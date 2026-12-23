#!/usr/bin/env python3
"""Create the proof-of-concept stories, background, lantern props and short
synthetic dialogue takes for the custom-artwork character benchmark."""

import json
import math
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
TAKES = ROOT / "takes"

VISEMES = {"A": "flat", "B": "teeth", "C": "small", "D": "open", "E": "oh", "F": "tiny", "G": "bit", "H": "grin", "X": "flat"}
CYCLE = ["A", "C", "B", "D", "E", "A", "G", "H", "F", "B", "C", "A"]


def write_street():
    ASSETS.mkdir(parents=True, exist_ok=True)
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="960" height="540" viewBox="0 0 960 540">',
        '<rect x="0" y="0" width="960" height="540" fill="#182742"/>',
        '<rect x="0" y="0" width="960" height="250" fill="#21365a"/>',
        '<ellipse cx="790" cy="84" rx="42" ry="42" fill="#ffe6a6"/>',
        '<ellipse cx="772" cy="76" rx="42" ry="42" fill="#21365a"/>',
        '<ellipse cx="120" cy="70" rx="3" ry="3" fill="#fff2c4"/><ellipse cx="250" cy="40" rx="2" ry="2" fill="#fff2c4"/><ellipse cx="430" cy="76" rx="2.5" ry="2.5" fill="#fff2c4"/><ellipse cx="600" cy="36" rx="2" ry="2" fill="#fff2c4"/><ellipse cx="900" cy="50" rx="2" ry="2" fill="#fff2c4"/>',
        # far buildings
        '<rect x="0" y="150" width="150" height="230" fill="#16223b"/>',
        '<rect x="150" y="112" width="130" height="268" fill="#1b2a48"/>',
        '<rect x="640" y="130" width="160" height="250" fill="#1a2946"/>',
        '<rect x="800" y="98" width="160" height="282" fill="#16223b"/>',
        '<rect x="22" y="190" width="28" height="38" fill="#f3b85b" opacity="0.55"/>',
        '<rect x="88" y="240" width="28" height="38" fill="#f3b85b" opacity="0.35"/>',
        '<rect x="176" y="154" width="28" height="38" fill="#f3b85b" opacity="0.45"/>',
        '<rect x="700" y="176" width="30" height="40" fill="#f3b85b" opacity="0.5"/>',
        '<rect x="840" y="140" width="30" height="40" fill="#f3b85b" opacity="0.4"/>',
        # workshop facade
        '<rect x="300" y="60" width="330" height="330" fill="#3e2c3f"/>',
        '<rect x="300" y="60" width="330" height="26" fill="#593f52"/>',
        '<rect x="328" y="112" width="112" height="150" fill="#f7d27c"/>',
        '<rect x="328" y="112" width="112" height="150" fill="none" stroke="#2b2233" stroke-width="6"/>',
        '<rect x="382" y="112" width="5" height="150" fill="#2b2233"/><rect x="328" y="182" width="112" height="5" fill="#2b2233"/>',
        '<rect x="512" y="140" width="86" height="176" fill="#2a1e2b"/>',
        '<rect x="518" y="146" width="74" height="164" fill="#3b2a3a"/>',
        '<rect x="548" y="150" width="6" height="156" fill="#2a1e2b"/>',
        '<ellipse cx="560" cy="228" rx="5" ry="5" fill="#ffd06f"/>',
        '<rect x="340" y="76" width="250" height="34" rx="8" fill="#22717c" stroke="#2b2233" stroke-width="4"/>',
        '<g transform="matrix(1 0 0 1 0 0)">',
        '<path d="M360 91 L382 82 L382 100 Z" fill="#ffd06f"/>',
        '<rect x="392" y="85" width="162" height="5" rx="2" fill="#f6e6c8"/><rect x="392" y="94" width="120" height="4" rx="2" fill="#ffd06f" opacity="0.8"/>',
        '</g>',
        '<ellipse cx="418" cy="142" rx="26" ry="10" fill="#ffd98a" opacity="0.8"/>',
        # cobbled street
        '<rect x="0" y="380" width="960" height="160" fill="#2b3348"/>',
        '<rect x="0" y="380" width="960" height="10" fill="#3b4660"/>',
        '<path d="M0 412 H960 M0 446 H960 M0 482 H960 M0 520 H960" stroke="#222a3d" stroke-width="3" fill="none"/>',
        '<path d="M40 390 L28 420 M138 392 L126 430 M252 392 L244 422 M706 391 L716 424 M812 392 L824 426 M900 392 L914 430" stroke="#222a3d" stroke-width="3" fill="none"/>',
        # crate / workbench beside Pip
        '<rect x="388" y="350" width="86" height="124" rx="5" fill="#7a5438" stroke="#2b2233" stroke-width="5"/>',
        '<rect x="388" y="350" width="86" height="16" rx="4" fill="#9a6c48" stroke="#2b2233" stroke-width="4"/>',
        '<path d="M394 376 H468 M394 412 H468 M394 448 H468 M430 366 V474" stroke="#5b3d29" stroke-width="4" fill="none"/>',
        '<circle cx="430" cy="392" r="4" fill="#ffd06f"/><circle cx="430" cy="430" r="4" fill="#ffd06f"/>',
        # warm lamp glow and hanging street lamp post right
        '<rect x="872" y="232" width="12" height="244" fill="#1b2539"/>',
        '<path d="M878 232 Q878 196 840 196" stroke="#1b2539" stroke-width="10" fill="none"/>',
        '<rect x="814" y="194" width="36" height="42" rx="8" fill="#ffd98a" stroke="#2b2233" stroke-width="4"/>',
        '<ellipse cx="832" cy="216" rx="40" ry="28" fill="#ffe6a6" opacity="0.16"/>',
        '<ellipse cx="410" cy="344" rx="56" ry="22" fill="#ffdf92" opacity="0.18"/>',
        '</svg>',
    ]
    (ASSETS / "street.svg").write_text("".join(svg))


