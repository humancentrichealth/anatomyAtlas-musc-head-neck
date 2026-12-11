# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Two exact Q42 projections of the native muscle and compartment partonomy."""
import json
from pathlib import Path

import author as m
import profiles as p

A=m.A
C=m.CANON
NS=A.NS
PREFIX=f"""@prefix a: <{NS}> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
"""
SCOPE="Bilateral facial expression, mastication, supra- and infrahyoid, cervical, prevertebral and suboccipital muscles. The preserved pretracheal, carotid and interscalene regions distinguish visceral tissues, vessel walls, neural tissue and residual anatomical clearance."
OPEN="Synthetic adult reference with authored muscle thickness and fascial spans. The intrasheath arterial, venous, tracheal and oesophageal lumina retain their separate identities. The scored regions are registered occupied connective-tissue dissection interfaces. The model uses a representative internal jugular and vagal relation. Subclavian vein remains anterior to anterior scalene. Patient-specific variation, fluid perfusion, cranio-cervical muscle force and clinical acceptance remain pending."
PRIOR="urn:qualia:anatomy:medical-atlas:muscular:adult-reference:female-mastication-and-cervical-strap-sternocleidomastoid-skl2:r2"
LITERATURE=(("https://pmc.ncbi.nlm.nih.gov/articles/PMC5244460/","Peri-oesophageal connective-tissue layers in cadaveric histology and imaging"),
 ("https://www.jstage.jst.go.jp/article/ofaj/84/2/84_2_49/_article/-char/en","Histology of the human carotid sheath"),
 ("https://pubmed.ncbi.nlm.nih.gov/28145065/","Cadaveric variation of the cervical vagus within the carotid sheath"),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC13634181/","Cadaveric relationships of the anterior scalene, middle scalene, artery and plexus"),
 ("https://pmc.ncbi.nlm.nih.gov/articles/PMC7973677/","Imaging of nerve roots and subclavian artery above the first rib"))
TERMS={"temporalis":("0001598","temporalis muscle",49006),
       "masseter":("0001597","masseter muscle",48996),
       "medial-pterygoid":("0006718","medial pterygoid muscle",49011),
       "lateral-pterygoid":("0006719","lateral pterygoid muscle",49015),
       "mylohyoid":("0001564","mylohyoid muscle",46320),
       "sternohyoid":("0001107","sternohyoid muscle",13341)}
CONTENTS={"visceral":("trachea","esophagus","left-thyroid","right-thyroid"),
          "carotid":("carotid-artery","internal-jugular-vein","vagus"),
          "interscalene":("subclavian-artery","upper-plexus-trunk","middle-plexus-trunk","lower-plexus-trunk")}


def query(vault,text):
    return json.loads(m.W.native(C,["sparql","--vault",vault,"--query",text,"--format","json","--limit",1000]).stdout)["bindings"]


def ontology():
    cases={}
    rdf="http://www.w3.org/2000/01/rdf-schema#label"
    for subject,(uberon,label,fma) in TERMS.items():
        urls=(
          ("http://purl.obolibrary.org/obo/UBERON_"+uberon,Path("C:/github/ontology/biomedical/uberon/uberon.q42"),"uberonBroaderReference",label),
          ("http://purl.org/sig/ont/fma/fma"+str(fma),Path("C:/github/ontology/biomedical/FMA/fma.q42"),"fmaBroaderReference",label.removesuffix(" muscle")))
        confirmed=[]
        for term,source,predicate,expected in urls:
            rows=query(source,f"SELECT ?label WHERE {{ <{term}> <{rdf}> ?label }}")
            accepted=[r for r in rows if r["?label"].removesuffix("@en").strip('"').casefold()==expected.casefold()]
            assert accepted,(subject,term,expected,rows)
            confirmed.append({"term":term,"predicate":predicate,"expectedSourceLabel":expected,"actualLabels":accepted,
                              "ontologyVault":A.pin(source),"laterality":"The reference is broader than each sided muscle."})
        cases[subject]=confirmed
    return cases


