"""Hand-authored 16 × 16 masters for the visual lab's cast-metal family."""

from PIL import Image

ITEM = (
    "................",
    "................",
    "..........oo....",
    ".......oooaaho..",
    "....oooaahhhho..",
    ".ooofaaahhhahho.",
    "ofhaaaaaaaaahhlo",
    "osfhaaaahlllmmso",
    "osffhallhmmfffso",
    "ossflhhmfffmfook",
    "ossfahmfffssok..",
    ".ossfmmfssokk...",
    "..osfasokk......",
    "...oskk.........",
    "................",
    "................",
)
ITEM_COLORS = {
    "guided": dict(zip("kosfmahl", (
        "#4d3323", "#6c472a", "#885930", "#a46c3c", "#ba7f46", "#ce9955", "#e6b270", "#f9d9a1",
    ))),
    "baseline": dict(zip("kosfmahl", (
        "#927657", "#9c7f60", "#a28463", "#aa8a68", "#b3916e", "#ba9670", "#c39d75", "#c9a37a",
    ))),
}
PANEL = (
    "hhwllhhhhlhhaaaf",
    "hlwlhhaahlllhhhs",
    "lwlhhaamhaahhhfs",
    "lhhaahmmhahaaams",
    "lhhaafmmhhaaamfs",
    "lhaaafmahhhaamfs",
    "haaaafmahhaamafs",
    "hahhaamaaamhaafs",
    "ahhhaamaffmhaafs",
    "ahhaaamffmahhaas",
    "ahaaamafmaaahmfs",
    "haammammaaaammfs",
    "haammaaammmaamfs",
    "hammmaaammmaafok",
    "ammmaaamffmfffok",
    "mffsfffossffssok",
)
PANEL_COLORS = dict(zip("kosfmahlw", (
    "#6c4638", "#835442", "#925e45", "#a36c4a", "#b37c52", "#be895b",
    "#c99565", "#d4a570", "#e4b784",
)))
# The recess stays fixed. Only the pane changes between the three light levels.
LENS = (
    "................",
    "................",
    "......rrrd......",
    "....rrddddrd....",
    "...rdllhlmddd...",
    "...dlhhtlmmdd...",
    "..rdlhtttlhmd...",
    "..ddhhttlhmmd...",
    "..ddlhhlhmmmd...",
    "...dhllhmmmdd...",
    "...ddmmmmdddr...",
    "....ddddddrr....",
    "......rrrr......",
    "................",
    "................",
    "................",
)
LENS_COLORS = (
    dict(zip("drlhmt", ("#774936", "#a66c46", "#d99552", "#ba7643", "#9b5a37", "#e8ac68"))),
    dict(zip("drlhmt", ("#774936", "#a66c46", "#efb96e", "#db9452", "#b57342", "#ffd692"))),
    dict(zip("drlhmt", ("#774936", "#a66c46", "#ffd58a", "#efae60", "#c68649", "#fff0b8"))),
)
SPARK = (
    "........",
    "...s....",
    "...a....",
    ".sahaa..",
    "...a....",
    "...s....",
    "........",
    "........",
)


def raster(rows, palette, over=None):
    """Apply one palette to the native swatches. Periods preserve transparency or the underlayer."""
    width, height = len(rows[0]), len(rows)
    if any(len(row) != width for row in rows):
        raise ValueError("the pixel master must be rectangular")
    if over is not None and over.size != (width, height):
        raise ValueError("the pixel master and underlayer must have the same size")
    image = Image.new("RGBA", (width, height)) if over is None else over.copy()
    colors = {key: (*bytes.fromhex(rgb[1:]), 255) for key, rgb in palette.items()}
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                image.putpixel((x, y), colors[key])
    return image


def alloy_sprite(variant):
    return raster(ITEM, ITEM_COLORS[variant])


def metal_panel():
    return raster(PANEL, PANEL_COLORS)


def lamp_frames(panel):
    return [raster(LENS, colors, over=panel) for colors in LENS_COLORS]


def glint_sprite():
    return raster(SPARK, {"s": "#ba784e", "a": "#e6ad68", "h": "#ffedba"})