def write_lantern():
    body = (
        '<path d="M-11 8 Q0 -10 11 8" fill="none" stroke="#2b2233" stroke-width="4"/>'
        '<rect x="-15" y="8" width="30" height="9" rx="4" fill="#c08a4b" stroke="#2b2233" stroke-width="3"/>'
        '<path d="M-14 17 L14 17 L18 46 Q0 54 -18 46 Z" fill="#ffcf6b" stroke="#2b2233" stroke-width="3.4"/>'
        '<path d="M-11 22 L-8 45 M11 22 L8 45" stroke="#c08a4b" stroke-width="2.4" fill="none"/>'
        '<ellipse cx="0" cy="34" rx="5" ry="8" fill="#fff6d4"/>'
        '<rect x="-17" y="45" width="34" height="8" rx="4" fill="#c08a4b" stroke="#2b2233" stroke-width="3"/>'
    )
    ASSETS.mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "lantern_held.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="44" height="60" viewBox="0 0 44 60">'
        '<g transform="matrix(1 0 0 1 22 4)">' + body + '</g></svg>'
    )
    (ROOT / "assets" / "lantern_table.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="44" height="60" viewBox="0 0 44 60">'
        '<g transform="matrix(1 0 0 1 410 318)">' + body + '</g></svg>'
    )


def write_take(name, text):
    TAKES.mkdir(parents=True, exist_ok=True)
    duration = max(0.75, 0.055 * len(text) + 0.22)
    rate = 24000
    frames = int(duration * rate)
    samples = []
    for i in range(frames):
        t = i / rate
        # Speech-like syllable envelope on a soft harmonic carrier.
        syllable = 0.5 + 0.5 * math.sin(2 * math.pi * 4.2 * t + 0.4)
        carrier = 0.55 * math.sin(2 * math.pi * 185 * t) + 0.3 * math.sin(2 * math.pi * 370 * t) + 0.15 * math.sin(2 * math.pi * 555 * t)
        fade = min(1.0, t / 0.045) * min(1.0, (duration - t) / 0.07)
        samples.append(int(0.22 * 32767 * carrier * (0.35 + 0.65 * syllable) * fade))
    with wave.open(str(TAKES / f"{name}.wav"), "wb") as target:
        target.setnchannels(1)
        target.setsampwidth(2)
        target.setframerate(rate)
        target.writeframes(b"".join(struct.pack("<h", s) for s in samples))
    cues = []
    t = 0.0
    index = 0
    while t < duration - 0.02:
        end = min(duration, t + 0.11)
        cues.append({"start": round(t, 3), "end": round(end, 3), "value": CYCLE[index % len(CYCLE)]})
        t = end
        index += 1
    (TAKES / f"{name}.json").write_text(json.dumps({"mouthCues": cues}, indent=1) + "\n")
    return duration


def key(frame, value, mode="smooth"):
    return [frame, value, mode]


def walk_feet(start, end, x0, feet, direction=1, step=15, arc=22, ground=454):
    """Build near/far foot target tracks for a walk with alternating swings.

    feet: {"near": node_start_x, "far": node_start_x}; direction +1 right, -1 left.
    Each swing advances two root steps (step pixels * 2), matching the root path.
    """
    tracks = {"near": [], "far": []}
    step_distance = abs((feet["swing_end"] - feet["swing_start"]) / 2) if False else None
    stances = []
    total = end - start
    count = total // step
    root_step = 100.0 if count == 4 else 50.0
    near_x, far_x = feet["near"], feet["far"]
    tracks["near"] = [key(start, [near_x, ground], "hold")]
    tracks["far"] = [key(start, [far_x, ground], "hold")]
    for i in range(count):
        a = start + i * step
        b = a + step
        swing = "far" if i % 2 == 0 else "near"
        planted = "near" if swing == "far" else "far"
        current = far_x if swing == "far" else near_x
        nxt = current + direction * 2 * (200.0 / count / 1.0) / 2 * 2 / 2  # root distance per 2 steps
        # Root advances 200/count per step, so one foot swing covers two steps.
        nxt = current + direction * 2 * (200.0 / count)
        mid = (current + nxt) / 2
        mid_frame = (a + b) // 2
        tracks[swing][-1] = key(a, [current, ground], "flow")
        tracks[swing].append(key(mid_frame, [mid, ground - arc], "flow"))
        tracks[swing].append(key(b, [nxt, ground], "hold"))
        # Make sure the planted foot is held across this interval.
        px = near_x if planted == "near" else far_x
        tracks[planted][-1] = key(a, [px, ground], "hold")
        if swing == "far":
            far_x = nxt
        else:
            near_x = nxt
        tracks[planted].append(key(b, [px, ground], "hold"))
    return tracks, near_x, far_x


