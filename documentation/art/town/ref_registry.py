"""REFERENCE REGISTRY: every visible element of the director's reference image (1672 x 941), catalogued from 2x crops. Source pixel boxes (x0,y0,x1,y1) and ground-contact y (base). Counts are what was identified by eye; dense foliage is itemised as trees (individual crowns) and shrub masses (clusters). PROPOSED analysis; the reference's art style is never used, only what exists and where."""
CATS = {"BLD": "building / structure", "LMK": "landmark", "STR": "stairs flight", "WAL": "retaining / terrace wall", "FEN": "wooden fence segment", "LMP": "lamp post", "BAN": "banner", "BEN": "bench", "PLT": "planter, flower bed, hedge bed", "ISL": "planted plaza island", "TRE": "tree crown", "SHR": "shrub / foliage mass", "ROK": "rock or boulder", "FLW": "flower patch", "WTR": "water feature", "PTH": "dirt path", "PAV": "paving zone", "NPC": "ambient character", "PRP": "set-dressing prop", "EMB": "emblem / sign decal"}
E_ = []
def add(cat, name, box, base=None, note=""): E_.append((cat, name, tuple(box), base if base else box[3], note))
# ---- buildings and structures
add("BLD", "Tamer Center (tower, west wing, east wing, porch)", (660, 130, 1070, 405), 395, "teal glass tower with hex emblem, wood-panel west wing, glass east wing, solar roofs, sign board, double glass door")
add("BLD", "House A, two storeys with balcony and left annex", (330, 225, 475, 380), 380)
add("BLD", "House B, tall narrow with small balcony", (120, 300, 235, 450), 450)
add("BLD", "House C, flat roof, door at right", (445, 380, 595, 515), 515)
add("BLD", "Market shop with striped awning, hex emblem and produce stand", (80, 455, 335, 630), 630)
add("BLD", "Cafe with cup sign, wood awning and terrace", (375, 535, 515, 695), 695)
add("BLD", "Blue-awning market stall with vendor counter", (578, 600, 705, 705), 705)
add("BLD", "Notice-board kiosk (wood gabled roof)", (740, 610, 830, 695), 695)
add("BLD", "House D, two storeys with balcony (right upper)", (1150, 185, 1315, 350), 350)
add("BLD", "House E, flat roof, door at left (right middle)", (1140, 380, 1280, 515), 515)
add("BLD", "House F, two storeys wood base with balcony (right lower)", (1100, 560, 1280, 725), 710)
add("BLD", "Waterside hut upper, blue roof", (1545, 365, 1645, 470), 470)
add("BLD", "Waterside hut lower, blue roof, with door and windows", (1540, 685, 1635, 780), 780)
add("BLD", "Wooden dock with posts", (1400, 765, 1575, 830), 830)
add("BLD", "Arched wooden footbridge with railings", (1340, 500, 1540, 600), 600)
# ---- landmarks
add("LMK", "Crystal monument, circular stone base and basin", (155, 15, 290, 150), 148)
add("LMK", "South entrance arch with two banner pillars", (775, 740, 990, 870), 870)
add("LMK", "Cave entrance in a rock face with emblem", (1460, 10, 1590, 125), 120)
add("LMK", "Plaza medallion (ellipse inlay)", (788, 455, 948, 530), 525)
add("WTR", "Waterfall upper", (1500, 185, 1600, 310), 305)
add("WTR", "Waterfall lower with splash pool", (1390, 345, 1500, 450), 445)
add("WTR", "River channel, full course (see water mask)", (1250, 350, 1672, 941), 941)
add("WTR", "Lily pad A", (1425, 665, 1465, 690)); add("WTR", "Lily pad B", (1305, 865, 1350, 890)); add("WTR", "Lily pad C", (1345, 895, 1385, 915))
# ---- stairs and walls
for i, b in enumerate([(450, 0, 515, 115), (185, 185, 245, 290), (480, 185, 540, 275), (190, 700, 250, 795), (470, 775, 530, 850), (1085, 775, 1145, 835), (300, 415, 350, 470), (1355, 185, 1385, 215)]): add("STR", f"Stair flight {i+1}", b)
for i, b in enumerate([(80, 180, 185, 265), (250, 180, 360, 270), (365, 165, 455, 215), (345, 420, 445, 455), (95, 700, 190, 780), (250, 745, 470, 860), (530, 790, 745, 840), (900, 800, 1100, 850), (1150, 745, 1300, 800), (1110, 795, 1300, 850), (1100, 175, 1260, 215)]): add("WAL", f"Stone retaining wall {i+1}", b)
# ---- fences
for i, b in enumerate([(95, 100, 185, 190), (255, 100, 350, 190), (545, 265, 610, 335), (355, 395, 445, 420), (1085, 255, 1130, 285), (50, 610, 175, 690), (265, 700, 460, 790), (540, 765, 725, 815), (985, 770, 1080, 800), (1150, 740, 1300, 790), (1610, 480, 1672, 510), (1595, 690, 1650, 830), (1290, 640, 1315, 705), (1080, 420, 1105, 475)]): add("FEN", f"Wooden fence {i+1}", b)
# ---- lamps, banners, benches
for i, (b, base) in enumerate([((650, 330, 690, 472), 472), ((1040, 330, 1100, 475), 475), ((700, 485, 745, 640), 640), ((1030, 490, 1080, 635), 635), ((730, 685, 775, 815), 815), ((990, 685, 1050, 812), 812)]): add("LMP", f"Lamp post {i+1}", b, base)
for i, b in enumerate([(630, 360, 665, 430), (1070, 355, 1100, 425), (690, 520, 725, 590), (1050, 520, 1085, 590), (720, 700, 755, 760), (985, 700, 1020, 760), (120, 50, 155, 120), (295, 55, 335, 125), (775, 800, 805, 855), (960, 795, 990, 855)]): add("BAN", f"Banner {i+1}", b)
add("BEN", "Bench in plaza island", (925, 590, 1045, 672), 672); add("BEN", "Bench on the north path", (788, 62, 865, 108), 105)
# ---- planters, beds, islands
for i, b in enumerate([(800, 345, 835, 385), (905, 345, 940, 385), (695, 340, 800, 390), (950, 340, 1045, 395), (90, 595, 170, 635), (360, 385, 445, 410), (445, 485, 530, 520), (1150, 335, 1310, 360), (1200, 490, 1280, 520), (1115, 740, 1200, 775), (775, 785, 810, 805), (960, 780, 995, 805), (395, 660, 425, 690), (1105, 700, 1190, 740)]): add("PLT", f"Planter, bed or hedge {i+1}", b)
for i, b in enumerate([(735, 615, 845, 710), (925, 585, 1050, 690), (555, 555, 605, 615), (755, 565, 835, 620)]): add("ISL", f"Planted plaza island {i+1}", b)
# ---- trees (crowns) and shrub masses
for i, b in enumerate([(80, 0, 200, 90), (330, 0, 440, 90), (555, 0, 780, 90), (900, 0, 1050, 110), (1050, 0, 1160, 60), (1200, 0, 1380, 115), (1340, 0, 1460, 120), (1590, 0, 1672, 60), (1560, 160, 1672, 290), (1340, 170, 1470, 290), (1575, 540, 1672, 640), (1560, 780, 1672, 941), (550, 140, 700, 260), (1000, 110, 1145, 205), (0, 100, 110, 260), (0, 330, 160, 500), (0, 790, 175, 941), (0, 500, 90, 620), (190, 820, 300, 941), (310, 860, 420, 941), (615, 790, 750, 920), (930, 860, 1100, 941), (1150, 860, 1230, 941), (1230, 800, 1330, 941), (270, 515, 315, 575), (1585, 60, 1672, 160)]): add("TRE", f"Tree crown {i+1}", b)
for i, b in enumerate([(710, 125, 810, 185), (210, 235, 300, 300), (480, 310, 560, 400), (270, 280, 330, 330), (555, 330, 620, 380), (570, 560, 640, 610), (1070, 520, 1110, 560), (1070, 590, 1110, 640), (1210, 700, 1260, 730), (50, 540, 110, 600), (1200, 745, 1260, 800), (800, 610, 860, 640)]): add("SHR", f"Shrub mass {i+1}", b)
# ---- rocks
for i, b in enumerate([(45, 195, 110, 250), (1180, 175, 1250, 205), (1235, 90, 1285, 125), (1395, 285, 1450, 335), (1330, 300, 1400, 345), (1295, 295, 1340, 335), (1480, 230, 1530, 300), (1330, 350, 1360, 400), (1330, 617, 1385, 675), (1490, 635, 1535, 670), (1310, 690, 1350, 740), (1490, 730, 1530, 770), (1250, 770, 1300, 820), (1290, 810, 1350, 860), (1320, 870, 1370, 930), (1445, 900, 1510, 941), (1510, 820, 1560, 870), (1475, 845, 1520, 880), (1600, 410, 1640, 440), (1235, 715, 1290, 740)]): add("ROK", f"Rock or boulder {i+1}", b)
# ---- flowers
for i, b in enumerate([(1210, 100, 1260, 140), (1060, 225, 1095, 260), (35, 245, 95, 290), (545, 95, 600, 140), (940, 120, 995, 170), (860, 120, 915, 160), (500, 795, 560, 840), (730, 890, 790, 935), (1395, 190, 1430, 215), (1590, 640, 1630, 680), (1100, 700, 1130, 740), (1590, 495, 1640, 520)]): add("FLW", f"Flower patch {i+1}", b)
# ---- paths and paving
for i, (n, b) in enumerate([("north loop path", (380, 95, 1150, 185)), ("path from monument", (240, 100, 420, 190)), ("path under stairs 0", (450, 100, 530, 190)), ("cave approach path", (1330, 120, 1580, 200)), ("south-west path", (200, 800, 340, 941)), ("south-centre path", (820, 860, 960, 941)), ("east-of-bridge path", (1520, 470, 1672, 575)), ("bottom-right path", (1150, 860, 1290, 941))]): add("PTH", n, b)
for n, b in [("main plaza cobble", (340, 395, 1130, 830)), ("Tamer Center entrance apron", (800, 385, 985, 425)), ("left market square paving", (50, 520, 480, 745)), ("NW terrace paving", (230, 300, 385, 525)), ("east terrace paving by house D", (1085, 290, 1160, 400)), ("arch promenade paving", (540, 780, 1100, 880)), ("bridge approach paving", (1130, 505, 1345, 570)), ("hut and dock packed earth", (1480, 690, 1672, 835))]: add("PAV", n, b)
# ---- NPCs (ambient, unapproved, no function) and props
for n, x, y in [("greeter at Tamer Center door", 810, 430), ("plaza walker", 1010, 520), ("hero in plaza centre", 870, 600), ("north path walker", 1168, 135), ("bridge walker", 1425, 525), ("cafe guest", 460, 715), ("stall vendor", 640, 670), ("stall customer", 612, 710), ("fisher on dock", 1440, 790)]: add("NPC", n, (x-18, y-55, x+18, y), y)
for n, b in [("cafe table A with umbrella and 2 chairs", (285, 610, 360, 690)), ("cafe table B with 2 chairs and drink", (365, 670, 445, 735)), ("cafe table C with umbrella and 2 chairs", (510, 650, 590, 735)), ("market produce crate stand", (255, 545, 330, 595)), ("stall produce counter", (590, 640, 700, 705)), ("barrel by the hut", (1500, 740, 1535, 780)), ("bicycle against house F", (1225, 690, 1280, 730)), ("monument torch left", (130, 40, 150, 60)), ("monument torch right", (305, 45, 325, 65))]: add("PRP", n, b)
for n, b in [("Tamer Center hex emblem", (865, 175, 935, 245)), ("TAMER CENTER sign board", (770, 282, 960, 322)), ("market hex emblem", (165, 475, 235, 535)), ("cafe cup sign", (435, 550, 495, 595)), ("arch hex emblem", (850, 755, 910, 805)), ("cave emblem", (1495, 15, 1545, 55))]: add("EMB", n, b)
def entries():
    out = []; cnt = {}
    for cat, name, box, base, note in E_:
        cnt[cat] = cnt.get(cat, 0)+1; out.append(dict(id=f"{cat}-{cnt[cat]:02d}", cat=cat, name=name, box=list(box), base=base, note=note))
    return out
if __name__ == "__main__":
    es = entries(); c = {}
    for e in es: c[e["cat"]] = c.get(e["cat"], 0)+1
    print(len(es), c)
