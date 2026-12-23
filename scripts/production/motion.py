"""Sample director-authored motion into ordinary ToonForge elements."""

from __future__ import annotations

import math
from bisect import bisect_right
from copy import deepcopy

from toonforge.studio.editor import multiply
from toonforge.studio.inbetween import TOKEN, path_between

IDENTITY = (1, 0, 0, 1, 0, 0)


def transform(x=0, y=0, angle=0, sx=1, sy=1, pivot=(0, 0)):
    u, v = pivot
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return (
        sx * c,
        sx * s,
        -sy * s,
        sy * c,
        x + u - u * sx * c + v * sy * s,
        y + v - u * sx * s - v * sy * c,
    )


def point(matrix, xy):
    a, b, c, d, x, y = matrix
    u, v = xy
    return a * u + c * v + x, b * u + d * v + y


def flowing(keys, i, u):
    """Keep velocity through passing keys without overshooting planted coordinates."""
    left, right = keys[i : i + 2]
    count = len(left[1]) if isinstance(left[1], list) else 1

    def component(j, k):
        v = keys[j][1]
        return v[k] if isinstance(v, list) else v

    def tangent(j, k):
        if j == 0 or j == len(keys) - 1:
            return 0.0
        incoming, outgoing = keys[j - 1 : j + 1]
        if any(len(key) < 3 or key[2] != "flow" for key in (incoming, outgoing)):
            return 0.0
        h0 = keys[j][0] - keys[j - 1][0]
        h1 = keys[j + 1][0] - keys[j][0]
        a = (component(j, k) - component(j - 1, k)) / h0
        b = (component(j + 1, k) - component(j, k)) / h1
        if a * b <= 0:
            return 0.0
        return 3 * (h0 + h1) / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b)

    dt = right[0] - left[0]
    smooth = u * u * (3 - 2 * u)
    result = [
        component(i, k)
        + (component(i + 1, k) - component(i, k)) * smooth
        + dt * u * (1 - u) * ((1 - u) * tangent(i, k) - u * tangent(i + 1, k))
        for k in range(count)
    ]
    return result if isinstance(left[1], list) else result[0]


def curve(keys, frame):
    """Key format [frame, value, outgoing easing?, signed perpendicular arc in pixels?]."""
    times = [k[0] for k in keys]
    if not times or any(x >= y for x, y in zip(times, times[1:])):
        raise ValueError("Keys need strictly increasing frame numbers")
    i = bisect_right(times, frame) - 1
    if i < 0:
        return keys[0][1]
    if i == len(keys) - 1:
        return keys[i][1]
    left, right = keys[i : i + 2]
    u = (frame - left[0]) / (right[0] - left[0])
    mode = left[2] if len(left) > 2 else "smooth"
    if mode == "hold" or isinstance(left[1], str):
        return left[1]
    if mode == "flow":
        if len(left) > 3:
            raise ValueError("Use an explicit passing key to curve a flow segment")
        return flowing(keys, i, u)
    if mode == "smooth":
        u = u * u * (3 - 2 * u)
    elif mode == "in":
        u = u * u
    elif mode == "out":
        u = 1 - (1 - u) ** 2
    elif mode != "linear":
        raise ValueError(f"Unknown easing {mode}")
    a, b = left[1], right[1]
    if isinstance(a, list):
        values = [x + (y - x) * u for x, y in zip(a, b, strict=True)]
        if len(left) > 3:
            dx, dy = b[0] - a[0], b[1] - a[1]
            offset = 4 * u * (1 - u) * left[3] / max(0.001, math.hypot(dx, dy))
            values[0] -= dy * offset
            values[1] += dx * offset
        return values
    return a + (b - a) * u


def sample_tracks(shot, frame, fps, springs):
    values = {}
    for action in shot.get("actions", []):
        start = action.get("start", 0)
        if frame < start or frame > action.get("end", shot["frames"] - 1):
            continue
        local = (frame - start) * action.get("rate", 1)
        for name, keys in action["tracks"].items():
            try:
                val = curve(keys, local)
            except ValueError as error:
                raise ValueError(f"Frame {frame}, channel {name}: {error}") from error
            if action.get("add"):
                prior = values.get(name)
                if prior is not None:
                    val = (
                        [x + y for x, y in zip(prior, val, strict=True)]
                        if isinstance(val, list)
                        else prior + val
                    )
            values[name] = val
    for target, settings in shot.get("springs", {}).items():
        source = values[settings["source"]]
        if "axis" in settings:
            source = source[settings["axis"]]
        aim = source * settings.get("gain", 1)
        angle, velocity = springs.get(target, (aim, 0))
        # Substeps keep stiff secondary motion stable at low playback rates.
        count = math.ceil(120 / fps)
        for _ in range(count):
            dt = 1 / (fps * count)
            velocity += (
                (aim - angle) * settings.get("stiffness", 140)
                - velocity * settings.get("drag", 14)
            ) * dt
            angle += velocity * dt
        springs[target] = (angle, velocity)
        values[target] = (
            values.get(target, 0) + angle - aim if settings.get("lag") else angle
        )
    return values


