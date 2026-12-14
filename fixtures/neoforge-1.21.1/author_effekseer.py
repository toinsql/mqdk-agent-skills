"""Write the visual fixture's original two-layer Effekseer project."""

import argparse
import math
from pathlib import Path
from xml.etree import ElementTree as xml


def value(parent, name, data):
    xml.SubElement(parent, name).text = str(data)


def ring(parent, name, radius, frames, color):
    node = xml.SubElement(parent, "Node")
    value(node, "Name", name)
    life = xml.SubElement(xml.SubElement(node, "CommonValues"), "Life")
    for key in ("Center", "Min", "Max"):
        value(life, key, frames)
    drawing = xml.SubElement(node, "DrawingValues")
    value(drawing, "Type", 4)
    geometry = xml.SubElement(drawing, "Ring")
    value(geometry, "VertexCount", 24)
    value(geometry, "CenterRatio_Fixed", 0.65)
    for label, edge in (("Inner", radius * 0.78), ("Outer", radius)):
        value(xml.SubElement(xml.SubElement(geometry, f"{label}_Fixed"), "Location"), "X", edge)
    for label, alpha in (("Inner", 0), ("Center", 210), ("Outer", 0)):
        rgba = xml.SubElement(geometry, f"{label}Color_Fixed")
        for key, component in zip("RGBA", (*color, alpha), strict=True):
            value(rgba, key, component)
    xml.SubElement(node, "Children")


def author(output, radius, frames):
    if not math.isfinite(radius) or not 0.1 <= radius <= 2 or not 12 <= frames <= 120:
        raise ValueError("Use radius 0.1–2 and duration 12–120 frames")
    if output.suffix.lower() != ".efkproj":
        raise ValueError("Expected an .efkproj output")
    project = xml.Element("EffekseerProject")
    root = xml.SubElement(project, "Root")
    value(root, "Name", "Root")
    children = xml.SubElement(root, "Children")
    ring(children, "Copper contact", radius, frames // 2, (255, 187, 112))
    ring(children, "Amber residue", radius * 1.3, frames, (181, 108, 53))
    value(project, "ToolVersion", "1.70e")
    value(project, "Version", 3)
    value(project, "StartFrame", 0)
    value(project, "EndFrame", frames)
    value(project, "IsLoop", "False")
    xml.indent(project)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        xml.ElementTree(project).write(stream, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--radius", type=float, required=True)
    parser.add_argument("--frames", type=int, required=True)
    args = parser.parse_args()
    try:
        author(args.output, args.radius, args.frames)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
