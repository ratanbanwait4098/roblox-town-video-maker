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
    skin_color: tuple[int, int, int] = (250, 215, 95),
    pants_color: tuple[int, int, int] = (50, 85, 160),
    hat_color: tuple[int, int, int] | None = None,
) -> None:
    """Append an articulated 3D Roblox-style blocky character to `faces`."""
    px, py, pz = pos
    jump_y = abs(math.sin(phase * 2.0)) * 0.85 if action == "jump" else 0.0
    base_y = py + jump_y

    leg_swing = math.sin(phase * 4.0) * 0.55 if action == "walk" else 0.0
    r_arm_rot = (-2.3 + math.sin(phase * 6.0) * 0.45) if action == "wave" else (-leg_swing * 0.8)
    l_arm_rot = leg_swing * 0.8

    # Character parts in local space around (0, 0, 0), rotated by yaw around Y
    local_faces: list[Face3D] = []
    # Legs (height 1.1, pivot at hip y=1.1)
    local_faces.extend(make_box((-0.26, 0.55, 0.0), (0.44, 1.1, 0.48), pants_color, rot_xyz=(leg_swing, 0.0, 0.0), pivot_offset=(0.0, 0.55, 0.0)))
    local_faces.extend(make_box((0.26, 0.55, 0.0), (0.44, 1.1, 0.48), pants_color, rot_xyz=(-leg_swing, 0.0, 0.0), pivot_offset=(0.0, 0.55, 0.0)))
    # Torso (y=1.1..2.3)
    local_faces.extend(make_box((0.0, 1.70, 0.0), (1.0, 1.2, 0.54), shirt_color))
    # Arms (pivot at shoulder y=2.2)
    local_faces.extend(make_box((-0.74, 1.70, 0.0), (0.42, 1.1, 0.44), skin_color, rot_xyz=(l_arm_rot, 0.0, 0.0), pivot_offset=(0.0, 0.50, 0.0)))
    local_faces.extend(make_box((0.74, 1.70, 0.0), (0.42, 1.1, 0.44), skin_color, rot_xyz=(r_arm_rot, 0.0, 0.0), pivot_offset=(0.0, 0.50, 0.0)))
    # Head (y=2.35..3.15)
    local_faces.extend(make_box((0.0, 2.75, 0.0), (0.76, 0.76, 0.76), skin_color))
    # Eyes (small dark 3D blocks on front +z face of head)
    local_faces.extend(make_box((-0.16, 2.80, 0.39), (0.10, 0.14, 0.04), (25, 25, 30), outline=False))
    local_faces.extend(make_box((0.16, 2.80, 0.39), (0.10, 0.14, 0.04), (25, 25, 30), outline=False))
    # Optional 3D hat/cap
    if hat_color is not None:
        local_faces.extend(make_box((0.0, 3.22, 0.0), (0.82, 0.24, 0.82), hat_color))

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
