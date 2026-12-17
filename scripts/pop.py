from atelier import *

skin = clay("Peach plasticine", "e28a50", 2.7)
blush = clay("Coral", "c86a3c", 1.15)
rosy = clay("Nose", "e47c43", 1.2)
cheek = clay("Blush", "df7f48", 1.2)
shadow = clay("Dimple", "ad553b")
ink = mat("Deep ink", "181126", 0.29)
ivory = clay("Ivory", "fff5d9", 0.48)
white = mat("Porcelain", "fffdf1", 0.33)
catch = mat("Catchlight", "ffffff", 0.12, glow=0.85)
suit = clay("Midnight wool", "1c2847", 1.25)
satin = clay("Blue lapels", "283553", 1.1)
hair = clay("Pewter", "b5c2c7", 1.5)
darkhair = clay("Brows", "50505a", 1.25)
hair2 = clay("Silver", "e5e3d7", 1.35)
honey = clay("Honey", "ffb725")
gold = mat("Brushed brass", "edb859", 0.30, 0.72)
mouth = mat("Chocolate", "42172a", 0.68)
lip = clay("Lip", "cc6041")
tongue = clay("Tongue", "ef706b")
wheat = clay("Goudblond", "f0a744", 2.2)
flax = clay("Zonlicht", "ffca69", 2)
straw = clay("Honingblond", "df9236", 2.2)
hazel = clay("Oogleden", "e9946a", 1.8)
tie = clay("Vermiljoen", "ce2920", 1.4)


