"""Disco ilustrativo de Ceres a partir de relevo e iluminação procedurais."""

from array import array
import base64
import math
import random
import struct
import zlib


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def disk_uri(size=940):
    rng = random.Random(2186)
    half = size / 2
    radius = half - 1.5
    step = 1 / radius
    axis = [(i + 0.5 - half) * step for i in range(size)]
    normals_z = array("f", [-1]) * (size * size)
    height = array("f", [0]) * (size * size)
    ejecta = array("f", [0]) * (size * size)
    spans = []

    for row, sy in enumerate(axis):
        ny = -sy
        edge = math.sqrt(max(0, 1 - ny * ny))
        left = max(0, math.ceil(half - 0.5 - edge * radius))
        right = min(size, math.floor(half - 0.5 + edge * radius) + 1)
        spans.append((left, right))
        for col in range(left, right):
            nx = axis[col]
            nz = math.sqrt(max(0, 1 - nx * nx - ny * ny))
            i = row * size + col
            normals_z[i] = nz
            height[i] = (
                0.0034 * math.sin(11 * nx + 9 * nz + 1.8 * math.sin(7 * ny - 5 * nz))
                * math.cos(10 * ny - 7 * nz)
                + 0.0015 * math.sin(29 * nx + 31 * ny + 10 * nz) * math.cos(29 * ny - 33 * nz)
                + 0.00052 * math.cos(73 * nx - 40 * nz) * math.sin(84 * ny + 61 * nz)
                + 0.00018 * math.sin(161 * nx + 149 * nz) * math.cos(181 * ny + 177 * nz)
            )

    # Ages overlap in drawing order. The prominent basins anchor the composition.
    craters = [
        (-0.50, 0.27, 0.186, 1.0),
        (-0.09, -0.24, 0.152, 0.35),
        (0.45, 0.48, 0.138, 0.22),
        (0.58, -0.18, 0.098, 0.1),
        (-0.31, -0.63, 0.120, 0.2),
        (-0.03, 0.63, 0.094, 0.48),
    ]
    for _ in range(1560):
        nz = rng.uniform(-0.13, 1)
        theta = rng.uniform(0, math.tau)
        rho = math.sqrt(1 - nz * nz)
        angle = 0.008 + 0.11 * rng.random() ** 5.4
        craters.append((rho * math.cos(theta), rho * math.sin(theta), angle, rng.random() ** 4))
    craters.sort(key=lambda crater: -crater[2])

    for cx, cy, angle, fresh in craters:
        cz = math.sqrt(max(0, 1 - cx * cx - cy * cy))
        reach = angle * 1.51
        cutoff = math.cos(reach)
        extent = radius * reach
        px = half - 0.5 + cx * radius
        py = half - 0.5 - cy * radius
        y1 = max(0, math.floor(py - extent))
        y2 = min(size, math.ceil(py + extent) + 1)
        x1 = max(0, math.floor(px - extent))
        x2 = min(size, math.ceil(px + extent) + 1)
        depth = angle * (0.070 + 0.067 * fresh)
        broad = rng.uniform(0.115, 0.23)
        crater_chord = 2 * math.sin(angle / 2)
        for row in range(y1, y2):
            lo, hi = spans[row]
            partial = -cy * axis[row]
            for col in range(max(x1, lo), min(x2, hi)):
                i = row * size + col
                dot = cx * axis[col] + partial + cz * normals_z[i]
                if dot <= cutoff:
                    continue
                d = math.sqrt(max(0, 2 - 2 * dot)) / crater_chord
                rim = math.exp(-((d - 0.98) / broad) ** 2)
                bowl = (1 - d * d) ** 1.2 if d < 1 else 0
                peak = 0.27 * fresh * math.exp(-(d / 0.16) ** 2) if angle > 0.085 else 0
                previous = 1 - 0.54 * max(0, 1 - d * d)
                height[i] = previous * height[i] + depth * (0.27 * rim - bowl + peak)
                ejecta[i] = previous * ejecta[i] + fresh * (0.082 * rim - 0.046 * bowl + 0.18 * peak)

    light_x, light_y, light_z = -0.657, 0.651, 0.38
    palette = [
        (0.00, (15, 29, 42)),
        (0.19, (37, 57, 74)),
        (0.46, (82, 110, 130)),
        (0.72, (146, 169, 179)),
        (1.00, (226, 228, 206)),
    ]
    shades = []
    for level in range(256):
        value = level / 255
        for (lo, c0), (hi, c1) in zip(palette, palette[1:]):
            if value <= hi:
                t = (value - lo) / (hi - lo)
                shades.append(tuple(round(a + (b - a) * t) for a, b in zip(c0, c1)))
                break

    bitmap = bytearray()
    for row, (left, right) in enumerate(spans):
        bitmap.append(0)
        bitmap.extend(b"\0" * (left * 4))
        ny = -axis[row]
        for col in range(left, right):
            i = row * size + col
            nx, nz = axis[col], normals_z[i]
            if (
                left < col < right - 1 and 0 < row < size - 1
                and normals_z[i - size] >= 0 and normals_z[i + size] >= 0
            ):
                h_x = (height[i + 1] - height[i - 1]) / (2 * step)
                h_y = (height[i - size] - height[i + size]) / (2 * step)
                offset = nx * h_x + ny * h_y
                sx = nx - h_x + nx * offset
                sy = ny - h_y + ny * offset
                sz = nz * (1 + offset)
                diffuse = (sx * light_x + sy * light_y + sz * light_z) / math.sqrt(sx * sx + sy * sy + sz * sz)
            else:
                diffuse = nx * light_x + ny * light_y + nz * light_z
            albedo = (
                0.042 * math.sin(17 * nx + 11 * nz) * math.sin(14 * ny - 21 * nz)
                + 0.024 * math.cos(46 * nx + 41 * ny) * math.cos(40 * ny + 20 * nz)
                + ejecta[i]
                + rng.uniform(-0.042, 0.042)
            )
            lit = max(0, diffuse)
            tone = 0.097 + 0.831 * lit ** 0.75 + albedo * (0.35 + 0.65 * lit)
            alpha = min(1, 0.5 + radius * (1 - math.hypot(nx, ny)))
            bitmap.extend((*shades[max(0, min(255, round(255 * tone)))], round(255 * alpha)))
        bitmap.extend(b"\0" * ((size - right) * 4))

    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", struct.pack(">2I5B", size, size, 8, 6, 0, 0, 0))
    data += png_chunk(b"IDAT", zlib.compress(bitmap, 8))
    data += png_chunk(b"IEND", b"")
    return "data:image/png;base64," + base64.b64encode(data).decode("ascii")
