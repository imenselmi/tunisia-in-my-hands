"""The 24 governorates: (governorate, place, short explanation, model)."""
import math
from scene import *

GREEN, DIRT, PALE = (60, 150, 80), (70, 110, 150), (150, 200, 230)

def land(top, items):
    base, lid = island(top, ROCK)
    return base, lid, items

def dome(x, y, z, r, colour=WHITE):
    return cone(x, y, z, r, r, colour, 8)

def house(x, z, h=0.25, wall=WHITE, roof=BLUE, w=0.13):
    return box(x, 0, z, w, h, w, wall) + dome(x, h, z, w * 0.8, roof)

def tower(x, z, h, colour, w=0.08):
    return box(x, 0, z, w, h, w, colour) + box(x, h, z, w * 1.3, 0.07, w * 1.3, colour)

def fort(colour, hill=0.0):
    f = box(0, 0, 0, 0.45, hill, 0.4, ROCK) if hill else []
    for x, z, w, d in ((0, -0.3, .4, .05), (0, .3, .4, .05), (-.4, 0, .05, .3), (.4, 0, .05, .3)):
        f += box(x, hill, z, w, 0.22, d, colour)
    for x in (-0.4, 0.4):
        for z in (-0.3, 0.3):
            f += box(x, hill, z, 0.09, 0.36, 0.09, colour)
    return f

def columns(n, h, colour, roof=True, z=0.0):
    f = []
    for i in range(n):
        f += box((i - (n - 1) / 2) * 0.2, 0.08, z, 0.035, h, 0.05, colour)
    f += box(0, 0, z, n * 0.11, 0.08, 0.14, colour)
    if roof:
        w, y = n * 0.11, 0.08 + h
        f += box(0, y, z, w, 0.07, 0.09, colour)
        f.append(([(-w, y + 0.07, z), (w, y + 0.07, z), (0, y + 0.3, z)], colour))
    return f

def palm(x, z, t, h=0.65):
    tip = (x + 0.05 * math.sin(t * 2 + x), h, z)
    f = limb((x, 0, z), tip, 0.03, TRUNK)
    for i in range(7):
        a = i * math.tau / 7
        end = (tip[0] + 0.28 * math.cos(a), h - 0.08, z + 0.28 * math.sin(a))
        f.append(([tip, (end[0], h + 0.05, end[2]), end], LEAF))
    return f

def tree(x, z, r=0.13, colour=LEAF):
    return box(x, 0, z, 0.02, r, 0.02, TRUNK) + blob((x, r * 2, z), r, colour)

def around(n, r):
    return [(r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)) for i in range(n)]

def waves(t):
    return sum((blob((x, 0.03 * math.sin(t * 4 + i), z), 0.06, FOAM)
                for i, (x, z) in enumerate(around(14, 0.85))), [])

# ---------- one model per place ----------
def nahli(t, a):
    return land(GREEN, sum((tree(x, z) for x, z in around(9, 0.65) + around(4, 0.25)), []))

def boukornine(t, a):
    f = cone(-0.25, 0, 0, 0.55, 0.85, DIRT, 8) + cone(0.3, 0, 0, 0.5, 0.65, GREEN, 8)
    return land(LEAF, f + blob((0.8 * math.cos(t), 1.0, 0.8 * math.sin(t)), 0.08, WHITE))

def battan(t, a):
    f = box(0, 0.22, 0, 0.85, 0.09, 0.14, STONE)
    for i in range(5):
        f += box(-0.7 + i * 0.35, 0, 0, 0.06, 0.22, 0.13, STONE)
    for i in range(10):
        f += blob((-0.5 + (i % 3) * 0.5, 0.03, ((t * 0.4 + i / 10) % 1) * 1.6 - 0.8), 0.04, FOAM)
    return land(GREEN, f)

def hammamet(t, a):
    f = fort(PALE) + house(-0.12, 0, 0.3) + house(0.17, 0.05, 0.22)
    return land(SEA, f + waves(t))

def zaghouan(t, a):
    f = cone(0, 0, -0.55, 0.55, 0.9, GREEN, 8)
    for i, (x, z) in enumerate(around(12, 0.55)):
        if z > -0.2:
            f += box(x, 0, z, 0.035, 0.4, 0.035, PALE)
    f += box(0, 0, 0.1, 0.25, 0.04 + 0.02 * math.sin(t * 3), 0.2, SEA)
    return land(SAND2, f)

