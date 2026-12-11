# Copyright (c) 2026 Timothy Charles Holborn
# CC BY-NC-ND 4.0 https://creativecommons.org/licenses/by-nc-nd/4.0/
"""Anatomical placement chart. Stations are x lateral, y superior, z anterior in mm."""

# Each profile has a real anatomical start and end and 2–5 intervening
# sections. Elliptic radii are in the plane perpendicular to its fibre axis.
MUSCLES={
 "temporalis":(("temporal-fossa","coronoid-process"),[(56,155,1,11,2.5),(58,143,9,15,4),(57,132,17,12,4.4),(51,116,23,5.3,3.3),(47,108,24,2.5,2.1)]),
 "masseter":(("zygomatic-arch","mandibular-angle"),[(63,121,26,4.7,9),(62,114,23,6,11),(59,104,21,6.3,9.9),(55,91,20,4.4,7.8),(53,86,19,2.6,5)]),
 "medial-pterygoid":(("medial-pterygoid-plate","medial-mandibular-angle"),[(26,116,19,2.3,3.5),(32,108,18,4,5.1),(37,98,18,4.2,5.8),(43,87,18,3.6,4.4),(47,83,17,1.8,2.5)]),
 "lateral-pterygoid":(("lateral-pterygoid-plate","mandibular-neck"),[(23,122,10,2.4,2.7),(30,123,6,3.2,3.7),(37,124,4,4.3,3.2),(46,126,2,2.9,2.9),(51,127,1,2,2)]),
 "buccinator":(("pterygomandibular-raphe","modiolus"),[(48,100,30,2,3.8),(42,98,38,3,5),(35,98,47,2.8,6.3),(26,97,52,2.3,5.4),(18,97,55,1.1,3.6)]),
 "anterior-digastric":(("digastric-fossa","digastric-tendon"),[(8,85,47,2.75,2.8),(11,80,40,2.9,3.5),(15,74,33,2.6,3),(19,68,28,1.2,1.3)]),
 "posterior-digastric":(("mastoid-notch","digastric-tendon"),[(45,104,-2,2,2),(39,91,3,3.4,3),(33,80,13,2.9,2.6),(22,68,25,1.4,1.3)]),
 "stylohyoid":(("styloid-process","greater-hyoid-cornu"),[(38,105,6,1.35,1.4),(34,92,12,1.4,1.7),(27,79,20,1.4,1.6),(20,67,23,1.1,1.1)]),
 "mylohyoid":(("mylohyoid-line","hyoid-body"),[(38,86,36,2,4),(30,82,39,3.5,6),(24,78,40,2.2,6),(15,73,39,2.1,5),(8,69,35,1.15,3.3)]),
 "geniohyoid":(("inferior-mental-spine","hyoid-body"),[(4.2,89,48,2.2,1.9),(5.3,82,40,2.3,2.4),(6.5,75,33,2.1,2.5),(7,70,28,1,1.5)]),
 "sternohyoid":(("posterior-manubrium","hyoid-body"),[(8,-40,35,2.6,1.6),(8,-18,46,3,2.2),(7,8,48,3.2,2.1),(7,46,49,2.7,1.9),(8,66,39,1.4,1.5)]),
 "sternothyroid":(("posterior-manubrium","thyroid-oblique-line"),[(14,-40,32,2.1,1.4),(13,-14,41,2.3,1.6),(13,11,42,2.75,1.65),(12,31,41,2.4,1.4),(13,43,39,1.2,1.1)]),
 "thyrohyoid":(("thyroid-oblique-line","greater-hyoid-cornu"),[(15,45,38.7,2.3,1.6),(15,52,39,2.8,1.8),(16,59,37.5,2,1.8),(17,66,32,1.1,1.2)]),
 "superior-omohyoid":(("omohyoid-tendon","greater-hyoid-cornu"),[(33,1,43,1.5,1.4),(26,18,44,2.1,1.7),(21,39,44,2,1.4),(20,65,34,1.1,1.1)]),
 "inferior-omohyoid":(("superior-scapular-border","omohyoid-tendon"),[(85,-26,15,1.3,1.4),(65,-18,30,2.4,1.8),(52,-10,38,2,1.9),(35,-1,44,1.25,1.1)]),
 "sternal-sternocleidomastoid":(("manubrial-front","mastoid-process"),[(13,-40,47,2.3,2.6),(17,-18,51,3.3,3.4),(24,12,55,4.1,4.4),(37,50,43,4.2,5.3),(44,80,24,4.1,5.3),(49,104,12,2.3,3.3)]),
 "clavicular-sternocleidomastoid":(("medial-clavicle","lateral-superior-nuchal-line"),[(30,-40,53,3.5,2.4),(31,-18,55,4.5,3),(34,13,56,4,3.2),(44,51,45,4.5,4.4),(51,79,26,4,3.5),(55,106,10,2.5,2.8)]),
 "anterior-scalene":(("c3-c6-anterior-tubercles","first-rib-scalene-tubercle"),[(25,46,6,2.1,2.5),(31,29,10,3,3.8),(42,12,13,3.3,4),(51,-4,12,4,3.6),(56,-29,11,2,2.5)]),
 "middle-scalene":(("c2-c7-posterior-tubercles","first-rib-posterior-to-subclavian-groove"),[(27,52,-13,1.7,2.1),(32,32,-16,3.1,3.9),(40,12,-17,3.4,4.4),(49,-7,-18,4.3,3.3),(58,-30,-17,2.3,2.5)]),
 "posterior-scalene":(("c4-c6-posterior-tubercles","second-rib"),[(29,34,-25,1.9,2.2),(35,15,-28,3.1,3),(42,-6,-32,3.4,2.9),(52,-32,-34,2.7,2.5),(56,-46,-35,2,1.8)]),
 "longus-colli":(("upper-thoracic-centrum","anterior-atlas-tubercle"),[(7,-34,-10,2.2,2.1),(8,-11,-9,4,2.9),(9,14,-9,4.2,3.2),(9,35,-9,3.4,2.7),(7,58,-9,2.9,2.4),(8,73,-9,1.7,1.6)]),
 "longus-capitis":(("c3-c6-anterior-tubercles","basilar-occipital-bone"),[(17,26,0,2.2,2.0),(17,42,-2,3.2,2.4),(15,58,-2.7,3.7,2.1),(13,79,-3,3,2.4),(11,100,-5,2.2,1.6)]),
 "rectus-capitis-anterior":(("atlas-lateral-mass","basilar-occipital-bone"),[(13,76,-15,2.1,1.5),(13,88,-13,2.8,1.8),(13,100,-10,1.4,1.5)]),
 "rectus-capitis-lateralis":(("atlas-transverse-process","occipital-jugular-process"),[(22,76,-18,1.8,1.8),(23,86,-15,2.5,2.4),(24,99,-13,1.8,1.5)]),
 "rectus-capitis-posterior-major":(("axis-spinous-process","lateral-inferior-nuchal-line"),[(7,62,-35,2.3,2),(12,77,-39,3.5,2.7),(19,90,-42,3.6,3.1),(24,104,-44,2.2,2.2)]),
 "rectus-capitis-posterior-minor":(("atlas-posterior-tubercle","medial-inferior-nuchal-line"),[(3,75,-37,1.2,1.4),(4.7,88,-39,2.2,2.2),(7,100,-40,1.7,1.7)]),
 "obliquus-capitis-superior":(("atlas-transverse-process","lateral-nuchal-area"),[(26,78,-27,2.4,2.4),(29,89,-33,3,2.9),(29,100,-39,2.8,2.5),(28,108,-43,1.8,1.6)]),
 "obliquus-capitis-inferior":(("axis-spinous-process","atlas-transverse-process"),[(10,62,-32,1.9,2),(15,67,-30,2.7,2.6),(21,71,-28,2.8,2.4),(27,76,-26,1.5,1.7)]),
}

