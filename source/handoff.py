# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Check native packages and freeze the bilateral target evidence."""
import json
from math import dist
from pathlib import Path
from struct import unpack_from

import author as m
import complete as package
import native_cap_audit as audit
import physical as g
import profiles as profile
import semantics as semantic

A=m.A
C=m.CANON
ROUTE_REVIEW=m.HERE/"supervisor/independent-native-external-crop-routes.json"
ROUTE_REVIEW_SHA="6885679f65b2581caf3292547908ad23f9b15dac0935f044e17d5b5cf6afff43"
FAILED_ROUTE=m.HERE/"evidence-before-route-correction/right-interscalene-interface-metrology.json"


def read(path):
    return json.loads(Path(path).read_bytes())


def term_hash(iri):
    result=0xcbf29ce484222325
    for b in iri.encode():
        result=((result^b)*0x100000001b3)&0xffffffffffffffff
    return result&0x0fffffffffffffff


def native_geometry():
    leaf=package.LEAF
    v,_,_,digest=audit.geometry(leaf)
    raw=m.RUN/"whole-geometric-screen.json"
    screen=read(raw) if raw.exists() else {}
    if screen.get("meshSHA256")!=digest:
        screen=audit.screen(leaf)
        A.write_json(raw,{**A.RIGHTS_JSON,**screen})
    assert screen["triangles"]>=6000 and screen["unbalancedEdges"]==screen["properCrossings"]==0,screen
    assert set(map(int,screen["edgeMultiplicity"]))=={2}
    data=A.section_bytes(leaf,16)
    terms=A.section_bytes(leaf,8)
    joints,closures=unpack_from("<HH",data,8)
    model,anchors=m.primary_rig()
    assert data[:4]==b"SKL2" and (joints,closures)==(len(model),len(anchors))
    for i,(name,parent,_) in enumerate(model):
        name=name if name.startswith("urn:") else m.ASSET+"#"+name
        hid,actual=unpack_from("<QH",data,32+i*64)
        assert hid==term_hash(name) and actual==(65535 if parent is None else parent) and name.encode() in terms
    frames=[]
    for i,(name,joint,expected) in enumerate(anchors):
        at=32+64*(joints+i)
        hid,ja,jb=unpack_from("<QHH",data,at)
        ap,bp=unpack_from("<3f",data,at+16),unpack_from("<3f",data,at+28)
        nearest=min(v,key=lambda point:dist(point,ap))
        assert hid==term_hash(m.ASSET+"#"+name) and ja==0 and jb==joint and ap==bp and dist(ap,expected)<2e-8
        assert dist(nearest,ap)<.0001
        frames.append({"iri":m.ASSET+"#"+name,"coordinateM":ap,"jointIndex":joint,
                       "nativeEndpoint":nearest,"physicalVertexDriftM":dist(nearest,ap)})
    references={key:[v for ring in m.profile_rings(row,28) for v in ring] for key,row in profile.SUPPORTS.items()}
    references["first-rib"]=[v for ring in m.profile_rings(m.first_rib("right"),m.N_MUSCLE) for v in ring]
    coupled=[]
    sites={"masseter":("zygomatic-arch","mandible"),"medial-pterygoid":(None,"mandible"),
           "mylohyoid":("mandible","hyoid"),"geniohyoid":("mandible","hyoid"),
           "sternohyoid":(None,"hyoid"),"thyrohyoid":(None,"hyoid"),
           "anterior-scalene":(None,"first-rib"),"middle-scalene":(None,"first-rib"),
           "obliquus-capitis-superior":(None,"lateral-occipital-surface"),
           "rectus-capitis-posterior-major":(None,"lateral-occipital-surface")}
    for side in ("right","left"):
        for muscle,spots in sites.items():
            for i,bone in enumerate(spots):
                if bone is None:
                    continue
                tissue=m.paired(m.profile_rings(profile.MUSCLES[muscle][1],m.N_MUSCLE),side)[0 if i==0 else -1]
                skeletal=m.paired([references[bone]],side)[0]
                a,b=min(((a,b) for a in tissue for b in skeletal),key=lambda pair:dist(*pair))
                a,b=(min(v,key=lambda q:dist(q,x)) for x in (a,b))
                coupled.append({"side":side,"tissue":muscle,"endpoint":"origin" if i==0 else "insertion",
                    "osseousSupport":bone,"nativeTissueVertexM":a,"nativeBoneVertexM":b,"closestSampledEndpointMm":1000*dist(a,b)})
    path=C/"geometry-qualification.json"
    A.write_json(path,{**A.RIGHTS_JSON,"source":A.pin(leaf),"topology":screen,"nativeJoints":joints,
        "nativeAnchorWitnesses":frames,"physicalOsseousReferenceApproaches":coupled,
        "interscaleneRelations":[g.interscalene_roles(side,v) for side in ("right","left")],
        "attachmentScope":"Native muscle origins and insertions use exact endpoint controls. Osseous approaches are measured samples on retained skeletal references."})
    return path,screen