def solve(arm, values, local_goal=None):
    """Bring a stage-space contact through the moving parent before solving both links.

    A post-transform shoe lock alone leaves the knee behind. Here the drawn
    leg ends at the ankle throughout weight transfer, including pelvis roll.
    """
    x, y = arm["root"]
    tx, ty = values[arm["target"]] if local_goal is None else local_goal
    for parent in arm.get("space", []) if local_goal is None else []:
        name = parent["id"]
        a, b, c, d, u, v = transform(
            *values.get(name + ".xy", (0, 0)),
            values.get(name + ".angle", 0),
            *values.get(name + ".scale", (1, 1)),
            pivot=parent.get("pivot", (0, 0)),
        )
        det = a * d - b * c
        if abs(det) < 1e-8:
            raise ValueError(f"Collapsed IK parent {name}")
        tx, ty = (
            ((tx - u) * d - (ty - v) * c) / det,
            ((ty - v) * a - (tx - u) * b) / det,
        )
    a, b = arm["lengths"]
    if min(a, b) <= 0:
        raise ValueError("IK link lengths must be positive")
    length = math.hypot(tx - x, ty - y)
    stretch = max(1, min(arm.get("stretch", 1), length / (a + b)))
    a, b = a * stretch, b * stretch
    r = min(a + b, max(abs(a - b), length, 1e-6))
    base = math.atan2(ty - y, tx - x)
    elbow = math.acos(max(-1, min(1, (r * r - a * a - b * b) / (2 * a * b)))) * arm.get(
        "bend", 1
    )
    angle = base - math.atan2(b * math.sin(elbow), a + b * math.cos(elbow))
    mid = (x + a * math.cos(angle), y + a * math.sin(angle))
    tip = (mid[0] + b * math.cos(angle + elbow), mid[1] + b * math.sin(angle + elbow))
    return mid, tip


def deform(path, handles, values):
    """Weighted displacement of Bézier vertices and handles on the drawing's own mesh."""
    tokens = TOKEN.findall(path)
    i = 0
    while i < len(tokens):
        if tokens[i].isalpha():
            if tokens[i] not in "MLCQZ":
                raise ValueError("Use absolute M/L/Q/C/Z for mesh deformation")
            i += 1
            continue
        x, y = float(tokens[i]), float(tokens[i + 1])
        dx = dy = 0
        for handle in handles:
            cx, cy = handle["center"]
            weight = max(0, 1 - math.hypot(x - cx, y - cy) / handle["radius"]) ** 2
            u, v = values[handle["track"]]
            dx += weight * u
            dy += weight * v
        tokens[i : i + 2] = [f"{x + dx:.3f}", f"{y + dy:.3f}"]
        i += 2
    return " ".join(tokens)


def evaluate(node, values, variants):
    """Resolve hierarchy, authored replacements, geometry corrections and optional pins."""
    name = node["id"]

    def get(key, default):
        return values.get(name + "." + key, default)

    element = deepcopy(node.get("art", {}))
    if "choices" in node:
        choice = get("choice", node.get("default"))
        if choice not in node["choices"]:
            raise ValueError(f"{name}: unknown replacement {choice}")
        element = deepcopy(node["choices"][choice])
    if "drawing" in node:
        element = deepcopy(variants[node["drawing"]])
    if "children" in node:
        element = {
            "kind": "group",
            "children": [
                evaluate(child, values, variants) for child in node["children"]
            ],
        }
    if "correct" in node:
        fix = node["correct"]
        element["d"] = path_between(
            element["d"], fix["d"], max(0, min(1, values.get(fix["track"], 0)))
        )
    if "mesh" in node:
        from .mesh import warp

        element["d"] = warp(element["d"], node["mesh"], values)
    if "pins" in node:
        element["d"] = deform(element["d"], node["pins"], values)
    x, y = get("xy", [0, 0])
    sx, sy = get("scale", [1, 1])
    angle = get("angle", 0)
    pivot = node.get("pivot", [0, 0])
    if "origin" in node:
        u, v = values[node["origin"]]
        x, y = x + u - pivot[0], y + v - pivot[1]
    if "aim" in node:
        target = values[node["aim"]]
        dx, dy = target[0] - pivot[0] - x, target[1] - pivot[1] - y
        angle += math.degrees(math.atan2(dy, dx))
        # Rigid artwork keeps its proportions; only the vector limb stretches.
        if not node.get("rigid"):
            sx *= math.hypot(dx, dy) / node["length"]
    if "limits" in node:
        low, high = node["limits"]
        angle = max(low, min(high, angle))
    matrix = multiply(
        transform(x, y, angle, sx, sy, pivot), element.get("transform", IDENTITY)
    )
    return {
        **element,
        "id": name,
        "name": node.get("name", name),
        "transform": matrix,
        "opacity": get("opacity", element.get("opacity", 1)),
    }