FASCIA={
 "visceral":[(0,-43,24,19,21),(0,-31,24,19.5,21.8),(0,-18,24,19.6,22),(0,0,24,19.2,22),(0,18,24,18.5,21.3),(0,32,24,17.5,20.5),(0,49,25,16,19)],
 "carotid":[(28,-42,22,11,10.5),(29,-26,21,11.2,10.7),(29,-10,21,11.3,10.8),(29,8,21,11.2,10.7),(28,27,20,10.4,10),(27,49,16,10.2,9.8),(27,74,11,9.8,9.5)],
 "interscalene":[(45,-14,-4,10.3,8.9),(51,-18,-4,10.2,8.7),(57,-21,-4,10.4,8.5),(64,-24,-4,10.4,8.25),(71,-28,-4,10,8),(78,-34,-4,9.8,7.9)],
}
TISSUE={
 "trachea":[(0,-49,29,8.0,7.3),(0,-31,29,8.3,7.5),(0,-14,29,8.1,7.6),(0,5,29,8.4,7.3),(0,24,29,8.9,7.4),(0,40,29,9.8,8.2),(0,55,29,10,7.9)],
 "esophagus":[(0,-50,13,6,3.4),(0,-31,13.2,6.1,3.5),(0,-11,13.5,6,3.6),(0,7,13.8,6,3.6),(0,25,14,6.2,3.7),(0,44,14,6.5,4.0),(0,55,14,6.3,3.7)],
 "thyroid":[(11,-31,31,2.3,3.1),(11,-19,31,3.1,5),(11,-6,31,3.8,5.7),(11,8,31,3.7,4.8),(11,19,31,1.4,2.4)],
 "carotid-artery":[(23,-47,23,3.2,3.2),(24,-27,22,3.5,3.5),(24,-10,22,3.6,3.7),(24,9,22,3.6,3.7),(23,27,21,3.7,3.8),(22,49,17,3.9,4.2),(23,76,12,3.3,3.6)],
 "internal-jugular-vein":[(33,-47,23,4.2,4.3),(34,-27,22,4.5,4.5),(34,-10,22,4.7,4.6),(34,9,22,4.6,4.5),(33,27,21,4.2,4.2),(32,49,17,4,4.3),(32,76,12,3.6,4.3)],
 "vagus":[(28,-47,15,1.4,1.45),(29,-27,14.9,1.5,1.5),(29,-10,14.9,1.6,1.55),(29,9,15,1.5,1.6),(28,27,14.4,1.4,1.5),(27,49,10.8,1.4,1.4),(27,76,6,1.2,1.4)],
 "subclavian-artery":[(39,-9,-5,2.5,2.4),(45,-18,-5,2.7,2.6),(51,-22,-5.6,2.9,2.6),(57,-25,-5.8,2.8,2.7),(64,-28,-6,2.9,2.6),(71,-32,-6,2.8,2.5),(80,-40,-6.5,2.7,2.6)],
 "subclavian-vein":[(42,-27,18,2.9,2.8),(52,-24,20,3.3,3.2),(62,-28,19,3.3,3.3),(73,-33,17.5,3.5,3.6),(81,-40,16,3.5,3.1)],
}