def actual_wall_crossings(leaf,points):
    vertices,triangles,_,_=audit.geometry(leaf)
    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))
    hits=[]
    for step,(p,q) in enumerate(zip(points,points[1:])):
        ray=m.sub(q,p)
        for face,(i,j,k) in enumerate(triangles):
            a,b,c=vertices[i],vertices[j],vertices[k]
            if any(max(p[x],q[x])<min(a[x],b[x],c[x]) or min(p[x],q[x])>max(a[x],b[x],c[x]) for x in range(3)):
                continue
            first,second=m.sub(b,a),m.sub(c,a)
            h=m.cross(ray,second)
            det=dot(first,h)
            if abs(det)<1e-16:
                continue
            s=m.sub(p,a)
            u=dot(s,h)/det
            t=m.cross(s,first)
            v=dot(ray,t)/det
            fraction=dot(second,t)/det
            if u>=-1e-7 and v>=-1e-7 and u+v<=1+1e-7 and 1e-7<fraction<1-1e-7:
                hits.append({"segment":step,"nativeTriangle":face})
    return hits


def verified_crop_route(region,data,scope):
    review=A.pin(ROUTE_REVIEW,ROUTE_REVIEW_SHA)
    reported=read(ROUTE_REVIEW)["regions"][region]
    leaf,field,_=g.source(scope)
    assert reported["source"]==A.pin(leaf) and reported["field"]==A.pin(field)
    path=reported["selectedSignedPathMetres"]
    _,sample,nearest,world,in_bounds,edge=audit.renderer_field(field)
    nodes=[nearest(p) for p in path]
    assert all(in_bounds(n) and dist(p,world(n))<2e-9 for p,n in zip(path,nodes))
    assert all(m.sub(b,a) in audit.TET_EDGES for a,b in zip(nodes,nodes[1:]))
    minimum=min(sample(n) for n in nodes)
    assert minimum>0 and abs(minimum-reported["minimumTruePositiveDistanceMetres"])<1e-9
    assert edge(nodes[-1]) and reported["terminalGridBoundary"]
    hits=actual_wall_crossings(leaf,path)
    assert len(hits)==reported["actualNativeWallCrossings"]==0
    original=data["openCropRoute"]
    raw_hits=actual_wall_crossings(leaf,original["exteriorPathM"])
    assert len(raw_hits)==reported["rawArchivedShortestRouteCrossings"]
    data["openCropRoute"]={"exterior":True,"exteriorPathM":path,"minimumSignedDistanceM":minimum,
        "terminalGridBoundary":True,"nativeWallCrossings":0,"independentReview":review}
    if raw_hits:
        archived=A.pin(FAILED_ROUTE)
        assert read(FAILED_ROUTE)["openCropRoute"]==json.loads(json.dumps(original))
        data["diagnosticRejectedShortestRoute"]={**original,"nativeWallCrossings":raw_hits,
            "status":"failed-native-wall-clearance","previousMetrology":archived}
    return review


def qualified(region):
    scope=region+"-interface"
    data=g.measure(region,package.LEAF)
    assert data["trueOccupiedTriangles"]>=350 and data["offTargetComponents"]==0,data
    assert data["wallTriangles"]>=200 and data["intactTissueTriangles"]>=200,data
    assert data["tissueBoundaryVerticesOutside"]==0 and data["matchedNegativeMaterialNodes"]>0,data
    assert data["pairedPrimaryCentreDriftMm"]<.08 and data["maximumTissueCentreDriftMm"]<.08,data
    assert data["radialDepth"] and data["openCropRoute"]["exterior"],data
    route_review=verified_crop_route(region,data,scope)
    path=C/"review"/(region+"-interface-metrology.json")
    A.write_json(path,data,overwrite=True)
    proof=A.pin(path)
    return {"side":region.split("-")[0],"member":g.member(scope),"sourceSha256":data["source"]["sha256"],
        "genuineLumenTriangles":data["trueOccupiedTriangles"],"offTargetComponents":0,
        "excludedBoundaryTriangles":data["nativeRawLumenTriangles"]-data["trueOccupiedTriangles"],
        "mode":"occupied-interface","intactPrimarySha256":data["intactPrimary"]["sha256"],
        "intactTissueSection":g.member(region+"-contents"),"intactTissueIri":m.CONTENTS,
        "intactTissueSourceSha256":data["intactTissueSource"]["sha256"],"qualifiedIntactTissueTriangles":data["intactTissueTriangles"],
        "radialDepth":data["radialDepth"],"boundaryComparison":proof,"intactRegistrationEvidence":proof,"cutawayReceipt":proof,
        "nativeWallClearCropRoute":route_review,
        "sameCoordinateInterfaceProof":"The cavity centroids must fall inside the native interface and an odd parity of preserved tissue contours. Even-nested tracheal, oesophageal or vascular voids and residual clearance are excluded in the intact comparison.",
        "artifacts":[proof,route_review,*([A.pin(FAILED_ROUTE)] if region=="right-interscalene" else []),
                     *[A.pin(path) for mode in ("interface","contents","populated") for path in g.source(region+"-"+mode)]]}