def graph(terms):
    root=m.ASSET
    rights=f'<{root}> dct:rights "{A.RIGHTS}" ; dct:license <{A.LICENSE_IRI}> .\n'
    parts=[f'<{root}> a a:HumanAnatomy ; rdfs:label "Bilateral facial and cervical muscles and fascial compartments" ; dct:isVersionOf <{PRIOR}> .',
           f'<{m.WALL}> a a:MusculofascialWall ; a:partOf <{root}> .',
           f'<{m.CONTENTS}> a a:RegisteredCompartmentTissue ; a:partOf <{root}> .',
           f'<{m.NEUTRAL}> a a:UnassignedMultipleCompartmentPick .']
    for label,cavity in zip(m.KINDS,m.CAVITIES):
        parts.append(f'<{cavity}> a a:NamedCavityReference ; a:partOf <{m.WALL}> ; a:compartmentOccupancy "tissue-occupied-dissection-interface" ; a:retainedTissue <{m.CONTENTS}> ; rdfs:label "{label} fascia and connective-tissue interface" .')
    for side in ("right","left"):
        parent=f"{root}#{side}-musculature"
        parts.append(f'<{parent}> a a:HeadNeckMuscularRegion ; a:partOf <{root}> ; a:side "{side}" .')
        for label in (*p.MUSCLES,"orbicularis-oculi","orbicularis-oris"):
            muscle=f"{root}#{side}-{label}"
            parts.append(f'<{muscle}> a a:SkeletalMuscle ; a:partOf <{parent}> ; rdfs:label "{side} {label.replace("-"," ")}" .')
            for linked in terms.get(label,[]):
                parts.append(f'<{muscle}> a:{linked["predicate"]} <{linked["term"]}> .')
        parts.append(f'<{root}#{side}-subclavian-vein> a:anteriorTo <{root}#{side}-anterior-scalene> ; a:outsideCompartment <{root}#{side}-interscalene> .')
        parts.append(f'<{root}#{side}-interscalene> a:boundedAnteriorlyBy <{root}#{side}-anterior-scalene> ; a:boundedPosteriorlyBy <{root}#{side}-middle-scalene> ; a:boundedInferiorlyBy <{root}#{side}-first-rib> .')
        parts.append(f'<{root}#{side}-carotid-vagus> a:posteriorTo <{root}#{side}-carotid-carotid-artery>, <{root}#{side}-carotid-internal-jugular-vein> .')
        parts.append(f'<{root}#{side}-carotid-carotid-artery> a:medialTo <{root}#{side}-carotid-internal-jugular-vein> .')
    for region in m.REGIONS:
        side,kind=region.split("-")
        cavity=m.CAVITIES[m.KINDS.index(kind)]
        lesion=f"{root}#{region}"
        section=f"{root}#section-{region}-interface"
        plane=",".join(A.fmt(v) for v in m.cut_plane(region))
        parts.extend((f'<{lesion}> a a:FascialCompartment ; a:partOf <{cavity}> ; a:side "{side}" .',
            f'<{section}> a a:NamedRegionalSection ; a:sectionLumen <{cavity}> ; a:plane "{plane}" .',
            f'<{root}#section-{region}-contents> a a:IntactTissueSection ; a:sectionTissue <{m.CONTENTS}> ; a:sameCoordinateSection <{section}> .'))
        for content in CONTENTS[kind]:
            parts.append(f'<{root}#{region}-{content}> a:containedIn <{lesion}> .')
    for key,joint,point in m.primary_rig()[1]:
        values=",".join(A.fmt(v) for v in point)
        parts.append(f'<{root}#{key}> a a:NativeMuscleAnchor ; a:meshCoordinateMetres "{values}" .')
    parts.extend(f'<{root}> dct:references <{url}> .' for url,_ in LITERATURE)
    return rights,"\n".join(parts)+"\n"


