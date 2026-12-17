from pop import *

walnut = clay("Mahonie", "874331", 0.62)
warmwood = clay("Politoer", "a85b32", 0.72)
woodedge = mat("Bies", "5f2d25", 0.4, bump=0.45)
felt = clay("Vilt", "145051")
lichen = clay("Lambrisering", "1b4b50")
panel = clay("Paneel", "205b5f")
ox = mat("Ossenbloed", "65352b", 0.44, bump=1.1)
cream = clay("Champagne", "fff1cc")
curtain = clay("Oker", "d99a37")
shade = mat("Lampenkap", "19734f", 0.28, bump=0.36)
trimm = mat("Goudrand", "ebb251", 0.33, 0.51)
silver = mat("Aluminium", "62707e", 0.38, 0.41, bump=0.18)
charcoal = mat("Toetsen", "202634", 0.48)
page = clay("Papier", "fcf1da", 0.44)


def office(nameplate):
    box("Achterwand", (0, 4.23, 3), (30, 0.24, 16), panel)
    for x in [-8, -6, -4, -2, 0, 2, 4, 6, 8]:
        box("Houtwerk", (x, 4.07, 1.9), (1.975, 0.12, 6), lichen)
        box("Vlak", (x, 4.016, 1.71), (1.82, 0.093, 4.66), panel)
    for z in [0.08, 0.17, 3.98, 4.07]:
        box("Deklijst", (0, 3.94, z), (24, 0.14, 0.08), trimm if z in [0.17, 3.98] else panel)
    # Backlit city seen between the drapes
    sky = mat("Ochtendlicht", "92d5ed", glow=0.62)
    box("Raam", (-2.97, 3.81, 2.77), (3.48, 0.08, 4.94), sky)
    for i in range(13):
        x = -4.5 + i * 0.256
        h = rng.uniform(0.36, 1.3)
        box("Stad", (x, 3.62, 0.35 + h / 2), (0.27, 0.12, h), [hair, hair2, cream][i % 3], 0.024)
        for j in range(3):
            box("Raampje", (x, 3.54, 0.48 + j * 0.20), (0.104, 0.04, 0.12), sky)
    ball("Koepel", (-2.89, 3.501, 1.05), (0.44, 0.17, 0.58), cream)
    rod("Toren", (-2.89, 3.52, 1.663), 0.095, 0.36, cream)
    for j in range(4):
        ball(
            "Wolk",
            (-4.3 + 0.38 * j, 3.66, 2.43),
            (0.51, 0.092, 0.13 + 0.28 * sin(pi * j / 3)),
            white,
            l=0.035,
        )
    for x in [-4.7, -3.58, -2.36, -1.23]:
        box("Kozijn", (x, 3.34, 2.75), (0.105, 0.18, 4.81), ivory)
    for z in [0.37, 1.93, 3.68]:
        box("Roede", (-2.96, 3.32, z), (3.5, 0.18, 0.10), ivory)
    for s in [-1, 1]:
        for j in range(5):
            x = -2.965 + s * (1.46 + j * 0.163)
            tube(
                "Gordijn",
                [
                    (x, 3.01, -0.89),
                    (x + 0.19 * s, 3.04, 1.27),
                    (x - 0.25 * s, 3.06, 2.999),
                    (x - 0.54 * s, 3.07, 4.8),
                ],
                0.211 if j % 2 == 0 else 0.19,
                curtain,
                rad=[1.43, 0.67, 1, 1.4],
            )
        tube(
            "Gordijnband",
            [(x + 0.45 * s, 2.89, 1.53), (x - 0.26 * s, 2.79, 1.441), (x - 0.7 * s, 2.84, 1.33)],
            0.083,
            gold,
        )
    # Draped flag, with small raised cloth stars
    G = group("Vlag", (2.17, 2.24, 2.8), rot=(0, 0.06, 0))
    rod("Stok", (0, 0.1, -0.38), 0.044, 5.87, gold, G)
    for i in range(13):
        x1 = -0.44 + i * 0.071
        x2 = -0.756 + i * 0.117
        x3 = -0.887 + i * 0.154
        tube(
            "Vouw",
            [
                (x1, 0.08 * sin(i), 2.11),
                (x1, 0.109 * cos(i), 0.66),
                (x2, 0.185 * sin(i + 1), -0.598),
                (x3, 0.18 * sin(i), -2.77),
            ],
            0.109,
            tie if i % 2 == 0 else ivory,
            G,
            rad=[0.91, 1, 1.3, 1.51],
        )
    for j in range(6):
        x = 0.07 + j * 0.094
        tube(
            "Kant",
            [(x, -0.15, 2), (x, -0.141, 0.732), (x + 0.128, -0.129, 0.134 - x * 0.74)],
            0.118,
            suit,
            G,
        )
        for i in range(6):
            star(
                (
                    x + 0.08 * max(0, 1.1 - 0.256 * i),
                    -0.265,
                    0.124 - x * 0.73 + 0.22 * i + 0.063 * (j % 2),
                ),
                0.04,
                ivory,
                G,
            )
    tube(
        "Goudkoord",
        [(0.47, -0.28, 1.32), (0.38, -0.31, 0.69), (0.2, -0.328, 0.12), (0.068, -0.32, -0.332)],
        0.022,
        gold,
        G,
    )
    ball("Kwast", (0.066, -0.318, -0.447), (0.066, 0.065, 0.158), honey, G)
    # National seal
    C = group("Wapen", (3.88, 3.69, 2.49))
    for i, (r, m) in enumerate(
        [(1.126, walnut), (1.069, trimm), (1.01, suit), (0.75, gold), (0.711, lichen)]
    ):
        rod("Schild", (0, -i * 0.05, 0), r, 0.12, m, C, (pi / 2, 0, 0))
    for j in range(16):
        star((0.879 * sin(j * pi / 8), -0.2, 0.879 * cos(j * pi / 8)), 0.083, trimm, C)
    emblem(C, (0, -0.335, 0.02), 1.2)
    # Leather chair, fluted walnut border
    for y, m, sz in [(1.26, walnut, 2.72), (1.14, ox, 2.56)]:
        box("Fauteuil", (0.24, y, 0.73), (sz, 0.427, 3.33), m, 0.21)
    for j in range(6):
        for i in range(3):
            ball(
                "Capiton",
                (-0.81 + j * 0.42, 0.911, 0.38 + 0.68 * i + 0.22 * (j % 2)),
                (0.063, 0.042, 0.063),
                woodedge,
            )
    for s in [-1, 1]:
        beam(
            "Stoel",
            (0.24 + 1.236 * s, 1.092, -0.46),
            (0.24 + 1.236 * s, 1.092, 2.36),
            0.086,
            walnut,
        )
        ball("Bol", (0.24 + 1.236 * s, 1.092, 2.368), 0.131, gold)
    box("Bureau", (0, -2.017, -0.176), (13, 2.85, 0.352), walnut, 0.097)
    box("Inleg", (0, -2.02, -0.095), (13.02, 2.862, 0.035), gold, 0.015)
    box("Bureaublad", (0, -2.01, -0.05), (12.97, 2.83, 0.111), warmwood, 0.035)
    box("Onderlegger", (0, -1.59, 0.015), (5.09, 1.91, 0.039), felt, 0.017)
    for x in [-2.442, 2.442]:
        box("Lijn", (x, -1.59, 0.036), (0.012, 1.72, 0.004), trimm)
    for y in [-0.73, -2.45]:
        box("Lijn", (0, y, 0.036), (4.892, 0.012, 0.004), trimm)
    lamp = group("Notarislamp", (3.055, -1.05, 0.014), rot=(0, 0, -0.33))
    for z, r, h, m in [
        (0.05, 0.429, 0.1, woodedge),
        (0.107, 0.377, 0.102, gold),
        (0.158, 0.296, 0.071, trimm),
        (0.255, 0.12, 0.19, gold),
        (0.812, 0.056, 1.27, gold),
        (1.341, 0.091, 0.188, trimm),
    ]:
        rod("Voet", (0, 0, z), r, h, m, lamp)
    tube(
        "Beugel",
        [(-0.67, 0, 1.827), (-0.616, 0, 1.486), (0, 0, 1.382), (0.616, 0, 1.486), (0.67, 0, 1.827)],
        0.039,
        gold,
        lamp,
    )
    box("Groen glas", (0, 0, 1.86), (1.23, 0.69, 0.547), shade, 0.213, lamp, (0.14, 0, 0))
    box("Zoom", (0, 0.023, 1.699), (1.27, 0.727, 0.129), gold, 0.06, lamp, (0.14, 0, 0))
    box(
        "Licht",
        (0, 0.038, 1.647),
        (1.182, 0.663, 0.104),
        mat("Gloeilamp", "fff6c4", glow=3),
        0.05,
        lamp,
        (0.14, 0, 0),
    )
    tube(
        "Ketting",
        [(-0.466, 0.02, 1.7), (-0.458, 0.02, 1.27), (-0.481, 0.02, 1.01)],
        0.01,
        gold,
        lamp,
    )
    ball("Trekknop", (-0.483, 0.02, 0.99), (0.046, 0.047, 0.061), trimm, lamp)
    spot("Lamplicht", (2.95, -1.21, 1.44), (0, 0, 0), 23, 0.32, "ffcf7e", "POINT")
    pl = group("Bordje", (0.299, -2.43, 0.046))
    box("Hout", (0, 0, 0.053), (1.995, 0.35, 0.103), woodedge, 0.037, pl)
    box("Lijst", (0, 0, 0.221), (1.905, 0.133, 0.336), gold, 0.037, pl, (-0.17, 0, 0))
    picture(
        "President",
        (0, -0.069, 0.234),
        -1.82,
        0.289,
        mat("Druk", "ffffff", im=nameplate),
        pl,
        (-0.17, 0, 0),
    )
    # Pencil cup
    P = group("Pennen", (-3.04, -0.96, 0.008))
    rod("Beker", (0, 0, 0.334), 0.268, 0.658, ox, P)
    for z in [0.06, 0.621]:
        rod("Bies", (0, 0, z), 0.27, 0.033, gold, P)
    for i in range(5):
        c = group(
            "Potlood",
            (0.123 * sin(i * 1.33), 0.112 * cos(i * 1.33), 0.29),
            P,
            (0.23 * cos(i * 1.33), 0.35 * sin(i * 1.33), 0),
        )
        h = 0.71 + 0.294 * rng.random()
        rod("Hout", (0, 0, h / 2), 0.052, h, [honey, panel, cream, blush, honey][i], c, n=6)
        rod("Metaal", (0, 0, h), 0.055, 0.084, gold, c)
        rod("Gum", (0, 0, h + 0.075), 0.049, 0.091, cheek, c)