def fit(label,transform):
    attachments,stations=MUSCLES[label]
    MUSCLES[label]=attachments,[transform(x,y,z,a,b) for x,y,z,a,b in stations]


# Fit the gross fibre courses to distinct normal anatomical strata.
fit("temporalis",lambda x,y,z,a,b:(x-1.7,y,z-3.2*max(0,min(1,(136-y)/18)),a*.92,b))
fit("masseter",lambda x,y,z,a,b:(x+2.0,y,z+1.7,a,b*.88))
fit("buccinator",lambda x,y,z,a,b:(max(x,25.3),y,z,a,b))
fit("anterior-digastric",lambda x,y,z,a,b:(x+2.2,y-2.8,z-1.8,a*.87,b*.86))
fit("mylohyoid",lambda x,y,z,a,b:(x,y+1.1,z+1.4,a*.91,b*.91))
fit("posterior-digastric",lambda x,y,z,a,b:(x+1.0,y,z-4.7,a*.90,b))
fit("stylohyoid",lambda x,y,z,a,b:(x-1.7,y,z+3.5,a,b))
fit("sternohyoid",lambda x,y,z,a,b:(x-1.3,y,z+7.0*max(0,min(1,(65-y)/20)),a,b))
fit("sternothyroid",lambda x,y,z,a,b:(x+1.9,y,z+9.4*max(0,min(1,(62-y)/23)),a,b))
fit("sternal-sternocleidomastoid",lambda x,y,z,a,b:(x-1.5*max(0,min(1,(68-y)/18)),y,z-11*max(0,min(1,(y-57)/29)),a*.91,b*.93))
fit("clavicular-sternocleidomastoid",lambda x,y,z,a,b:(x+4.5,y,z-10*max(0,min(1,(y-57)/29)),a*.95,b*.9))
fit("anterior-scalene",lambda x,y,z,a,b:(x,y,z-7.7*max(0,min(1,(y-9)/15)),a*.91,b*.88))
FASCIA["visceral"]=[(x,y,z,rx-2.2,rz-.8) for x,y,z,rx,rz in FASCIA["visceral"]]
FASCIA["carotid"]=[(x,y,z,rx,rz) for x,y,z,rx,rz in FASCIA["carotid"] if y<=49]+[(27.7,60,13.8,10.3,9.9)]
FASCIA["interscalene"]=[(x,y,z+2.25,a,b) for x,y,z,a,b in FASCIA["interscalene"]]
TISSUE["internal-jugular-vein"]=[(x-.75*max(0,min(1,(y-27)/20)),y,z,rx,rz)
                               for x,y,z,rx,rz in TISSUE["internal-jugular-vein"]]