def build_test_story():
    ground = 454
    # Walk 24..84 advances root 180 -> 380 in four 15-frame steps.
    tracks = {}
    root_keys = [key(0, [180, 356], "hold"), key(24, [180, 356], "flow")]
    for f in range(28, 85, 4):
        u = (f - 24) / 60
        x = 180 + 200 * u
        y = 356 - 6 * abs(math.sin(math.pi * 4 * u))
        root_keys.append(key(f, [round(x, 2), round(y, 2)], "flow"))
    root_keys[-1] = key(84, [380, 356], "hold")
    root_keys += [
        key(174, [380, 356], "flow"), key(180, [380, 363], "in"),
        key(186, [380, 270], "out"), key(191, [380, 252], "in"),
        key(198, [380, 365], "out"), key(204, [380, 356], "smooth"),
        key(236, [376, 356], "flow"), key(260, [380, 356], "hold"),
    ]
    tracks["pip.xy"] = root_keys
    tracks["pip.scale"] = [key(0, [1, 1], "hold"), key(88, [-1, 1], "hold"), key(116, [1, 1], "hold"),
                           key(198, [1.05, 0.94], "out"), key(204, [1, 1], "smooth")]
    # Feet: walk, planted stance, jump tuck and landing.
    near, far = [], []
    walk_near = [key(0, [170, ground], "hold"), key(24, [170, ground], "flow")]
    walk_far = [key(0, [190, ground], "hold")]
    # Step 0: far swings 190 -> 290 (frames 24-39)
    walk_far += [key(24, [190, ground], "flow"), key(31, [240, ground - 22], "flow"), key(39, [290, ground], "hold")]
    # Step 1: near swings 170 -> 270 (39-54)
    walk_near += [key(39, [170, ground], "flow"), key(46, [220, ground - 22], "flow"), key(54, [270, ground], "hold")]
    # Step 2: far swings 290 -> 390 (54-69)
    walk_far += [key(54, [290, ground], "flow"), key(61, [340, ground - 22], "flow"), key(69, [390, ground], "hold")]
    # Step 3: near swings 270 -> 370 (69-84)
    walk_near += [key(69, [270, ground], "flow"), key(76, [320, ground - 22], "flow"), key(84, [370, ground], "hold")]
    # Hold stance, jump tuck, land, then planted.
    for track, x in ((walk_near, 370), (walk_far, 390)):
        track += [
            key(174, [x, ground], "hold"),
            key(181, [x, ground], "flow"),
            key(188, [x, 348 if x == 370 else 338], "flow"),
            key(194, [x, ground - 4], "in"),
            key(198, [x, ground], "hold"),
            key(260, [x, ground], "hold"),
        ]
    tracks["foot"] = walk_near
    tracks["farFoot"] = walk_far
    # Arm IK target (local character coords): rest, point, wave, jump, pickup, settle.
    tracks["reach"] = [
        key(0, [-26, 0], "hold"), key(24, [-26, 0], "flow"),
        key(28, [-38, 4], "flow"), key(36, [-18, -6], "flow"), key(44, [-38, 4], "flow"),
        key(52, [-18, -6], "flow"), key(60, [-38, 4], "flow"), key(68, [-18, -6], "flow"),
        key(76, [-38, 4], "flow"), key(84, [-26, 0], "flow"),
        key(116, [-26, 0], "hold"), key(122, [40, -96], "out"), key(132, [48, -104], "flow"), key(142, [44, -100], "hold"),
        key(146, [-44, -128], "smooth"), key(152, [-50, -136], "flow"), key(158, [-36, -126], "flow"),
        key(164, [-50, -136], "flow"), key(170, [-44, -124], "smooth"), key(174, [-26, 0], "smooth"),
        key(181, [-30, 18], "smooth"), key(187, [30, -105], "flow"), key(193, [20, -80], "flow"), key(198, [-10, 20], "smooth"), key(204, [-26, 0], "flow"),
        key(208, [-30, 8], "flow"), key(214, [26, -34], "smooth"), key(220, [30, -31], "hold"),
        key(226, [30, -31], "hold"), key(232, [-10, -10], "smooth"), key(236, [-26, 0], "hold"),
        key(240, [-32, -6], "smooth"), key(246, [-20, -60], "smooth"), key(254, [-30, -72], "flow"), key(260, [-26, -10], "smooth"),
    ]
    tracks["hand_near.choice"] = [
        key(0, "relax", "hold"), key(116, "point", "hold"), key(146, "open", "hold"),
        key(174, "relax", "hold"), key(206, "open", "hold"), key(232, "relax", "hold"),
    ]
    tracks["hand_near.angle"] = [
        key(0, 0, "hold"), key(116, 0, "smooth"), key(122, -8, "smooth"), key(146, 0, "hold"),
        key(150, -28, "flow"), key(156, 24, "flow"), key(162, -24, "flow"), key(168, 20, "flow"), key(174, 0, "hold"),
        key(260, 0, "hold"),
    ]
    tracks["head.angle"] = [
        key(0, 0, "smooth"), key(24, -3, "flow"), key(40, 4, "flow"), key(60, -4, "flow"), key(84, -2, "smooth"),
        key(92, 10, "smooth"), key(100, -18, "smooth"), key(118, -4, "smooth"), key(132, -6, "smooth"),
        key(146, 6, "smooth"), key(158, -5, "flow"), key(166, 5, "flow"), key(174, 0, "smooth"),
        key(181, 8, "smooth"), key(188, -10, "smooth"), key(198, 6, "smooth"), key(204, 10, "smooth"),
        key(220, 14, "smooth"), key(232, 4, "smooth"), key(240, -14, "smooth"), key(248, 10, "smooth"), key(260, 0, "smooth"),
    ]
    tracks["torso.angle"] = [
        key(0, 0, "smooth"), key(24, 2, "flow"), key(54, -2, "flow"), key(84, 0, "smooth"),
        key(92, -8, "smooth"), key(104, 5, "smooth"), key(118, 0, "smooth"), key(136, 4, "smooth"),
        key(160, -5, "smooth"), key(174, 0, "smooth"), key(180, 6, "smooth"), key(188, -6, "smooth"),
        key(198, 4, "smooth"), key(214, 5, "smooth"), key(226, -3, "smooth"), key(238, -8, "smooth"), key(260, 0, "smooth"),
    ]
    tracks["far_upper_arm.angle"] = [
        key(0, 0, "smooth"), key(28, 22, "flow"), key(36, -22, "flow"), key(44, 22, "flow"), key(52, -22, "flow"),
        key(60, 22, "flow"), key(68, -22, "flow"), key(76, 22, "flow"), key(84, 0, "smooth"),
        key(150, 10, "smooth"), key(188, -55, "smooth"), key(198, 15, "smooth"), key(214, 25, "smooth"),
        key(226, 10, "smooth"), key(238, -28, "smooth"), key(260, 0, "smooth"),
    ]
    tracks["far_forearm.angle"] = [
        key(0, 0, "smooth"), key(188, -28, "smooth"), key(198, 10, "smooth"), key(238, -12, "smooth"), key(260, 0, "smooth"),
    ]
    tracks["lantern_table.opacity"] = [key(0, 1, "hold"), key(222, 0, "hold")]
    tracks["lantern_held.opacity"] = [key(0, 0, "hold"), key(222, 1, "hold")]
    events = [
        {"frame": 0, "character": None, "expression": "neutral"},
        {"frame": 22, "character": None, "expression": "happy"},
        {"frame": 90, "character": None, "expression": "thinking"},
        {"frame": 100, "character": None, "expression": "surprised"},
        {"frame": 112, "character": None, "expression": "happy"},
        {"frame": 120, "character": None, "expression": "talk"},
        {"frame": 148, "character": None, "expression": "happy"},
        {"frame": 178, "character": None, "expression": "thinking"},
        {"frame": 186, "character": None, "expression": "surprised"},
        {"frame": 200, "character": None, "expression": "happy"},
        {"frame": 212, "character": None, "expression": "thinking"},
        {"frame": 222, "character": None, "expression": "happy"},
        {"frame": 238, "character": None, "expression": "surprised"},
        {"frame": 246, "character": None, "expression": "sad"},
        {"frame": 254, "character": None, "expression": "happy"},
    ]
    story = {
        "title": "Pip • Custom Artwork Character Test",
        "width": 960,
        "height": 540,
        "fps": 24,
        "brief": "A single custom-artwork character stands, walks, turns, looks up, points, waves, jumps, lands, picks up a lantern and reacts.",
        "background": "#182742",
        "shots": [{
            "id": "moves",
            "name": "Stand Walk Turn Look Point Wave Jump Land Pickup React",
            "intent": "Exercise the existing rig, IK, expression choices, camera staging and props with original PNG artwork.",
            "frames": 260,
            "focus": [480, 270],
            "character": "characters/pip.json",
            "rig": {
                "nodes": [
                    {"id": "lantern_table", "art": "assets/lantern_table.svg"},
                    {"id": "lantern_held", "attach_to": "pip", "art": "assets/lantern_held.svg"},
                ],
                "bindings": {"lantern_held": {"from": "wrist", "rest": [0, 0]}},
            },
            "set": "assets/street.svg",
            "actions": [{"tracks": tracks}],
            "expressions": events,
            "events": [
                {"frame": 24, "kind": "step"}, {"frame": 54, "kind": "step"}, {"frame": 84, "kind": "turn"},
                {"frame": 118, "kind": "point"}, {"frame": 146, "kind": "wave"}, {"frame": 181, "kind": "jump"},
                {"frame": 198, "kind": "land"}, {"frame": 222, "kind": "pickup"}, {"frame": 240, "kind": "react"},
            ],
        }],
    }
    (ROOT / "test-story.json").write_text(json.dumps(story, indent=1) + "\n")


