import os, struct, zlib, math

W = H = 1024
px = bytearray(W * H * 3)

def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            set_px(x, y, c)

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                set_px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def poly(points, c):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                set_px(x, y, c)

def line(x1, y1, x2, y2, w, c):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    for s in range(steps + 1):
        x = x1 + (x2 - x1) * s / steps
        y = y1 + (y2 - y1) * s / steps
        circle(int(x), int(y), w, c)

def arc(cx, cy, r, a0, a1, w, c):
    steps = 120
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        circle(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), w, c)

def save(path):
    raw = b''.join(b'\x00' + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(raw, 9))
           + chunk(b'IEND', b''))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png)

# --- scene: calm kitchen wall and floor ---
WALL = (250, 238, 214); FLOOR = (196, 141, 95); FLOOR_D = (170, 118, 76)
rect(0, 0, W, 700, WALL)
rect(0, 700, W, H, FLOOR)
for x in range(0, W, 128):
    rect(x, 700, x + 6, H, FLOOR_D)
rect(0, 690, W, 706, (222, 196, 158))
# window with innocent daylight
rect(90, 90, 350, 380, (173, 216, 240))
rect(90, 90, 350, 112, (255, 255, 255)); rect(90, 358, 350, 380, (255, 255, 255))
rect(90, 90, 112, 380, (255, 255, 255)); rect(328, 90, 350, 380, (255, 255, 255))
rect(212, 90, 228, 380, (255, 255, 255))
circle(285, 165, 38, (255, 214, 90))
ellipse(160, 300, 55, 24, (255, 255, 255)); ellipse(205, 285, 45, 20, (255, 255, 255))

# --- the cat: sitting perfectly upright, far too calm ---
CAT = (245, 150, 60); CAT_D = (214, 116, 38); CREAM = (255, 240, 220)
# tail curled neatly around the side
arc(470, 830, 150, 20, 200, 26, CAT)
arc(470, 830, 150, 20, 200, 26, CAT)
for a in (45, 80, 115, 150):
    x = int(470 + 150 * math.cos(math.radians(a))); y = int(830 + 150 * math.sin(math.radians(a)))
    circle(x, y, 27, CAT_D)
# body and chest
ellipse(470, 740, 165, 190, CAT)
ellipse(470, 770, 95, 140, CREAM)
# front legs straight down, paws together like a statue
rect(408, 760, 458, 925, CAT); rect(482, 760, 532, 925, CAT)
ellipse(433, 930, 42, 22, CAT); ellipse(507, 930, 42, 22, CAT)
line(433, 918, 433, 940, 3, CAT_D); line(507, 918, 507, 940, 3, CAT_D)
# ears, then head
poly([(355, 430), (375, 300), (465, 385)], CAT)
poly([(585, 430), (565, 300), (475, 385)], CAT)
poly([(378, 405), (390, 335), (440, 385)], (250, 183, 170))
poly([(562, 405), (550, 335), (500, 385)], (250, 183, 170))
circle(470, 470, 140, CAT)
# forehead stripes
for dx in (-55, 0, 55):
    line(470 + dx, 345, 470 + dx, 395, 9, CAT_D)
# halo of innocence, floating a little too proudly
ellipse(470, 265, 105, 26, (255, 205, 60))
ellipse(470, 265, 78, 15, WALL)
# eyes shut in serene denial, tiny smug smile
arc(415, 470, 34, 15, 165, 7, (60, 40, 30))
arc(525, 470, 34, 15, 165, 7, (60, 40, 30))
poly([(455, 515), (485, 515), (470, 535)], (220, 110, 120))
arc(448, 532, 24, 10, 130, 6, (60, 40, 30))
arc(492, 532, 24, 50, 170, 6, (60, 40, 30))
ellipse(380, 530, 30, 16, (252, 190, 160)); ellipse(560, 530, 30, 16, (252, 190, 160))
# whiskers, perfectly still
for dy, tilt in ((-18, -14), (0, 0), (18, 14)):
    line(360, 515 + dy, 250, 515 + dy + tilt, 4, (120, 90, 70))
    line(580, 515 + dy, 690, 515 + dy + tilt, 4, (120, 90, 70))

# --- the evidence: one tipped fishbowl, still rocking ---
WATER = (110, 190, 235); WATER_D = (70, 150, 210); GLASS = (205, 235, 248)
ellipse(800, 905, 215, 52, WATER)                 # puddle
ellipse(745, 895, 90, 26, WATER_D)
ellipse(880, 918, 70, 20, WATER_D)
# bowl on its side, mouth facing the cat
ellipse(825, 790, 120, 118, GLASS)
ellipse(825, 790, 120, 118, GLASS)
ellipse(730, 790, 34, 92, (235, 248, 255))          # open mouth
ellipse(730, 790, 22, 74, WATER)
arc(825, 790, 118, -70, 250, 6, (150, 200, 225))
ellipse(860, 735, 42, 20, (255, 255, 255))          # glass shine
# gravel spilled out
for gx, gy, gc in [(660, 880, (240, 180, 90)), (700, 905, (150, 200, 160)),
                   (640, 915, (230, 140, 160)), (715, 865, (160, 170, 230)),
                   (680, 940, (240, 210, 120))]:
    circle(gx, gy, 13, gc)
# the goldfish, alive, flopping in the puddle, glaring at the cat
ellipse(655, 845, 52, 30, (255, 140, 40))
poly([(700, 845), (748, 812), (748, 878)], (255, 115, 30))
circle(628, 838, 9, (255, 255, 255)); circle(626, 838, 5, (40, 30, 25))
arc(610, 858, 12, 200, 330, 4, (160, 70, 20))
arc(655, 800, 26, 200, 340, 5, WATER_D)             # splash arcs
arc(705, 815, 18, 200, 340, 5, WATER_D)

# --- the single clue: wet pawprints from bowl straight to the cat ---
def pawprint(cx, cy, s, c):
    ellipse(cx, cy, int(20 * s), int(16 * s), c)
    for dx, dy in [(-24, -20), (-8, -28), (8, -28), (24, -20)]:
        ellipse(cx + int(dx * s), cy + int(dy * s), int(8 * s), int(11 * s), c)

for i, (px_, py_) in enumerate([(725, 962), (660, 985), (600, 962)]):
    pawprint(px_, py_, 0.95, WATER_D)
# one last wet print right beside the cat's own dry, innocent paws
pawprint(562, 928, 1.0, WATER_D)

save('/output/entry.png')