def emblem(P, pos, k):
    g = group("Gouden embleem", pos, P)
    g.scale = (k,) * 3
    ball("Body", (0, 0, -0.126), (0.426, 0.061, 0.215), trimm, g)
    ball("Kop", (-0.146, 0, 0.113), (0.225, 0.053, 0.224), trimm, g)
    ball("Snuit", (-0.372, 0, 0.076), (0.134, 0.04, 0.062), trimm, g)
    ball("Oog", (-0.2, -0.051, 0.15), 0.042, ink, g)
    ball("Staart", (0.305, 0.004, -0.053), (0.204, 0.057, 0.091), trimm, g, (0, -0.752, 0))


def laptop(images):
    D = group("Laptop", (-1.442, -1.322, 0.037), rot=(0, 0, -0.375))
    box("Base", (0, -0.023, 0.053), (2.447, 1.424, 0.107), silver, 0.046, D)
    for i in range(5):
        for j in range(13):
            box(
                "Toets",
                ((j - 6) * 0.163, -0.498 + 0.14 * i, 0.108),
                (0.139, 0.12, 0.027),
                charcoal,
                0.013,
                D,
            )
    box("Spatie", (0, 0.228, 0.11), (0.869, 0.115, 0.026), charcoal, 0.012, D)
    box("Trackpad", (0, 0.504, 0.106), (0.792, 0.344, 0.009), hair, 0.004, D)
    L = group("Klep", (0, -0.655, 0.076), D, (0.178, 0, 0))
    box("Deksel", (0, 0, 0.746), (2.466, 0.106, 1.513), silver, 0.05, L)
    box("Rand", (0, 0.046, 0.741), (2.401, 0.051, 1.436), charcoal, 0.025, L)
    emblem(L, (0, -0.063, 0.814), 0.471)
    screen = [
        mat("AI " + str(i), "ffffff", glow=0.69, im=filename) for i, filename in enumerate(images)
    ]
    pic = picture("Scherm", (0, 0.075, 0.746), -2.271, 1.287, screen[0], L, (0, 0, pi))
    ball("Webcam", (0, 0.074, 1.424), 0.021, ink, L)
    return D, L, pic, screen