def compile():
    C.mkdir(exist_ok=True)
    links=ontology()
    rights,statements=graph(links)
    shapes=PREFIX+"""a:CavityShape a sh:NodeShape ; sh:targetClass a:NamedCavityReference ; sh:property a:FascialParent, a:OccupiedKind .
a:FascialParent sh:path a:partOf ; sh:minCount 1 ; sh:maxCount 1 .
a:OccupiedKind sh:path a:compartmentOccupancy ; sh:minCount 1 ; sh:maxCount 1 .
a:NamedSectionShape a sh:NodeShape ; sh:targetClass a:NamedRegionalSection ; sh:property a:PickTarget .
a:PickTarget sh:path a:sectionLumen ; sh:minCount 1 ; sh:maxCount 1 .
"""
    manifest=f'''schema: yaml-ld-q42/v2
id: "{m.ASSET}"
copyright: "{A.RIGHTS}"
license: "{A.LICENSE}"
license_iri: "{A.LICENSE_IRI}"
units: metre
geometry:
  leaf: export/{m.SLUG}.10d
  field: export/{m.SLUG}.sdfb
  spatial_resolutions: [56,48]
multiscale_strata_l0_l6:
  L0: Signed anatomy surfaces and exact section metrology
  L1: Cranio-cervical SKL2 axes and native endpoint witnesses
  L2: Registered fascial and neurovascular boundaries
  L3: Outside teaching scope
  L4: Native tissue and muscle region partonomy
  L5: Outside teaching scope
  L6QuantumPhysics: Outside teaching scope
'''
    outputs={"element.n3":PREFIX+rights+statements,"element.shacl.ttl":shapes,"manifest.q42.yaml":manifest,
        "element.shex":f"PREFIX a: <{NS}>\n<NamedCavityReference> {{ a:partOf IRI ; a:compartmentOccupancy LITERAL }}\n<NamedRegionalSection> {{ a:sectionLumen IRI }}\n",
        "partonomy-rules.n3":PREFIX+"{ ?a a:partOf ?b . ?b a:partOf ?c . } => { ?a a:regionalPartOf ?c . } .\n",
        "rights/authorship.n3":PREFIX+rights,"species.md":f"# Bilateral head and neck musculature\n\n{SCOPE}\n\n{OPEN}\n\n"
        +"\n".join(f"- [{label}]({url})" for url,label in LITERATURE)+"\n"}
    for name,content in outputs.items():
        A.write_text(C/name,A.HEADER+content)
    A.write_json(C/"source-register.json",{**A.RIGHTS_JSON,"historicalAuthor":A.pin(m.HISTORY/"author.py"),
        "historicalHandoff":A.pin(m.HISTORY/"producer-handoff.json"),"goldenTemplate":A.pin(m.GOLD),
        "chart":A.pin(m.HERE/"profiles.py"),"ontologyEndpointLabelReadbacks":links,
        "literature":[{"url":url,"label":label} for url,label in LITERATURE]})
    reports=[]
    for key in ("element",m.SLUG):
        vault=C/(key+".q42")
        if not vault.exists():
            m.W.native(C,["compile","--source",C/"element.n3","--out",vault,"--format","n3"],C/(key+"-compile.log"))
        occupied=query(vault,f"SELECT ?s ?o WHERE {{ ?s <{NS}compartmentOccupancy> ?o }}")
        nodes=query(vault,f"SELECT ?s WHERE {{ ?s a <{NS}SkeletalMuscle> }}")
        terminology={}
        for predicate in ("fmaBroaderReference","uberonBroaderReference"):
            actual=query(vault,f"SELECT ?s ?o WHERE {{ ?s <{NS}{predicate}> ?o }}")
            expected={(m.ASSET+"#"+side+"-"+muscle,row["term"]) for muscle,rows in links.items()
                      for side in ("right","left") for row in rows if row["predicate"]==predicate}
            assert {(row["?s"].strip("<>"),row["?o"].strip("<>")) for row in actual}==expected
            terminology[predicate]=sorted(actual,key=lambda row:(row["?s"],row["?o"]))
        assert len(nodes)==2*(len(p.MUSCLES)+2)
        assert {v["?s"].strip("<>") for v in occupied}==set(m.CAVITIES)
        assert all("tissue-occupied-dissection-interface" in v["?o"] for v in occupied)
        reports.append({"vault":A.pin(vault),"occupiedInterfaces":occupied,"nativeMuscleTerms":nodes,
                        "verifiedBroaderReferences":terminology})
    assert reports[0]["occupiedInterfaces"]==reports[1]["occupiedInterfaces"]
    assert reports[0]["nativeMuscleTerms"]==reports[1]["nativeMuscleTerms"]
    assert reports[0]["verifiedBroaderReferences"]==reports[1]["verifiedBroaderReferences"]
    A.write_json(C/"semantic-parity.json",{**A.RIGHTS_JSON,"parity":True,"vaults":reports})


if __name__=="__main__":
    compile()
