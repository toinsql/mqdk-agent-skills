"""Original native-grid artwork for the Vale do Junco calibration mod."""

from PIL import Image, ImageDraw


def sprite(rows, palette, size=(16, 16)):
    """Render rows drawn at the export size. Missing trailing cells are transparent."""
    width, height = size
    if len(rows) > height or any(len(row) > width for row in rows):
        raise ValueError(f"Pixel master exceeds {width} × {height}")
    image = Image.new("RGBA", size)
    for y, row in enumerate(rows):
        for x, key in enumerate(row):
            if key != ".":
                image.putpixel((x, y), palette[key])
    return image


def colors(keys, swatches):
    return {role: (*bytes.fromhex(rgb), 255) for role, rgb in zip(keys, swatches.split(), strict=True)}


# Bronze ranges from plum-brown occlusion to amber edge glints. The ash handle has its own ramp.
METAL = colors("dkmsahlw", "3d282a 64392d 925139 b96e3e d78b50 e8a762 f8cb82 ffe0a3")
WOOD = colors("brouv", "332821 65472d 88613a a47a46 be9457")

TOOLS = {
    "bronze_pickaxe": (
        "", "", "......kkkmk", ".....kaahlak.b", "......mmlahkru", ".........mskoam",
        ".........burmhal", "........bvo.msak", ".......bur..ksak", "......bub...kmam",
        ".....bvr....kmhk", "....bur......kk", "...bub", "..bvr", "..rb",
    ),
    "bronze_axe": (
        "", ".........kk", "........klwk", ".......klhak", "......klhaamdk",
        "......khasskorb", ".......kmmdksab", "........burksak", ".......bur..kk",
        "......bur", ".....bvr", "....bur", "...bub", "..bur", "..rb", "",
    ),
    "bronze_shovel": (
        "", "", "...........kk", "..........klhkd", ".........khwask", "........khahsmk",
        "........ksahsm", ".........masm", "........burk", ".......bvr", "......bur",
        ".....bub", "...burv", "..bvr", "..rb",
    ),
    "bronze_hoe": (
        "", "", "......kkkk", ".....klhhmk", "......mmhaakr", "........mkahkb",
        ".........rumsd", "........burkk", ".......bvr", "......bub", ".....bur",
        "....bvr", "...bub", "..bur", "..rb",
    ),
    "bronze_sword": (
        "..............kd", ".............klk", "............klak", "...........klak",
        "..........khask", ".........khask", "..bb....kahsm", "..bvr..kahsm",
        "...borrhask", "...burmask", "....buomk", "...bvooum", "..bur.roub",
        ".bvb...rrbb", "bur......bb", "br",
    ),
}


