"""Check physical pixels against the package's native grid and masks."""

import io
import struct
from collections import Counter

from PIL import Image, ImageChops, ImageDraw

from art_manifest import digest, require
from art_sheets import plot_rect, png, scaled


def png_bytes(image):
    output = io.BytesIO()
    png(image, output)
    return output.getvalue()


def difference(left, right):
    return ImageChops.difference(left, right).getbbox(alpha_only=False)


def changed_pixels(left, right):
    channels = ImageChops.difference(left, right).split()
    mask = channels[0]
    for channel in channels[1:]:
        mask = ImageChops.lighter(mask, channel)
    return mask.point([0] + [255] * 255)


def file_image(raw, expected=None, *, mask=False):
    with Image.open(io.BytesIO(raw)) as source:
        require(source.format == "PNG" and not source.is_animated and source.get_format_mimetype() != "image/apng",
                "Expected a static PNG")
        require(expected is None or source.size == tuple(expected),
                f"Canvas differs: expected {expected}, got {source.size}")
        require(source.width * source.height <= 4096**2, "PNG exceeds the local decode limit")
        depth, color = struct.unpack_from("BB", raw, 24)
        info = {
            "size": list(source.size), "mode": source.mode, "bit_depth": depth, "color_type": color,
            "has_alpha": "A" in source.getbands() or "transparency" in source.info,
            "chunks": sorted(source.info.keys()),
        }
        for key in ("srgb", "gamma", "dpi", "aspect"):
            if key in source.info:
                value = source.info[key]
                info[key] = list(value) if isinstance(value, tuple) else value
        for key in ("icc_profile", "exif"):
            if key in source.info:
                info[f"{key}_sha256"] = digest(source.info[key])
        require(depth <= 8, "PNG would lose precision on conversion to RGBA8")
        source.verify()
    with Image.open(io.BytesIO(raw)) as source:
        image = source.convert("RGBA")
    if not mask:
        return image, info
    red, green, blue, alpha = image.split()
    require(alpha.getextrema() == (255, 255) and red.tobytes() == green.tobytes() == blue.tobytes()
            and not any(red.histogram()[1:255]), "Expected an opaque binary grayscale mask")
    return red


