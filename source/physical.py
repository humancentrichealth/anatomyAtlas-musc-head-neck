# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Count actual occupied tissue footprints on native sectional interfaces."""
import json
from math import dist
import os
from pathlib import Path
import sys

import author as m
import native_cap_audit as audit

prior=m.load("w79_footprint",m.PROD/"anatomy-wave79/limb-hand-joints-bilateral-r4/physical.py")
area,inside,centre=prior.area,prior.inside,prior.centre
LOCAL=m.HERE/os.environ.get("W80_P3_LOCAL_NATIVE",m.RUN.name)


def source_run(scope):
    return m.RUN if scope=="whole" else LOCAL


def source(scope):
    root=source_run(scope)/("field-"+scope)/"export"
    leaf=root/(m.stem(scope)+".10d")
    return leaf,leaf.with_suffix(".sdfb"),root/"sections"/(scope+".json")


def descriptor(scope):
    leaf,field,path=source(scope)
    content=json.loads(path.read_bytes())
    assert content["source_sha256"]==m.A.sha(leaf)
    assert m.A.section_bytes(leaf,24)==field.read_bytes()
    return content


def member(scope):
    return "outputs/sections/"+scope+".json"


def near(loop,choices):
    return min(choices,key=lambda p:dist(centre(loop),centre(p))+350*abs(area(loop)-area(p)))


def tissue_at(point,loops):
    return sum(inside(point,p) for p in loops)%2==1


def body_loops(loops):
    return [loop for loop in loops if sum(inside(loop[0],other) for other in loops if other is not loop)%2==0]


def axis_projection(plane):
    axis=max(range(3),key=lambda k:abs(plane[k]))
    return axis,[i for i in range(3) if i!=axis]


def world(q,plane):
    axis,indices=axis_projection(plane)
    p=[0.,0.,0.]
    for i,v in zip(indices,q):
        p[i]=v*1e-8
    p[axis]=(-plane[3]-sum(p[k]*plane[k] for k in indices))/plane[axis]
    return p


