"""Triangular cage deformation for editable vector anchor points and controls."""

from toonforge.studio.inbetween import TOKEN


def weights(p, a, b, c):
    x, y = p
    ax, ay = a
    bx, by = b
    cx, cy = c
    area = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(area) < 1e-8:
        raise ValueError("Degenerate rest triangle")
    u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / area
    v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / area
    return u, v, 1 - u - v


def warp(path, cage, values):
    vertices = cage["vertices"]
    moved = [
        (x + dx, y + dy)
        for x, y, track in vertices
        for dx, dy in [values[track] if track else (0, 0)]
    ]
    faces = cage["triangles"]
    if any(
        len(face) != 3 or any(i < 0 or i >= len(vertices) for i in face)
        for face in faces
    ):
        raise ValueError("A mesh face needs three valid vertex indices")
    parts = TOKEN.findall(path)
    index = 0
    while index < len(parts):
        if parts[index].isalpha():
            if parts[index] not in "MLQCZ":
                raise ValueError("Use absolute M/L/Q/C/Z paths for meshes")
            index += 1
            continue
        point = list(map(float, parts[index : index + 2]))
        for face in faces:
            w = weights(point, *(vertices[i][:2] for i in face))
            if min(w) >= -1e-7:
                parts[index : index + 2] = [
                    f"{sum(w[k] * moved[i][axis] for k, i in enumerate(face)):.5f}"
                    for axis in (0, 1)
                ]
                break
        index += 2
    return " ".join(parts)
