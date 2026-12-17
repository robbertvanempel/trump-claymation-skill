"""One clay actor in the office, driven by the per-exposure performance plan."""

import json
from decor import *

plan = json.loads(Path(sys.argv[1]).read_text())
studio()
spot("Raam", (-4.3, -4.3, 6.54), (0, 0, 1.1), 592, 4.0, "ffebce")
spot("Vulling", (4, -4.3, 3.8), (0, 0, 1), 313, 4.5, "d6ebff")
spot("Randlicht", (0.8, 2.4, 5.2), (0, 0, 1.5), 537, 3.2, "fff2db")
office(plan["nameplate"])
desk, lid, display, surfaces = laptop(plan["images"])
left, right = Arm(-1), Arm(1)
head, _, eyes, brows, mouths = face()
body_root = body()


def pose(f):
    a = plan["frames"][f]
    shot = a["camera"]
    display.data.materials[0] = surfaces[a["image"]]
    # Mirror once in the compositor. Focus on the eyes or the inner display.
    if shot == "screen":
        camera((-1.418, 1.921, 1.862), (-1.74, -2.083, 0.793), 48, (-1.70, -2.08, 0.82), 1.26)
    elif shot == "close":
        camera((-0.87, -8, 2.434), (-0.079, -0.04, 2.035), 59.5, (0, -1.046, 2.05), 0.62)
    elif shot == "medium":
        camera((-0.75, -9, 2.49), (0.334, 0, 1.964), 58, (0, -0.86, 2.05), 0.58)
    else:
        camera((0, -12, 2.86), (0, -0.77, 1.445), 52.2, (0, -0.77, 2.05), 0.47)
    i = a["i"]
    accent = a["energy"]
    # A gesture anticipates its accented syllable. End on a held expression.
    gesture = a["gesture"]
    emphatic = gesture == "point"
    reading = a["look"] == "screen"
    mood = a["mood"]
    proud = mood == "proud"
    doubt = mood == "doubt"
    surprise = mood == "surprise"
    beat = a["beat"]
    talk = a["talk"]
    j = random.Random(8781 + f).uniform(-0.0055, 0.0055)
    lean = (
        (0.25 if doubt else 0.07)
        - 0.12 * surprise
        + 0.09 * beat * accent
        - 0.08 * cos(f * 0.52) * talk
    )
    pitch = (
        (0.16 if reading else 0.017)
        + 0.10 * doubt
        - 0.09 * proud
        - 0.10 * surprise
        + 0.086 * beat * accent
        - 0.046 * sin(f * 0.51) * talk
    )
    yaw = (-0.366 if reading else 0.03) + 0.084 * sin(i * 0.33) * talk + 0.035 * beat
    roll = -0.074 - 0.07 * doubt + 0.063 * sin(f * 0.237) + 0.025 * accent
    z = 2.066 - 0.324 * lean + 0.018 * sin(0.35 * f) + j
    place(head, (0.24 - lean * 0.55 + j, -0.017 - lean, z), (pitch + j, roll - j, yaw + j))
    place(
        body_root,
        (0.24 - 0.164 * lean, -0.021 - lean * 0.31, 0),
        (0.049 * lean, roll * 0.141, yaw * 0.135),
    )

    close = max(0, 1 - 0.66 * abs((f + 12) % 31 - 15))
    up = 0.019 + 0.019 * accent + 0.027 * surprise - 0.014 * doubt
    gaze = (-0.039 if reading else 0.006) + 0.009 * sin(f * 0.63)
    brow = 0.115 + 0.092 * doubt - 0.171 * surprise + 0.104 * beat
    for s, (_, p, eyelid), br in zip((-1, 1), eyes, brows):
        p.location = (
            gaze - 0.012 * s,
            -0.14 + 0.014 * abs(gaze / 0.07),
            -0.018 if reading else -0.005,
        )
        p.scale.z = 1 - 0.9999 * close
        eyelid.location.z = up * (1 - close) - 0.091 * close
        br.location.z = 0.344 + up + s * (0.016 + 0.056 * (doubt or emphatic))
        br.rotation_euler.y = -s * brow
    key = a["mouth"]
    if key == "rest" and not talk:
        key = {"proud": "grin", "surprise": "oh", "doubt": "hm", "dry": "rest"}[mood]
    for k, obj in mouths.items():
        show(obj, k == key)

    weight = a["weight"]
    lift = 0.045
    if gesture in ("open", "point"):
        lift += weight * ((0.76 if emphatic else 0.44) + 0.26 * accent + 0.12 * beat)
    point = weight if emphatic else 0
    rest = max(0, 1 - lift * 2.15)
    tilt = 0.14 + 1.29 * rest
    twist = -0.15 + 0.109 * sin(i * 0.437) - 0.05 * accent
    pivot = -0.48 + 0.18 * point + 0.126 * sin(0.24 * f) - rest * 0.23
    palm = (1.302 + 0.314 * lift + j, -1.082 + 0.264 * lift, 0.231 + 1.47 * lift)
    elbow = (1.522 + 0.16 * lift, -0.422, 0.24 + 0.353 * lift)
    right.pose(
        palm, (tilt, twist, pivot), elbow, point, 0.108 + 0.188 * sin(f * 0.22) ** 2 - 0.033 * rest
    )
    tap = 0.051 * (0.5 + 0.5 * cos(f * pi * 0.74)) if gesture == "type" else 0.01
    left.pose(
        (-0.799, -0.963, 0.253 + tap), (1.386, 0.014, -0.31), (-1.098, -0.383, 0.285), 0, 0.157
    )


shoot(pose, [int(n) for n in sys.argv[2:]] or range(len(plan["frames"])))