def interscalene_roles(side,full_surface):
    cut=m.cut_plane(side+"-interscalene")
    source_leaf,_,_=source(side+"-interscalene-interface")
    inner=min(audit.mesh_planes(source_leaf,cut),key=area)
    lo_y,lo_z=(min(p[i] for p in inner)*1e-5 for i in (0,1))
    hi_y,hi_z=(max(p[i] for p in inner)*1e-5 for i in (0,1))
    directory=m.CANON/"export"/"anatomical-roles"
    roles={}
    for key in ("anterior-scalene","middle-scalene","posterior-scalene","first-rib","second-rib","subclavian-vein"):
        witness=directory/(side+"-"+key+".10d")
        points,_,_,_=audit.geometry(witness)
        sample=[min(dist(v,p) for p in full_surface) for v in points[::max(1,len(points)//16)]]
        assert max(sample)<.0001,(key,max(sample))
        contours=audit.mesh_planes(witness,cut)
        roles[key]={"leaf":m.A.pin(witness),"primarySurfaceSampleMaxDriftM":max(sample),
                    "exactNativeContours":len(contours),
                    "minimumYmm":min((p[0]*1e-5 for c in contours for p in c),default=None),
                    "maximumYmm":max((p[0]*1e-5 for c in contours for p in c),default=None),
                    "minimumZmm":min((p[1]*1e-5 for c in contours for p in c),default=None),
                    "maximumZmm":max((p[1]*1e-5 for c in contours for p in c),default=None)}
    bounds=roles
    assert bounds["anterior-scalene"]["minimumZmm"]>hi_z
    assert bounds["middle-scalene"]["maximumZmm"]<lo_z
    assert bounds["first-rib"]["maximumYmm"]<lo_y
    assert bounds["subclavian-vein"]["minimumZmm"]>bounds["anterior-scalene"]["maximumZmm"]
    return {"side":side,"planeAbcd":cut,"interfaceBoundsYZmm":[lo_y,lo_z,hi_y,hi_z],"roles":roles,
            "relations":"Native anterior and middle scalene contours straddle the intact interface in depth, the first rib lies inferior, and the native subclavian vein lies anterior to anterior scalene."}


def measure(region,primary):
    cut=region+"-interface"
    intact=region+"-contents"
    pop=region+"-populated"
    leaf,field,_=source(cut)
    filled,filled_field,_=source(intact)
    occupied,pop_field,_=source(pop)
    d=descriptor(cut)
    t=descriptor(intact)
    pop_d=descriptor(pop)
    plane=d["plane_abcd"]
    assert plane==t["plane_abcd"]==pop_d["plane_abcd"]
    axis,indices=axis_projection(plane)
    loops=audit.mesh_planes(leaf,plane)
    assert len(loops)==2,(region,[area(p) for p in loops])
    inner=min(loops,key=area)
    full=audit.mesh_planes(primary,plane)
    primary_inner=near(inner,full)
    materials=audit.mesh_planes(filled,plane)
    boundaries=body_loops(materials)
    comparison=[]
    for material in materials:
        counterpart=near(material,full)
        comparison.append({"identityAreaMm2":area(material),"centreM":world(centre(material),plane),
            "centreErrorMm":dist(centre(material),centre(counterpart))*1e-5,
            "relativeAreaError":abs(area(material)-area(counterpart))/area(material)})
    r=audit.exact_centroid_filter(field,leaf,plane)
    points,components=audit.section_caps(field,plane)
    inside_interface=[c for c in points if inside(tuple(c[k]*1e8 for k in indices),inner)]
    supported=sum(tissue_at(tuple(c[k]*1e8 for k in indices),materials) for c in inside_interface)
    max_centre=max((z["centreErrorMm"] for z in comparison),default=float("inf"))
    outside=sum(not inside(point,inner) for loop in boundaries for point in loop)
    model,sgn,integer,physical,_,_=audit.renderer_field(pop_field)
    seed=world(centre(inner),plane)
    route=audit.inspect_routes(field,{"interface":seed})
    lattice=integer(seed)
    kept=0
    residual=0
    for a in range(model["dim"][indices[0]]):
        for b in range(model["dim"][indices[1]]):
            q=list(lattice)
            for i,v in zip(indices,(a,b)):
                q[i]=v
            q=tuple(q)
            w=physical(q)
            coord=tuple(w[i]*1e8 for i in indices)
            if not inside(coord,inner):
                continue
            if tissue_at(coord,materials) and sgn(q)<0:
                kept+=1
            elif not any(inside(coord,poly) for poly in boundaries) and sgn(q)>0:
                residual+=1
    return {**m.A.RIGHTS_JSON,"region":region,"planeAbcd":plane,"intactPrimary":m.A.pin(primary),
        "source":m.A.pin(leaf),"registeredField":m.A.pin(field),"intactTissueSource":m.A.pin(filled),
        "intactTissueField":m.A.pin(filled_field),"populatedSource":m.A.pin(occupied),"populatedField":m.A.pin(pop_field),
        "compartmentOccupancy":"tissue-occupied-dissection-interface","target":m.CAVITIES[m.KINDS.index(region.split("-")[1])],
        "nativeRawLumenTriangles":d["lumen_triangles"],"trueOccupiedTriangles":supported,
        "excludedUnoccupiedClearanceTriangles":len(inside_interface)-supported,
        "excludedBoundaryTriangles":len(points)-len(inside_interface),"offTargetComponents":r["offTargetComponents"],
        "wallTriangles":d["cut_wall_triangles"],"intactTissueTriangles":t["cut_wall_triangles"],
        "rawPopulatedPositiveTriangles":pop_d["lumen_triangles"],
        "physicalCapAreaMm2":area(inner),"pairedPrimaryAreaMm2":area(primary_inner),
        "pairedPrimaryCentreDriftMm":dist(centre(inner),centre(primary_inner))*1e-5,
        "tissueBoundaryCount":len(boundaries),"tissueSectionContours":comparison,
        "maximumTissueCentreDriftMm":max_centre,"tissueBoundaryVerticesOutside":outside,
        "materialParityRule":"Even nesting remains void. Airway, oesophageal, and vascular lumen centroids do not count as preserved removed tissue.",
        "radialDepth":prior.radial_bounds(boundaries,inner)["radialDepth"] if not outside else [],
        "matchedNegativeMaterialNodes":kept,"residualPositiveNodesOutsideFilledEnvelopes":residual,
        "openCropRoute":route["anchors"]["interface"]}


if __name__=="__main__":
    primary=m.RUN/"geometry/export/whole.10d"
    for region in sys.argv[1:] or m.REGIONS:
        try:
            data=measure(region,primary)
            m.A.write_json(m.RUN/"measurements"/(region+".json"),data)
            print({k:data[k] for k in ("region","trueOccupiedTriangles","wallTriangles","intactTissueTriangles",
                     "offTargetComponents","pairedPrimaryCentreDriftMm","tissueBoundaryCount","tissueBoundaryVerticesOutside")},flush=True)
        except (ValueError,FileNotFoundError,AssertionError) as error:
            print(region,type(error).__name__,str(error),flush=True)