TISSUE["thyroid"]=[(x+.95,y,z+.8,rx*.85,rz*.93) for x,y,z,rx,rz in TISSUE["thyroid"]]
TISSUE["thyroid"]=[(x-.68,y,z,rx*.93,rz) for x,y,z,rx,rz in TISSUE["thyroid"]]
fit("sternohyoid",lambda x,y,z,a,b:(x-1.75,y,z+6*max(0,min(1,(-15-y)/25)),a*.85,b))
fit("sternothyroid",lambda x,y,z,a,b:(x-3.8*max(0,min(1,(3-y)/24)),y,z,a*.85,b))
fit("anterior-digastric",lambda x,y,z,a,b:(x,y-4.4,z-.85,a*.84,b*.83))
fit("stylohyoid",lambda x,y,z,a,b:(x-1.8,y,z-4*max(0,min(1,(y-80)/18)),a*.83,b*.85))
fit("posterior-digastric",lambda x,y,z,a,b:(x+1.7,y,z-7.8*max(0,min(1,(y-59)/16)),a,b))
fit("sternal-sternocleidomastoid",lambda x,y,z,a,b:(x+4.9*max(0,min(1,(y-62)/15,(99-y)/14)),y,z-3.2*max(0,min(1,(y-54)/18)),a,b))
fit("clavicular-sternocleidomastoid",lambda x,y,z,a,b:(x+.75,y,z-3.5*max(0,min(1,(y-68)/18)),a,b))
MUSCLES["buccinator"]=(MUSCLES["buccinator"][0],[(49,100,31,1.55,3.7),(42,98.8,39,2.1,4.5),
                                                    (34,98,46.8,2.1,4.6),(29,97.7,50.5,1.9,3.4),
                                                    (24.2,97.4,53.5,1.05,2.0)])

# Thin surviving skeletal surfaces from the teaching dissection.
SUPPORTS={
 "mandible": [(1.1,86,46,1.9,3.0),(8,86,44.2,2.5,3.4),(19,86,38.7,2.7,3.5),
      (30,86,31.5,3.2,3.9),(41,87,24.1,3.8,4.1),(49,90,16,3.4,4),(50,103,10.6,3.3,3.8),
      (51,116,8.8,3.2,3.6),(52,124,6.5,2.8,3.2)],
 "zygomatic-arch": [(39,120,43,2.3,2.0),(47,121,38,2.5,2.4),(55,123,31,2.2,2.1),
      (64,125.5,27.7,2.0,2.0),(69,126,22,1.5,1.5)],
 "supraorbital-rim": [(7,141,47,2.0,2.5),(15,147,46,2.1,2.6),(26,149,46,1.85,2.4),
      (37,147.5,46,1.8,2.25),(48,142,44,1.7,2.1)],
 "hyoid": [(1.25,66,34,1.6,1.45),(6,66,34,1.6,1.45),(11,66,32,1.65,1.55),
      (16,66,28,1.45,1.55),(21,66,23,1.25,1.42),(24,66,18,1.1,1.35)],
 "clavicle": [(24,-47,49,2.5,3.8),(34,-46,48,3,3.1),(47,-46,49,3,3.2),
      (59,-45,52,3.3,3.1),(74,-44,51,3.1,3.2),(89,-44,46,2.3,2.6)],
 "lateral-occipital-surface": [(8,104,-47,1.75,1.6),(17,108,-47,2.5,2.2),(28,111,-45,2.9,2.3),
      (38,111,-40,2.6,2.5),(47,108,-32,2.2,2.3)],
}


def course(label,stations):
    MUSCLES[label]=(MUSCLES[label][0],stations)