def face():
    h = group("Trump • parodie")

    def form(x, y, z):
        # Flatten the planes of the cheeks, widen the jaw, carve sockets into the clay
        from math import exp

        X = abs(x)

        def dent(u, v, w, d):
            return exp(-(((X - u) / w) ** 2) - ((z - v) / d) ** 2)

        d = (
            0.088 * dent(0.367, 0.143, 0.27, 0.15)
            - 0.091 * dent(0.455, -0.089, 0.284, 0.154)
            - 0.11 * dent(0.588, -0.498, 0.30, 0.31)
            - 0.065 * dent(0.0, -0.339, 0.432, 0.158)
            - 0.195 * dent(0, -0.74, 0.35, 0.21)
        )
        return x * (1 - 0.09 * z + 0.1 * dent(0.6, -0.54, 0.6, 0.25)), y + d * max(0, -y) ** 0.6, z

    ball("Hoofd", (0, 0, 0), (0.916, 0.835, 1.05), skin, h, l=0.021, n=124, form=form)
    ball("Kin", (0, -0.564, -0.643), (0.421, 0.207, 0.241), skin, h, l=0.027, n=60)
    for s in [-1, 1]:
        ball(
            "Oor",
            (0.916 * s, -0.002, -0.044),
            (0.2, 0.161, 0.309),
            skin,
            h,
            (0.08, s * 0.25, s * 0.12),
            0.046,
            46,
        )
        ball(
            "Oorschelp",
            (0.977 * s, -0.133, -0.049),
            (0.098, 0.039, 0.18),
            blush,
            h,
            (0.05, s * 0.25, 0),
            0.08,
        )
        tube(
            "Krul",
            [
                (1.021 * s, -0.17, 0.003),
                (0.967 * s, -0.182, 0.041),
                (0.942 * s, -0.18, -0.045),
                (0.99 * s, -0.174, -0.094),
            ],
            0.027,
            skin,
            h,
            rad=[0.41, 0.84, 1, 0.48],
        )
        tube(
            "Lachplooi",
            [
                (0.139 * s, -0.879, -0.175),
                (0.28 * s, -0.80, -0.307),
                (0.362 * s, -0.746, -0.462),
                (0.391 * s, -0.687, -0.564),
            ],
            0.024,
            cheek,
            h,
            rad=[0.25, 1, 0.96, 0.08],
        )
        tube(
            "Lachplooi",
            [(0.15 * s, -0.867, -0.184), (0.247 * s, -0.825, -0.294), (0.322 * s, -0.76, -0.424)],
            0.011,
            blush,
            h,
            rad=[0.12, 1, 0.17],
        )
    # Bulk of the hair, then individually teased overlapping ridges following each wave.
    ball("Kuif", (0, 0.061, 0.803), (0.94, 0.854, 0.425), wheat, h, (0, 0.07, 0), 0.047, 64)
    ball("Achterkant", (0, 0.433, 0.155), (0.949, 0.521, 0.88), straw, h, l=0.034, n=54)

    def lock(pts, rad, tint, thick, strands=4):
        tube("Lok", pts, thick, tint, h, rad=rad)
        for jj in range(strands):
            a = 1.21 * (2 * (jj + 0.5) / strands - 1)
            cur = []
            for j, (x, y, z) in enumerate(pts):
                k = thick * rad[j]
                dx = pts[min(j + 1, len(pts) - 1)][0] - pts[max(0, j - 1)][0]
                dz = pts[min(j + 1, len(pts) - 1)][2] - pts[max(0, j - 1)][2]
                n = sqrt(dx * dx + dz * dz) + 0.0001
                cur.append(
                    (
                        x - k * sin(a) * dz / n,
                        y - k * cos(a),
                        z + k * sin(a) * dx / n + 0.011 * sin(2 * j + jj),
                    )
                )
            tube("Streng", cur, thick * 0.12, [wheat, flax, tint, straw, flax][jj % 5], h, rad=rad)

    for s in [-1, 1]:
        for j in range(5):
            lock(
                [
                    (0.61 * s, 0.3, 0.44),
                    (0.868 * s, 0.311, 0.111),
                    ((0.959 - j * 0.03) * s, 0.246 + 0.09 * j, -0.29),
                    ((1.078 - j * 0.063) * s, 0.2 + 0.074 * j, -0.532),
                ],
                [0.5, 1.1, 1, 0.16],
                wheat if j % 2 else straw,
                0.139,
                3,
            )
        for j in range(3):
            lock(
                [
                    (0.37 * s, -0.581, 0.92 - 0.135 * j),
                    (0.719 * s, -0.433, 0.755 - 0.127 * j),
                    (0.93 * s, -0.196, 0.643 - j * 0.121),
                    (1.014 * s, 0.011, 0.351 - 0.089 * j),
                    (0.96 * s, 0.173, 0.059 - 0.085 * j),
                ],
                [0.48, 1.26, 1, 0.76, 0.13],
                [wheat, straw, wheat][j],
                0.149,
                4,
            )
        lock(
            [(0.791 * s, -0.32, 0.561), (0.849 * s, -0.29, 0.337), (0.846 * s, -0.235, 0.137)],
            [0.5, 1, 0.055],
            wheat,
            0.107,
        )
    lock(
        [
            (0.851, -0.241, 0.604),
            (0.621, -0.531, 0.957),
            (0.18, -0.622, 1.11),
            (-0.406, -0.534, 1.032),
            (-0.91, -0.424, 0.763),
            (-1.04, -0.414, 0.971),
        ],
        [0.32, 0.93, 1.02, 1.24, 0.75, 0.09],
        wheat,
        0.217,
        7,
    )
    lock(
        [
            (0.834, -0.319, 0.664),
            (0.624, -0.634, 0.813),
            (0.246, -0.755, 0.851),
            (-0.153, -0.792, 0.978),
            (-0.765, -0.672, 0.679),
            (-1.022, -0.598, 0.726),
            (-0.917, -0.584, 1.032),
        ],
        [0.2, 0.96, 0.95, 1.18, 1.09, 0.61, 0.038],
        wheat,
        0.161,
        6,
    )
    lock(
        [
            (0.546, -0.72, 0.791),
            (0.211, -0.887, 0.804),
            (-0.096, -0.922, 0.831),
            (-0.546, -0.85, 0.644),
            (-0.9, -0.779, 0.62),
        ],
        [0.076, 0.97, 1, 0.93, 0.06],
        wheat,
        0.107,
        5,
    )
    eyes = []
    brows = []
    for s in [-1, 1]:
        e = group("Oog", (0.33 * s, -0.716, 0.125), h, (0, -0.018 * s, 0.24 * s))
        ball("Oogwit", (0, 0, 0), (0.195, 0.143, 0.085), ivory, e, l=0.012, n=44)
        p = group("Pupil", (0, -0.135, 0), e)
        ball("Iris", (0, 0, 0), (0.083, 0.039, 0.081), ink, p, l=0.008, n=36)
        ball("Licht", (-0.029, -0.035, 0.035), 0.019, catch, p, n=16)
        top = group("Ooglid", (0, 0, 0.0), e)
        ball("Ooglid", (0, -0.107, 0.128), (0.242, 0.103, 0.119), hazel, top, l=0.041, n=40)
        tube(
            "Rand",
            [
                (x * 0.22, -0.115 - 0.076 * (1 - x * x), 0.036 - 0.029 * x * x)
                for x in [-1, -0.72, 0, 0.72, 1]
            ],
            0.019,
            cheek,
            top,
            rad=[0.19, 0.96, 1, 0.96, 0.21],
        )
        ball("Wallen", (0, -0.106, -0.124), (0.232, 0.098, 0.097), hazel, e, l=0.041, n=40)
        tube(
            "Wallen",
            [
                (x * 0.217, -0.11 - 0.067 * (1 - x * x), -0.048 + 0.038 * x * x)
                for x in [-1, -0.72, 0, 0.72, 1]
            ],
            0.018,
            cheek,
            e,
            rad=[0.35, 0.96, 1, 0.96, 0.32],
        )
        for j in range(2):
            tube(
                "Kraaienpootje",
                [
                    (s * 0.513, -0.681, 0.098),
                    (0.607 * s, -0.606, 0.089 - 0.026 * j),
                    (0.69 * s, -0.54, 0.139 - 0.092 * j),
                ],
                0.012,
                blush,
                h,
                rad=[0.15, 1, 0.15],
            )
        eyes.append((e, p, top))
        a = group("Wenkbrauw", (s * 0.342, -0.819, 0.348), h)
        for j in range(4):
            tube(
                "Frons",
                [
                    (-0.226 * s, -0.009, 0.024 * j - 0.053),
                    (-0.117 * s, -0.045, 0.025 * j - 0.01),
                    (0.052 * s, 0.013, 0.036 * j + 0.021),
                    (0.218 * s, 0.098, 0.035 * j + 0.002),
                    (0.283 * s, 0.171, -0.031 + j * 0.041),
                ],
                0.049,
                [straw, wheat, flax, wheat][j],
                a,
                rad=[0.17, 1.23, 1, 0.56, 0.05],
            )
        for j in range(4):
            tube(
                "Borstel",
                [
                    (-0.195 * s + 0.056 * j * s, -0.074, -0.028),
                    (-0.143 * s + 0.05 * j * s, -0.093, 0.041),
                    (-0.103 * s + 0.052 * j * s, -0.077, 0.12 + j * 0.009),
                ],
                0.019,
                flax,
                a,
                rad=[0.12, 1, 0.12],
            )
        brows.append(a)
    for z in [0.526, 0.614]:
        tube(
            "Denkrimpel",
            [
                (-0.297, -0.835 * sqrt(1 - z * z - 0.097), z),
                (-0.032, -0.838 * sqrt(1 - (z - 0.018) ** 2), z - 0.018),
                (0.217, -0.841 * sqrt(1 - z * z - 0.054), z + 0.003),
            ],
            0.013,
            cheek,
            h,
            rad=[0.18, 0.92, 0.17],
        )
    g = group("Reserve", parent=h)
    ball(
        "Neusbrug", (0, -0.827, 0.012), (0.136, 0.161, 0.287), skin, h, (0.312, 0.011, 0), 0.033, 46
    )
    ball("Neus", (0, -0.964, -0.102), (0.161, 0.182, 0.123), rosy, h, (0.1, 0.022, 0.04), 0.038, 48)
    for s in [-1, 1]:
        ball(
            "Neusvleugel",
            (0.128 * s, -0.917, -0.121),
            (0.093, 0.113, 0.087),
            rosy,
            h,
            l=0.033,
            n=36,
        )
        ball(
            "Neusgat",
            (0.12 * s, -1.021, -0.162),
            (0.042, 0.027, 0.023),
            mouth,
            h,
            (0.28, 0.2 * s, 0.02),
            0.04,
        )
    mouths = {}
    for key, w, ht, sm, tooth in [
        ("rest", 0.17, 0.013, -0.033, 0),
        ("grin", 0.32, 0.081, 0.088, 1),
        ("hm", 0.182, 0.016, -0.069, 0),
        ("m", 0.212, 0.014, -0.008, 0),
        ("a", 0.258, 0.159, 0.036, 1),
        ("e", 0.274, 0.082, 0.026, 1),
        ("u", 0.111, 0.118, 0, 0),
        ("o", 0.147, 0.145, 0, 0),
        ("f", 0.213, 0.069, -0.01, 1),
        ("d", 0.233, 0.055, 0.005, 1),
        ("oh", 0.096, 0.074, 0, 0),
    ]:
        obj = group("Phoneme " + key, (0, -0.837, -0.386), h)
        mouths[key] = obj

        def arc(x):
            return sm * x * x

        ball(
            "Mond",
            (0, 0, 0),
            (w, 0.041, ht),
            mouth,
            obj,
            l=0.016,
            n=44,
            form=lambda x, y, z: (x, y + 0.39 * x * x, z + arc(x) / ht),
        )
        tube(
            "Onderlip",
            [
                (w * x, 0.001 + 0.023 * x * x, arc(x) - ht * sqrt(max(0, 1 - x * x)) - 0.007)
                for x in [-1, -0.8, -0.4, 0, 0.4, 0.8, 1]
            ],
            0.042,
            lip,
            obj,
            rad=[0.3, 0.73, 0.96, 1, 0.96, 0.73, 0.3],
        )
        tube(
            "Bovenlip",
            [
                (w * x, 0.002 + 0.031 * x * x, arc(x) + ht * sqrt(max(0, 1 - x * x)) + 0.01)
                for x in [-1, -0.8, -0.4, 0, 0.4, 0.8, 1]
            ],
            0.031,
            lip,
            obj,
            rad=[0.21, 0.69, 1, 0.76, 1, 0.69, 0.21],
        )
        if tooth:
            tube(
                "Tanden",
                [
                    (x * w, -0.037 + 0.017 * x * x, arc(x) + ht * 0.56 * sqrt(1 - x * x))
                    for x in [-0.91, -0.6, 0, 0.6, 0.91]
                ],
                min(0.039, 0.386 * ht),
                ivory,
                obj,
                rad=[0.18, 0.84, 1, 0.84, 0.18],
            )
        if ht > 0.071:
            ball(
                "Tong",
                (0, -0.028, -ht * 0.56),
                (0.62 * w, 0.015, ht * 0.31),
                tongue,
                obj,
                l=0.023,
                n=24,
            )
    return h, g, eyes, brows, mouths


