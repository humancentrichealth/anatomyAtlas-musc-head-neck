# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Produce source-bound native head and neck leaves from ruled anatomical stations."""
from concurrent.futures import ThreadPoolExecutor
from importlib.util import module_from_spec,spec_from_file_location
from math import copysign,cos,dist,pi,sin,sqrt
import os
from pathlib import Path
import sys

import profiles as p

HERE=Path(__file__).resolve().parent
PROD=HERE.parent.parent
GOLD=PROD/"anatomy-wave59/limb-wrist-carpal-r2/author.py"
HISTORY=PROD/"anatomy-wave60/musc-head-neck-r2"
def load(name,path):
    spec=spec_from_file_location(name,path)
    obj=module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


w79=load("w79_assembly",PROD/"anatomy-wave79/limb-hand-joints-bilateral-r4/author.py")
A=w79.A
W=w79.W
W.HERE=HERE
CANON=HERE/"canonical"
RUN=HERE/os.environ.get("W80_P3_NATIVE","native-a")
JOB="MUSC-HEAD-NECK"
PRODUCER="w80-p3-musc-head-neck-complete"
ASSET="urn:qualia:anatomy:medical-atlas:muscular:adult-reference:female-bilateral-facial-expression-mastication-suprahyoid-infrahyoid-sternocleidomastoid-scalene-and-deep-prevertebral-suboccipital-muscles-skl2:r3"
SLUG=ASSET.rsplit(":",2)[-2]
WALL=ASSET+"#muscle-and-fascial-tissue"
CONTENTS=ASSET+"#preserved-visceral-and-neurovascular-tissues"
NEUTRAL=ASSET+"#unassigned-multiple-compartments"
KINDS=("visceral","carotid","interscalene")
CAVITIES=tuple(ASSET+"#"+s for s in ("pretracheal-visceral-fascial-compartment-lumen",
    "bilateral-carotid-sheath-neurovascular-lumen","interscalene-brachial-subclavian-cleft-lumen"))
REGIONS=("mid-visceral","right-carotid","left-carotid","right-interscalene","left-interscalene")
PLANES=(("axial-cervical-fascial-compartments-carotid-sheath",(0,1,0,.008)),
        ("coronal-mastication-pterygoid-scalene",(0,0,1,-.011)),
        ("midsagittal-oral-hyoid-prevertebral",(1,0,0,0)))
N_MUSCLE=20
N_FASCIA=64
N_TISSUE=40


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def normal(a):
    length=sqrt(sum(x*x for x in a))
    return tuple(x/length for x in a)


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def paired(rings,side):
    sign=1 if side=="right" else -1
    return [[(.001*sign*x,.001*y,.001*z) for x,y,z in (ring if sign==1 else ring[::-1])] for ring in rings]


def draft():
    return w79.draft().copy()


def loft(rows,name,rings,caps=True):
    return w79.loft(rows,name,rings,caps)


def merge(rows,name,parts):
    rows.extend((A.assemble_vibe(name+"_assembly",parts),f"let {name}={name}_assembly.mesh;"))
    return name


def profile_rings(data,count,axis=None,offset=0.,power=1.):
    rings=[]
    for i,(x,y,z,rx,rz) in enumerate(data):
        xyz=(x,y,z)
        tangent=normal(sub(data[min(i+1,len(data)-1)][:3],data[max(i-1,0)][:3]))
        if axis:
            tangent=axis
        ref=(0,0,1) if abs(tangent[2])<.91 else (0,1,0)
        u=normal(cross(tangent,ref))
        v=normal(cross(u,tangent))
        shape=lambda x:copysign(abs(x)**power,x)
        rings.append([tuple(c+(rx+offset)*shape(cos(2*pi*j/count))*a+(rz+offset)*shape(sin(2*pi*j/count))*b
                            for c,a,b in zip(xyz,u,v)) for j in range(count)])
    return rings


def tube(rows,name,side,data,n,axis=None,thickness=0.,power=1.):
    outside=profile_rings(data,n,axis,power=power)
    if thickness:
        inner=profile_rings(data,n,axis,-thickness,power)
        exterior,interior=paired(outside,side),paired(inner,side)
        pieces=(loft(rows,name+"_outer",exterior,False),
                loft(rows,name+"_inner",[ring[::-1] for ring in interior],False),
                loft(rows,name+"_proximal_rim",[interior[0],exterior[0]],False),
                loft(rows,name+"_distal_rim",[exterior[-1],interior[-1]],False))
        return merge(rows,name,pieces)
    return loft(rows,name,paired(outside,side))


