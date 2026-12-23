"""Custom artwork characters for the existing ToonForge production pipeline.

A character definition supplies original artwork (transparent PNG or SVG part
images) and maps it onto the same rig JSON that ``motion.animate`` already
evaluates.  The adapter replaces drawing data only.  Pivots, IK chains,
bindings, poses, acting tracks, contacts, cameras, timing, rendering and
continuity metadata stay in the existing engine.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
from xml.etree import ElementTree

try:
    from . import assets
except ImportError:  # direct import from scripts/
    from production import assets

FORMAT = "video-studio/custom-character/1"
SUPPORTED_EXT = {".png", ".webp", ".jpg", ".jpeg", ".svg"}
RASTER_EXT = {".png", ".webp", ".jpg", ".jpeg"}

CORE_ROLES = [
    "head",
    "torso",
    "upper_arm_near",
    "forearm_near",
    "hand_near",
    "upper_arm_far",
    "forearm_far",
    "hand_far",
    "upper_leg_near",
    "lower_leg_near",
    "foot_near",
    "upper_leg_far",
    "lower_leg_far",
    "foot_far",
]

ROLE_ALIASES = {
    "arm_near": "upper_arm_near",
    "arm_far": "upper_arm_far",
    "near_arm": "upper_arm_near",
    "far_arm": "upper_arm_far",
    "near_forearm": "forearm_near",
    "far_forearm": "forearm_far",
    "near_hand": "hand_near",
    "far_hand": "hand_far",
    "near_leg": "upper_leg_near",
    "far_leg": "upper_leg_far",
    "near_shin": "lower_leg_near",
    "far_shin": "lower_leg_far",
    "near_foot": "foot_near",
    "far_foot": "foot_far",
    "shoe_near": "foot_near",
    "shoe_far": "foot_far",
    "shin_near": "lower_leg_near",
    "shin_far": "lower_leg_far",
    "thigh_near": "upper_leg_near",
    "thigh_far": "upper_leg_far",
    "upperarm_near": "upper_arm_near",
    "upperarm_far": "upper_arm_far",
    "lower_arm_near": "forearm_near",
    "lower_arm_far": "forearm_far",
    "forearm": "forearm_near",
    "hand": "hand_near",
    "upper_arm": "upper_arm_near",
    "upper_leg": "upper_leg_near",
    "lower_leg": "lower_leg_near",
    "foot": "foot_near",
    "eye": "eyes",
    "brow": "brows",
    "hair": "hair_front",
    "hat": "accessory",
    "prop": "effect",
}

# Draw order defaults: smaller numbers are painted first (far side behind body).
ROLE_LAYER = {
    "effect": 0,
    "hair_back": 5,
    "foot_far": 10,
    "lower_leg_far": 11,
    "upper_leg_far": 12,
    "hand_far": 13,
    "forearm_far": 14,
    "upper_arm_far": 15,
    "tail": 16,
    "torso": 20,
    "clothing": 22,
    "lower_leg_near": 17,
    "upper_leg_near": 16,
    "foot_near": 18,
    "head": 30,
    "eyes": 31,
    "brows": 32,
    "mouth": 33,
    "clothing_front": 34,
    "hair_front": 35,
    "accessory": 36,
    "hand_near": 40,
    "forearm_near": 41,
    "upper_arm_near": 42,
}

DEFAULT_VISEMES = ["flat", "teeth", "small", "open", "oh", "tiny", "bit", "grin"]


class CharacterError(ValueError):
    """A custom character definition cannot be compiled for the engine."""


def normalize_role(value):
    if not isinstance(value, str):
        return None
    key = value.strip().lower().replace("-", "_").replace(" ", "_")
    key = ROLE_ALIASES.get(key, key)
    key = key.replace("_left", "_near").replace("_right", "_far")
    key = key.replace("_l", "_near") if key.endswith("_l") else key
    key = key.replace("_r", "_far") if key.endswith("_r") else key
    return key


def _issue(code, path, message, suggestion=None):
    item = {"code": code, "path": path, "message": message}
    if suggestion:
        item["suggestion"] = suggestion
    return item


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _point(value):
    return (
        isinstance(value, (list, tuple))
        and len(value) == 2
        and _is_number(value[0])
        and _is_number(value[1])
    )


def _load_json(path):
    path = Path(path)
    if not path.is_file():
        raise CharacterError(f"Character file not found: {path}")
    try:
        return json.loads(path.read_text())
    except json.JSONDecodeError as error:
        raise CharacterError(f"{path}: invalid JSON: {error}") from error


def _read_artwork(path, base, issues=None, path_label=""):
    """Validate and describe one artwork file without loading it into a project."""
    full = (base / path).resolve() if not Path(path).is_absolute() else Path(path)
    label = path_label or str(path)
    if full.suffix.lower() not in SUPPORTED_EXT:
        if issues is not None:
            issues.append(
                _issue(
                    "unsupported_format",
                    label,
                    f"Unsupported artwork format {full.suffix or '(none)'}; use transparent PNG, WebP, JPEG or SVG.",
                    "Convert the image to RGBA PNG: `magick input.gif -background none output.png` (or resave as .png).",
                )
            )
        return None
    if not full.is_file():
        if issues is not None:
            issues.append(
                _issue(
                    "missing_artwork",
                    label,
                    f"Artwork file not found: {path}",
                    f"Place the drawing at {full} or correct the path in the character definition.",
                )
            )
        return None
    suffix = full.suffix.lower()
    if suffix == ".svg":
        try:
            root = ElementTree.parse(full).getroot()
            assets.svg(full)
        except Exception as error:
            if issues is not None:
                issues.append(
                    _issue(
                        "unreadable_image",
                        label,
                        f"Cannot read SVG artwork {path}: {error}",
                        "Export the SVG with absolute M/L/Q/C/Z paths, matrix() transforms and no text/filter nodes.",
                    )
                )
            return None
        width = height = None
        if "viewBox" in root.attrib:
            parts = root.attrib["viewBox"].replace(",", " ").split()
            if len(parts) == 4:
                width, height = float(parts[2]), float(parts[3])
        if not width or not height:
            try:
                width = float(str(root.attrib.get("width", "")).replace("px", ""))
                height = float(str(root.attrib.get("height", "")).replace("px", ""))
            except ValueError:
                pass
        if not width or not height:
            if issues is not None:
                issues.append(
                    _issue(
                        "unreadable_image",
                        label,
                        f"SVG artwork {path} needs a width and height or viewBox.",
                        "Add width=\"120\" height=\"80\" viewBox=\"0 0 120 80\" to the root <svg>.",
                    )
                )
            return None
        return {"path": full, "width": width, "height": height, "format": "SVG", "has_alpha": True}
    try:
        from PIL import Image

        with Image.open(full) as image:
            fmt = image.format
            width, height = image.size
            has_alpha = image.mode in ("RGBA", "LA", "PA") or (
                image.mode == "P" and "transparency" in image.info
            )
            image.verify() if False else None
    except Exception as error:
        if issues is not None:
            issues.append(
                _issue(
                    "unreadable_image",
                    label,
                    f"Cannot read image {path}: {error}",
                    "Re-save the artwork as a standard RGBA PNG.",
                )
            )
        return None
    if fmt not in ("PNG", "WEBP", "JPEG", "MPO"):
        if issues is not None:
            issues.append(
                _issue(
                    "unsupported_format",
                    label,
                    f"{path} is {fmt}; use transparent PNG or WebP for character parts.",
                    "Re-save the image as RGBA PNG.",
                )
            )
        return None
    if not has_alpha and issues is not None:
        issues.append(
            _issue(
                "no_transparency",
                label,
                f"{path} ({fmt}) has no alpha channel; square corners may cover other parts.",
                "Re-save with a transparent background as RGBA PNG.",
            )
        )
    return {"path": full, "width": width, "height": height, "format": fmt, "has_alpha": has_alpha}


def _part_art_paths(part):
    paths = []
    art = part.get("art")
    default = part.get("default")
    variants = part.get("variants") or {}
    if isinstance(art, str) and art:
        paths.append(("art", art, None))
    if isinstance(variants, dict):
        for name, value in variants.items():
            if isinstance(value, str) and value:
                paths.append((f"variants.{name}", value, name))
    if isinstance(art, dict) and art.get("kind") == "image":
        # Embedded artwork is allowed; its dimensions are already present.
        paths.append(("art", art, None))
    return paths


def _part_mapping(nodes):
    found = {}

    def walk(items):
        for node in items or []:
            if isinstance(node, dict) and node.get("id"):
                found[node["id"]] = node
            walk(node.get("children", []))

    walk(nodes)
    return found


def _load_skeleton(data, base):
    rig = data.get("rig")
    if rig is None:
        return {}, None
    if isinstance(rig, str):
        path = (base / rig).resolve()
        if not path.is_file():
            raise CharacterError(f"Skeleton rig file not found: {pair_path(rig, base)}")
        return _load_json(path), path.parent
    if isinstance(rig, dict):
        return copy.deepcopy(rig), base
    raise CharacterError("Character `rig` must be a path string or an inline rig object")


def pair_path(value, base):
    path = Path(value)
    return path if path.is_absolute() else base / path


def _walk_nodes(nodes):
    for node in nodes or []:
        yield node
        yield from _walk_nodes(node.get("children", []))


def _layer_sort_key(part_id, part):
    explicit = part.get("layer")
    if _is_number(explicit):
        return (float(explicit), str(part_id))
    role = normalize_role(part.get("role"))
    return (float(ROLE_LAYER.get(role, 50)), str(part_id))


def _computed_order(parts):
    children = {pid: [] for pid in parts}
    roots = []
    for pid, part in parts.items():
        parent = part.get("parent")
        if parent in parts and parent != pid:
            children[parent].append(pid)
        else:
            roots.append(pid)
    ordered = []

    def visit(pid):
        ordered.append(pid)
        for child in sorted(children[pid], key=lambda key: _layer_sort_key(key, parts[key])):
            visit(child)

    for pid in sorted(roots, key=lambda key: _layer_sort_key(key, parts[key])):
        visit(pid)
    return ordered, children, roots


def _bbox(part, art_dims, default_at):
    at = part.get("at", default_at)
    pivot = part.get("pivot")
    scale = part.get("scale", 1)
    sx, sy = (scale, scale) if _is_number(scale) else (scale[0], scale[1])
    width, height = art_dims
    x0 = at[0] - sx * pivot[0]
    y0 = at[1] - sy * pivot[1]
    x1 = x0 + sx * width
    y1 = y0 + sy * height
    return (x0, y0, x1, y1)


def validate_character(character, base=None):
    """Inspect a custom character and return actionable errors, warnings and fixes.

    ``character`` is either a path to a character JSON file or an already
    loaded dictionary.  Artwork paths resolve relative to the character file.
    """
    errors, warnings = [], []
    label = str(character) if isinstance(character, (str, Path)) else "<inline character>"
    if isinstance(character, (str, Path)):
        path = Path(character).resolve()
        base = path.parent
        try:
            data = _load_json(path)
        except CharacterError as error:
            return {"ok": False, "character": label, "errors": [_issue("invalid_json", label, str(error))], "warnings": [], "suggestions": []}
    else:
        data = copy.deepcopy(character)
        base = Path(base or ".")
    if not isinstance(data, dict):
        return {"ok": False, "character": label, "errors": [_issue("invalid_format", label, "Character definition must be a JSON object.")], "warnings": [], "suggestions": []}
    if data.get("format") not in (None, FORMAT):
        errors.append(_issue("format", "format", f"Unknown character format {data.get('format')!r}.", f"Use format {FORMAT!r}."))
    cid = data.get("id")
    if not isinstance(cid, str) or not cid.strip():
        errors.append(_issue("missing_id", "id", "Character needs a non-empty `id`.", "Set `id` to a short lowercase identifier, for example `pip`."))
    if "name" not in data:
        warnings.append(_issue("missing_name", "name", "Character has no display `name`.", "Add a readable name; it appears in previews and credits."))
    parts = data.get("parts")
    if not isinstance(parts, dict) or not parts:
        errors.append(_issue("missing_parts", "parts", "Character needs a `parts` object with artwork per body part.", "Add parts such as torso, head, arms, legs, hands and feet."))
        parts = {}
    try:
        skeleton, skeleton_base = _load_skeleton(data, base)
    except CharacterError as error:
        errors.append(_issue("missing_rig", "rig", str(error), "Create the skeleton JSON or remove the `rig` reference so a rig is built from part parents and pivots."))
        skeleton, skeleton_base = {}, None
    skeleton_nodes = skeleton.get("nodes", []) if skeleton else []
    node_map = _part_mapping(skeleton_nodes)

    required = data.get("required_roles", CORE_ROLES)
    roles = {}
    art_info = {}
    part_nodes = {}
    for pid, part in parts.items():
        where = f"parts.{pid}"
        if not isinstance(part, dict):
            errors.append(_issue("invalid_part", where, f"Part {pid} must be an object."))
            continue
        role = normalize_role(part.get("role"))
        if not role:
            errors.append(_issue("missing_role", where + ".role", f"Part {pid} has no semantic `role`.", "Add roles such as torso, head, upper_arm_near, forearm_near, hand_near, upper_leg_near, lower_leg_near, foot_near."))
        else:
            roles.setdefault(role, []).append(pid)
        parent = part.get("parent")
        if parent is not None and parent not in parts:
            errors.append(_issue("missing_parent", where + ".parent", f"Parent part {parent!r} does not exist.", "Use one of: " + ", ".join(sorted(parts))))
        # Layers.
        if not _is_number(part.get("layer")):
            default = ROLE_LAYER.get(role, 50)
            errors.append(_issue("missing_layer", where + ".layer", f"Part {pid} has no numeric draw `layer`.", f"Add \"layer\": {default} (default for role {role or 'unknown'})."))
        if not _is_number(part.get("at") if part.get("at") is not None else 0):
            pass
        target_node = part.get("rig", pid)
        if skeleton:
            if target_node not in node_map:
                hint = ", ".join(sorted(node_map)[:8])
                errors.append(_issue("missing_rig_mapping", where + ".rig", f"Part {pid} maps to rig node {target_node!r}, but the skeleton has no such node.", f"Set `rig` to an existing skeleton node ({hint}) or add node {target_node!r} to the skeleton."))
            else:
                node = node_map[target_node]
                default_at = node.get("pivot", [0, 0])
                if part.get("at") is None:
                    # Skeleton pivots are character-space joints; usable directly.
                    pass
                part_nodes[pid] = target_node
        else:
            part_nodes[pid] = target_node
            default_at = None

        # Artwork paths and dimensions.
        dims = None
        paths = _part_art_paths(part)
        if not paths:
            errors.append(_issue("missing_artwork", where + ".art", f"Part {pid} has no artwork file.", "Add \"art\": \"art/part.png\" or a variants map."))
        for kind, value, variant in paths:
            if isinstance(value, dict) and value.get("kind") == "image":
                dims = (value.get("width"), value.get("height"))
                info = {"width": dims[0], "height": dims[1], "format": "EMBEDDED", "has_alpha": True}
            else:
                local_issues = []
                info = _read_artwork(value, base, local_issues, f"{where}.{kind if variant is None else 'variants.' + variant}")
                errors.extend(local_issues)
            if info:
                art_info.setdefault(pid, {})[variant or "__default__"] = info
                if variant is None or dims is None:
                    dims = (info["width"], info["height"]) if info else dims
        primary = next((v for k, v in art_info.get(pid, {}).items() if k != "__default__"), None) or art_info.get(pid, {}).get("__default__")
        # Pivot validation.
        if not _point(part.get("pivot")):
            suggestion = None
            if primary:
                role_default = [primary["width"] / 2, primary["height"] / 2]
                if role in ("upper_arm_near", "upper_arm_far", "forearm_near", "forearm_far", "upper_leg_near", "upper_leg_far", "lower_leg_near", "lower_leg_far"):
                    role_default = [min(12, primary["width"] * 0.2), primary["height"] / 2]
                elif role in ("hand_near", "hand_far"):
                    role_default = [min(8, primary["width"] * 0.2), primary["height"] / 2]
                elif role in ("foot_near", "foot_far", "head", "torso", "accessory"):
                    role_default = [primary["width"] / 2, primary["height"] * 0.65]
                suggestion = f"Set \"pivot\": [{role_default[0]:.0f}, {role_default[1]:.0f}] (estimate for {role}); adjust to the joint or attachment anchor."
            errors.append(_issue("missing_pivot", where + ".pivot", f"Part {pid} has no artwork `pivot` point [x, y] in pixels.", suggestion or "Add the pixel coordinate where this part attaches to its parent."))
        elif primary:
            px, py = part["pivot"]
            for key, info in art_info.get(pid, {}).items():
                if not (-0.5 <= px <= info["width"] + 0.5 and -0.5 <= py <= info["height"] + 0.5):
                    errors.append(_issue("pivot_out_of_bounds", where + ".pivot", f"Pivot {part['pivot']} lies outside {info['width']}x{info['height']} artwork ({key}).", f"Clamp pivot to [{min(max(px, 0), info['width']):.0f}, {min(max(py, 0), info['height']):.0f}] or redraw art on a matching canvas."))
        # Rest placement.
        at = part.get("at")
        if at is None:
            if not skeleton or target_node not in node_map:
                errors.append(_issue("missing_rest", where + ".at", f"Part {pid} has no rest position `at` [x, y].", "Add the joint position in character space, for example [0, 0] for the root origin."))
        elif not _point(at):
            errors.append(_issue("invalid_rest", where + ".at", f"Part {pid} `at` must be [x, y] numbers.", "Use two numbers in character units."))
        # Scale.
        scale = part.get("scale", 1)
        if not (_is_number(scale) or (_point(scale) and scale[0] > 0 and scale[1] > 0)) or (_is_number(scale) and scale <= 0):
            errors.append(_issue("invalid_scale", where + ".scale", f"Part {pid} scale must be a positive number or [sx, sy].", "Use 1 or [1, 1] to keep proportions."))
        # Rig length hints.
        if skeleton and target_node in node_map:
            node = node_map[target_node]
            if "length" in node and _point(part.get("pivot")) and primary and part.get("length") is None:
                px, py = part["pivot"]
                reach = primary["width"] - px
                if node["length"] > 0 and reach > 0 and abs(reach - node["length"]) / node["length"] > 0.35:
                    warnings.append(_issue("proportion_mismatch", where, f"Part {pid} artwork length ({reach:.0f}px from pivot to right edge) does not match rig length {node['length']} for node {target_node!r}.", f"Redraw the limb at {node['length']} units long from pivot, set \"length\": {reach:.0f} on the part and update the chain length, or keep \"rigid\": true to avoid stretching."))
        # Attachments.
        attachments = part.get("attachments") or {}
        if not isinstance(attachments, dict):
            errors.append(_issue("invalid_attachment", where + ".attachments", f"Attachments for {pid} must be an object of name -> [x, y]."))
        else:
            for name, point in attachments.items():
                if not _point(point):
                    errors.append(_issue("invalid_attachment", where + f".attachments.{name}", f"Attachment {name} on {pid} must be [x, y].", "Use artwork pixel coordinates inside the part image."))
                elif primary and not (0 <= point[0] <= primary["width"] and 0 <= point[1] <= primary["height"]):
                    errors.append(_issue("broken_attachment", where + f".attachments.{name}", f"Attachment {name} {point} is outside {primary['width']}x{primary['height']} artwork on {pid}.", f"Set it to [{min(max(point[0], 0), primary['width']):.0f}, {min(max(point[1], 0), primary['height']):.0f}] or measure the real contact point."))

    # Missing core body roles.
    for role in required:
        if role not in roles and parts:
            errors.append(_issue("missing_part_role", "parts", f"Required body role `{role}` has no artwork part.", f"Add a part with \"role\": \"{role}\" and original artwork, or remove it from `required_roles` if this character intentionally omits it."))
    # Parent cycles.
    for pid in parts:
        seen = set()
        current = pid
        while current in parts and current not in seen:
            seen.add(current)
            current = parts[current].get("parent") if isinstance(parts[current], dict) else None
        if current in seen:
            errors.append(_issue("parent_cycle", f"parts.{pid}.parent", f"Part {pid} is in a parent cycle.", "Make the hierarchy a tree; set at least one parent to null."))
            break
    # Layer conflicts and layer_order.
    if parts:
        _, children, roots = _computed_order(parts)
        sibling_sets = [roots] + list(children.values())
        for siblings in sibling_sets:
            if len(siblings) < 2:
                continue
            seen_layers = {}
            for pid in siblings:
                part = parts.get(pid, {})
                layer = part.get("layer")
                if not _is_number(layer):
                    continue
                if layer in seen_layers:
                    used = sorted({float(parts[p].get("layer")) for p in siblings if _is_number(parts[p].get("layer"))})
                    candidate = int(max(used) + 1)
                    errors.append(_issue("duplicate_layer", f"parts.{pid}.layer", f"Parts {seen_layers[layer]} and {pid} share layer {layer} under the same parent.", f"Give {pid} a unique layer such as {candidate}."))
                else:
                    seen_layers[layer] = pid
        order, _, _ = _computed_order(parts)
        declared_order = data.get("layer_order")
        if declared_order is not None:
            if not isinstance(declared_order, list) or sorted(map(str, declared_order)) != sorted(parts):
                errors.append(_issue("invalid_layer_order", "layer_order", "layer_order must list every part exactly once.", "Use the computed order: " + ", ".join(order)))
            elif list(map(str, declared_order)) != order:
                errors.append(_issue("layer_order_conflict", "layer_order", "Declared layer_order disagrees with parts' parent/layer draw order.", "Replace layer_order with: " + ", ".join(order)))

    # Attachments at character level.
    attachments = data.get("attachments") or {}
    if not isinstance(attachments, dict):
        errors.append(_issue("invalid_attachment", "attachments", "`attachments` must be an object.", "Map names to {node, point} or part-local points."))
    else:
        for name, attachment in attachments.items():
            if not isinstance(attachment, dict) or not attachment.get("node"):
                errors.append(_issue("broken_attachment", f"attachments.{name}", f"Attachment {name} needs a `node` and `point`.", "Reference a part id or skeleton node id and give [x, y] in that node's rest coordinates."))
                continue
            ref = attachment["node"]
            if ref not in parts and ref not in node_map:
                errors.append(_issue("broken_attachment", f"attachments.{name}.node", f"Attachment {name} references unknown node {ref!r}.", "Use a part id such as hand_near or an existing skeleton node."))
            if not _point(attachment.get("point")):
                errors.append(_issue("broken_attachment", f"attachments.{name}.point", f"Attachment {name} needs a numeric point [x, y].", "Use rest coordinates in the node's local space, or a named part attachment."))

    # Expressions and variants.
    expressions = data.get("expressions") or {}
    if expressions and not isinstance(expressions, dict):
        errors.append(_issue("invalid_expression", "expressions", "`expressions` must map expression names to part variant choices."))
    variants_by_part = {pid: set((part.get("variants") or {}).keys()) for pid, part in parts.items() if isinstance(part, dict)}
    if expressions and isinstance(expressions, dict):
        required_expr = data.get("required_expressions", ["neutral"])
        for name in required_expr:
            if name not in expressions:
                errors.append(_issue("missing_expression", "expressions", f"Required expression `{name}` is missing.", f"Add \"{name}\" to expressions, mapping face parts to available variants."))
        if "neutral" not in expressions and "neutral" not in required_expr:
            warnings.append(_issue("missing_expression", "expressions", "No neutral expression is defined.", "Add a neutral expression for previews and idle shots."))
        for name, mapping in expressions.items():
            if not isinstance(mapping, dict) or not mapping:
                errors.append(_issue("invalid_expression", f"expressions.{name}", f"Expression {name} must map part ids to variant names."))
                continue
            for part_id, variant in mapping.items():
                if part_id not in parts:
                    # Allow direct rig node ids too.
                    if part_id not in node_map:
                        errors.append(_issue("unknown_expression_part", f"expressions.{name}.{part_id}", f"Expression {name} references unknown part {part_id!r}.", "Use one of: " + ", ".join(sorted(parts))))
                    continue
                if not isinstance(variant, str) or variant not in variants_by_part.get(part_id, set()):
                    available = sorted(variants_by_part.get(part_id, set()))
                    errors.append(_issue("unknown_variant", f"expressions.{name}.{part_id}", f"Expression {name} asks {part_id} for variant {variant!r}, but it has {available or 'no variants'}.", f"Use one of {available} or add the drawing to parts.{part_id}.variants."))
    visemes = data.get("visemes")
    mouth_parts = [pid for pid, part in parts.items() if isinstance(part, dict) and normalize_role(part.get("role")) == "mouth"]
    if visemes and not mouth_parts:
        errors.append(_issue("missing_part_role", "parts", "Character declares visemes but has no mouth part.", "Add a mouth part with role `mouth` and variant artwork per viseme."))
    if mouth_parts:
        needed = visemes or (DEFAULT_VISEMES if data.get("dialogue", True) else [])
        for pid in mouth_parts:
            available = variants_by_part.get(pid, set())
            if available:
                missing = [v for v in needed if v not in available]
                if missing:
                    where = "visemes" if visemes else "parts." + pid + ".variants"
                    errors.append(_issue("missing_variant", where, f"Mouth part {pid} is missing required viseme variants: {', '.join(missing)}.", f"Draw and add variants {', '.join(missing)} to parts.{pid}.variants, or set \"dialogue\": false / \"visemes\": [...] to declare what this character supports."))
    # Constraints.
    constraints = data.get("constraints") or {}
    if constraints and not isinstance(constraints, dict):
        errors.append(_issue("invalid_constraints", "constraints", "`constraints` must be an object."))
    elif constraints:
        limits = constraints.get("rotation_limits") or {}
        if not isinstance(limits, dict):
            errors.append(_issue("invalid_constraints", "constraints.rotation_limits", "rotation_limits must map node ids to [min_deg, max_deg]."))
        else:
            known = set(parts) | set(parts[p].get("rig", p) for p in parts if isinstance(parts[p], dict)) | set(node_map)
            for node_id, pair in limits.items():
                if node_id not in known and not any(parts.get(p, {}).get("rig", p) == node_id for p in parts):
                    errors.append(_issue("invalid_constraints", f"constraints.rotation_limits.{node_id}", f"Rotation limit references unknown node {node_id!r}.", "Use a part id or skeleton node id from: " + ", ".join(sorted(known))))
                if not (_point(pair) and pair[0] <= pair[1]):
                    errors.append(_issue("invalid_constraints", f"constraints.rotation_limits.{node_id}", "Rotation limit must be [minimum_degrees, maximum_degrees] with min <= max.", "For example [-25, 25]."))
        max_stretch = constraints.get("max_stretch")
        if max_stretch is not None and not (_is_number(max_stretch) and max_stretch >= 1):
            errors.append(_issue("invalid_constraints", "constraints.max_stretch", "max_stretch must be a number >= 1.", "Use 1.05 to 1.12 for limbs; set larger only after visual testing."))

    # Proportions.
    proportions = data.get("proportions") or {}
    if proportions and not isinstance(proportions, dict):
        errors.append(_issue("invalid_proportions", "proportions", "`proportions` must be an object."))
    elif proportions:
        boxes = []
        for pid, part in parts.items():
            if not isinstance(part, dict) or not _point(part.get("pivot")) or not _point(part.get("at")):
                continue
            infos = art_info.get(pid) or {}
            primary_info = next((v for k, v in infos.items() if k != "__default__"), None) or infos.get("__default__")
            if not primary_info:
                continue
            try:
                boxes.append(_bbox(part, (primary_info["width"], primary_info["height"]), part["at"]))
            except Exception:
                continue
        if boxes and _is_number(proportions.get("height")):
            art_height = max(b[3] for b in boxes) - min(b[1] for b in boxes)
            declared = proportions["height"]
            if art_height > 0 and abs(declared - art_height) / art_height > 0.2:
                errors.append(_issue("incompatible_proportions", "proportions.height", f"Declared character height {declared} differs from artwork rest height {art_height:.0f} by more than 20%.", f"Set \"height\": {art_height:.0f} in proportions or adjust part `at`/`scale` values."))
        elif proportions and not _is_number(proportions.get("height")):
            errors.append(_issue("invalid_proportions", "proportions.height", "proportions.height must be a number.", "Set it to the character's rest height in canvas units."))

    # Skeleton chains.
    if skeleton:
        for index, chain in enumerate(skeleton.get("chains", [])):
            for field in ("target", "elbow", "wrist"):
                if not chain.get(field):
                    errors.append(_issue("invalid_chain", f"rig.chains.{index}", f"IK chain is missing `{field}`.", "Set target, elbow and wrist track names, matching the action tracks."))
            lengths = chain.get("lengths")
            if not (isinstance(lengths, list) and len(lengths) == 2 and all(_is_number(v) and v > 0 for v in lengths)):
                errors.append(_issue("invalid_chain", f"rig.chains.{index}.lengths", "IK chain needs two positive link lengths.", "Use [upper_length, lower_length] in character units."))
            for parent in chain.get("space", []):
                if parent.get("id") not in node_map:
                    errors.append(_issue("missing_rig_mapping", f"rig.chains.{index}.space", f"IK chain parent {parent.get('id')!r} is not a skeleton node.", "Add the root node to the skeleton or fix the space id."))

    order, _, _ = _computed_order(parts) if parts else ([], {}, [])
    suggestions = [e["suggestion"] for e in errors if e.get("suggestion")]
    for warning in warnings:
        if warning.get("suggestion"):
            suggestions.append(warning["suggestion"])
    boxes = []
    for pid, part in parts.items():
        if not isinstance(part, dict) or not _point(part.get("pivot")) or not _point(part.get("at")):
            continue
        infos = [info for info in (art_info.get(pid) or {}).values() if info]
        if not infos:
            continue
        try:
            boxes.append(_bbox(part, (infos[0]["width"], infos[0]["height"]), part["at"]))
        except Exception:
            continue
    computed_height = round(max(b[3] for b in boxes) - min(b[1] for b in boxes), 2) if boxes else None
    return {
        "ok": not errors,
        "character": cid or label,
        "name": data.get("name"),
        "format": data.get("format", FORMAT),
        "parts": len(parts),
        "errors": errors,
        "warnings": warnings,
        "suggestions": suggestions,
        "computed_layer_order": order,
        "computed_height": computed_height,
    }


def repair_character(character, base=None):
    """Return (repaired_data, changes) for safe, deterministic auto-corrections."""
    if isinstance(character, (str, Path)):
        path = Path(character).resolve()
        data = _load_json(path)
        base = path.parent
    else:
        data = copy.deepcopy(character)
        base = Path(base or ".")
    changes = []
    parts = data.get("parts")
    if not isinstance(parts, dict):
        return data, changes
    # Normalize missing/duplicate layers per sibling group.
    computed, children, roots = _computed_order(parts)
    for siblings in [roots] + list(children.values()):
        used = set()
        for pid in sorted(siblings, key=lambda key: _layer_sort_key(key, parts[key])):
            part = parts.get(pid)
            if not isinstance(part, dict):
                continue
            layer = part.get("layer")
            role = normalize_role(part.get("role"))
            if not _is_number(layer):
                layer = ROLE_LAYER.get(role, 50)
                while layer in used:
                    layer += 1
                part["layer"] = layer
                changes.append(f"{pid}: set layer {layer}")
            elif layer in used:
                while layer in used:
                    layer += 1
                part["layer"] = layer
                changes.append(f"{pid}: moved duplicate layer to {layer}")
            used.add(part["layer"])
    # Recompute layer_order.
    order, _, _ = _computed_order(parts)
    if data.get("layer_order") != order:
        data["layer_order"] = order
        changes.append("layer_order: updated to computed draw order")
    # Clamp out-of-range attachments when dimensions are known.
    for pid, part in parts.items():
        if not isinstance(part, dict):
            continue
        attachments = part.get("attachments")
        if not isinstance(attachments, dict):
            continue
        info = None
        paths = [(v, k) for k, v in (part.get("variants") or {}).items() if isinstance(v, str)]
        default = part.get("art")
        if isinstance(default, str):
            info = _read_artwork(default, base)
        if info is None and paths:
            info = _read_artwork(paths[0][0], base)
        if not info:
            continue
        for name, point in attachments.items():
            if _point(point):
                clamped = [round(min(max(point[0], 0), info["width"]), 2), round(min(max(point[1], 0), info["height"]), 2)]
                if clamped != list(point):
                    attachments[name] = clamped
                    changes.append(f"{pid}.attachments.{name}: clamped to {clamped}")
    # Proportions height.
    proportions = data.get("proportions")
    if isinstance(proportions, dict):
        boxes = []
        for pid, part in parts.items():
            if not isinstance(part, dict) or not _point(part.get("pivot")) or not _point(part.get("at")):
                continue
            default = part.get("art")
            info = _read_artwork(default, base) if isinstance(default, str) else None
            if info is None:
                variants = [v for v in (part.get("variants") or {}).values() if isinstance(v, str)]
                if variants:
                    info = _read_artwork(variants[0], base)
            if info:
                boxes.append(_bbox(part, (info["width"], info["height"]), part["at"]))
        if boxes:
            height = round(max(b[3] for b in boxes) - min(b[1] for b in boxes), 2)
            if _is_number(proportions.get("height")) and abs(proportions["height"] - height) / max(height, 1) > 0.2:
                proportions["height"] = height
                changes.append(f"proportions.height: set to {height}")
    return data, changes


def _art_element(path, base, at, pivot, scale):
    element = assets.load(str(path), base) if isinstance(path, str) else copy.deepcopy(path)
    info = _read_artwork(path, base) if isinstance(path, str) else None
    if info is not None:
        width, height = info["width"], info["height"]
    else:
        width, height = element.get("width", 0), element.get("height", 0)
    if _is_number(scale):
        sx = sy = float(scale)
    else:
        sx, sy = float(scale[0]), float(scale[1])
    placement = (sx, 0.0, 0.0, sy, at[0] - sx * pivot[0], at[1] - sy * pivot[1])
    if "transform" in element:
        # assets.svg can return a group with its own matrix.
        from toonforge.studio.editor import multiply

        element["transform"] = list(multiply(placement, tuple(element["transform"])))
    else:
        element["transform"] = list(placement)
    element["width"] = width
    element["height"] = height
    return element


def _expand_at(part, skeleton_node, skeleton):
    if _point(part.get("at")):
        return list(part["at"])
    if skeleton_node is not None and _point(skeleton_node.get("pivot")):
        return list(skeleton_node["pivot"])
    return None


def _prefix_track(name, namespace, known_tracks):
    if not namespace or not isinstance(name, str):
        return name
    if name in known_tracks or name.endswith(".angle"):
        return name
    return f"{namespace}_{name}"


def _namespace_rig(rig, namespace, character_id):
    """Prefix every node id and track name so several characters can share one rig."""
    if not namespace:
        return rig
    nodes = rig.get("nodes", [])
    # Identify the character root; create one when the skeleton has no root.
    root = next((n for n in nodes if n.get("id") == character_id), None)
    if root is None:
        root = {"id": character_id, "pivot": [0, 0], "children": nodes}
        nodes = [root]
        rig["nodes"] = nodes
    root["id"] = namespace
    renamed = {character_id: namespace}

    def rename_nodes(items):
        for node in items:
            nid = node.get("id")
            if nid and nid != namespace:
                renamed[nid] = f"{namespace}_{nid}"
            rename_nodes(node.get("children", []))

    rename_nodes(root.get("children", []))
    # Any top-level node outside the root also gets a prefix.
    for node in nodes:
        nid = node.get("id")
        if nid and nid not in renamed and nid != namespace:
            renamed[nid] = f"{namespace}_{nid}"

    def apply_names(item):
        nid = item.get("id")
        if nid:
            item["id"] = renamed.get(nid, nid)
        for child in item.get("children", []):
            apply_names(child)

    for node in nodes:
        apply_names(node)
    # Tracks produced by chains and referenced by nodes/bindings.
    tracks = set()
    for chain in rig.get("chains", []):
        for field in ("target", "elbow", "wrist"):
            if chain.get(field):
                tracks.add(chain[field])
    for node in _walk_nodes(nodes):
        for field in ("origin", "aim"):
            if isinstance(node.get(field), str):
                tracks.add(node[field])
        if isinstance(node.get("correct"), dict) and isinstance(node["correct"].get("track"), str):
            tracks.add(node["correct"]["track"])
        if isinstance(node.get("mesh"), dict):
            for vertex in node["mesh"].get("vertices", []):
                if len(vertex) > 2 and vertex[2]:
                    tracks.add(vertex[2])
        for pin in node.get("pins", []):
            if isinstance(pin, dict) and pin.get("track"):
                tracks.add(pin["track"])
    for key, bind in rig.get("bindings", {}).items():
        if isinstance(bind, dict) and isinstance(bind.get("from"), str):
            tracks.add(bind["from"])
    track_map = {name: f"{namespace}_{name}" for name in tracks}
    for chain in rig.get("chains", []):
        for field in ("target", "elbow", "wrist"):
            if chain.get(field) in track_map:
                chain[field] = track_map[chain[field]]
        for parent in chain.get("space", []):
            if parent.get("id") in renamed:
                parent["id"] = renamed[parent["id"]]
    for node in _walk_nodes(nodes):
        for field in ("origin", "aim"):
            if node.get(field) in track_map:
                node[field] = track_map[node[field]]
        if isinstance(node.get("correct"), dict) and node["correct"].get("track") in track_map:
            node["correct"]["track"] = track_map[node["correct"]["track"]]
        if isinstance(node.get("mesh"), dict):
            for vertex in node["mesh"].get("vertices", []):
                if len(vertex) > 2 and vertex[2] in track_map:
                    vertex[2] = track_map[vertex[2]]
        for pin in node.get("pins", []):
            if isinstance(pin, dict) and pin.get("track") in track_map:
                pin["track"] = track_map[pin["track"]]
    bindings = {}
    for key, bind in rig.get("bindings", {}).items():
        bind = copy.deepcopy(bind)
        if isinstance(bind, dict) and bind.get("from") in track_map:
            bind["from"] = track_map[bind["from"]]
        bindings[renamed.get(key, key)] = bind
    rig["bindings"] = bindings
    rig["_namespace"] = namespace
    return rig


def _source_hash(data, base):
    digest = hashlib.sha256()
    digest.update(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())
    for pid, part in sorted((data.get("parts") or {}).items()):
        if not isinstance(part, dict):
            continue
        for _, value, _ in _part_art_paths(part):
            if isinstance(value, str):
                path = (base / value).resolve() if not Path(value).is_absolute() else Path(value)
                digest.update(pid.encode())
                digest.update(path.name.encode())
                if path.is_file():
                    digest.update(path.read_bytes())
    return digest.hexdigest()[:16]


def compile_character(character, base=None, namespace=None, validate=True):
    """Build a standard ToonForge rig from a custom character definition.

    Artwork becomes ordinary `image` (or SVG) elements inside the existing
    node tree.  The caller receives a plain rig dict for ``motion.animate``.
    """
    if isinstance(character, (str, Path)):
        path = Path(character).resolve()
        base = path.parent
        data = _load_json(path)
        source_path = str(path)
    else:
        data = copy.deepcopy(character)
        base = Path(base or ".")
        source_path = data.get("source_path")
    if validate:
        report = validate_character(data if not isinstance(character, (str, Path)) else character, base)
        if not report["ok"]:
            details = "; ".join(
                f"{error['path']}: {error['message']}" + (f" ({error['suggestion']})" if error.get("suggestion") else "")
                for error in report["errors"][:8]
            )
            raise CharacterError(f"Invalid custom character {data.get('id', source_path)}: {details}")
    parts = data.get("parts") or {}
    if not isinstance(parts, dict) or not parts:
        raise CharacterError("Character has no parts")
    skeleton, _ = _load_skeleton(data, base)
    skeleton = copy.deepcopy(skeleton) if skeleton else {}
    nodes = skeleton.get("nodes")
    if nodes is None:
        # Build a node tree from part hierarchy.
        root = {"id": data["id"], "pivot": [0, 0], "children": []}
        skeleton["nodes"] = [root]

        def make_node(pid):
            part = parts[pid]
            at = part.get("at", [0, 0])
            return {
                "id": part.get("rig", pid),
                "pivot": list(at),
                "children": [
                    make_node(child)
                    for child in sorted(
                        [cid for cid, cpart in parts.items() if isinstance(cpart, dict) and cpart.get("parent") == pid],
                        key=lambda key: _layer_sort_key(key, parts[key]),
                    )
                ],
            }

        root_parts = sorted(
            [pid for pid, part in parts.items() if isinstance(part, dict) and part.get("parent") not in parts],
            key=lambda key: _layer_sort_key(key, parts[key]),
        )
        root["children"] = [make_node(pid) for pid in root_parts]
        nodes = skeleton["nodes"]
    else:
        nodes = skeleton["nodes"]
    node_map = _part_mapping(nodes)
    # Add missing nodes when the skeleton does not define a part.
    for pid, part in parts.items():
        if not isinstance(part, dict):
            continue
        node_id = part.get("rig", pid)
        if node_id not in node_map:
            node = {"id": node_id, "pivot": list(part.get("at", [0, 0])), "children": []}
            parent_id = part.get("parent")
            parent_node_id = parts.get(parent_id, {}).get("rig", parent_id) if parent_id in parts else None
            if parent_node_id in node_map:
                node_map[parent_node_id].setdefault("children", []).append(node)
            else:
                nodes.append(node)
            node_map[node_id] = node
    # Ensure root exists in a supplied skeleton; otherwise wrap top nodes.
    root = next((n for n in nodes if n.get("id") == data["id"]), None)
    if root is None:
        root = {"id": data["id"], "pivot": [0, 0], "children": nodes}
        nodes = [root]
        skeleton["nodes"] = nodes
        node_map = _part_mapping(nodes)
    # Attach custom artwork and placement to mapped nodes.
    attachments = {}
    resolved_attachments = {}
    for pid, part in parts.items():
        if not isinstance(part, dict):
            continue
        node_id = part.get("rig", pid)
        node = node_map.get(node_id)
        if node is None:
            continue
        at = _expand_at(part, node, skeleton)
        if at is None:
            at = [0, 0]
        pivot = list(part.get("pivot", [0, 0]))
        scale = part.get("scale", 1)
        variants = part.get("variants") if isinstance(part.get("variants"), dict) else {}
        default_art = part.get("art")
        if variants:
            keys = list(variants.keys())
            default = part.get("default") or ("neutral" if "neutral" in variants else ("flat" if "flat" in variants else keys[0]))
            if default not in variants and default_art is not None:
                variants = {**variants, default: default_art}
            choices = {}
            for name, value in variants.items():
                if value is None:
                    continue
                choices[name] = _art_element(value, base, at, pivot, scale)
            if not choices:
                raise CharacterError(f"Part {pid} has no usable artwork variants")
            if default not in choices:
                default = next(iter(choices))
            node["choices"] = choices
            node["default"] = default
            node.pop("art", None)
        else:
            if default_art is None:
                raise CharacterError(f"Part {pid} has no artwork")
            node["art"] = _art_element(default_art, base, at, pivot, scale)
            node.pop("choices", None)
            node.pop("default", None)
        node["pivot"] = [float(at[0]), float(at[1])]
        if part.get("rigid", True):
            node["rigid"] = True
        else:
            node.pop("rigid", None)
        if _is_number(part.get("length")):
            node["length"] = float(part["length"])
        # Convert pixel attachments to rest coordinates in node local space.
        if isinstance(part.get("attachments"), dict):
            sx, sy = (scale, scale) if _is_number(scale) else scale
            for name, point in part["attachments"].items():
                if _point(point):
                    rest = [at[0] + sx * (point[0] - pivot[0]), at[1] + sy * (point[1] - pivot[1])]
                    resolved_attachments[f"{pid}.{name}"] = {"node": node_id, "point": rest, "part": pid, "pixel": list(point)}
    # A node with children is a group in motion.evaluate and does not draw its
    # own art.  Wrap custom artwork in a leaf child so the group's pivot still
    # rotates the art and its children together (existing rig convention).
    part_layers = {}
    for pid, part in parts.items():
        if not isinstance(part, dict):
            continue
        node_id = part.get("rig", pid)
        node = node_map.get(node_id)
        if node is None:
            continue
        layer = part.get("layer")
        if not _is_number(layer):
            layer = ROLE_LAYER.get(normalize_role(part.get("role")), 50)
        part_layers[node_id] = float(layer)
        if node.get("children") and ("art" in node or "choices" in node):
            base_wrapper = f"{node_id}_art"
            wrapper_id = base_wrapper
            suffix = 2
            while wrapper_id in node_map:
                wrapper_id = f"{base_wrapper}_{suffix}"
                suffix += 1
            wrapper = {"id": wrapper_id, "pivot": [0, 0]}
            for key in ("art", "choices", "default", "rigid", "limits"):
                if key in node:
                    wrapper[key] = node.pop(key)
            node["children"].append(wrapper)
            node_map[wrapper_id] = wrapper
            part_layers[wrapper_id] = float(layer)
    # Sort sibling draw order by authored part layers; unmapped nodes stay last.
    def sort_children(node):
        children = node.get("children")
        if children:
            indexed = list(enumerate(children))
            indexed.sort(key=lambda pair: (part_layers.get(pair[1].get("id"), 50.0), pair[0]))
            node["children"] = [child for _, child in indexed]
            for child in node["children"]:
                sort_children(child)

    for node in nodes:
        sort_children(node)
    # Character-level attachments resolve through part attachments or direct points.
    for name, attachment in (data.get("attachments") or {}).items():
        if not isinstance(attachment, dict):
            continue
        ref = attachment.get("node")
        point = attachment.get("point")
        if ref not in parts and ref in node_map:
            node_id = ref
            attachments[name] = {"node": node_id, "point": list(point)}
        elif ref in parts:
            node_id = parts[ref].get("rig", ref)
            if isinstance(point, str) and f"{ref}.{point}" in resolved_attachments:
                found = resolved_attachments[f"{ref}.{point}"]
                attachments[name] = {"node": found["node"], "point": found["point"], "part": ref}
            elif _point(point):
                part = parts[ref]
                at = _expand_at(part, node_map.get(node_id), skeleton) or [0, 0]
                pivot = part.get("pivot", [0, 0])
                scale = part.get("scale", 1)
                sx, sy = (scale, scale) if _is_number(scale) else scale
                attachments[name] = {
                    "node": node_id,
                    "point": [at[0] + sx * (point[0] - pivot[0]), at[1] + sy * (point[1] - pivot[1])],
                    "part": ref,
                }
    # Record parts that the rig needs to keep for expressions and mapping.
    rig = skeleton
    rig.setdefault("chains", [])
    rig.setdefault("bindings", {})
    rig.setdefault("drawings", {})

    def load_reference_art(node):
        for key in ("art",):
            value = node.get(key)
            if isinstance(value, str):
                node[key] = assets.load(value, base)
        for name, value in list((node.get("choices") or {}).items()):
            if isinstance(value, str):
                node["choices"][name] = assets.load(value, base)
        for child in node.get("children", []):
            load_reference_art(child)

    for node in rig.get("nodes", []):
        load_reference_art(node)
    for key, value in list(rig.get("drawings", {}).items()):
        if isinstance(value, str):
            rig["drawings"][key] = assets.load(value, base)
    # Apply rotation limits directly to nodes (motion clamps them when present).
    part_node = {pid: part.get("rig", pid) for pid, part in parts.items() if isinstance(part, dict)}
    constraints = copy.deepcopy(data.get("constraints") or {})
    for key, pair in (constraints.get("rotation_limits") or {}).items():
        node_id = part_node.get(key, key)
        if node_id in node_map and _point(pair):
            node_map[node_id]["limits"] = [float(pair[0]), float(pair[1])]
    for key, value in constraints.get("per_node", {}).items():
        node_id = part_node.get(key, key)
        if node_id in node_map and isinstance(value, dict):
            if _point(value.get("rotation_limits")):
                node_map[node_id]["limits"] = [float(v) for v in value["rotation_limits"]]
            if value.get("rigid") is False:
                node_map[node_id].pop("rigid", None)
    # Namespace before metadata so expression tracks use final node ids.
    rig = _namespace_rig(rig, namespace, data["id"])
    ns_map = {pid: (f"{namespace}_{nid}" if namespace else nid) for pid, nid in part_node.items()}
    if namespace:
        ns_map = {}
        for pid, nid in part_node.items():
            ns_map[pid] = namespace if nid == data["id"] else f"{namespace}_{nid}"
    expression_tracks = {}
    for name, mapping in (data.get("expressions") or {}).items():
        if not isinstance(mapping, dict):
            continue
        tracks = {}
        for part_id, variant in mapping.items():
            node_id = ns_map.get(part_id, f"{namespace}_{part_id}" if namespace else part_id)
            if node_id in _part_mapping(rig.get("nodes", [])):
                tracks[node_id + ".choice"] = variant
        expression_tracks[name] = tracks
    # Resolve attachment node ids through namespace.
    if namespace:
        for item in resolved_attachments.values():
            item["node"] = namespace if item["node"] == data["id"] else f"{namespace}_{item['node']}"
        for item in attachments.values():
            item["node"] = namespace if item["node"] == data["id"] else f"{namespace}_{item['node']}"
    # Layer order after namespace is based on part tree, independent of prefixes.
    order, _, _ = _computed_order(parts)
    rig.setdefault("character", {})
    rig["character"] = {
        "format": FORMAT,
        "id": data.get("id"),
        "name": data.get("name", data.get("id")),
        "version": data.get("version"),
        "source": source_path,
        "namespace": namespace or data.get("id"),
        "root": namespace or data["id"],
        "identity": copy.deepcopy(data.get("identity") or {}),
        "proportions": copy.deepcopy(data.get("proportions") or {}),
        "clothing": copy.deepcopy(data.get("clothing") or {}),
        "accessories": copy.deepcopy(data.get("accessories") or {}),
        "constraints": constraints,
        "expressions": copy.deepcopy(data.get("expressions") or {}),
        "expression_tracks": expression_tracks,
        "attachments": attachments,
        "part_attachments": resolved_attachments,
        "parts": {pid: {"node": ns_map.get(pid, pid), "role": normalize_role(part.get("role")), "layer": part.get("layer")} for pid, part in parts.items() if isinstance(part, dict)},
        "layer_order": [ns_map.get(pid, pid) for pid in order],
        "source_hash": _source_hash(data, base),
        "reuse": copy.deepcopy(data.get("reuse") or {}),
    }
    return rig


def merge_rigs(base, additions):
    """Combine rig dicts without replacing the existing skeleton or solver."""
    merged = copy.deepcopy(base or {})
    merged.setdefault("nodes", [])
    merged.setdefault("chains", [])
    merged.setdefault("bindings", {})
    merged.setdefault("drawings", {})
    existing = _part_mapping(merged["nodes"])
    for rig in additions:
        nodes = copy.deepcopy(rig.get("nodes", []))
        for node in _walk_nodes(nodes):
            nid = node.get("id")
            if nid in existing:
                raise CharacterError(f"Duplicate rig node id {nid!r} while combining cast; give each character a unique namespace.")
            existing[nid] = node
        merged["nodes"].extend(nodes)
        merged["chains"].extend(copy.deepcopy(rig.get("chains", [])))
        merged["bindings"].update(copy.deepcopy(rig.get("bindings", {})))
        merged["drawings"].update(copy.deepcopy(rig.get("drawings", {})))
        if "character" in rig:
            merged.setdefault("characters", []).append(rig["character"])
    # Optional props can declare attach_to so they inherit a character's transform.
    attached = []
    for node in list(merged["nodes"]):
        target_id = node.pop("attach_to", None)
        if not target_id:
            continue
        target = _part_mapping([n for n in merged["nodes"] if n is not node]).get(target_id)
        if target is None:
            raise CharacterError(f"Prop {node.get('id')} attaches to unknown node {target_id!r}")
        merged["nodes"].remove(node)
        target.setdefault("children", []).append(node)
        attached.append(node)
    return merged


def resolve_reference(spec, ref, base):
    """Resolve a character reference from story cast, a JSON path or inline dict."""
    if isinstance(ref, dict) and "format" not in ref and "ref" in ref:
        ref = ref["ref"]
    cast_table = spec.get("characters") if isinstance(spec, dict) else None
    if isinstance(ref, str) and isinstance(cast_table, dict) and ref in cast_table:
        ref = cast_table[ref]
    if isinstance(ref, dict):
        if "format" in ref or "parts" in ref:
            data = copy.deepcopy(ref)
            # Paths inside an inline definition resolve from the storyboard.
            data.setdefault("source_path", None)
            return data, base
        if "path" in ref:
            ref = ref["path"]
        elif "source" in ref:
            ref = ref["source"]
    if not isinstance(ref, str):
        raise CharacterError("Character reference must be a cast name, JSON path or definition")
    path = Path(ref)
    if not path.is_absolute():
        path = (base / path).resolve()
    return path, path.parent


def _character_def(spec, ref, base):
    resolved, char_base = resolve_reference(spec, ref, base)
    if isinstance(resolved, (str, Path)):
        path = Path(resolved).resolve()
        data = _load_json(path)
        data["source_path"] = str(path)
        return data, path.parent, str(path)
    data = resolved
    return data, char_base, data.get("source_path")


def rest_tracks(rig, positions=None):
    """Neutral rest targets for every IK chain, overridden by authored actions."""
    characters = rig.get("characters") or ([rig["character"]] if rig.get("character") else [])
    if not characters:
        return {}
    positions = positions or {}
    roots = {c["root"] for c in characters}
    tracks = {}
    for root in roots:
        tracks[root + ".xy"] = [[0, list(positions.get(root, [0, 0]))]]
        tracks[root + ".scale"] = [[0, [1, 1]]]
        tracks[root + ".angle"] = [[0, 0]]
    for chain in rig.get("chains", []):
        lengths = chain.get("lengths") or [0, 0]
        local = [chain.get("root", [0, 0])[0], chain.get("root", [0, 0])[1] + sum(lengths)]
        parent = next((p.get("id") for p in reversed(chain.get("space", [])) if p.get("id") in roots), None)
        if parent is not None:
            origin = positions.get(parent, [0, 0])
            local = [origin[0] + local[0], origin[1] + local[1]]
        if chain.get("target"):
            tracks[chain["target"]] = [[0, local]]
    return tracks


def resolve_shot_rig(spec, shot, base):
    """Return (rig, meta) for a shot, compiling custom characters if requested.

    Supported, backwards-compatible forms:
      shot["rig"] = path to a custom character JSON
      shot["character"] = cast name/path/inline character
      shot["cast"] = list of cast names/paths/objects with optional namespace, xy, scale
      story["characters"] = reusable cast table
    """
    meta = {"characters": [], "initial_tracks": {}, "expression_events": []}
    rig_spec = shot.get("rig")
    base_rig = None
    base_is_character = False
    if isinstance(rig_spec, str):
        resolved = (base / rig_spec).resolve()
        if resolved.is_file():
            raw = _load_json(resolved)
            if isinstance(raw, dict) and raw.get("format") == FORMAT:
                base_is_character = True
                base_rig = raw
            else:
                base_rig = raw
    elif isinstance(rig_spec, dict):
        base_rig = copy.deepcopy(rig_spec)
        if base_rig.get("format") == FORMAT:
            base_is_character = True
    single = shot.get("character")
    cast = shot.get("cast")
    if base_is_character:
        char_data, char_base, source = base_rig, (base / rig_spec).resolve().parent if isinstance(rig_spec, str) else base, rig_spec if isinstance(rig_spec, str) else None
        if source:
            char_data["source_path"] = str((base / source).resolve())
        namespace = shot.get("character_namespace")
        rig = compile_character(char_data, char_base, namespace=namespace, validate=True)
        meta["characters"].append(rig["character"])
        base_rig = None
    elif single is not None and not cast:
        data, char_base, source = _character_def(spec, single, base)
        namespace = shot.get("character_namespace")
        rig = compile_character(data, char_base, namespace=namespace, validate=True)
        meta["characters"].append(rig["character"])
    elif cast is not None:
        entries = cast if isinstance(cast, list) else [cast]
        if not entries:
            raise CharacterError(f"Shot {shot.get('id')} has an empty cast")
        compiled = []
        for entry in entries:
            if isinstance(entry, str):
                entry = {"character": entry}
            if not isinstance(entry, dict):
                raise CharacterError("Each cast entry must be a cast name, path or object")
            ref = entry.get("character", entry.get("ref", entry.get("source", entry.get("path"))))
            if ref is None:
                raise CharacterError("Cast entry needs `character` (cast name or path)")
            data, char_base, source = _character_def(spec, ref, base)
            namespace = entry.get("namespace") or entry.get("id") or data.get("id")
            if len(entries) == 1 and shot.get("namespace_cast") is False:
                namespace = None
            rig_one = compile_character(data, char_base, namespace=namespace, validate=True)
            compiled.append(rig_one)
            meta["characters"].append(rig_one["character"])
            root = rig_one["character"]["root"]
            initial = {}
            if entry.get("xy") is not None:
                initial[root + ".xy"] = [[0, list(entry["xy"])]]
            if entry.get("scale") is not None:
                scale = entry["scale"]
                initial[root + ".scale"] = [[0, [scale, scale] if _is_number(scale) else list(scale)]]
            if entry.get("angle") is not None:
                initial[root + ".angle"] = [[0, entry["angle"]]]
            if entry.get("expression") is not None:
                meta["expression_events"].append({"frame": 0, "character": namespace, "expression": entry["expression"]})
            meta["initial_tracks"].update(initial)
        rig = compiled[0] if len(compiled) == 1 else merge_rigs({}, compiled)
        if len(compiled) == 1 and isinstance(rig, dict):
            # Keep single cast metadata shape, but merge base rig if supplied.
            pass
        if isinstance(rig_spec, dict):
            rig = merge_rigs(rig_spec, compiled)
            base_rig = None
        elif isinstance(rig_spec, str) and base_rig is not None and not base_is_character:
            rig = merge_rigs(base_rig, compiled)
            base_rig = None
        if len(compiled) == 1:
            # merge_rigs({}, [rig_one]) stores metadata under `characters`; expose `character` too.
            rig["character"] = compiled[0]["character"]
    else:
        return (base_rig if base_rig is not None else {}), meta
    if base_rig is not None:
        rig = merge_rigs(base_rig, [rig]) if not base_is_character else rig
    positions = {}
    if cast is not None:
        entries = cast if isinstance(cast, list) else [cast]
        for entry in entries:
            if isinstance(entry, dict) and entry.get("xy") is not None:
                ns = entry.get("namespace") or entry.get("id") or (entry.get("character") if isinstance(entry.get("character"), str) else None)
                if ns:
                    positions[ns] = list(entry["xy"])
    rest = rest_tracks(rig, positions)
    meta["initial_tracks"] = {**rest, **meta["initial_tracks"]}
    # Initial cast offsets and expressions become ordinary action tracks.
    if shot.get("expression") is not None:
        if isinstance(shot["expression"], dict):
            for name, expression in shot["expression"].items():
                meta["expression_events"].append({"frame": 0, "character": name, "expression": expression})
        else:
            meta["expression_events"].append({"frame": 0, "character": None, "expression": shot["expression"]})
    for event in shot.get("expressions", []) or []:
        if isinstance(event, dict):
            meta["expression_events"].append({"frame": event.get("frame", 0), "character": event.get("character"), "expression": event.get("expression")})
    meta["expression_tracks"] = build_expression_tracks(rig, meta["expression_events"], shot.get("frames", 1))
    # Dialogue mouth names: allow part ids when unambiguous, or character + part.
    resolve_dialogue_mouths(rig, meta["characters"], shot)
    return rig, meta


def build_expression_tracks(rig, events, frames):
    """Compile expression events into hold tracks on existing choice channels."""
    characters = rig.get("characters") or ([rig["character"]] if rig.get("character") else [])
    if not events or not characters:
        return {}
    by_ns = {c["namespace"]: c for c in characters}
    # Default neutral at frame 0 if one exists, so choices start deterministically.
    tracks = {}
    for character in characters:
        neutral = character.get("expression_tracks", {}).get("neutral")
        if neutral:
            for key, value in neutral.items():
                tracks.setdefault(key, [[0, value, "hold"]])
    for event in sorted(events, key=lambda e: e.get("frame", 0)):
        frame = int(event.get("frame", 0))
        if frame < 0 or frame >= frames:
            raise CharacterError(f"Expression frame {frame} is outside the shot")
        wanted = event.get("character")
        candidates = [by_ns[wanted]] if wanted in by_ns else ([] if wanted else characters)
        if wanted and wanted not in by_ns:
            raise CharacterError(f"Expression references unknown character {wanted!r}; cast names: {', '.join(by_ns) or 'none'}")
        expression = event.get("expression")
        matched = False
        for character in candidates:
            mapping = character.get("expression_tracks", {}).get(expression)
            if mapping is None:
                continue
            matched = True
            for key, value in mapping.items():
                track = tracks.setdefault(key, [[0, value, "hold"]])
                if track[-1][0] == frame:
                    track[-1] = [frame, value, "hold"]
                else:
                    track[-1] = [*track[-1][:2], "hold"] if len(track[-1]) == 2 else track[-1]
                    track.append([frame, value, "hold"])
        if not matched and expression not in {name for c in candidates for name in c.get("expression_tracks", {})}:
            available = sorted({name for c in candidates for name in c.get("expression_tracks", {})})
            raise CharacterError(f"Unknown expression {expression!r}; available: {', '.join(available)}")
    return tracks


def resolve_dialogue_mouths(rig, characters, shot):
    lines = shot.get("dialogue") or []
    if not lines or not characters:
        return
    by_ns = {c["namespace"]: c for c in characters}
    for line in lines:
        mouth = line.get("mouth")
        if not mouth:
            continue
        line_character = line.get("character")
        candidates = [by_ns[line_character]] if line_character in by_ns else characters
        known_nodes = set(_part_mapping(rig.get("nodes", [])))
        if mouth in known_nodes:
            continue
        resolved = None
        for character in candidates:
            part = next((p for p, info in character.get("parts", {}).items() if p == mouth or info.get("role") == normalize_role(mouth)), None)
            if part:
                resolved = character["parts"][part]["node"]
                break
        if resolved:
            line["mouth"] = resolved
        else:
            raise CharacterError(f"Dialogue mouth {mouth!r} matches no part in the cast; use a part id or node id.")


# ---------------------------------------------------------------- previews
def _demo_tracks(rig, frames=48):
    """Small neutral-motion test driven only by roles present in the rig."""
    metadata = rig.get("character", {})
    root = metadata.get("root", metadata.get("id"))
    parts = metadata.get("parts", {})
    tracks = {}
    if root:
        tracks[root + ".xy"] = [[0, [0, 0], "smooth"], [frames // 2, [26, -8], "smooth"], [frames - 1, [0, 0]]]
    head = parts.get("head", {}).get("node")
    if head:
        tracks[head + ".angle"] = [[0, 0, "smooth"], [frames // 4, -14, "smooth"], [frames // 2, 8, "smooth"], [3 * frames // 4, -8, "smooth"], [frames - 1, 0]]
    torso = parts.get("torso", {}).get("node")
    if torso:
        tracks[torso + ".angle"] = [[0, 0, "smooth"], [frames // 3, 4, "smooth"], [2 * frames // 3, -3, "smooth"], [frames - 1, 0]]
    for pid in ("upper_arm_near", "upper_arm_far"):
        node = parts.get(pid, {}).get("node")
        if node and not node.endswith("_none"):
            # Only direct nodes with art and no IK aim can be posed by angle.
            node_def = _part_mapping(rig.get("nodes", [])).get(node, {})
            if node_def and not node_def.get("aim"):
                tracks[node + ".angle"] = [[0, 0, "smooth"], [frames // 3, -32, "smooth"], [2 * frames // 3, 28, "smooth"], [frames - 1, 0]]
    expressions = metadata.get("expressions") or {}
    if "happy" in expressions and "neutral" in expressions:
        events = [{"frame": 0, "character": None, "expression": "neutral"}, {"frame": frames // 3, "character": None, "expression": "happy"}, {"frame": 2 * frames // 3, "character": None, "expression": "neutral"}]
        tracks.update(build_expression_tracks({"character": metadata}, events, frames))
    return tracks


def preview_character(character, out_dir, frames=48, render_video=True, base=None):
    """Validate, build a neutral pose and a motion test with the real engine."""
    from pathlib import Path as _Path
    import sys

    scripts = _Path(__file__).resolve().parents[1]
    if str(scripts) not in sys.path:
        sys.path.insert(0, str(scripts))
    import produce

    out = _Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    report = validate_character(character, base)
    (out / "validation.json").write_text(json.dumps(report, indent=2))
    if not report["ok"]:
        raise CharacterError("Character validation failed; see validation.json")
    data, char_base, source = _character_def({}, character, _Path(base or ".").resolve())
    rig = compile_character(data, char_base, validate=True)
    metadata = rig["character"]
    root = metadata["root"]
    # Neutral pose at the canvas centre.
    neutral_tracks = {**rest_tracks(rig, {root: [240, 330]}), root + ".xy": [[0, [240, 330]]]}
    neutral_spec = {
        "title": f"{data.get('name', data.get('id'))} neutral preview",
        "width": 480,
        "height": 480,
        "fps": 24,
        "shots": [{
            "id": "neutral",
            "frames": 1,
            "rig": rig,
            "actions": [{"tracks": neutral_tracks}],
            "background": "#f3e8d8",
        }],
    }
    neutral_dir = out / "neutral"
    if neutral_dir.exists():
        import shutil
        shutil.rmtree(neutral_dir)
    neutral_dir.mkdir()
    project, _ = produce.build(neutral_spec, char_base, neutral_dir, neutral_dir)
    from toonforge.studio.render import frame_markup
    import resvg_py

    (out / "neutral.png").write_bytes(
        resvg_py.svg_to_bytes(svg_string=frame_markup(project, project.scenes[0], 0))
    )
    # Motion test built from ordinary tracks on the same compiled rig.
    tracks = rest_tracks(rig, {root: [240, 330]})
    tracks.update(_demo_tracks(rig, frames))
    tracks[root + ".xy"] = [[0, [240, 330], "smooth"], [frames // 2, [266, 322], "smooth"], [frames - 1, [240, 330]]]
    motion_spec = {
        "title": f"{data.get('name', data.get('id'))} motion preview",
        "width": 480,
        "height": 480,
        "fps": 24,
        "shots": [{
            "id": "motion",
            "frames": frames,
            "rig": rig,
            "actions": [{"tracks": tracks}],
            "background": "#f3e8d8",
        }],
    }
    motion_dir = out / "motion"
    if motion_dir.exists():
        import shutil
        shutil.rmtree(motion_dir)
    motion_dir.mkdir()
    project2, _ = produce.build(motion_spec, char_base, motion_dir, motion_dir)
    from PIL import Image
    from io import BytesIO

    picks = sorted({0, frames // 4, frames // 2, 3 * frames // 4, frames - 1})
    tiles = []
    for f in picks:
        png = resvg_py.svg_to_bytes(svg_string=frame_markup(project2, project2.scenes[0], f))
        tiles.append(Image.open(BytesIO(png)).convert("RGB"))
    tile_w, tile_h = tiles[0].size
    sheet = Image.new("RGB", (tile_w * 2, tile_h * ((len(tiles) + 1) // 2)), "#ffffff")
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % 2) * tile_w, (i // 2) * tile_h))
    sheet.save(out / "motion-sheet.png")
    if render_video:
        from toonforge.studio.render import export_video

        export_video(project2, out / "motion.mp4")
    return {"ok": True, "out": str(out), "neutral": str(out / "neutral.png"), "sheet": str(out / "motion-sheet.png"), "character": metadata["id"], "source_hash": metadata["source_hash"]}