def body():
    B = group("Donkerblauw pak")
    ball(
        "Colbert",
        (0, 0.102, 0.247),
        (1.353, 0.707, 1.028),
        suit,
        B,
        l=0.018,
        n=64,
        form=lambda x, y, z: (x * (1 - 0.025 * z), y, z),
    )
    ball("Overhemd", (0, -0.471, 0.45), (0.498, 0.197, 0.971), ivory, B, l=0.024, n=44)
    for s in [-1, 1]:
        lap = [
            (0.184 * s, -0.129),
            (0.54 * s, 1.081),
            (0.872 * s, 0.827),
            (0.698 * s, 0.709),
            (0.899 * s, 0.607),
        ]
        if s > 0:
            lap.reverse()
        slab("Revers", lap, (0, -0.571, 0), 0.127, satin, 0.033, B, (0.07, 0.0, s * 0.14))
        pts = [(0.036 * s, 0.999), (0.451 * s, 1.132), (0.32 * s, 0.613)]
        slab("Kraag", pts if s < 0 else pts[::-1], (0, -0.666, 0), 0.087, ivory, 0.024, B)
    slab(
        "Stropdas",
        [(-0.212, -0.384), (0.212, -0.384), (0.103, 0.685), (-0.098, 0.685)],
        (0, -0.691, 0),
        0.093,
        tie,
        0.029,
        B,
    )
    slab(
        "Knoop",
        [
            (-0.083, 0.614),
            (0.086, 0.614),
            (0.186, 0.802),
            (0.123, 0.889),
            (-0.117, 0.889),
            (-0.177, 0.806),
        ],
        (0, -0.742, 0),
        0.162,
        tie,
        0.049,
        B,
    )
    pin = group("Reversspeld", (-0.756, -0.597, 0.63), B, (0.08, 0.12, -0.1))
    box("Speld", (0, 0, 0), (0.226, 0.038, 0.145), gold, 0.012, pin)
    for i in range(7):
        box(
            "Streep",
            (0, -0.021, 0.052 - i * 0.0173),
            (0.206, 0.008, 0.0174),
            ivory if i % 2 else tie,
            0.002,
            pin,
        )
    box("Sterren", (0.056, -0.028, 0.027), (0.096, 0.008, 0.069), suit, 0.002, pin)
    for i in range(4):
        for j in range(3):
            ball("Ster", (0.023 + 0.022 * i, -0.034, 0.009 + 0.019 * j), 0.005, ivory, pin, n=8)
    return B