def loop_rings(centre,rx,ry,depth,width):
    rings=[]
    for i in range(72):
        angle=2*pi*i/72
        x,y,z=centre
        lift=.83*cos(2*angle)
        local_width=width*(.86+.14*sin(angle)**2)
        rings.append([(x+(rx+local_width*cos(2*pi*j/20))*cos(angle),
                       y+(ry+local_width*cos(2*pi*j/20))*sin(angle),
                       z+lift+depth*(.87+.13*cos(angle)**2)*sin(2*pi*j/20)) for j in range(20)])
    return rings


ORBIT=( (30,132,51.5),18,11.8,2.0,2.25 )
ORIS=( (0,98,57.5),20,7.0,1.8,2.05 )


def orbicularis(rows,label,side,data):
    rings=loop_rings(*data)
    return loft(rows,label,paired([*rings,rings[0]],side),False)


def plexus(label):
    # Trunks rise above the artery, within the anterior/middle scalene interval.
    # Patient-specific root merging and axillary branching are outside this chart.
    layer={"upper":(4.2,2.6),"middle":(1.2,1.75),"lower":(-1.65,1.9)}[label]
    dy,dz=layer
    return [(44,-14+dy,-3+dz,1.15,1.18),(50,-17+dy,-2.8+dz,1.40,1.40),
        (57,-20+dy,-2.7+dz,1.42,1.42),(64,-23+dy,-2.6+dz,1.35,1.35),
        (71,-26+dy,-2.5+dz,1.32,1.35),(80,-33+dy,-2.7+dz,1.20,1.22)]


def boundary(rows,region):
    side,kind=region.split("-")
    axis=(0,1,0) if kind!="interscalene" else (1,0,0)
    thickness={"visceral":1.40,"carotid":1.07,"interscalene":1.30}[kind]
    power={"interscalene":.53,"visceral":.73,"carotid":1.}[kind]
    return tube(rows,region.replace("-","_")+"_fascia","right" if side=="mid" else side,p.FASCIA[kind],N_FASCIA,axis,thickness,power)


def contents(rows,region):
    side,kind=region.split("-")
    if kind=="visceral":
        return [tube(rows,t,"right",p.TISSUE[t],N_TISSUE,(0,1,0),th) for t,th in (("trachea",1.65),("esophagus",1.52))]+[
                tube(rows,l+"_thyroid",l,p.TISSUE["thyroid"],N_TISSUE,(0,1,0)) for l in ("right","left")]
    if kind=="carotid":
        fields=(("carotid-artery",.96),("internal-jugular-vein",.90),("vagus",0))
        return [tube(rows,region.replace("-","_")+"_"+t.replace("-","_"),side,p.TISSUE[t],N_TISSUE,(0,1,0),d) for t,d in fields]
    fields=[tube(rows,side+"_subclavian_artery",side,p.TISSUE["subclavian-artery"],N_TISSUE,(1,0,0),.98)]
    return fields+[tube(rows,side+"_"+t+"_plexus_trunk",side,plexus(t),N_TISSUE,(1,0,0)) for t in ("upper","middle","lower")]


def first_rib(side):
    return [(15,-41,-31,2.3,2.1),(28,-42,-29,2.5,2.0),(47,-43,-24,2.6,2.1),
            (61,-43,-17,2.7,2.4),(71,-44,-8,2.75,2.5),(72,-44,1,2.6,2.25),
            (67,-43.5,11,2.5,2.2),(53,-44,22,2.7,2.2),(38,-43,30,2.8,2.3),(25,-42,35,2.3,2.2)]


SECOND_RIB=[(23,-54,-42,1.8,1.9),(35,-55,-39,2.1,2.2),(49,-55,-36,2.4,2.3),
            (58,-55,-34.4,2.35,2.35),(69,-56,-30,2.3,2.3),(80,-57,-24,2.2,2.0)]


def muscle(rows,side,label):
    return tube(rows,side+"_"+label.replace("-","_"),side,p.MUSCLES[label][1],N_MUSCLE)