def freeze():
    metrology,topology=native_geometry()
    assert A.sha(package.PRIMARY)==A.sha(package.STRICT)
    model=read(C/"model-validation.json")["response"]["result"]
    assert (model.get("structuredContent") or json.loads(model["content"][0]["text"]))["status"]=="pass"
    assert read(C/"verify-native.json")["overall_technical_status"]=="pass"
    by_kind={}
    for r in m.REGIONS:
        by_kind.setdefault(r.split("-")[1],[]).append(qualified(r))
    targets={iri:{**by_kind[kind][0],"counterparts":by_kind[kind][1:]} for kind,iri in zip(m.KINDS,m.CAVITIES)}
    planes={key:{"member":g.member(key),"reason":"Exact whole-model comparison with neutral region labels; measured focus is in the source-bound registered sections."} for key,_ in m.PLANES}
    sections={}
    for path in (package.X/"sections").glob("*.json"):
        key=path.stem
        leaf=package.LEAF if key in planes else package.X/(m.stem(key)+".10d")
        data=read(path)
        assert data["source_sha256"]==A.sha(leaf)
        if key in planes:
            assert data["cut_wall_triangles"]>=200,(key,data)
        sections[key]={"member":g.member(key),"sourceMember":"outputs/"+leaf.name,"sourceSha256":A.sha(leaf),
            "plane":data["plane_abcd"],"wallTriangles":data["cut_wall_triangles"],"lumenTriangles":data["lumen_triangles"],
            "pickGroups":data["pick_groups"]}
    report=C/"target-and-plane-qualification.json"
    A.write_json(report,{**A.RIGHTS_JSON,"targetReviews":targets,"planeReviews":planes,"nativeSections":sections},overwrite=True)
    baseline=Path("C:/github/anatomy")
    ledger=baseline/"working/medical-atlas/production-wave-79/active-release.json"
    historic=next(row for row in read(ledger)["jobs"] if row["job"]==m.JOB)
    assert historic["assetId"]==semantic.PRIOR
    lineage=C/"historic-lineage.json"
    A.write_json(lineage,{**A.RIGHTS_JSON,"release":A.pin(ledger),"predecessor":historic["assetId"],
        "verifiedCanonicalFiles":{key:A.pin(m.w79.native_path(baseline/record["path"]),record["sha256"])
                                  for key,record in historic["files"].items()},
        "relationship":"Earlier atlas identity and comparison baseline. The current geometry is a separate registered head and neck reconstruction."})
    files={"leaf":A.pin(package.LEAF),"field":A.pin(package.FIELD),"bundle":A.pin(package.PRIMARY),
           "structureVault":A.pin(C/(m.SLUG+".q42")),"elementVault":A.pin(C/"element.q42")}
    views={key:A.pin(package.PREVIEW/(label+"-view-assumed.png")) for key,label in (
        ("front","front"),("side","side"),("threeQuarter","three-quarter"))}
    receipts=[A.pin(path) for path in (metrology,report,lineage,C/"model-validation.json",C/"parameter-ledger.json",
        C/"semantic-parity.json",C/"source-register.json",C/"hmc-member-evidence.json",C/"verify-native.json",
        package.PREVIEW/"review-receipt.json",*sorted((C/"review").glob("*.json")))]
    row={"job":m.JOB,"assetId":m.ASSET,"producer":m.PRODUCER,"scope":semantic.SCOPE,"openScope":semantic.OPEN,
            "mode":"repaired","packageRoot":str(m.HERE),"files":files,"strictHmc":A.pin(package.STRICT),
            "threeViews":views,"reviewEvidence":receipts}
    selection=m.HERE/"selection.json"
    A.write_json(selection,{**A.RIGHTS_JSON,"schema":"qualia.anatomy.wave80.selection/v1","rows":[row]},overwrite=True)
    all_pins=[A.pin(selection),row["strictHmc"],*files.values(),*views.values(),*receipts]
    for views_in_target in by_kind.values():
        for obs in views_in_target:
            all_pins.extend(obs["artifacts"])
    for path in (Path(__file__),C/"source.vibe",C/"repack.vibe",m.RUN/"geometry/export/whole.10d",m.RUN/"whole-geometric-screen.json",
                *package.X.rglob("*"),*(C/"supplementary").rglob("*")):
        if path.is_file():
            all_pins.append(A.pin(path))
    result={**A.RIGHTS_JSON,"schema":"qualia.anatomy.producer-handoff/v1","job":m.JOB,"assetId":m.ASSET,"producer":m.PRODUCER,
        "candidateRun":"canonical","geometryAttempt":m.RUN.name,"hmc":str(package.PRIMARY),
        "candidateMember":"outputs/"+package.LEAF.name,"fieldMember":"outputs/"+package.FIELD.name,
        "meshTriangleCount":topology["triangles"],"reopenMatch":True,"scope":semantic.SCOPE,"openScope":semantic.OPEN,
        "targetReviews":targets,"planeReviews":planes,"sections":sections,
        "artifacts":list({p["path"]:p for p in all_pins}.values())}
    print(A.write_json(m.HERE/"producer-handoff.json",result,overwrite=True),flush=True)


if __name__=="__main__":
    freeze()
