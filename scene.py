"""One Day in Tunisia: four animated low-poly worlds (CPU only). Colours are BGR."""
import math, random
import cv2
import numpy as np

WHITE, BLUE, SEA, FOAM = (245, 245, 250), (200, 110, 20), (190, 130, 20), (235, 220, 150)
ROCK, PINK, STONE = (110, 150, 190), (150, 60, 230), (100, 165, 215)
SAND, SAND2, CAMEL = (80, 185, 240), (60, 160, 225), (50, 105, 160)
LEAF, TRUNK, GOLD, NIGHT = (50, 140, 40), (40, 80, 130), (40, 200, 255), (90, 50, 40)

def ring(x, y, z, r, n):
    return [(x + r * math.cos(2 * math.pi * i / n), y, z + r * math.sin(2 * math.pi * i / n))
            for i in range(n)]

def cone(x, y, z, r, h, colour, n=6):
    base = ring(x, y, z, r, n)
    return [([base[i], base[(i + 1) % n], (x, y + h, z)], colour) for i in range(n)]

def blob(p, r, colour):
    return cone(*p, r, r, colour) + cone(*p, r, -r, colour)

def limb(a, b, r, colour):
    """A solid tapered leg from point a down to point b."""
    top = ring(a[0], a[1], a[2], r * 1.3, 6)
    end = ring(b[0], b[1], b[2], r * 0.8, 6)
    sides = [([top[i], top[i-1], end[i-1], end[i]], colour) for i in range(6)]
    return sides + blob(a, r * 1.3, colour) + blob(b, r, colour)

def project(face, cx, cy, size, angle):
    ca, sa = math.cos(angle), math.sin(angle)
    ct, st = math.cos(0.3), math.sin(0.3)
    pts, depth = [], 0.0
    for x, y, z in face:
        x, z = x * ca + z * sa, -x * sa + z * ca
        y, z = y * ct - z * st, y * st + z * ct
        pts.append((int(cx + x * size), int(cy - y * size)))
        depth += z
    return pts, depth / len(face)

def box(x, y, z, w, h, d, colour):
    p = [(x + i * w, y + j * h, z + k * d) for i in (-1, 1) for j in (0, 1) for k in (-1, 1)]
    sides = [(0,1,3,2), (4,5,7,6), (0,1,5,4), (2,3,7,6), (1,3,7,5)]
    shade = [0.8, 0.95, 0.7, 0.88, 1.08]
    return [([p[i] for i in s], tuple(min(255, c * k) for c in colour)) for s, k in zip(sides, shade)]

def island(top, under):
    return cone(0, 0, 0, 1.0, -0.6, under, 12), [(ring(0, 0, 0, 1.0, 12), top)]

def sidi_bou_said(t, age):
    base, lid = island(SEA, ROCK)
    items = []
    for i in range(12):                                   # moving waves
        a = i * math.pi / 6 + t * 0.4
        items += blob((0.86 * math.cos(a), 0.03 * math.sin(t * 4 + i), 0.86 * math.sin(a)), 0.07, FOAM)
    items += box(0, 0, 0, 0.55, 0.1, 0.45, ROCK)
    for x, z, h in ((-0.3, -0.15, 0.4), (0.18, -0.2, 0.55), (0.28, 0.2, 0.3), (-0.2, 0.22, 0.25)):
        items += box(x, 0.1, z, 0.17, h, 0.15, WHITE)
        items += cone(x, 0.1 + h, z, 0.14, 0.17, BLUE, 8)
        items += box(x, 0.1, z + 0.155, 0.04, 0.14, 0.01, BLUE)           # door
    for x, z in ((-0.5, 0.2), (0.45, -0.05), (0.02, 0.34)):
        items += blob((x, 0.17, z), 0.09, PINK)
    for i in range(3):                                    # seagulls
        a, y = t * 1.3 + i * 2.1, 0.85 + 0.08 * i
        x, z, flap = 0.8 * math.cos(a), 0.8 * math.sin(a), 0.09 * math.sin(t * 9 + i)
        for side in (-0.14, 0.14):
            items.append(([(x, y, z), (x + side, y + flap, z), (x + side / 3, y - 0.03, z)], WHITE))
    return base, lid, items