def bones(rows):
    result=[]
    for i,y in enumerate((-28.,-14.,0.,14.,28.,42.,56.)):
        start=y-5.3
        end=y+5.3
        widths=(14.4-.29*i,7.1-.14*i)
        z=-23.2+.26*i
        chart=[(0,start,z,*widths),(0,y,z+.4,widths[0]+.7,widths[1]+.55),(0,end,z,*widths)]
        result.append(tube(rows,"cervical_body_"+str(7-i),"right",chart,28,(0,1,0)))
    manubrium=[(0,-52,41,20,5.1),(0,-48,42.6,22,5.5),(0,-45.5,43,19.5,4.8)]
    result.append(tube(rows,"manubrial_attachment_surface","right",manubrium,30,(0,1,0)))
    return result


def gross(rows):
    parts=[]
    for side in ("right","left"):
        pieces=[muscle(rows,side,label) for label in p.MUSCLES]
        pieces.append(orbicularis(rows,side+"_orbicularis_oculi",side,ORBIT))
        pieces.append(tube(rows,side+"_first_rib",side,first_rib(side),N_MUSCLE))
        pieces.append(tube(rows,side+"_second_rib",side,SECOND_RIB,N_MUSCLE))
        pieces.extend(tube(rows,side+"_"+label.replace("-","_"),side,profile,28) for label,profile in p.SUPPORTS.items())
        pieces.append(tube(rows,side+"_subclavian_vein",side,p.TISSUE["subclavian-vein"],N_TISSUE,(1,0,0),.82))
        for kind in ("carotid","interscalene"):
            region=side+"-"+kind
            pieces.extend((boundary(rows,region),*contents(rows,region)))
        parts.append(merge(rows,side+"_head_neck",pieces))
    parts.extend((orbicularis(rows,"circumoral_sphincter","right",ORIS),
                  boundary(rows,"mid-visceral"),*contents(rows,"mid-visceral"),*bones(rows)))
    return merge(rows,"whole",parts)


def primary_rig():
    joints=[("cranio-cervical-root",None,(0,0,0,0)),("hyoid",0,(.32,.31,-.12,.12)),
            ("mandible",0,(.54,.42,-.15,.15)),("cervical-spine",0,(.46,.40,-.27,.27))]
    anchors=[]
    for side in ("right","left"):
        for label,(names,profile) in p.MUSCLES.items():
            parent=2 if label in ("temporalis","masseter","medial-pterygoid","lateral-pterygoid","buccinator") else (
                1 if label in ("anterior-digastric","posterior-digastric","stylohyoid","mylohyoid","geniohyoid","sternohyoid","sternothyroid","thyrohyoid","superior-omohyoid","inferior-omohyoid") else 3)
            idx=len(joints)
            joints.append((side+"-"+label,parent,(.20,.20,-.09,.09)))
            rings=paired(profile_rings(profile,N_MUSCLE),side)
            for j in (0,1):
                anchor=rings[0 if j==0 else -1][0]
                anchors.append((side+"-"+label+("-origin-" if j==0 else "-insertion-")+names[j],idx,anchor))
        for label,region,stations,parent in (
            ("orbicularis-oculi",ORBIT,((36,"medial-palpebral"),(0,"lateral-palpebral")),0),
            ("orbicularis-oris",ORIS,((0,"modiolus"),(14,"labial-segment")),2)):
            idx=len(joints)
            joints.append((side+"-"+label,parent,(.15,.15,-.12,.12)))
            rings=paired(loop_rings(*region),side)
            for station,label_attachment in stations:
                anchors.append((side+"-"+label+"-"+label_attachment,idx,rings[station][0]))
    joints.extend((iri,0,(0,0,0,0)) for iri in CAVITIES)
    return joints,anchors


def vec(a):
    return "["+",".join(A.fmt(x) for x in a)+"]"


def rig(rows):
    joints,anchors=primary_rig()
    records=[]
    for key,parent,limits in joints:
        iri=key if key.startswith("urn:") else ASSET+"#"+key
        parent_ref="" if parent is None else f"parent:{parent},"
        records.append(f'{{iri:"{iri}",{parent_ref}swing_twist_rad:{vec(limits)},solver_regime:0,epistemic_tier:6,observation_method:0,confidence_q8:158,flags:0,provenance_assertion_idx:0}}')
    links=[]
    for key,joint,point in anchors:
        pos=vec(point)
        links.append(f'{{iri:"{ASSET}#{key}",joint_a:0,joint_b:{joint},closure_type:0,anchor_a_m:{pos},anchor_b_m:{pos},'
                     'stiffness_n_m:7.5,damping_n_s_m:0.34,rest_angle_rad:0.0,tolerance_m:0.0001,provenance_word:0}')
    rows.append('let rigged=capability.invoke("hypermedia.kinetics.compile_skl2_rig",{source:sealed.asset,joints:['
                +",".join(records)+"],loop_closures:["+ ",".join(links)+"]});")


