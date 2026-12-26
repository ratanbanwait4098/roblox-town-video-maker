"""True 3D perspective mesh renderer for Roblox-style towns and characters."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw

# 6 faces of a unit box (indices into 8 vertices)
BOX_FACES = (
    (0, 1, 2, 3),  # back  (-z)
    (4, 5, 6, 7),  # front (+z)
    (0, 4, 7, 3),  # left  (-x)
    (1, 5, 6, 2),  # right (+x)
    (3, 2, 6, 7),  # top   (+y)
    (0, 1, 5, 4),  # bottom(-y)
)


@dataclass
class Face3D:
    """A 3D quad face in world space with base color."""

    verts: np.ndarray  # shape (4, 3)
    color: tuple[int, int, int]
    outline: bool = True


def _rot_x(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]], dtype=np.float32)


def _rot_y(a: float) -> np.ndarray:
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]], dtype=np.float32)


def make_box(
    center: tuple[float, float, float],
    size: tuple[float, float, float],
    color: tuple[int, int, int],
    rot_xyz: tuple[float, float, float] = (0.0, 0.0, 0.0),
    pivot_offset: tuple[float, float, float] = (0.0, 0.0, 0.0),
    outline: bool = True,
) -> list[Face3D]:
    """Create 6 3D faces for an oriented 3D cuboid."""
    hx, hy, hz = size[0] * 0.5, size[1] * 0.5, size[2] * 0.5
    local = np.array(
        [
            [-hx, -hy, -hz],
            [hx, -hy, -hz],
            [hx, hy, -hz],
            [-hx, hy, -hz],
            [-hx, -hy, hz],
            [hx, -hy, hz],
            [hx, hy, hz],
            [-hx, hy, hz],
        ],
        dtype=np.float32,
    )
    po = np.array(pivot_offset, dtype=np.float32)
    local = local - po
    rx, ry, rz = rot_xyz
    if rx != 0.0:
        local = local @ _rot_x(rx).T
    if ry != 0.0:
        local = local @ _rot_y(ry).T
    local = local + po + np.array(center, dtype=np.float32)

    return [Face3D(verts=local[list(f)], color=color, outline=outline) for f in BOX_FACES]


def add_3d_character(
    faces: list[Face3D],
    pos: tuple[float, float, float],
    yaw: float,
    phase: float,
    action: str,
    shirt_color: tuple[int, int, int],
    skin_color: tuple[int, int, int] = (250, 215, 130),
    pants_color: tuple[int, int, int] = (45, 78, 155),
    hair_color: tuple[int, int, int] | None = (75, 42, 24),
    stripe_color: tuple[int, int, int] | None = None,
) -> None:
    """Append an articulated 3D Roblox-style R6 avatar to `faces`."""
    px, py, pz = pos
    jump_y = abs(math.sin(phase * 2.0)) * 0.85 if action == "jump" else 0.0
    base_y = py + jump_y

    leg_swing = math.sin(phase * 4.0) * 0.55 if action == "walk" else 0.0
    r_arm_rot = (-2.3 + math.sin(phase * 6.0) * 0.45) if action == "wave" else (-leg_swing * 0.75)
    l_arm_rot = leg_swing * 0.75

    local_faces: list[Face3D] = []
    # R6 Legs (touching, with dark shoes at bottom)
    for lx, lrot in ((-0.28, leg_swing), (0.28, -leg_swing)):
        local_faces.extend(make_box((lx, 0.62, 0.0), (0.50, 0.96, 0.54), pants_color, rot_xyz=(lrot, 0.0, 0.0), pivot_offset=(0.0, 0.52, 0.0)))
        local_faces.extend(make_box((lx, 0.12, 0.03), (0.52, 0.22, 0.60), (35, 35, 42), rot_xyz=(lrot, 0.0, 0.0), pivot_offset=(0.0, 1.02, 0.0)))

    # R6 Torso (1.12 wide x 1.15 tall x 0.58 deep)
    local_faces.extend(make_box((0.0, 1.72, 0.0), (1.12, 1.15, 0.58), shirt_color))
    if stripe_color:
        local_faces.extend(make_box((0.0, 1.82, 0.0), (1.14, 0.22, 0.60), stripe_color, outline=False))
        local_faces.extend(make_box((0.0, 1.46, 0.0), (1.14, 0.20, 0.60), stripe_color, outline=False))

    # R6 Arms: upper sleeve (shirt_color) + lower forearm/hand (skin_color)
    for ax, arot in ((-0.80, l_arm_rot), (0.80, r_arm_rot)):
        local_faces.extend(make_box((ax, 1.92, 0.0), (0.46, 0.66, 0.50), shirt_color, rot_xyz=(arot, 0.0, 0.0), pivot_offset=(0.0, 0.30, 0.0)))
        local_faces.extend(make_box((ax, 1.40, 0.0), (0.44, 0.42, 0.48), skin_color, rot_xyz=(arot, 0.0, 0.0), pivot_offset=(0.0, 0.82, 0.0)))

    # Classic Roblox rounded-top/bottom R6 Head
    local_faces.extend(make_box((0.0, 2.74, 0.0), (0.80, 0.72, 0.80), skin_color))
    local_faces.extend(make_box((0.0, 3.12, 0.0), (0.68, 0.12, 0.68), skin_color, outline=False))
    local_faces.extend(make_box((0.0, 2.35, 0.0), (0.64, 0.10, 0.64), skin_color, outline=False))

    # Expressive Roblox face on +z front: white sclera + dark pupils + smile
    for ex in (-0.17, 0.17):
        local_faces.extend(make_box((ex, 2.80, 0.405), (0.14, 0.18, 0.02), (248, 248, 252), outline=False))
        local_faces.extend(make_box((ex, 2.80, 0.418), (0.08, 0.12, 0.02), (20, 20, 25), outline=False))
    local_faces.extend(make_box((0.0, 2.57, 0.408), (0.26, 0.07, 0.02), (30, 25, 25), outline=False))

    # 3D Layered Roblox Hair (top + back + side bangs)
    if hair_color is not None:
        local_faces.extend(make_box((0.0, 3.22, -0.02), (0.86, 0.24, 0.86), hair_color))
        local_faces.extend(make_box((0.0, 2.86, -0.40), (0.84, 0.64, 0.14), hair_color))
        local_faces.extend(make_box((-0.24, 3.10, 0.36), (0.36, 0.16, 0.18), hair_color))
        local_faces.extend(make_box((0.20, 3.08, 0.36), (0.38, 0.18, 0.18), hair_color))

    ry = _rot_y(yaw).T
    offset = np.array([px, base_y, pz], dtype=np.float32)
    for f in local_faces:
        faces.append(Face3D(verts=(f.verts @ ry) + offset, color=f.color, outline=f.outline))


def render_3d_scene(
    faces: list[Face3D],
    cam_pos: tuple[float, float, float],
    cam_yaw: float,
    cam_pitch: float,
    fov_deg: float,
    img: Image.Image,
    sun_dir: tuple[float, float, float] = (0.45, 0.8, 0.4),
) -> Image.Image:
    """Project and rasterize all 3D faces onto `img` with perspective & lighting."""
    w, h = img.size
    draw = ImageDraw.Draw(img)

    cp = np.array(cam_pos, dtype=np.float32)
    rot = (_rot_x(cam_pitch) @ _rot_y(cam_yaw)).T

    sun = np.array(sun_dir, dtype=np.float32)
    sun /= max(1e-6, float(np.linalg.norm(sun)))

    focal = (h * 0.5) / math.tan(math.radians(fov_deg * 0.5))
    cx_img, cy_img = w * 0.5, h * 0.5

    projected: list[tuple[float, list[tuple[float, float]], tuple[int, int, int], bool]] = []

    for f in faces:
        # Transform to camera space (camera looks down +Z)
        cam_v = (f.verts - cp) @ rot
        if np.any(cam_v[:, 2] <= 0.35):
            continue

        # Face normal & directional lighting in world space
        v0, v1, v2 = f.verts[0], f.verts[1], f.verts[2]
        normal = np.cross(v1 - v0, v2 - v0)
        n_len = float(np.linalg.norm(normal))
        if n_len < 1e-6:
            continue
        normal /= n_len
        # Two-sided diffuse + ambient
        light = 0.52 + 0.48 * abs(float(np.dot(normal, sun)))
        shaded = (
            max(0, min(255, int(f.color[0] * light))),
            max(0, min(255, int(f.color[1] * light))),
            max(0, min(255, int(f.color[2] * light))),
        )

        # Perspective projection
        zs = cam_v[:, 2]
        xs = cx_img + (cam_v[:, 0] / zs) * focal
        ys = cy_img - (cam_v[:, 1] / zs) * focal

        if np.max(xs) < -50 or np.min(xs) > w + 50 or np.max(ys) < -50 or np.min(ys) > h + 50:
            continue

        depth = float(np.mean(zs))
        pts = [(float(xs[i]), float(ys[i])) for i in range(4)]
        projected.append((depth, pts, shaded, f.outline))

    # Painter's algorithm: draw farthest faces first
    projected.sort(key=lambda item: item[0], reverse=True)

    for _, pts, col, has_outline in projected:
        out_col = (
            max(0, int(col[0] * 0.45)),
            max(0, int(col[1] * 0.45)),
            max(0, int(col[2] * 0.45)),
        ) if has_outline else None
        draw.polygon(pts, fill=col, outline=out_col)

    return img