course("posterior-digastric",[(45,104,-4,1.6,1.5),(40,94,-1,2.0,2.0),(37,86,7,2.05,2.1),
    (34,78,21,1.85,1.8),(30,73,25,1.55,1.4),(25,68.9,26.5,1.05,1.05)])
course("geniohyoid",[(4.2,88.7,41.6,1.5,1.55),(5.0,84,37.5,1.9,2.0),(5.5,77,34,1.6,2.1),(6.8,70,28,1,1.4)])
course("anterior-digastric",[(10.5,80.5,45,2.1,2.0),(13,75,39.4,2.1,2.4),
    (16.5,69.5,34,1.8,2.0),(22,63.2,29,1.0,1.15)])
fit("medial-pterygoid",lambda x,y,z,a,b:(x-3.2*max(0,min(1,(113-y)/13)),y,z,a*.86,b*.93))
fit("mylohyoid",lambda x,y,z,a,b:(x,y-1.4*max(0,min(1,(x-14)/10)),z-1.15*max(0,min(1,(x-14)/12)),a,b))
fit("stylohyoid",lambda x,y,z,a,b:(x,y+1.8*max(0,min(1,(77-y)/10)),z+1.6*max(0,min(1,(76-y)/10)),a,b))
fit("sternal-sternocleidomastoid",lambda x,y,z,a,b:(x+3.5*max(0,min(1,(4-y)/23)),y,z+.85*max(0,min(1,(2-y)/16)),a,b))
SUPPORTS["hyoid"][-1]=(22.6,66,21.8,1.1,1.35)
FASCIA["interscalene"]=[(x,y,z-.8,a,b+.45) for x,y,z,a,b in FASCIA["interscalene"]]
for label,tip in (("anterior-scalene",(66.5,-40.3,11.7,1.35,1.65)),
                  ("middle-scalene",(61.7,-40.1,-17.1,1.65,1.70)),
                  ("posterior-scalene",(55.5,-51.95,-35,1.3,1.45))):
    course(label,[*MUSCLES[label][1],tip])
course("anterior-digastric",[(10.5,81.6,47,1.4,1.5),(12,76.2,43.5,1.65,1.75),
    (15.4,71.7,38.6,1.75,1.85),(20.4,67,32.5,1.5,1.5),(22.4,63,29,1.0,1.05)])
fit("mylohyoid",lambda x,y,z,a,b:(x,y+1.7*max(0,min(1,(27-x)/8)),z-2.4*max(0,min(1,(27-x)/8)),a,b*.85))
fit("thyrohyoid",lambda x,y,z,a,b:(x-.9,y,z+1.0*max(0,min(1,(y-55)/10)),a*.88,b))
fit("medial-pterygoid",lambda x,y,z,a,b:(x,y,z-4.2*max(0,min(1,(107-y)/10)),a*.92,b*.87))
fit("sternothyroid",lambda x,y,z,a,b:(x,y,z+5.25*max(0,min(1,(-12-y)/20)),a,b))
fit("geniohyoid",lambda x,y,z,a,b:(x,y,z-1.9*max(0,min(1,(y-74)/12)),a,b))
fit("anterior-digastric",lambda x,y,z,a,b:(x-1.1*max(0,min(1,(y-67)/9)),y-3.3*max(0,min(1,(81.6-y)/4,(y-64)/8)),z,a,b))
fit("stylohyoid",lambda x,y,z,a,b:(x,y,z-4.0*max(0,min(1,(y-83)/10)),a,b))
fit("sternal-sternocleidomastoid",lambda x,y,z,a,b:(x+2.6*max(0,min(1,(-8-y)/16)),y,z+1.6*max(0,min(1,(-8-y)/16)),a,b))
FASCIA["carotid"][0]=(28,-37,22,11,10.5)
for name in ("anterior-scalene","middle-scalene"):
    original=MUSCLES[name][1]
    x,y,z,a,b=original[-1]
    course(name,[*original[:-1],(x,y+1.7,z,a,b)])
course("superior-omohyoid",[(33,1,43,1.5,1.4),(26,18,44,2.1,1.7),
    (22.3,39,43,1.8,1.45),(22.5,51,36.5,1.62,1.5),(23.1,57,29.5,1.4,1.35),(23.3,64.3,25.3,1.0,1.10)])
FASCIA["carotid"]=[(x+1.05*max(0,min(1,(-23-y)/12)),y,z,a,b) for x,y,z,a,b in FASCIA["carotid"]]