def stem(scope):
    return SLUG if scope=="whole" else scope+"-registered"


def cut_plane(region):
    side,kind=region.split("-")
    if kind=="interscalene":
        return (1,0,0,-.0603 if side=="right" else .0603)
    return (0,1,0,.0102)


def field(scope):
    rows=draft()
    cavity=NEUTRAL
    tissue=WALL
    padding=.003
    if scope=="whole":
        mesh=gross(rows)
        planes=PLANES
    else:
        side,kind,mode=scope.split("-")
        region=side+"-"+kind
        planes=((scope,cut_plane(region)),)
        if mode=="interface":
            cavity=CAVITIES[KINDS.index(kind)]
            mesh=boundary(rows,region)
        else:
            items=contents(rows,region)
            if mode=="populated":
                items.append(boundary(rows,region))
            else:
                tissue=CONTENTS
            mesh=merge(rows,"regional",items)
    rows.append(f'let sealed=capability.invoke("hypermedia.manifold.seal_sdf_brick_10d",{{mesh:{mesh},entity_iri:"{ASSET}",'
                f'wall_iri:"{tissue}",lumen_iri:"{cavity}",resolution:{56 if scope=="whole" else 48},padding:{padding},narrow_band_voxels:4.0}});')
    asset="sealed.asset"
    if scope=="whole":
        rig(rows)
        asset="rigged.container_10d"
    bank={stem(scope)+".10d":asset,stem(scope)+".sdfb":"sealed.field"}
    for i,(key,plane) in enumerate(planes):
        rows.append(f'let cut_{i}=capability.invoke("hypermedia.manifold.configure_interactive_cutaway",{{source:{asset},plane_abcd:{vec(plane)}}});')
        bank["sections/"+key+".json"]=f"cut_{i}.descriptor"
    return W.produce(RUN/("field-"+scope),A.file_bank(rows,bank))


def raw():
    rows=draft()
    mesh=gross(rows)
    rows.append(f'let leaf=capability.invoke("hypermedia.manifold.compile_10d",{{mesh:{mesh},entity_iri:"{ASSET}"}});')
    return W.produce(RUN/"geometry",A.file_bank(rows,{"whole.10d":"leaf"}))


def roles():
    rows=draft()
    bank={}
    for side in ("right","left"):
        geometry={
            "anterior-scalene":muscle(rows,side,"anterior-scalene"),
            "middle-scalene":muscle(rows,side,"middle-scalene"),
            "posterior-scalene":muscle(rows,side,"posterior-scalene"),
            "first-rib":tube(rows,side+"_first_rib_role",side,first_rib(side),N_MUSCLE),
            "second-rib":tube(rows,side+"_second_rib_role",side,SECOND_RIB,N_MUSCLE),
            "subclavian-vein":tube(rows,side+"_subclavian_vein_role",side,p.TISSUE["subclavian-vein"],N_TISSUE,(1,0,0),.82)}
        for label,mesh in geometry.items():
            key=side+"-"+label
            token=mesh+"_role_asset"
            rows.append(f'let {token}=capability.invoke("hypermedia.manifold.compile_10d",{{mesh:{mesh},entity_iri:"{ASSET}#{key}"}});')
            bank["anatomical-roles/"+key+".10d"]=token
    return W.produce(RUN/"roles",A.file_bank(rows,bank))


SCOPES=tuple(region+"-"+mode for region in REGIONS for mode in ("interface","contents","populated"))

if __name__=="__main__":
    if "probe" in sys.argv:
        print(raw(),flush=True)
    if "roles" in sys.argv:
        print(roles(),flush=True)
    if "field" in sys.argv:
        names=sys.argv[sys.argv.index("field")+1:] or SCOPES
        with ThreadPoolExecutor(max_workers=3) as pool:
            for path in pool.map(field,names):
                print(path,flush=True)