class Digit:
    """A continuous clay finger over the knuckle, middle and distal joints."""

    def __init__(self, parent, r, name="Vinger"):
        self.r = r
        self.arc = tube(
            name,
            [(0, 0, z) for z in (0, 0.12, 0.21, 0.28)],
            r,
            skin,
            parent,
            rad=[1.11, 1.04, 0.98, 0.93],
        )
        self.tip = ball("Top", (0, 0, 0.28), r * 0.938, skin, parent, l=0.015, n=24)

    def bend(self, points):
        for bp, p in zip(self.arc.data.splines[0].bezier_points, points):
            bp.co = p
        self.tip.location = points[-1]


class Hand:
    """The normal on the palm is -Y. Fingers extend along local +Z."""

    def __init__(self, s):
        self.s = s
        self.root = h = group("Hand")
        ball("Palm", (0, 0, -0.014), (0.213, 0.117, 0.228), skin, h, l=0.018, n=44)
        ball("Knokkels", (0, -0.004, 0.074), (0.237, 0.104, 0.123), skin, h, l=0.019, n=36)
        ball(
            "Duimmuis",
            (-s * 0.121, -0.055, -0.035),
            (0.12, 0.099, 0.151),
            skin,
            h,
            (0, -s * 0.304, 0),
            0.018,
            32,
        )
        self.thumb = Digit(h, 0.074, "Duim")
        self.fingers = [Digit(h, r) for r in (0.064, 0.066, 0.059, 0.052)]

    def gesture(self, p, rot, point, flex):
        place(self.root, p, rot)
        s = self.s
        for i, digit in enumerate(self.fingers):
            spread = [-0.115, -0.018, 0.068, 0.174][i] * s
            x = [-0.166, -0.044, 0.078, 0.181][i] * s
            a = (flex + 0.043 * i) * (1 - point) + point * (0.006 if not i else 0.718 + i * 0.061)
            base = V((x, -0.011, [0.096, 0.11, 0.092, 0.057][i]))
            pts = [base]
            for j, (gain, length) in enumerate([(1, 0.126), (2.28, 0.092), (3.16, 0.071)]):
                angle = a * gain
                u = 0.23 if point > 0.5 and i > 0 else 1
                direction = V((spread * u * cos(angle), -sin(angle), cos(angle))).normalized()
                pts.append(pts[-1] + direction * length * (1, 0.998, 0.914, 0.799)[i])
            digit.bend(pts)
        self.thumb.bend(
            [
                (-s * 0.106, -0.076, -0.073),
                (-s * (0.211 - 0.034 * point), -0.118, -0.008),
                (-s * (0.287 - 0.152 * point), -0.153 - 0.061 * point, 0.069),
                (-s * (0.321 - 0.267 * point), -0.171 - 0.072 * point, 0.143 - 0.078 * point),
            ]
        )
        return V(p) + Euler(rot).to_matrix() @ V((0, 0.01, -0.169))