OBJECTS = {
    "silt_bronze": (
        "", "", "..........kkd", ".......kkkahk", "....kkkmaaahlk", ".kkkmshaahhhlak.",
        "khahmaaahlhlaamk", "khmasmaahlhaamkd", "ksamhaahhaamsmkd", "ksmmlaahamsmkkd",
        "kmsmmshsmmkkdd", ".kmsmmskkdd", "..kmskkdd", "...kdd", "", "",
    ),
    "reed_seeds": (
        "", "", "", "..........k", ".....k...kak", "....khk..ksk", "....kam...m",
        "....sm..k..", "..k....kah...k", ".khk...ksa..ksk", ".kam...km...kah",
        "..m.........sm", ".....kam", ".....ksk", "......m",
    ),
    "reed_head": (
        "", "............kk", "..........kkaak", ".........klhasm", "........klhsmk",
        ".......klaham", ".......khasm", "........mms", "......gsG",
        ".GG..ggg", "..GggGL", "...LlgG", "....Gg", "...Gg", "..GL", "...G",
    ),
    "pressed_pulp": (
        "", "", "", "........ggG", ".....gGgLLlG", "....GgLlLgglG", "..GgLLlghlLlGG",
        ".GgLghgllahGggG", ".GLllglhaLGglgG", ".GGggLlgLLggGgG", "..GGggLGgglGgG",
        "...GgGGggGGgG", ".....GGGGgG", "", "", "",
    ),
    "reed_cake": (
        "", "", "........sss", ".....ssshaass", "...sshlaaaahls", "..shlaahsaahask",
        ".slaasahhaasmamk", ".shaaahssaaahsmk", ".kmaahsaaahammsk", ".kmshsmmmmamsmsk",
        "..kkmssamsmsmkk", "...kkmsmssmkkk", ".....kkkkkkd", "", "", "",
    ),
    "reed_strider": (
        "", "...........GG", "..........GihG", ".........GiagmG", ".........GgasmG",
        "........GgLamkG", ".......GihmskG", "......GgamsGG", "....GGGGkkG",
        "...GihkG", "...GiaGmG", "..GgLamG", ".GihasG", ".GgmsG", "..GGG",
    ),
    "waymark": (
        "", "", "....kkkkkkk", "...klhhaaamkd", "..klhhhaaaamkd", "..khaahdaaaakd",
        "..khaaddkaaskd", "..khaadmdkaskd", "..khsmsdsaaskd", "..khsasdsaamkd",
        "..kmahsdsaamkd", "..kmsmsssmlakd", "...kkssmmakdd", "....ddkkkddd", "", "",
    ),
    "trail_dough": (
        "", "", "", "........kks", ".....kkshhak", "....kshwlhasm", "...khwlhahasmk",
        "..khllhasmhasm", "..khlwhaasmmask", "..kahhaaaasasmd", "...kamsmmssmdk",
        "....kssmssddk", "......kkkkk", "", "", "",
    ),
    "camp_ration": (
        "", "", "", "........skd", ".....sskhask", "....shlaaashk", "...shashsaamsk",
        "..khlhaahassmk", "..khaaasahhamsd", "..khasahsammsad", "...kmmsmsamsdk",
        "....ksmamskdd", "......kkkkd", "", "", "",
    ),
}
GRAIN = colors("dkmsahlw", "442d2c 624036 9a5f3b ab7646 d39a56 e4b56b f4d58e ffe1a2")
GREENS = colors("GgLi", "304234 4e6839 789046 a5ae56")
FOOD = colors("dkmsahlw", "57312b 783f2b 9a4e2c b97037 d59145 eab052 f5cc75 ffe2a7")
DOUGH = colors("dkmsahlw", "77523d 946947 ad8052 c2985f d7ae71 e5c184 f0d197 f6dfae")


def item(name):
    if name in TOOLS:
        return sprite(TOOLS[name], METAL | WOOD)
    palette = {"reed_head": GRAIN | GREENS, "reed_seeds": GRAIN, "pressed_pulp": GREENS | GRAIN,
               "reed_cake": FOOD, "reed_strider": METAL | GREENS, "waymark": METAL,
               "trail_dough": DOUGH, "camp_ration": FOOD}.get(name, METAL)
    return sprite(OBJECTS[name], palette)


# Growth uses three hand-drawn stages. Paired ages vary the anatomy by a row of growth.
# The ripe spikelets lean in opposite directions and stand above hanging leaves.
REED_SHORT = ("", "", "", "", "", "", "", "", "", "", "....L....i", "....Lg...Lg",
              ".....G..gG..L", ".....gGgg..Lg", "....gGgGL.gg", ".....GGgGGG")
REED_LEAVES = ("", "", "", "", "", "..i..........L", "...ig......igG", "...LgG.....igG",
               "....LgG...igG", "....gLG..LggG", ".g...igG.gLG..L", "..LggLGG.LG..igG",
               "...gLi.GggG.LgG", "....GgGgLgGLGG", ".....gGGGgGgG", ".....GG.GGGG")
REED_HEADS = ("", "..s........", "..hak......i", "..has...ak.i", "...asm..hskLg",
              "...ms..ahsmGg", "....G..asmLGg", "...gG..mgGLG", "...iG..LG.gG",
              "L..gLG.gG.LG..g", "igg.igGLgGg.Gig", ".iLggGGGLGggigG", "..gLLgLgLGgLGG",
              "...GGgGLgGLGG", ".....gGGGgGgG", ".....GG.GGGG")