def build_scene_story():
    ground_pip, ground_bram = 454, 454
    # Shared shot rig props; animations differ per shot.
    def props(nodes=True):
        return {
            "nodes": [
                {"id": "lantern_table", "art": "assets/lantern_table.svg"},
                {"id": "lantern_pip", "attach_to": "pip", "art": "assets/lantern_held.svg"},
                {"id": "lantern_bram", "attach_to": "bram", "art": "assets/lantern_held.svg"},
            ],
            "bindings": {
                "lantern_pip": {"from": "pip_wrist", "rest": [0, 0]},
                "lantern_bram": {"from": "bram_wrist", "rest": [0, 0]},
            },
        }

    # Shot 1: wide. Pip walks in carrying the lantern; Bram waves; two dialogue lines.
    t1 = {}
    root1 = [key(0, [140, 356], "hold"), key(2, [140, 356], "flow")]
    for f in range(6, 61, 4):
        u = (f - 0) / 60
        x = 180 + 200 * u
        y = 356 - 5 * abs(math.sin(math.pi * 4 * u))
        root1.append(key(f, [round(x, 2), round(y, 2)], "flow"))
    root1[-1] = key(60, [380, 356], "hold")
    root1 += [key(150, [380, 356], "smooth"), key(164, [382, 356], "hold")]
    t1["pip.xy"] = root1
    # Pip feet: start root 180, walk 60 frames to 380.
    t1["pip_foot"] = [key(0, [170, ground_pip], "hold"), key(2, [170, ground_pip], "flow"),
                      key(24, [220, ground_pip - 20], "flow"), key(30, [270, ground_pip], "hold"),
                      key(46, [320, ground_pip - 20], "flow"), key(60, [370, ground_pip], "hold"), key(164, [370, ground_pip], "hold")]
    t1["pip_farFoot"] = [key(0, [190, ground_pip], "hold"), key(2, [190, ground_pip], "flow"),
                         key(16, [240, ground_pip - 20], "flow"), key(30, [290, ground_pip], "hold"),
                         key(38, [340, ground_pip - 20], "flow"), key(46, [390, ground_pip], "hold"), key(164, [390, ground_pip], "hold")]
    t1["pip_reach"] = [key(0, [-26, 0], "hold"), key(164, [-26, 10], "smooth")]
    t1["pip_head.angle"] = [key(0, -3, "smooth"), key(30, 3, "smooth"), key(60, 0, "smooth"), key(70, -8, "smooth"), key(90, 2, "smooth"), key(110, -7, "smooth"), key(135, 0, "smooth"), key(164, 4, "smooth")]
    t1["pip_torso.angle"] = [key(0, 2, "smooth"), key(30, -2, "smooth"), key(60, 0, "smooth"), key(80, 4, "smooth"), key(120, -3, "smooth"), key(164, 0, "smooth")]
    t1["pip_far_upper_arm.angle"] = [key(0, 0, "smooth"), key(8, -22, "flow"), key(16, 22, "flow"), key(24, -22, "flow"), key(32, 22, "flow"), key(40, -22, "flow"), key(48, 22, "flow"), key(58, 0, "smooth"), key(164, 0, "smooth")]
    t1["bram.xy"] = [key(0, [700, 388], "hold"), key(164, [700, 388], "smooth")]
    t1["bram_foot"] = [key(0, [684, ground_pip], "hold"), key(164, [684, ground_pip], "hold")]
    t1["bram_farFoot"] = [key(0, [716, ground_pip], "hold"), key(164, [716, ground_pip], "hold")]
    t1["bram_reach"] = [key(0, [-48, 4], "smooth"), key(90, [-48, 4], "smooth"), key(98, [-52, -122], "out"),
                        key(106, [-62, -118], "flow"), key(114, [-54, -126], "flow"), key(122, [-64, -116], "flow"),
                        key(132, [-50, -120], "smooth"), key(142, [-48, 4], "smooth"), key(164, [-48, 4], "smooth")]
    t1["bram_hand_near.choice"] = [key(0, "relax", "hold"), key(96, "open", "hold"), key(140, "relax", "hold")]
    t1["bram_hand_near.angle"] = [key(0, 0, "hold"), key(98, -18, "flow"), key(106, 18, "flow"), key(114, -18, "flow"), key(122, 18, "flow"), key(132, -10, "flow"), key(140, 0, "hold")]
    t1["bram_head.angle"] = [key(0, 0, "smooth"), key(40, -8, "smooth"), key(80, -6, "smooth"), key(100, -12, "smooth"), key(120, 4, "smooth"), key(138, -2, "smooth"), key(164, 0, "smooth")]
    t1["bram_torso.angle"] = [key(0, 0, "smooth"), key(40, 4, "smooth"), key(100, -4, "smooth"), key(140, 2, "smooth"), key(164, 0, "smooth")]
    t1["bram_far_upper_arm.angle"] = [key(0, 0, "smooth"), key(100, 18, "smooth"), key(140, -8, "smooth"), key(164, 0, "smooth")]
    t1["lantern_table.opacity"] = [key(0, 0, "hold")]
    t1["lantern_pip.opacity"] = [key(0, 1, "hold")]
    t1["lantern_bram.opacity"] = [key(0, 0, "hold")]
    t1["camera"] = [key(0, [0, -10, 0, 1.0], "smooth"), key(60, [-8, -10, 0, 1.03], "smooth"), key(164, [4, -10, 0, 1.02], "smooth")]
    shot1 = {
        "id": "wide_walk_in",
        "name": "Wide exterior - Pip arrives with the lantern",
        "intent": "Introduce both custom characters in one continuous wide shot. Pip walks in carrying the lantern and Bram waves from the workshop.",
        "frames": 164,
        "focus": [480, 280],
        "set": "assets/street.svg",
        "cast": [
            {"character": "characters/pip.json", "namespace": "pip", "xy": [140, 356]},
            {"character": "characters/bram.json", "namespace": "bram", "xy": [700, 388]},
        ],
        "rig": props(),
        "actions": [{"tracks": t1}],
        "dialogue": [
            {"frame": 62, "text": "Evening, Bram. I brought the lantern.", "file": "takes/line0.wav", "cues": "takes/line0.json", "mouth": "pip_mouth", "character": "pip"},
            {"frame": 114, "text": "Ah! The workshop lamp is ready.", "file": "takes/line1.wav", "cues": "takes/line1.json", "mouth": "bram_mouth", "character": "bram"},
        ],
        "expressions": [
            {"frame": 0, "character": "pip", "expression": "neutral"},
            {"frame": 30, "character": "pip", "expression": "happy"},
            {"frame": 112, "character": "pip", "expression": "happy"},
            {"frame": 0, "character": "bram", "expression": "neutral"},
            {"frame": 84, "character": "bram", "expression": "happy"},
            {"frame": 140, "character": "bram", "expression": "blink"},
            {"frame": 144, "character": "bram", "expression": "happy"},
        ],
        "events": [{"frame": 0, "kind": "step"}, {"frame": 15, "kind": "step"}, {"frame": 30, "kind": "step"}, {"frame": 45, "kind": "step"}, {"frame": 62, "kind": "talk"}, {"frame": 114, "kind": "talk"}],
    }

    # Shot 2: close-up on Pip and the crate. Pip sets the lantern down, looks up and points.
    t2 = {}
    t2["pip.xy"] = [key(0, [380, 356], "hold"), key(24, [380, 359], "smooth"), key(40, [380, 356], "smooth"), key(96, [380, 356], "smooth")]
    t2["pip_foot"] = [key(0, [370, ground_pip], "hold"), key(96, [370, ground_pip], "hold")]
    t2["pip_farFoot"] = [key(0, [390, ground_pip], "hold"), key(96, [390, ground_pip], "hold")]
    t2["pip_reach"] = [
        key(0, [-26, 0], "smooth"), key(8, [-26, 0], "smooth"), key(16, [28, -34], "smooth"),
        key(24, [30, -31], "hold"), key(30, [30, -31], "smooth"), key(38, [-26, 0], "smooth"),
        key(44, [-26, 0], "smooth"), key(52, [44, -100], "out"), key(64, [48, -104], "flow"), key(76, [44, -100], "hold"),
        key(84, [-26, 0], "smooth"), key(96, [-26, 4], "smooth"),
    ]
    t2["pip_hand_near.choice"] = [key(0, "relax", "hold"), key(10, "open", "hold"), key(74, "point", "hold"), key(82, "relax", "hold"), key(96, "open", "hold")]
    t2["pip_hand_near.angle"] = [key(0, 0, "hold"), key(46, 0, "smooth"), key(52, -10, "smooth"), key(80, 0, "smooth"), key(96, 0, "hold")]
    t2["pip_head.angle"] = [key(0, 0, "smooth"), key(8, 10, "smooth"), key(24, 12, "smooth"), key(34, 2, "smooth"), key(46, -16, "smooth"), key(70, -14, "smooth"), key(84, -4, "smooth"), key(96, 0, "smooth")]
    t2["pip_torso.angle"] = [key(0, 0, "smooth"), key(12, 5, "smooth"), key(30, 0, "smooth"), key(48, -3, "smooth"), key(80, 0, "smooth"), key(96, 0, "smooth")]
    t2["pip_far_upper_arm.angle"] = [key(0, 0, "smooth"), key(14, 12, "smooth"), key(30, 0, "smooth"), key(54, 26, "smooth"), key(78, 10, "smooth"), key(96, 0, "smooth")]
    t2["bram.xy"] = [key(0, [700, 388], "hold")]
    t2["bram_foot"] = [key(0, [684, ground_pip], "hold")]
    t2["bram_farFoot"] = [key(0, [716, ground_pip], "hold")]
    t2["bram_reach"] = [key(0, [-48, 4], "hold")]
    t2["lantern_table.opacity"] = [key(0, 0, "hold"), key(24, 1, "hold")]
    t2["lantern_pip.opacity"] = [key(0, 1, "hold"), key(24, 1, "hold"), key(25, 0, "hold")]
    t2["lantern_bram.opacity"] = [key(0, 0, "hold")]
    t2["camera"] = [key(0, [160, -30, 0, 1.62], "smooth"), key(44, [164, -28, 0, 1.68], "smooth"), key(96, [160, -30, 0, 1.64], "smooth")]
    shot2 = {
        "id": "closeup_place_light",
        "name": "Close-up - Pip places the lantern and points up",
        "intent": "Change the camera to a close shot on the same street set. Pip sets the lantern on the crate and points to the lamp.",
        "frames": 96,
        "focus": [320, 300],
        "set": "assets/street.svg",
        "cast": [
            {"character": "characters/pip.json", "namespace": "pip", "xy": [380, 356]},
            {"character": "characters/bram.json", "namespace": "bram", "xy": [700, 388]},
        ],
        "rig": props(),
        "actions": [{"tracks": t2}],
        "dialogue": [
            {"frame": 34, "text": "I'll light the street.", "file": "takes/line2.wav", "cues": "takes/line2.json", "mouth": "pip_mouth", "character": "pip"},
        ],
        "expressions": [
            {"frame": 0, "character": "pip", "expression": "neutral"},
            {"frame": 8, "character": "pip", "expression": "thinking"},
            {"frame": 26, "character": "pip", "expression": "happy"},
            {"frame": 46, "character": "pip", "expression": "surprised"},
            {"frame": 58, "character": "pip", "expression": "happy"},
            {"frame": 88, "character": "pip", "expression": "happy"},
            {"frame": 0, "character": "bram", "expression": "neutral"},
        ],
        "events": [{"frame": 24, "kind": "place"}, {"frame": 34, "kind": "talk"}, {"frame": 52, "kind": "point"}],
    }

    # Shot 3: medium two-shot. Bram walks to the crate, picks up the lantern and speaks.
    t3 = {}
    root3 = [key(0, [700, 388], "hold"), key(2, [700, 388], "flow")]
    for f in range(6, 61, 4):
        u = (f) / 60
        x = 700 - 200 * u
        y = 388 - 5 * abs(math.sin(math.pi * 4 * u))
        root3.append(key(f, [round(x, 2), round(y, 2)], "flow"))
    root3[-1] = key(60, [500, 388], "hold")
    root3 += [key(96, [500, 388], "smooth"), key(126, [502, 388], "hold")]
    t3["bram.xy"] = root3
    # Bram walk left 700 -> 500 over 60 frames, four 15-frame steps.
    t3["bram_farFoot"] = [key(0, [684, ground_bram], "hold"), key(2, [684, ground_bram], "flow"),
                          key(16, [634, ground_bram - 18], "flow"), key(30, [584, ground_bram], "hold"),
                          key(38, [534, ground_bram - 18], "flow"), key(46, [484, ground_bram], "hold"), key(126, [484, ground_bram], "hold")]
    t3["bram_foot"] = [key(0, [716, ground_bram], "hold"), key(2, [716, ground_bram], "flow"),
                       key(8, [666, ground_bram - 18], "flow"), key(16, [616, ground_bram], "hold"),
                       key(24, [616, ground_bram], "flow"), key(31, [566, ground_bram - 18], "flow"), key(38, [516, ground_bram], "hold"),
                       key(54, [516, ground_bram], "flow"), key(60, [516, ground_bram], "hold"), key(126, [516, ground_bram], "hold")]
    t3["bram_reach"] = [
        key(0, [-48, 4], "smooth"), key(8, [-32, 10], "flow"), key(16, [-48, 4], "flow"), key(24, [-34, 8], "flow"),
        key(32, [-48, 4], "flow"), key(40, [-36, 8], "flow"), key(56, [-52, 10], "flow"),
        key(62, [-90, -63], "smooth"), key(68, [-90, -63], "hold"), key(76, [-60, -38], "smooth"), key(82, [-48, 4], "smooth"), key(126, [-48, 8], "smooth"),
    ]
    t3["bram_hand_near.choice"] = [key(0, "relax", "hold"), key(58, "open", "hold"), key(80, "relax", "hold")]
    t3["bram_hand_near.angle"] = [key(0, 0, "hold"), key(62, -8, "smooth"), key(70, 4, "smooth"), key(82, 0, "hold")]
    t3["bram_head.angle"] = [key(0, 0, "smooth"), key(20, -3, "smooth"), key(40, 2, "smooth"), key(62, 10, "smooth"), key(72, 6, "smooth"), key(86, -6, "smooth"), key(126, 0, "smooth")]
    t3["bram_torso.angle"] = [key(0, 0, "smooth"), key(16, -3, "smooth"), key(36, 3, "smooth"), key(64, 5, "smooth"), key(84, -2, "smooth"), key(126, 0, "smooth")]
    t3["bram_far_upper_arm.angle"] = [key(0, 0, "smooth"), key(8, 20, "flow"), key(16, -20, "flow"), key(24, 20, "flow"), key(32, -20, "flow"), key(40, 20, "flow"), key(48, -20, "flow"), key(58, 0, "smooth"), key(66, 14, "smooth"), key(84, 0, "smooth"), key(126, 0, "smooth")]
    t3["pip.xy"] = [key(0, [380, 356], "hold"), key(126, [382, 356], "smooth")]
    t3["pip_foot"] = [key(0, [370, ground_pip], "hold"), key(126, [370, ground_pip], "hold")]
    t3["pip_farFoot"] = [key(0, [390, ground_pip], "hold"), key(126, [390, ground_pip], "hold")]
    t3["pip_reach"] = [key(0, [-26, 4], "hold"), key(56, [-26, 4], "smooth"), key(66, [-74, -80], "smooth"), key(84, [-70, -74], "smooth"), key(100, [-26, 4], "smooth"), key(126, [-26, 4], "smooth")]
    t3["pip_hand_near.choice"] = [key(0, "open", "hold"), key(60, "open", "hold"), key(126, "open", "hold")]
    t3["pip_hand_near.angle"] = [key(0, 0, "smooth"), key(66, -24, "flow"), key(72, 22, "flow"), key(78, -22, "flow"), key(84, 20, "flow"), key(92, 0, "smooth"), key(126, 0, "smooth")]
    t3["pip_head.angle"] = [key(0, 0, "smooth"), key(50, -6, "smooth"), key(70, 4, "smooth"), key(92, -8, "smooth"), key(110, 0, "smooth"), key(126, 0, "smooth")]
    t3["pip_torso.angle"] = [key(0, 0, "smooth"), key(66, -3, "smooth"), key(96, 2, "smooth"), key(126, 0, "smooth")]
    t3["pip_far_upper_arm.angle"] = [key(0, 0, "smooth"), key(66, 22, "smooth"), key(84, -16, "smooth"), key(100, 8, "smooth"), key(126, 0, "smooth")]
    t3["lantern_table.opacity"] = [key(0, 1, "hold"), key(68, 1, "hold"), key(69, 0, "hold")]
    t3["lantern_pip.opacity"] = [key(0, 0, "hold")]
    t3["lantern_bram.opacity"] = [key(0, 0, "hold"), key(68, 0, "hold"), key(69, 1, "hold")]
    t3["camera"] = [key(0, [-60, -55, 0, 1.18], "smooth"), key(50, [-66, -58, 0, 1.22], "smooth"), key(126, [-64, -56, 0, 1.20], "smooth")]
    shot3 = {
        "id": "two_shot_pickup",
        "name": "Medium two-shot - Bram takes the lantern",
        "intent": "Bram crosses to the crate, picks up the same lantern, and both characters hold continuity into the next cut.",
        "frames": 126,
        "focus": [540, 325],
        "set": "assets/street.svg",
        "cast": [
            {"character": "characters/pip.json", "namespace": "pip", "xy": [380, 356]},
            {"character": "characters/bram.json", "namespace": "bram", "xy": [700, 388]},
        ],
        "rig": props(),
        "actions": [{"tracks": t3}],
        "dialogue": [
            {"frame": 70, "text": "Perfect. Let's begin.", "file": "takes/line3.wav", "cues": "takes/line3.json", "mouth": "bram_mouth", "character": "bram"},
        ],
        "expressions": [
            {"frame": 0, "character": "bram", "expression": "neutral"},
            {"frame": 52, "character": "bram", "expression": "thinking"},
            {"frame": 68, "character": "bram", "expression": "happy"},
            {"frame": 104, "character": "bram", "expression": "happy"},
            {"frame": 0, "character": "pip", "expression": "happy"},
            {"frame": 60, "character": "pip", "expression": "happy"},
            {"frame": 110, "character": "pip", "expression": "happy"},
        ],
        "events": [{"frame": 0, "kind": "step"}, {"frame": 15, "kind": "step"}, {"frame": 30, "kind": "step"}, {"frame": 45, "kind": "step"}, {"frame": 69, "kind": "pickup"}, {"frame": 70, "kind": "talk"}],
    }
    story = {
        "title": "Pip & Bram • The Workshop Lantern",
        "width": 960,
        "height": 540,
        "fps": 24,
        "target_lufs": -14,
        "brief": "Two original custom-artwork characters meet outside the workshop, place and pick up the same lantern, and speak across three camera shots on one continuous street set.",
        "profiles": {
            "default": {"voice": "af_bella", "speed": 1.0, "visemes": VISEMES},
        },
        "subtitles": {"size": 22, "back": "#1b2436", "color": "#fff8e8"},
        "shots": [shot1, shot2, shot3],
    }
    (ROOT / "scene-story.json").write_text(json.dumps(story, indent=1) + "\n")


def main():
    write_street()
    write_lantern()
    texts = [
        "Evening, Bram. I brought the lantern.",
        "Ah! The workshop lamp is ready.",
        "I'll light the street.",
        "Perfect. Let's begin.",
    ]
    for i, text in enumerate(texts):
        duration = write_take(f"line{i}", text)
        print(f"line{i}: {duration:.2f}s {text}")
    build_test_story()
    build_scene_story()
    print("wrote test-story.json, scene-story.json, assets and takes")


if __name__ == "__main__":
    main()
