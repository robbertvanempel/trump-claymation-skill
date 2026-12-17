"""Render a scripted clay sketch locally. No network or voice-cloning calls."""

import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
R, FPS = 48000, 12
HOP = R // FPS
VISEMES = {"rest", "grin", "hm", "m", "a", "e", "u", "o", "f", "d", "oh"}


def read_voice(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(R),
            "-af",
            "highpass=f=75",
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(raw, dtype="<f4").astype(float)
    if not len(x) or np.max(abs(x)) < 0.00005:
        raise ValueError(f"Geen spraak gevonden in {path}")
    n = min(len(x) // 2, round(0.008 * R))
    if n:
        x[:n] *= np.linspace(0, 1, n)
        x[-n:] *= np.linspace(1, 0, n)
    # Gentle compression, preserving phrasing and natural silences.
    x = np.tanh(1.48 * x / np.max(abs(x)))
    return x * 0.67 / np.max(abs(x))


def mouth_track(x, keys):
    if not len(x):
        return [], []
    slices = np.pad(x, (0, (-len(x)) % HOP)).reshape(-1, HOP)
    rms = np.sqrt((slices**2).mean(axis=1))
    energy = np.clip(rms / max(np.percentile(rms, 90), 0.01), 0, 1)
    if keys:
        for index, (k, state) in enumerate(keys):
            if (
                not isinstance(k, int)
                or k < 0
                or (index and k <= keys[index - 1][0])
                or state not in VISEMES
            ):
                raise ValueError(f"Ongeldige mondstand op positie {index}")
        track = [
            next((state for k, state in reversed(keys) if k <= j + 1), "rest")
            for j in range(len(rms))
        ]
        return track, energy
    # Rough first pass for new clips. Manual keys can follow actual consonant closures.
    hz = np.fft.rfftfreq(HOP, 1 / R)
    spectrum = abs(np.fft.rfft(slices * np.hanning(HOP), axis=1)) ** 2
    total = spectrum.sum(axis=1) + 1e-14

    def band(lo, hi):
        return spectrum[:, (hz >= lo) & (hz < hi)].sum(axis=1) / total

    lows = band(100, 480)
    mid = band(480, 1150)
    high = band(1700, 3600)
    hiss = band(3900, 11000)
    track = []
    for i, level in enumerate(energy):
        if level < 0.048:
            key = "rest"
        elif hiss[i] > 0.23:
            key = "f"
        elif level < 0.17:
            key = "m" if i + 1 < len(energy) and energy[i + 1] > 0.5 else "d"
        elif lows[i] > 0.76 and high[i] < 0.08:
            key = "u" if level < 0.63 else "o"
        elif mid[i] > 0.22 and level > 0.52:
            key = "a"
        elif high[i] > 0.12 or level > 0.47:
            key = "e"
        else:
            key = "d"
        track.append(key)
    return track, energy


def wrap(text, font, width):
    result = []
    for para in text.splitlines():
        current = ""
        for word in para.split():
            merged = (current + " " + word).strip()
            if current and font.getlength(merged) > width:
                result.append(current)
                current = word
            else:
                current = merged
        result.append(current)
    return result


def screen_texture(text, path):
    im = Image.new("RGB", (1800, 1020), "#fcf5e4")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((110, 76, 275, 201), radius=35, fill="#ffdc20")
    d.text(
        (192, 142),
        "AI",
        font=ImageFont.load_default(size=80),
        fill="#152432",
        anchor="mm",
    )
    d.line((110, 267, 1690, 267), fill="#a8bbb8", width=5)
    for size in range(146, 63, -4):
        font = ImageFont.load_default(size=size)
        lines = wrap(text, font, 1540)
        if len(lines) * 1.32 * size < 665 and all(font.getlength(l) < 1550 for l in lines):
            break
    else:
        raise ValueError("Kort de schermtekst in of verdeel deze over twee shots.")
    for i, l in enumerate(lines):
        d.text((117, 350 + size * (0.55 + i * 1.32)), l, font=font, fill="#152432", anchor="lm")
    im.save(path)


def nameplate_texture(path):
    im = Image.new("RGB", (1000, 160), "#28333c")
    draw = ImageDraw.Draw(im)
    draw.rectangle((7, 7, 992, 152), outline="#d0a35f", width=5)
    draw.text(
        (500, 80),
        "P R E S I D E N T",
        fill="#f3d9a1",
        font=ImageFont.load_default(size=80),
        anchor="mm",
    )
    im.save(path)


def choose(row, name, options):
    v = row.get(name, options[0])
    if v not in options:
        raise ValueError(f"Onbekende waarde {name}={v}, kies uit {options}")
    return v


def frames(t):
    if not 0 <= float(t) < 3600:
        raise ValueError("Controleer de tijdsduur")
    return round(float(t) * FPS)


def timestamp(i):
    t = round(i * 1000 / FPS)
    return f"{t // 3600000:02d}:{t // 60000 % 60:02d}:{t // 1000 % 60:02d},{t % 1000:03d}"


def background_mix(dialogue, config, scene_dir, activity):
    start = float(config.get("start", 0.0))
    gain = float(config.get("gain", 0.38))
    if not math.isfinite(start) or start < 0 or not 0 <= gain <= 1:
        raise ValueError("Controleer start en gain van de achtergrondmuziek")
    source = scene_dir / config["file"]
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-ss",
            str(start),
            "-i",
            str(source),
            "-map",
            "0:a:0",
            "-vn",
            "-t",
            str(len(dialogue) / R),
            "-ac",
            "2",
            "-ar",
            str(R),
            "-f",
            "f32le",
            "-",
        ]
    )
    music = np.frombuffer(raw, dtype="<f4").astype(float).reshape(-1, 2)
    if not len(music):
        raise ValueError("Geen achtergrondmuziek gevonden binnen deze starttijd")
    music = music[: len(dialogue)]
    n = len(music)
    clock = np.arange(n) / R
    # Make room for consonants, including the onset of a line.
    duty = np.asarray(activity, float)
    padded = np.pad(duty, (2, 2))
    nearby = np.maximum.reduce([padded[i : i + len(duty)] for i in range(5)])
    duck = np.interp(clock * FPS, np.arange(len(nearby)), 1.0 - 0.47 * nearby)
    fade = np.minimum(1, clock / 0.12) * np.minimum(1, (n - np.arange(n) - 1) / (R * 0.65))
    mixed = np.repeat(dialogue[:, None], 2, axis=1)
    mixed[:n] += music * (gain * duck * fade)[:, None]
    return mixed * min(1.0, 0.94 / max(0.001, np.max(np.abs(mixed))))