def el_jem(t, age):
    base, lid = island(SAND2, ROCK)
    items = []
    for tier in range(3):
        for i in range(18):
            if age < 1 + (tier * 18 + i) * 0.06 or (tier == 2 and 2 < i < 8):
                continue                                  # built stone by stone
            a = i * math.pi / 9
            x, z, y = 0.72 * math.cos(a), 0.55 * math.sin(a), tier * 0.22
            items += box(x, y, z, 0.035, 0.16, 0.035, STONE)
            items += box(x, y + 0.16, z, 0.095, 0.05, 0.06, STONE)
    for i in range(8):                                    # golden dust of history
        a = t * 1.5 + i * math.pi / 4
        items += blob((0.35 * math.cos(a), 0.3 + 0.25 * math.sin(t * 2 + i), 0.3 * math.sin(a)), 0.03, GOLD)
    return base, lid, items

def sahara(t, age):
    base, lid = island(SAND, SAND2)
    items = []
    for i in range(-4, 4):                                # rippling dunes
        for j in range(-4, 4):
            def pt(a, b):
                x, z = a * 0.17, b * 0.17
                return (x, max(0, 0.11 * math.sin(x * 5 + t * 2) * math.cos(z * 4)), z)
            face = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]
            items.append((face, SAND if (i + j) % 2 else SAND2))
    cx, s = 0.35 * math.sin(t * 0.7), math.sin(t * 5) * 0.08     # walking camel
    items += blob((cx - 0.1, 0.45, 0), 0.19, CAMEL) + blob((cx + 0.1, 0.45, 0), 0.17, CAMEL)
    items += blob((cx - 0.05, 0.63, 0), 0.11, CAMEL)
    items += limb((cx + 0.2, 0.48, 0), (cx + 0.38, 0.72, 0), 0.04, CAMEL)
    items += blob((cx + 0.43, 0.73, 0), 0.08, CAMEL)
    for x, step in ((-0.18, s), (0.17, -s)):
        for z, k in ((-0.08, 1), (0.08, -1)):
            items += limb((cx + x, 0.38, z), (cx + x + step * k, 0.05, z), 0.028, CAMEL)
    for px, pz in ((-0.65, -0.2), (0.6, 0.35)):           # swaying palms
        tip = (px + 0.07 * math.sin(t * 2 + px), 0.8, pz)
        items += limb((px, 0, pz), tip, 0.035, TRUNK)
        for i in range(7):
            a = i * math.tau / 7
            end = (tip[0] + 0.32 * math.cos(a), tip[1] - 0.1, tip[2] + 0.32 * math.sin(a))
            items.append(([tip, (end[0], end[1] + 0.12, end[2]), end], LEAF))
    items += blob((0.9 * math.cos(t * 0.5), 1.0, 0.9 * math.sin(t * 0.5)), 0.14, GOLD)
    return base, lid, items

def jasmine_night(t, age):
    base, lid = island(NIGHT, (60, 35, 30))
    items = []
    bloom = min(age / 3, 1)
    flowers = [(0, 0.75, 0, 0.3)] + [(0.65 * math.cos(a + t), 0.35 + 0.15 * math.sin(t * 2 + a),
                                     0.65 * math.sin(a + t), 0.14) for a in (0, 1.57, 3.14, 4.71)]
    items += limb((0, 0, 0), (0, 0.7, 0), 0.025, LEAF)
    for x, y, z, r in flowers:                            # five petals each
        for i in range(5):
            a = i * math.tau / 5 + t
            def pt(d, k):
                return (x + d * r * bloom * math.cos(a + k), y + d * r * 0.35,
                        z + d * r * bloom * math.sin(a + k))
            items.append(([(x, y, z), pt(0.7, -0.45), pt(1.1, 0), pt(0.7, 0.45)], WHITE))
        items += blob((x, y + 0.02, z), r * 0.13, GOLD)
    for i in range(24):                                   # spiral of fireflies
        a, h = i * 0.7 + t * 2, (i / 24 + t * 0.15) % 1
        items += blob((0.9 * math.cos(a), h * 1.3, 0.9 * math.sin(a)), 0.018, GOLD)
    return base, lid, items