class Arm:
    def __init__(self, s):
        self.s = s
        self.hand = Hand(s)
        self.a = rod("Mouw", (0, 0, 0), 0.223, 1, suit, edge=0.087)
        self.e = ball("Elleboog", (0, 0, 0), 0.225, suit, l=0.021)
        self.b = rod("Onderarm", (0, 0, 0), 0.208, 1, suit, edge=0.076)
        self.c = rod("Manchet", (0, 0, 0), 0.164, 1, ivory, edge=0.028)
        self.w = ball("Pols", (0, 0, 0), 0.137, skin, l=0.012)

    def sleeve(self, w, elbow):
        q = V(elbow)
        setpos(self.a, (0.24 + 0.865 * self.s, 0.051, 0.591), q)
        self.e.location = q
        axis = (q - w).normalized()
        setpos(self.b, q, w + axis * 0.118)
        setpos(self.c, w + axis * 0.171, w - axis * 0.013)
        self.w.location = w - axis * 0.036

    def pose(self, p, rot, elbow, point, flex):
        self.sleeve(self.hand.gesture(p, rot, point, flex), elbow)


class PageGrip:
    """Clamp the page block between pads and thumb in the cover's local frame.
    Origin on the visible outer edge. X out from the book, +Y toward reader,
    +Z toward the top edge. Reverse Y to show the thumbnail from overhead.
    """

    def __init__(self):
        g = self.root = group("Boekgreep")
        ball(
            "Palm",
            (0.139, 0.087, -0.048),
            (0.143, 0.174, 0.198),
            skin,
            g,
            (0.1, -0.28, 0),
            0.025,
            40,
        )
        ball(
            "Duimmuis",
            (0.098, 0.147, 0.015),
            (0.106, 0.099, 0.156),
            skin,
            g,
            (0.04, -0.35, 0),
            0.024,
            36,
        )
        ball("Knokkels", (0.13, -0.014, 0.016), (0.112, 0.101, 0.186), skin, g, l=0.019, n=36)
        self.digits = [Digit(g, r) for r in (0.054, 0.055, 0.051, 0.046)]
        self.thumb = Digit(g, 0.075, "Duim")
        self.wrist = V((0.207, 0.185, -0.11))

    def hold(self, origin, basis, thickness=0.066, release=0, pressure=0):
        self.root.location = origin
        # A reflection exchanges hands without exchanging thumb and fingertips.
        mirror = -1 if basis.determinant() < 0 else 1
        self.root.rotation_euler = (basis @ Matrix.Diagonal((mirror, 1, 1))).to_euler()
        self.root.scale = (mirror, 1, 1)
        for i, d in enumerate(self.digits):
            z = [0.152, 0.046, -0.057, -0.147][i]
            reaching = [0.104, 0.115, 0.098, 0.049][i]
            distal = z - 0.012 + 0.039 * (1.4 - i) + pressure * (i == 0) * 0.021
            d.bend(
                [
                    (0.159, 0.019, z - 0.03),
                    (0.106, -0.072 - release * 0.028, z + 0.006),
                    (0.005, -0.078 - release * 0.056, (z + distal) * 0.5),
                    (-reaching + 0.052 * release, -0.909 * d.r - 0.067 * release, distal),
                ]
            )
        self.thumb.bend(
            [
                (0.153, 0.132, -0.068),
                (0.087, thickness + 0.131, 0.0),
                (-0.033, thickness + 0.091 + release * 0.089, 0.052),
                (
                    -0.133 + 0.054 * release,
                    thickness + 0.07 + 0.148 * release,
                    0.089 + 0.047 * pressure,
                ),
            ]
        )
        return V(origin) + basis @ self.wrist