def prepare_outro(config, scene_dir):
    lines = config.get("lines", [])
    if len(lines) != 2 or not all(isinstance(line, str) and line.strip() for line in lines):
        raise ValueError("Schrijf precies twee korte regels voor de eindkaart")
    count = frames(config.get("duration", 3.75))
    if count < 30:
        raise ValueError("Geef de eindkaart minstens 2,5 seconden leestijd")
    background = config.get("background")
    return {"lines": lines, "frames": count, "website": config.get("website", ""),
            "background": str(scene_dir / background) if background else ""}


def outro_pixels(outro, size):
    width, height = size
    background = outro["background"]
    if background:
        with Image.open(background) as file:
            base = file.convert("RGB").resize(size, Image.Resampling.LANCZOS)
    else:
        base = Image.new("RGB", size, "#10363c")
    x = round(width * (0.715 if background else 0.5))
    available = round(width * (0.44 if background else 0.85))
    for px in range(round(width * 0.061), round(width * 0.033) - 1, -1):
        headline = ImageFont.load_default(size=px)
        if max(headline.getlength(line) for line in outro["lines"]) <= available:
            break
    else:
        raise ValueError("Kort de twee regels op de eindkaart in")
    images = []
    first, punchline = outro["lines"]
    for stage in range(3):
        card = base.copy()
        d = ImageDraw.Draw(card)
        d.text((x, round(height * 0.36)), first, font=headline, fill="#fff7e1", anchor="mm")
        if stage >= 1:
            d.text((x, round(height * 0.49)), punchline, font=headline, fill="#ffdc53", anchor="mm")
        if stage == 2 and outro["website"]:
            label = ImageFont.load_default(size=round(width * 0.037))
            pad = round(width * 0.040)
            half = round(label.getlength(outro["website"]) / 2) + pad
            if half * 2 > available:
                raise ValueError("Het webadres past niet op de eindkaart")
            top = round(height * 0.64)
            button_height = round(height * 0.112)
            radius = round(width * 0.016)
            for depth, color in [(0.017, "#09262c"), (0.010, "#b3afa2"), (0, "#fff3d4")]:
                y = top + round(height * depth)
                d.rounded_rectangle((x - half, y, x + half, y + button_height), radius=radius, fill=color)
            d.text((x, top + button_height // 2), outro["website"], font=label, fill="#10373e", anchor="mm")
        images.append(card.tobytes())
    return images


def prepare(src, out):
    config = json.loads(src.read_text())
    nameplate = out / "nameplate.png"
    nameplate_texture(nameplate)
    plan = {
        "frames": [],
        "captions": [],
        "images": [],
        "nameplate": str(nameplate),
        "title": config.get("title", "Kleiparodie"),
    }
    tracks = []
    shots = config["shots"]
    if not shots:
        raise ValueError("Voeg minstens één shot toe")
    screen = ""
    images = {}
    for number, s in enumerate(shots, 1):
        try:
            extra = set(s) - {
                "audio",
                "nl",
                "text",
                "lead",
                "hold",
                "mouth",
                "camera",
                "look",
                "gesture",
                "mood",
                "screen",
                "ping",
            }
            if extra:
                raise ValueError(f"Onbekende velden {sorted(extra)}")
            cam = choose(s, "camera", ["wide", "medium", "close", "screen"])
            look = choose(s, "look", ["lens", "screen"])
            mood = choose(s, "mood", ["dry", "proud", "doubt", "surprise"])
            gesture = choose(s, "gesture", ["down", "open", "point", "type"])
            screen = s.get("screen", screen)
            if cam == "screen" and not screen:
                raise ValueError("Geef tekst voor het laptopscherm op")
            if screen not in images:
                path = out / f"display-{len(images)}.png"
                screen_texture(screen, path)
                images[screen] = len(images)
                plan["images"].append(str(path))
            if s.get("text") and not s.get("audio"):
                raise ValueError("De ingesproken regel ontbreekt")
            x = read_voice(src.parent / s["audio"]) if s.get("audio") else np.zeros(0)
            lips, energy = mouth_track(x, s.get("mouth"))
            lead = frames(s.get("lead", 0.25 if len(x) else 0))
            hold = frames(s.get("hold", 0.33 if len(x) else 1.0))
            duration = lead + len(lips) + hold
            if duration < 1:
                raise ValueError("Leeg shot")
            start = len(plan["frames"])
            audio = np.zeros(duration * HOP)
            audio[lead * HOP : lead * HOP + len(x)] = x
            if s.get("ping"):
                t = np.arange(min(len(audio), int(0.39 * R))) / R
                for delay, hz in [(0, 784), (0.075, 1046.5)]:
                    sec = np.maximum(0, t - delay)
                    chime = (
                        0.095
                        * np.sin(2 * np.pi * hz * sec)
                        * (1 - np.exp(-420 * sec))
                        * np.exp(-18 * sec)
                    )
                    audio[: len(t)] += chime
            tracks.append(audio)
            if s.get("nl"):
                begin = start + max(0, lead - 1)
                stop = start + (min(duration, lead + len(lips) + 2) if len(lips) else duration)
                if begin < stop:
                    plan["captions"].append([begin, stop, s["nl"]])
            for i in range(duration):
                k = i - lead
                state = lips[k] if 0 <= k < len(lips) else "rest"
                if k == -1 and s.get("mouth") and s["mouth"][0][0] == 0:
                    state = s["mouth"][0][1]
                e = sum(energy[max(0, k) : max(0, k + 3)]) / 3
                weight = max(0, min(1, (i + 1) / 6, (duration - i - 1) / 5))
                plan["frames"].append(
                    dict(
                        i=i,
                        camera=cam,
                        look=look,
                        gesture=gesture,
                        mood=mood,
                        image=images[screen],
                        mouth=state,
                        talk=int(-1 <= k < len(lips) and bool(lips)),
                        energy=round(e, 4),
                        beat=round(math.sin(k * 0.52 + 0.32), 4),
                        weight=round(weight, 4),
                    )
                )
            print(
                f"Shot {number}   poses {start}–{start + duration - 1}   {cam}   {duration / FPS:.2f} s",
                flush=True,
            )
        except Exception as exc:
            raise ValueError(f"Shot {number}: {exc}") from exc
    joined = np.concatenate(tracks)
    activity = [frame["energy"] for frame in plan["frames"]]
    if "outro" in config:
        plan["outro"] = prepare_outro(config["outro"], src.parent)
        extra = plan["outro"]["frames"]
        joined = np.pad(joined, (0, extra * HOP))
        activity += [0] * extra
    music = config.get("music")
    if music:
        credit = (src.parent / music["credit"]).read_text().strip() if music.get("credit") else ""
        if credit:
            plan["music_credit"] = credit
            (out / "Muziekcredit.txt").write_text(credit + "\n")
        joined = background_mix(joined, music, src.parent, activity)
    with wave.open(str(out / "mix.wav"), "wb") as fp:
        fp.setparams((2 if joined.ndim == 2 else 1, 2, R, 0, "NONE", "not compressed"))
        fp.writeframes(np.rint(32767 * joined).astype("<i2").tobytes())
    (out / "tijdlijn.json").write_text(json.dumps(plan, ensure_ascii=False, indent=2))
    (out / "Nederlands.srt").write_text(
        "\n".join(
            f"{j}\n{timestamp(a)} --> {timestamp(b)}\n{txt}\n"
            for j, (a, b, txt) in enumerate(plan["captions"], 1)
        )
    )
    return plan


def subtitle(im, text):
    w, h = im.size
    for px in range(round(w * 0.033), round(w * 0.022) - 1, -1):
        font = ImageFont.load_default(size=px)
        lines = wrap(text, font, 0.864 * w)
        if len(lines) <= 2 and all(font.getlength(l) < 0.865 * w for l in lines):
            break
    else:
        raise ValueError(f"Verdeel het onderschrift over meerdere shots: {text}")
    d = ImageDraw.Draw(im, "RGBA")
    dx = round(max(font.getlength(l) for l in lines) / 2 + 0.017 * w)
    low = round(h * 0.941)
    high = round(low - len(lines) * px * 1.22 - px * 0.45)
    d.rounded_rectangle(
        (w // 2 - dx, high, w // 2 + dx, low), radius=round(w * 0.011), fill=(9, 20, 25, 227)
    )
    for j, line in enumerate(lines):
        d.text(
            (w // 2, round(high + px * (0.78 + j * 1.22))),
            line,
            anchor="mm",
            font=font,
            fill="#fffdf1",
        )


def compose(out, plan, width, source):
    targets = ["film"] + (["film-NL"] if plan["captions"] else [])
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{width}x{width * 9 // 16}",
        "-r",
        "12",
        "-i",
        "-",
        "-i",
        str(out / "mix.wav"),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-threads",
        "4",
        "-crf",
        "15",
        "-vf",
        "fps=24,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-ac",
        "2",
        "-metadata",
        "title=" + plan["title"],
        "-metadata",
        "comment=Kleiparodie"
        + ("\n" + plan["music_credit"] if plan.get("music_credit") else ""),
        "-movflags",
        "+faststart",
    ]
    outro = plan.get("outro")
    cards = outro_pixels(outro, (width, width * 9 // 16)) if outro else None
    pipes = [sp.Popen(args + [str(out / (name + ".part.mp4"))], stdin=sp.PIPE) for name in targets]
    try:
        labels = {i: t for a, b, t in plan["captions"] for i in range(a, b)}
        for i, k in enumerate(source):
            with Image.open(out / "frames" / f"{k:04d}.png") as raw:
                im = raw.convert("RGB").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            pipes[0].stdin.write(im.tobytes())
            if len(pipes) > 1:
                if i in labels:
                    subtitle(im, labels[i])
                pipes[1].stdin.write(im.tobytes())
        if cards:
            for frame in range(outro["frames"]):
                stage = int(frame >= 4) + int(frame >= 9)
                for pipe in pipes:
                    pipe.stdin.write(cards[stage])
    finally:
        for pipe in pipes:
            try:
                pipe.stdin.close()
            except BrokenPipeError:
                pass
        status = [p.wait() for p in pipes]
    if any(status):
        raise RuntimeError(f"FFmpeg {status}")
    for name in targets:
        tmp = out / (name + ".part.mp4")
        sp.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(tmp), "-f", "null", "-"], check=True)
        tmp.replace(out / (name + ".mp4"))
        print(out / (name + ".mp4"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path, help="scene.json")
    parser.add_argument("output", type=Path, help="Nieuwe map voor deze montage")
    parser.add_argument("--preview", action="store_true", help="768 px, 6 samples")
    parser.add_argument("--plan", action="store_true", help="Alleen tijdlijn, ondertitels en stem")
    parser.add_argument("--stills", type=int, nargs="+", help="Alleen deze poses")
    args = parser.parse_args()
    binary = os.path.expanduser(os.environ.get("TRUMP_BLENDER") or sys.executable)
    if not args.plan and shutil.which(binary) is None:
        parser.error(f"Python met bpy 4.5.3 onvindbaar: {binary}")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    plan = prepare(args.scene.resolve(), out)
    if args.plan:
        return
    width, samples = (768, 6) if args.preview else (1920, 12)
    env = dict(
        os.environ,
        PYTHONDONTWRITEBYTECODE="1",
        OUT=str(out / "frames"),
        WIDTH=str(width),
        SAMPLES=str(samples),
    )
    # A screen insert has no visible actor. Hold a single real exposure.
    source = []
    for f, row in enumerate(plan["frames"]):
        source.append(f - row["i"] if row["camera"] == "screen" else f)
    indices = sorted(set(source))
    if args.stills:
        if not all(0 <= n < len(source) for n in args.stills):
            raise ValueError(f"Kies poses tussen 0 en {len(source) - 1}")
        indices = sorted(set(args.stills))
    cmd = [binary, str(HERE / "scene.py"), str(out / "tijdlijn.json"), *map(str, indices)]
    print(f"Blender maakt {len(indices)} poses, zie {out}/render.log", flush=True)
    with (out / "render.log").open("w") as log:
        proc = sp.run(cmd, env=env, stdout=log, stderr=sp.STDOUT)
    if proc.returncode:
        raise RuntimeError((out / "render.log").read_text()[-1600:])
    if args.stills:
        for i in indices:
            with Image.open(out / "frames" / f"{i:04d}.png") as im:
                im.transpose(Image.Transpose.FLIP_LEFT_RIGHT).save(out / f"pose-{i:04d}.png")
    else:
        compose(out, plan, width, source)


if __name__ == "__main__":
    main()