WORLDS = {1: sidi_bou_said, 2: el_jem, 3: sahara, 4: jasmine_night}
SCATTER = np.random.default_rng(3).normal(0, 260, (3000, 2))

def draw_world(img, scene, cx, cy, size, angle, t, age):
    """Faces fly in from all sides and assemble during the first 1.6 seconds."""
    if size < 5:
        return
    loose = max(0.0, 1 - (age - 0.6) / 1.6) ** 3
    n = 0
    for group in WORLDS[scene](t, age):                   # ground first, then objects
        flat = [(project(f, cx, cy + int(size * 0.2), size, angle), c) for f, c in group]
        for (pts, depth), colour in sorted(flat, key=lambda item: item[0][1]):
            n += 1
            pts = np.array(pts)
            if loose:
                pts = pts + (SCATTER[n % 3000] * loose).astype(int)
            cv2.fillConvexPoly(img, pts, colour, cv2.LINE_AA)

# ---------- particles: NumPy arrays, so thousands stay fast on a CPU ----------
rng = np.random.default_rng()

class Particles:
    def __init__(self):
        self.pos, self.vel = np.empty((0, 2)), np.empty((0, 2))
        self.col, self.life = np.empty((0, 3)), np.empty(0)

    def add(self, pos, vel, colours, life):
        n = len(pos)
        col = np.array(colours)[rng.integers(0, len(colours), n)]
        self.pos = np.vstack([self.pos, pos])
        self.vel = np.vstack([self.vel, vel])
        self.col = np.vstack([self.col, col])
        self.life = np.concatenate([self.life, rng.uniform(life * 0.5, life, n)])

    def burst(self, x, y, scene):
        """The big cloud between two scenes."""
        colours = {1: [(255, 255, 255), (220, 140, 30), (180, 110, 250)],
                   2: [(40, 180, 250), (90, 140, 210), (255, 255, 255)],
                   3: [(0, 120, 255), (60, 190, 255), (90, 60, 200)],
                   4: [(255, 255, 255), (255, 170, 120), (180, 80, 120)],
                   0: [(255, 255, 255), (60, 200, 250)]}[(scene - 1) % 4 + 1 if scene else 0]
        a, s = rng.uniform(0, 2 * np.pi, 7000), rng.gamma(2.0, 5.0, 7000)
        vel = np.column_stack([np.cos(a) * s * 1.5, np.sin(a) * s])
        self.add(rng.normal((x, y), 40, (7000, 2)), vel, colours, 38)

    def draw(self, img):
        if not len(self.life):
            return
        self.pos += self.vel + rng.normal(0, 0.7, self.pos.shape)
        self.vel *= 0.95
        self.life -= 1
        keep = self.life > 0
        self.pos, self.vel = self.pos[keep], self.vel[keep]
        self.col, self.life = self.col[keep], self.life[keep]
        h, w = img.shape[:2]
        x, y = self.pos[:, 0].astype(int), self.pos[:, 1].astype(int)
        ok = (x >= 0) & (x < w - 2) & (y >= 0) & (y < h - 2)
        x, y, col = x[ok], y[ok], self.col[ok].astype(np.uint8)
        if len(x) > 4000:                              # soft glow for big clouds
            glow = np.zeros((h // 8, w // 8, 3), np.float32)
            glow[y // 8, x // 8] = col
            mask = np.zeros(glow.shape[:2], np.float32)
            mask[y // 8, x // 8] = 1
            glow = cv2.GaussianBlur(glow, (0, 0), 3)
            mask = cv2.GaussianBlur(mask, (0, 0), 3)[..., None]
            colour = cv2.resize(glow / np.maximum(mask, 1e-3), (w, h))
            alpha = cv2.resize(np.minimum(mask * 1.5, 0.6), (w, h))[..., None]
            img[:] = (img * (1 - alpha) + colour * alpha).astype(np.uint8)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            img[y + dy, x + dx] = col