def bizerte(t, a):
    f = house(-0.55, -0.3) + house(-0.25, -0.45, 0.33) + house(0.15, -0.45) + house(0.5, -0.3, 0.35)
    for i, x in enumerate((-0.35, 0.3)):
        z, y = 0.3 + 0.1 * i, 0.03 * math.sin(t * 3 + i)
        f += box(x, y, z, 0.2, 0.09, 0.08, ((40, 60, 200), BLUE)[i])
        f += box(x, y + 0.09, z, 0.012, 0.35, 0.012, TRUNK)
    return land(SEA, f)

def dougga(t, a):
    return land(GREEN, columns(6, 0.6, STONE) + tree(0.7, 0.3) + tree(-0.7, 0.25))

def tabarka(t, a):
    f = cone(0, 0, 0, 0.65, 0.4, GREEN, 9) + box(0, 0.3, 0, 0.2, 0.22, 0.16, DIRT)
    return land(SEA, f + tower(0.16, 0, 0.7, DIRT) + waves(t))

def kef(t, a):
    f = fort(PALE, 0.3) + house(0, 0, 0.55)
    return land(DIRT, f + house(-0.7, 0.35, 0.15) + house(0.65, 0.4, 0.18))

def makthar(t, a):
    f = sum((box(x, 0, 0, 0.1, 0.55, 0.12, STONE) for x in (-0.3, 0.3)), [])
    f += box(0, 0.55, 0, 0.42, 0.18, 0.13, STONE)
    return land(GREEN, f + columns(3, 0.25, PALE, False, 0.45))

def ribat(colour, th):
    def model(t, a):
        flag = [(0.4, th + 0.3, 0.3), (0.62, th + 0.24 + 0.04 * math.sin(t * 6), 0.3), (0.4, th + 0.18, 0.3)]
        f = fort(colour) + tower(0.4, 0.3, th, colour) + [(flag, (40, 30, 220))]
        return land(SAND, f + dome(-0.1, 0.0, 0, 0.18) + waves(t))
    return model

def sfax(t, a):
    f = []
    for i, (x, z) in enumerate(around(20, 0.72)):
        f += box(x, 0, z, 0.07, 0.25 if i % 4 else 0.4, 0.07, PALE)
    return land(SAND2, f + house(-0.25, 0.1) + house(0.25, -0.15) + tower(0.05, 0.2, 0.55, STONE))

def kairouan(t, a):
    f = box(0, 0, -0.1, 0.55, 0.2, 0.3, PALE) + dome(-0.3, 0.2, -0.1, 0.16) + dome(0.3, 0.2, -0.1, 0.12)
    for y, w, h in ((0, 0.14, 0.45), (0.45, 0.11, 0.2), (0.65, 0.07, 0.14)):
        f += box(0, y, 0.38, w, h, w, STONE)
    return land(SAND, f + dome(0, 0.79, 0.38, 0.08) + columns(5, 0.12, STONE, False, 0.65))

def sbeitla(t, a):
    f = []
    for x in (-0.48, 0, 0.48):
        f += box(x, 0, 0, 0.19, 0.12, 0.17, STONE)
        for dx in (-0.13, 0.13):
            f += box(x + dx, 0.12, 0, 0.03, 0.45, 0.05, STONE)
        f += box(x, 0.57, 0, 0.18, 0.08, 0.1, STONE)
        f.append(([(x - 0.18, 0.65, 0), (x + 0.18, 0.65, 0), (x, 0.82, 0)], PALE))
    return land(SAND2, f)

def olives(t, a):
    f = sum((tree(x * 0.32, z * 0.32, 0.1, (80, 140, 110))
             for x in range(-2, 3) for z in range(-2, 3) if x * x + z * z < 7), [])
    return land(DIRT, f)

def gabes(t, a):
    f = sum((palm(x, z, t, 0.45 + 0.1 * (i % 3)) for i, (x, z) in enumerate(around(7, 0.5))), [])
    return land(SEA, box(0, 0, 0, 0.6, 0.06, 0.55, SAND) + f + waves(t))