def plant(art, targets, parent=IDENTITY):
    """Lock a local contact point in scene space, before applying the camera."""
    for node in art:
        local = node.get("transform", IDENTITY)
        world = multiply(parent, local)
        if node.get("id") in targets:
            pin = targets[node["id"]]
            px, py = point(world, pin["point"])
            dx, dy = pin["at"][0] - px, pin["at"][1] - py
            a, b, c, d, _, _ = parent
            det = a * d - b * c
            if abs(det) < 1e-7:
                raise ValueError("Cannot constrain through a zero scale")
            delta = transform((d * dx - c * dy) / det, (a * dy - b * dx) / det)
            node["transform"] = multiply(delta, local)
            world = multiply(parent, node["transform"])
        plant(node.get("children", []), targets, world)


def transforms(art, parent=IDENTITY):
    for node in art:
        world = multiply(parent, node.get("transform", IDENTITY))
        if node.get("id"):
            yield node["id"], (parent, world)
        yield from transforms(node.get("children", []), world)


def contact_goal(pin, matrices, original):
    """Compute wrist displacement from the actual drawn contact point, in its parent space."""
    parent, hand = matrices[pin["id"]]
    x, y = point(hand, pin["point"])
    tx, ty = (
        point(matrices[pin["surface"]][1], pin["at"]) if "surface" in pin else pin["at"]
    )
    a, b, c, d, _, _ = parent
    det = a * d - b * c
    if abs(det) < 1e-8:
        raise ValueError("Collapsed contact parent")
    return (
        original[0] + (d * (tx - x) - c * (ty - y)) / det,
        original[1] + (a * (ty - y) - b * (tx - x)) / det,
    )


def draw_pose(rig, values):
    """Refresh linked drawings every time a constraint moves their driver."""
    for name, bind in rig.get("bindings", {}).items():
        if bind["from"] in values:
            x, y = values[bind["from"]]
            u, v = bind.get("rest", [0, 0])
            values[name + ".xy"] = [x - u, y - v]
    return [evaluate(n, values, rig.get("drawings", {})) for n in rig.get("nodes", [])]


def animate(rig, shot, fps, visemes):
    springs = {}
    for f in range(shot["frames"]):
        values = sample_tracks(shot, f, fps, springs)
        for chain in rig.get("chains", []):
            if chain["target"] not in values:
                continue
            mid, tip = solve(chain, values)
            values[chain["elbow"]] = mid
            values[chain["wrist"]] = tip
        for binding, cues in visemes.items():
            if f in cues:
                values[binding + ".choice"] = cues[f]
        camera = values.get("camera", [0, 0, 0, 1])
        pan_x, pan_y, roll, zoom = camera
        pivot = shot.get("focus", [0, 0])
        view = transform(pan_x, pan_y, roll, zoom, zoom, pivot)
        art = draw_pose(rig, values)
        pins = {
            pin["id"]: pin
            for pin in shot.get("contacts", [])
            if pin["start"] <= f <= pin["end"]
        }
        # A constrained end effector must drive the limb, not just its terminal drawing.
        links = {c["wrist"]: c for c in rig.get("chains", [])}
        fixed = {k: v for k, v in pins.items() if "chain" not in v}
        if fixed:
            plant(art, fixed)
        for pin in pins.values():
            if "chain" not in pin:
                continue
            chain = links[pin["chain"]]
            goal = contact_goal(pin, dict(transforms(art)), values[chain["wrist"]])
            mid, tip = solve(chain, values, local_goal=goal)
            error = math.dist(tip, goal)
            if error > pin.get("tolerance", 0.5):
                raise ValueError(
                    f"Frame {f}: {pin['id']} misses contact by {error:.2f} local units. Adjust the root or reach."
                )
            values[chain["elbow"]], values[chain["wrist"]] = mid, tip
            art = draw_pose(rig, values)
            if fixed:
                plant(art, fixed)
        yield f, view, art, values