def sprout(age):
    if age < 2:
        rows = REED_SHORT
    elif age < 6:
        rows = REED_LEAVES
    else:
        rows = REED_HEADS
    height = (5, 6, 7, 8, 10, 11, 13, 15)[age]
    husk = colors("skmahl", "66674a 525740 78734c 8a824e a29958 c0aa67") if age == 6 else GRAIN
    base = sprite(rows, GREENS | husk)
    _, top, _, bottom = base.getbbox()
    # Remove empty rows through the plant rather than scale or interpolate texels.
    remove = bottom - top - height
    source = base.crop((0, top, 16, bottom))
    upper = min(4, height // 2)
    result = Image.new("RGBA", (16, 16))
    result.paste(source.crop((0, 0, 16, upper)), (0, 16 - height))
    result.paste(source.crop((0, upper + remove, 16, source.height)), (0, 16 - height + upper))
    return result


SILT = (
    "ahhhssshhiaahhlm", "haaaaasmhhaahaam", "aaaahaasmmaaaasm", "asahaaaamsaaaham",
    "saaaaasmhaaaaasm", "saasaasmmssaassm", "msassskmmsmasskk", "kkmmkkdkkkkmkkdk",
    "ahhmaslhaaaklhaa", "ahamskhhaasmsaha", "ahhamkhiaasmsaaa", "aasamsaaaasmsaaa",
    "aassmsaaaaamsasa", "asammssassasmsas", "ssmksmssmskksmss", "kkkdkkmkkkkdkkmk",
)
CLAY = colors("dkmsahli", "433831 584a3e 6c5a4b 7a6958 897764 96816b a58d73 8d7a64")

PRESS_SIDE = (
    "mksaaamsaahmksmm", "kkmssmksaaakmmam", "mksaamksahakmsam", "sksaamkmhahkmsam",
    "aksaamkmhhakmsam", "aksaamksahakmsam", "mksaamksaaakmsam", "mksaamksaaakmsam",
    "mkshamkmsaakmsam", "mkshamkmsaakmsam", "akshamksaaakmsam", "aksaamksaaakmsam",
    "mksaamksahammsmm", "mksaamksahammsmm", "mammmmkmmmmammmm", "mdkmmmdkmmmkkmdk",
)
TIMBER = colors("dkmsahl", "463127 674936 7e5a3e 906747 a27851 b08759 c69b6b")
IRON = colors("IceqEzw", "292527 484142 61585a 817373 a39788 cbc0aa d8b783")
PRESS_JAW = (
    "", "", "...cc....cc", "..cEeqeeeEecc", "..czEEqqqEEec", "..ceqeeeqqeec",
    "..kmsmmmsmmmk", "..kqIIIIIqIck", "..kqIcIIIIcck", "..kceccIcekk", "...ceqeqeeek",
    "....cEeeEek", "", "",
)
PRESS_TOP = (
    "", "...cc.....ccc", "..cEQcccEccqEk", "..cEwlhaaEeeqk", "..cqwlhaqEeeck", "..cqllhaeEqeck",
    "..cEqeeqeEecck", "..ceqIcqqEeckk", "..cEeccqeEeckk", "..cEqqeEeQeckk", "..cEeqeEeEeckk",
    "..cEwlhhaEqeck", "..cEQwahaEecck", "...ceqeeqecck", "....kkckkkkk", "",
)


def press_face(kind):
    shell = sprite(PRESS_SIDE, TIMBER)
    middle = {"front": PRESS_JAW, "top": PRESS_TOP}.get(kind)
    if middle:
        shell.alpha_composite(sprite(middle, TIMBER | IRON | {"Q": IRON["q"]}))
    return shell


def brick():
    return sprite(SILT, CLAY)


FUR = colors("Dsbmhlcwep", "332825 4b3930 604735 7a573a 98704b b48960 cfad82 e1c6a2 272021 a6756c")


def hare():
    canvas = Image.new("RGBA", (64, 32))

    def patch(x, y, rows):
        tile = sprite(rows, FUR, (max(map(len, rows)), len(rows)))
        canvas.alpha_composite(tile, (x, y))

    # Mojmap RabbitModel.createBodyLayer uses 64 × 32 box UVs. Paint the base
    # planes for each part, then carry saddle and pale underside across their joins.
    cubes = [(0, 0, 6, 5, 10), (32, 0, 5, 4, 5), (0, 15, 2, 7, 2), (8, 15, 2, 7, 2),
             (16, 15, 2, 4, 5), (30, 15, 2, 4, 5), (8, 24, 2, 1, 7), (26, 24, 2, 1, 7),
             (52, 0, 2, 5, 1), (58, 0, 2, 5, 1), (52, 6, 3, 3, 2), (32, 9, 1, 1, 1)]
    draw = ImageDraw.Draw(canvas)
    for x, y, w, h, d in cubes:
        faces = [(d, 0, w, d, "h"), (d+w, 0, w, d, "c"), (0, d, d, h, "m"),
                 (d, d, w, h, "h"), (d+w, d, d, h, "m"), (2*d+w, d, w, h, "b")]
        for ox, oy, fw, fh, tone in faces:
            draw.rectangle((x+ox, y+oy, x+ox+fw-1, y+oy+fh-1), fill=FUR[tone])
    patch(10, 0, ("mbsmhh","bbsmhh","bssbmm","msbbmm","mbbbmh","hbmmmh","mbsmhh","mbbmhh","mmbmhl","hmmhll"))
    patch(16, 0, ("ccccwc","cwwwwc","wwccww","wwcccc","cwcccc","cccccw","wcccwc","wwcclc","ccclhl","cllhlh"))
    patch(0, 10, ("sbbbmmmhhh","bbmmbmhhmh","mbmhhmmlhh","mmhhlmlclh","hccclcccll"))
    patch(16, 10, ("hhhmmmbbss","hhmlhmmbbs","lmmhhmhlmb","llchlmhmmm","lclccccchh"))
    patch(10, 10, ("mhhmhh","hhllhh","cclccc","cwccwc","lccccl"))
    patch(26, 10, ("bmsbbb","bmmbbs","mmmbbm","hmmmbm","llhhlh"))
    patch(37, 0, ("mmhmm","mhmhm","hhmml","hmlhh","llhhl"))
    patch(42, 0, ("lhlhl","ccclc","ccccc","clwcc","llcll"))
    patch(32, 5, ("mmhhh","bmhhh","bbhlc","mhlcc"))
    patch(37, 5, ("lhlhl","hemel","lcclc","cwlwc"))
    patch(42, 5, ("hhhmm","hhmmb","clhbb","cclhm"))
    patch(47, 5, ("hmmbm","mhmbb","hhmmm","lmhml"))
    for x in (52, 58):
        patch(x+1, 0, ("bb", "sb", "mp", "hp", "lp", "lh"))
        patch(x+4, 1, ("sb", "bm", "hm", "lm", "lh"))
    patch(54, 6, ("wwc","cwc","ccc","lcl","hhm"))
    patch(32, 10, ("pppD",))
    for x in (0, 8):
        patch(x+2, 17, ("mh","hh","hl","hl","ch","cc","cb"))
    for x in (16, 30):
        patch(x+7, 20, ("hmmbm", "hmhhm", "lclhh", "cllhl"))
    for x in (8, 26):
        patch(x+7, 24, ("ll","hl","ll","ch","lc","cc","cb"))
    return canvas


def press_gui():
    """A vanilla-style container panel with a standalone, pixel-aligned arrow fill."""
    art = Image.new("RGBA", (176, 181))
    d = ImageDraw.Draw(art)
    d.rounded_rectangle((0, 0, 175, 165), radius=3, fill="#c6c6c6", outline="#212121")
    d.line((2, 1, 172, 1), fill="#ffffff")
    d.line((1, 2, 1, 162), fill="#ffffff")
    d.line((174, 3, 174, 163), fill="#555555")
    d.line((3, 164, 173, 164), fill="#555555")
    slots = [(44, 35), (115, 35)] + [(8+col*18, 84+row*18) for col in range(9) for row in range(3)]
    slots += [(8+col*18, 142) for col in range(9)]
    for x, y in slots:
        d.rectangle((x-1, y-1, x+16, y+16), fill="#8b8b8b")
        d.line((x-1, y-1, x+15, y-1), fill="#373737")
        d.line((x-1, y-1, x-1, y+15), fill="#373737")
        d.line((x-1, y+16, x+16, y+16), fill="#ffffff")
        d.line((x+16, y-1, x+16, y+16), fill="#ffffff")
    d.rectangle((112, 32, 133, 53), outline="#9b9b9b")
    arrow = ((0, 6), (17, 6), (17, 1), (26, 7), (26, 8), (17, 14), (17, 9), (0, 9))
    d.polygon([(x+74, y+36) for x, y in arrow], fill="#8b8b8b")
    d.polygon([(x, y+166) for x, y in arrow], fill="#bb7949")
    d.line((0, 172, 16, 172), fill="#e0a566")
    return art


def chaff():
    return sprite(("", "", ".....s", "...hha", "..lhas", "..am", "", ""), GRAIN, (8, 8))
