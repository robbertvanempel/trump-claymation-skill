"""Small-scale clay modelling and photography tools. All distances in set units."""

import os, math, random, sys, time
from pathlib import Path
from math import sin, cos, pi, radians, sqrt
import bpy as b
from mathutils import Vector as V, Euler, Matrix
from mathutils.noise import noise_vector

b.ops.wm.read_factory_settings(use_empty=True)
S = b.context.scene
rng = random.Random(784)


def col(c):
    if not isinstance(c, str):
        return c
    return tuple(((int(c[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in [0, 2, 4]) + (1,)


def mat(name, c, rough=0.56, metal=0, bump=0, glow=0, im=None):
    m = b.data.materials.new(name)
    m.use_nodes = True
    nd = m.node_tree.nodes
    link = m.node_tree.links.new
    pr = nd.get("Principled BSDF")

    def put(k, x):
        pr.inputs[k].default_value = x

    put("Base Color", col(c))
    put("Roughness", rough)
    put("Metallic", metal)
    if glow:
        put("Emission Color", col(c))
        put("Emission Strength", glow)
    if im:
        tex = nd.new("ShaderNodeTexImage")
        tex.image = b.data.images.load(str(im), check_existing=True)
        link(tex.outputs["Color"], pr.inputs["Base Color"])
        if glow:
            link(tex.outputs["Color"], pr.inputs["Emission Color"])
    if bump:
        coord = nd.new("ShaderNodeTexCoord")
        prev = None
        for freq, power, dist in [(8, 0.32, 0.022), (55, 0.20, 0.007)]:
            tex = nd.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = freq
            tex.inputs["Detail"].default_value = 2.2
            link(coord.outputs["Object"], tex.inputs["Vector"])
            bu = nd.new("ShaderNodeBump")
            bu.inputs["Strength"].default_value = power * bump
            bu.inputs["Distance"].default_value = dist
            link(tex.outputs[0], bu.inputs["Height"])
            if prev:
                link(prev, bu.inputs["Normal"])
            prev = bu.outputs["Normal"]
        link(prev, pr.inputs["Normal"])
    return m


def clay(name, c, amount=1):
    return mat(name, c, 0.535, bump=amount)


def link(o, pos, parent=None, rot=None):
    S.collection.objects.link(o)
    o.parent = parent
    o.location = pos
    if rot:
        o.rotation_euler = rot
    return o


def group(name, pos=(0, 0, 0), parent=None, rot=None):
    return link(b.data.objects.new(name, None), pos, parent, rot)


def mesh(name, verts, faces, pos, m, parent=None, rot=None, smooth=False):
    data = b.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.materials.append(m)
    if smooth:
        for p in data.polygons:
            p.use_smooth = True
    return link(b.data.objects.new(name, data), pos, parent, rot)


def roundoff(o, r, seg=4):
    if r:
        mod = o.modifiers.new("Hand-rounded", "BEVEL")
        mod.width = r
        mod.segments = seg
        mod.harden_normals = True
        mod = o.modifiers.new("Soft planes", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
    return o


def box(name, p, d, m, r=0.04, P=None, rot=None):
    a, c, h = [v / 2 for v in d]
    v = [(i * a, j * c, k * h) for k in (-1, 1) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    f = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    return roundoff(mesh(name, v, f, p, m, P, rot), min(r, min(d) * 0.48), 6)


def slab(name, points, at, depth, m, r=0.02, P=None, rot=None):
    n = len(points)
    v = [(x, y, z) for y in [-depth / 2, depth / 2] for x, z in points]
    f = [tuple(range(n)), tuple(reversed(range(n, n * 2)))] + [
        (i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)
    ]
    return roundoff(mesh(name, v, f, at, m, P, rot), r)


def picture(name, p, w, h, m, P=None, rot=None):
    o = mesh(
        name,
        [(x * w / 2, 0, z * h / 2) for x, z in [(-1, -1), (1, -1), (1, 1), (-1, 1)]],
        [(0, 1, 2, 3)],
        p,
        m,
        P,
        rot,
    )
    uv = o.data.uv_layers.new()
    for i, u in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = u
    return o


def ball(name, p, d, m, P=None, rot=None, l=0.0, n=28, form=None):
    if type(d) in (float, int):
        d = (d, d, d)
    shift = V([rng.uniform(-20, 20) for j in range(3)])
    v = []
    f = []
    mid = n // 2
    for i in range(1, mid):
        u = pi * (i / mid - 0.5)
        for j in range(n):
            t = 2 * pi * j / n
            a = V((cos(t) * cos(u), sin(t) * cos(u), sin(u)))
            if form:
                a = V(form(*a))
            if l:
                a *= 1 + l * (
                    noise_vector(shift + a * 2.35).x + 0.44 * noise_vector(shift + a * 5.5).y
                )
            v.append(tuple(a[k] * d[k] for k in range(3)))
    for i in range(mid - 2):
        for j in range(n):
            a = i * n + j
            c = i * n + (j + 1) % n
            f.append((a, c, c + n, a + n))
    a = len(v)
    for s in [-1, 1]:
        vn = form(0, 0, s) if form else (0, 0, s)
        v.append(tuple(vn[k] * d[k] for k in range(3)))
    for j in range(n):
        f.extend([(a, (j + 1) % n, j), (a + 1, a - n + j, a - n + (j + 1) % n)])
    return mesh(name, v, f, p, m, P, rot, True)


def rod(name, p, r, h, m, P=None, rot=None, edge=0.015, n=40):
    v = [
        (r * cos(t * 2 * pi / n), r * sin(t * 2 * pi / n), s * h / 2)
        for s in (-1, 1)
        for t in range(n)
    ]
    f = [tuple(reversed(range(n))), tuple(range(n, n * 2))] + [
        (i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)
    ]
    o = mesh(name, v, f, p, m, P, rot)
    for face in list(o.data.polygons)[2:]:
        face.use_smooth = True
    return roundoff(o, min(edge, h * 0.45, r * 0.45), 3)


def tube(name, pts, r, m, P=None, cyc=False, rad=None):
    cr = b.data.curves.new(name, "CURVE")
    cr.dimensions = "3D"
    cr.resolution_u = 8
    cr.bevel_depth = r
    cr.bevel_resolution = 4
    cr.use_fill_caps = True
    sp = cr.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    sp.use_cyclic_u = cyc
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
        if rad:
            bp.radius = rad[i]
    cr.materials.append(m)
    return link(b.data.objects.new(name, cr), (0, 0, 0), P)


def hoop(name, p, r, th, m, P=None, rot=None, aspect=1):
    o = tube(
        name,
        [(r * cos(i * pi / 6), 0, r * aspect * sin(i * pi / 6)) for i in range(12)],
        th,
        m,
        P,
        True,
    )
    o.location = p
    if rot:
        o.rotation_euler = rot
    return o


def star(p, r, m, P=None):
    return slab(
        "Sterrenspeld",
        [
            (
                sin(i * pi / 5) * r * (0.46 if i % 2 else 1),
                cos(i * pi / 5) * r * (0.46 if i % 2 else 1),
            )
            for i in reversed(range(10))
        ],
        p,
        r * 0.3,
        m,
        r * 0.06,
        P,
    )


def setpos(o, p, q):
    d = V(q) - V(p)
    o.location = (V(p) + V(q)) / 2
    o.scale.z = d.length
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def beam(name, p, q, r, m, P=None):
    return setpos(rod(name, (0, 0, 0), r, 1, m, P, edge=0.012), p, q)


def place(o, p, rot=None, k=1):
    o.location = p
    if rot is not None:
        o.rotation_euler = rot
    o.scale = (k,) * 3


def show(o, yes=True):
    o.scale = (1,) * 3 if yes else (0.00001,) * 3


def curve(t, *keys):
    if t < keys[0][0]:
        return keys[0][1]
    for (t1, a), (t2, z) in zip(keys, keys[1:]):
        if t <= t2:
            x = (t - t1) / (t2 - t1)
            return a + (z - a) * (x * x * (3 - 2 * x))
    return keys[-1][1]


def spot(name, p, to, watts, size, color, kind="AREA"):
    data = b.data.lights.new(name, kind)
    data.energy = watts
    data.color = col(color)[:3]
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    else:
        data.shadow_soft_size = size
    light = link(b.data.objects.new(name, data), p)
    light.rotation_euler = (V(to) - V(p)).to_track_quat("-Z", "Y").to_euler()
    return light


cam = link(b.data.objects.new("Macro", b.data.cameras.new("Miniature lens")), (0, 0, 0))
S.camera = cam
cam.data.dof.use_dof = True


def camera(p, t, lens, focus, stop=1):
    cam.location = p
    cam.rotation_euler = (V(t) - V(p)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = stop
    cam.data.dof.focus_distance = (V(focus) - V(p)).dot((V(t) - V(p)).normalized())


def studio():
    S.world = b.data.worlds.new("Ambient")
    S.world.use_nodes = True
    bg = S.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = col("ffeedb")
    bg.inputs[1].default_value = 0.31
    S.render.engine = "CYCLES"
    S.cycles.samples = int(os.getenv("SAMPLES", 8))
    S.cycles.use_denoising = True
    S.cycles.denoising_use_gpu = True
    S.cycles.denoising_prefilter = "FAST"
    S.cycles.max_bounces = 4
    S.cycles.diffuse_bounces = 1
    S.cycles.glossy_bounces = 2
    S.cycles.use_adaptive_sampling = False
    S.cycles.use_animated_seed = False
    S.cycles.sample_clamp_indirect = 3
    S.cycles.blur_glossy = 1.2
    S.render.use_persistent_data = True
    S.render.resolution_percentage = 100
    S.render.resolution_x = int(os.getenv("WIDTH", 832))
    S.render.resolution_y = S.render.resolution_x * 9 // 16
    S.render.fps = 12
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGB"
    S.render.image_settings.compression = 15
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    try:
        prefs = b.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL"
        if any(d.use for d in prefs.devices):
            S.cycles.device = "GPU"
    except Exception:
        pass
    print("Rendering", S.render.resolution_x, S.cycles.device, flush=True)


def shoot(pose, frames):
    out = Path(os.environ["OUT"])
    out.mkdir(parents=True, exist_ok=True)
    for f in frames:
        start = time.time()
        S.render.filepath = str(out / f"{f:04d}.png")
        pose(f)
        b.ops.render.render(write_still=True)
        print("POSE", f, round(time.time() - start, 2), flush=True)