def djerba(t, a):
    f = house(-0.25, -0.1, 0.22, roof=WHITE, w=0.2) + house(0.25, 0.15, 0.3, roof=WHITE)
    return land(SEA, box(0, 0, 0, 0.55, 0.05, 0.5, SAND) + f + palm(0.35, -0.3, t) + waves(t))

def tataouine(t, a):
    f = []
    for x, z in around(16, 0.65):
        if z < 0.35:
            for y in range(3 if z < -0.2 else 2):
                f += box(x, y * 0.17, z, 0.11, 0.12, 0.11, PALE)
                f += dome(x, y * 0.17 + 0.12, z, 0.11, STONE)
    return land(SAND2, f)

def gafsa(t, a):
    f = []
    for x, z, w, d in ((0, -0.5, .6, .08), (0, .5, .6, .08), (-.55, 0, .08, .42), (.55, 0, .08, .42)):
        f += box(x, 0, z, w, 0.3, d, STONE)
    f += box(0, 0, 0, 0.47, 0.06, 0.42, SEA)
    for i, (x, z) in enumerate(around(8, 0.25)):
        f += blob((x, 0.1 + 0.04 * math.sin(t * 4 + i), z), 0.03, FOAM)
    return land(SAND, f + palm(-0.7, -0.4, t))

def tozeur(t, a):
    brick = (80, 150, 200)
    f = box(-0.15, 0, -0.1, 0.4, 0.4, 0.14, brick)
    for i in range(5):
        for j in range(3):
            f += box(-0.47 + i * 0.16, 0.08 + j * 0.11, 0.05, 0.03 + 0.02 * ((i + j) % 2), 0.04, 0.015, PALE)
    return land(SAND, f + palm(0.55, 0.1, t, 0.8) + palm(0.3, 0.45, t) + palm(-0.6, 0.35, t))

# place number -> data. Order: north to south.
PLACES = [
    ("Tunis", "Sidi Bou Said", "white houses and blue doors above the sea", sidi_bou_said),
    ("Ariana", "Nahli Park", "a green lung for the city", nahli),
    ("Ben Arous", "Jebel Boukornine", "the mountain with two peaks", boukornine),
    ("Manouba", "El Battan Bridge", "old stone arches on the Medjerda river", battan),
    ("Nabeul", "Hammamet", "a seaside medina and its kasbah", hammamet),
    ("Zaghouan", "Temple of Water", "where Roman Carthage got its water", zaghouan),
    ("Bizerte", "The Old Port", "colourful boats and white walls", bizerte),
    ("Beja", "Dougga", "a Roman city and its Capitol, UNESCO", dougga),
    ("Jendouba", "Tabarka", "coral coast and the Genoese fort", tabarka),
    ("Le Kef", "The Kasbah", "a fortress watching over the city", kef),
    ("Siliana", "Makthar", "Roman arches in the highlands", makthar),
    ("Sousse", "The Ribat", "an early Islamic fortress by the medina", ribat(STONE, 0.75)),
    ("Monastir", "Ribat of Monastir", "a golden fortress facing the sea", ribat(SAND2, 0.6)),
    ("Mahdia", "El Jem", "one of the largest Roman amphitheatres", el_jem),
    ("Sfax", "The Medina", "long ramparts around a living old town", sfax),
    ("Kairouan", "Great Mosque of Uqba", "the historic heart of Islam in North Africa", kairouan),
    ("Kasserine", "Sbeitla", "three Roman temples side by side", sbeitla),
    ("Sidi Bouzid", "The Olive Fields", "farmland that feeds the country", olives),
    ("Gabes", "Coastal Oasis", "where palm trees meet the sea", gabes),
    ("Medenine", "Djerba", "the island of white domes and palms", djerba),
    ("Tataouine", "Ksar Ouled Soltane", "stacked granaries built by Amazigh people", tataouine),
    ("Gafsa", "Roman Pools", "ancient stone basins in the old town", gafsa),
    ("Tozeur", "The Old Town", "patterned brickwork and date palms", tozeur),
    ("Kebili", "Douz", "the gateway to the Sahara", sahara),
    ("Tunisia", "24 governorates", "one country, one jasmine", jasmine_night),
]