def exact_native(image, scale):
    native = image.resize((image.width // scale, image.height // scale), Image.Resampling.NEAREST)
    return native, changed_pixels(image, scaled(native, scale))


def pixel_data(image):
    return image.get_flattened_data() if hasattr(image, "get_flattened_data") else image.getdata()


def edge_phases(image, scale):
    phases = []
    for width, height, horizontal in ((image.width, image.height, True), (image.height, image.width, False)):
        if width < 2:
            phases.append({})
            continue
        left = image.crop((0, 0, image.width - int(horizontal), image.height - int(not horizontal)))
        right = image.crop((int(horizontal), int(not horizontal), image.width, image.height))
        transitions = changed_pixels(left, right)
        histogram = Counter()
        for i in range(width - 1):
            line = transitions.crop((i, 0, i + 1, height) if horizontal else (0, i, height, i + 1))
            if line.getbbox():
                histogram[str((i + 1) % scale)] += 1
        phases.append(dict(sorted(histogram.items())))
    return phases


def recover(image, scale, mask, policy):
    native, mismatches = exact_native(image, scale)
    report = {"scale": scale, "nonuniform_blocks": 0, "round_trip_exact": not mismatches.getbbox(),
              "repaired": [], "unresolved": [], "max_channel_error": 0, "physical_pixels_changed": 0}
    if report["round_trip_exact"]:
        return native, report
    report["edge_transition_phases_xy"] = edge_phases(image, scale)
    # A native cell is suspect if any of its physical pixels differ from its re-expanded sample.
    suspect = mismatches.resize(native.size, Image.Resampling.BOX).point([0] + [255] * 255)
    # BOX on a binary 0/255 mask can round a single mismatch to zero at large S.
    if scale >= 23:
        for y in range(native.height):
            for x in range(native.width):
                if mismatches.crop((x * scale, y * scale, (x + 1) * scale, (y + 1) * scale)).getbbox():
                    suspect.putpixel((x, y), 255)
    delta = policy.get("max_channel_delta", 0)
    limit = policy.get("max_blocks", 0)
    for i, nonuniform in enumerate(pixel_data(suspect)):
        if not nonuniform:
            continue
        x, y = i % native.width, i // native.width
        report["nonuniform_blocks"] += 1
        if not delta or not mask.getpixel((x, y)):
            if len(report["unresolved"]) < 32:
                report["unresolved"].append([x, y])
            continue
        rect = (x * scale, y * scale, (x + 1) * scale, (y + 1) * scale)
        counts = Counter(pixel_data(image.crop(rect)))
        color, count = counts.most_common(1)[0]
        error = max(abs(a - b) for pixel in counts for a, b in zip(color, pixel))
        changed = scale * scale - count
        if (color[3] != 255 or any(pixel[3] != 255 for pixel in counts) or error > delta
                or 20 * changed > scale * scale or len(report["repaired"]) >= limit):
            if len(report["unresolved"]) < 32:
                report["unresolved"].append([x, y])
            continue
        native.putpixel((x, y), color)
        report["repaired"].append({"xy": [x, y], "rgba": list(color), "pixels_changed": changed,
                                   "original_rgba_counts": [[list(pixel), n] for pixel, n in sorted(counts.items())]})
        report["max_channel_error"] = max(report["max_channel_error"], error)
        report["physical_pixels_changed"] += changed
    return native, report


def alpha_shape(image):
    return image.getchannel("A").point([0] + [255] * 255)


def raster_report(native, base, asset, palette, rules):
    alpha = native.getchannel("A")
    histogram = alpha.histogram()
    bounds = alpha.getbbox()
    policy = asset["raster"]["alpha"]
    materials = asset["raster"]["materials"]
    colors = {p[:3] for p in pixel_data(native) if p[3]}
    entries = {value.lower() for material in materials for value in palette[material]["ramp"]}
    outside = sorted("#%02x%02x%02x" % color for color in colors
                     if "#%02x%02x%02x" % color not in entries)
    total = native.width * native.height
    occupied = total - histogram[0]
    metrics = {"bounds": list(bounds) if bounds else None, "occupied_texels": occupied, "native": list(native.size),
               "transparent_texels": histogram[0], "partial_alpha_texels": sum(histogram[1:255]),
               "distinct_visible_rgb": len(colors), "unlisted_colors": len(outside),
               "unlisted_rgb_sample": outside[:24]}
    errors, flags = [], []
    if not occupied:
        errors.append("empty-slot")
    if policy == "opaque" and occupied != total or policy in ("binary", "opaque") and metrics["partial_alpha_texels"]:
        errors.append(f"alpha-{policy}")
    if asset["raster"].get("lock_source_silhouette") and difference(alpha_shape(native), alpha_shape(base)):
        errors.append("locked-silhouette-changed")
    if bounds:
        margins = [bounds[0], bounds[1], native.width - bounds[2], native.height - bounds[3]]
        metrics["clear_edge_texels"] = margins
        if min(margins) < rules.get("clear_border", 0):
            errors.append("required-clear-border")
        if not min(margins) and asset["kind"] == "item":
            flags.append("icon-touches-slot-edge")
    if occupied < rules.get("min_occupied", 0):
        errors.append("minimum-occupancy")
    if rules.get("expected_bounds") and list(bounds or ()) != rules["expected_bounds"]:
        errors.append("expected-occupancy-bounds")
    if outside:
        (errors if rules.get("strict_palette") else flags).append("colors-outside-material-ramps")
    # Large fully opaque backgrounds are suspicious for binary sprites. A paired
    # checker pattern in all corners also leaves a machine-observable signal.
    if occupied == total and policy != "opaque" and asset["kind"] in ("item", "vfx"):
        flags.append("sprite-has-no-transparent-background")
        if native.width >= 4 and native.height >= 4:
            corners = [pixel_data(native.crop((x, y, x + 2, y + 2)))
                       for x in (0, native.width - 2) for y in (0, native.height - 2)]
            checker = [tuple(p) for p in corners]
            if all(a == d and b == c and a != b and {a, b} == set(checker[0])
                   for a, b, c, d in checker):
                errors.append("opaque-checkerboard-corners")
    if asset["kind"] == "vfx":
        metrics["frame_occupancy"] = [
            sum(alpha.crop(frame["rect"]).histogram()[1:]) for frame in asset["vfx"]["frames"]
        ]
        if any(count == 0 for count in metrics["frame_occupancy"]):
            errors.append("empty-vfx-frame")
    return metrics, errors, flags


def contact(path, rows, factor):
    gap, title = 8, 18
    rows = [(label, scaled(image.convert("RGBA"), factor)) for label, image in rows]
    width = max(max(image.width, len(label) * 7) for label, image in rows) + gap * 2
    height = gap + sum(image.height + title + gap for _, image in rows)
    sheet = Image.new("RGB", (width, height), "#22272e")
    draw = ImageDraw.Draw(sheet)
    y = gap
    for label, image in rows:
        draw.text((gap, y), label, fill="white")
        y += title
        step = max(4, factor)
        for x in range(0, image.width, step):
            for dy in range(0, image.height, step):
                color = "#909aa1" if (x // step + dy // step) % 2 else "#434e55"
                plot_rect(draw, (gap + x, y + dy, gap + min(x + step, image.width),
                                 y + min(dy + step, image.height)), fill=color)
        sheet.paste(image, (gap, y), image)
        y += image.height + gap
    png(sheet, path)
