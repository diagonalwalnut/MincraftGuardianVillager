#!/usr/bin/env python3
"""Regenerates the guard texture (64x64, vanilla-villager UV layout) and both pack icons. Requires Pillow."""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN, SKIN_D = (196, 146, 108), (166, 118, 86)
NOSE, NOSE_D = (176, 124, 92), (146, 100, 72)
BROW = (84, 58, 42)
ROBE, ROBE_D = (112, 82, 54), (88, 62, 40)
NAVY, NAVY_D = (46, 66, 108), (34, 50, 84)
GOLD, LEATHER = (212, 172, 48), (70, 46, 28)
IRON, IRON_D = (170, 174, 180), (128, 132, 140)
PANTS, BOOT = (70, 50, 34), (40, 32, 28)


def box(d, u, v, w, h, dp, color, shade=None):
    """Paint all six faces of a Minecraft box net starting at (u, v). Returns face rects."""
    faces = {
        "top": (u + dp, v, w, dp), "bottom": (u + dp + w, v, w, dp),
        "right": (u, v + dp, dp, h), "front": (u + dp, v + dp, w, h),
        "left": (u + dp + w, v + dp, dp, h), "back": (u + 2 * dp + w, v + dp, w, h),
    }
    for name, (x, y, fw, fh) in faces.items():
        c = shade if (shade and name in ("bottom", "left", "back", "right")) else color
        d.rectangle([x, y, x + fw - 1, y + fh - 1], fill=c)
    return faces


def rect(d, x, y, w, h, c):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)


def main():
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Head 8x10x8 at (0,0): bald villager head, heavy unibrow, green eyes. Front face = (8,8)-(15,17).
    box(d, 0, 0, 8, 10, 8, SKIN, SKIN_D)
    rect(d, 8, 0, 8, 8, SKIN_D)                      # top
    rect(d, 8, 11, 8, 1, BROW); rect(d, 8, 10, 8, 1, SKIN)  # brow row (unibrow)
    rect(d, 9, 12, 2, 2, (240, 240, 240)); rect(d, 13, 12, 2, 2, (240, 240, 240))
    rect(d, 10, 12, 1, 2, (50, 130, 70)); rect(d, 13, 12, 1, 2, (50, 130, 70))
    rect(d, 8, 9, 3, 1, BROW); rect(d, 13, 9, 3, 1, BROW)
    rect(d, 11, 16, 2, 1, (128, 84, 66))             # mouth line

    # Nose 2x4x2 at (24,0)
    box(d, 24, 0, 2, 4, 2, NOSE, NOSE_D)

    # Body 8x12x6 at (16,20): robe base. Front face = (22,26)-(29,37).
    box(d, 16, 20, 8, 12, 6, ROBE, ROBE_D)
    # Robe overlay 8x18x6 at (0,38): front face = (6,44)-(13,61). Guard tabard in navy with gold trim.
    box(d, 0, 38, 8, 18, 6, ROBE, ROBE_D)
    rect(d, 6, 44, 8, 18, ROBE)
    rect(d, 8, 44, 4, 18, NAVY)                       # tabard front panel
    rect(d, 8, 44, 1, 18, GOLD); rect(d, 11, 44, 1, 18, GOLD)
    rect(d, 9, 49, 2, 3, GOLD)                        # emblem
    rect(d, 6, 53, 8, 2, LEATHER); rect(d, 9, 53, 2, 2, GOLD)   # belt + buckle
    rect(d, 20, 44, 8, 18, ROBE_D)                    # back
    rect(d, 22, 44, 4, 18, NAVY_D); rect(d, 20, 53, 8, 2, LEATHER)
    rect(d, 6, 44, 8, 1, IRON)                        # collar trim front
    rect(d, 0, 44, 6, 2, IRON_D); rect(d, 14, 44, 6, 2, IRON_D)  # shoulder band on sides

    # Arms 4x12x4 at (40,46): robe sleeves, iron shoulder cap, skin hands
    box(d, 40, 46, 4, 12, 4, ROBE, ROBE_D)
    for x in (44, 48, 52, 40):
        rect(d, x, 50, 4, 2, IRON if x in (44,) else IRON_D)  # shoulder cap band
    for x, dp in ((44, 4), (52, 4), (48, 4), (40, 4)):
        rect(d, x, 59, 4, 3, SKIN)                    # hands

    # Legs 4x12x4 at (0,22): dark pants, boots
    box(d, 0, 22, 4, 12, 4, PANTS, ROBE_D)
    for x in (0, 4, 8, 12):
        rect(d, x, 32, 4, 2 if x in (4, 12) else 2, BOOT)
    rect(d, 4, 26, 4, 8, PANTS)
    rect(d, 4, 32, 4, 2, BOOT)

    im.save(os.path.join(ROOT, "RP/textures/entity/guard_villager/guard_villager.png"))

    # Pack icons: the guard's face on a navy field
    icon = Image.new("RGBA", (64, 64), NAVY)
    face = im.crop((8, 8, 16, 18)).resize((40, 50), Image.NEAREST)
    nose = im.crop((26, 2, 28, 6)).resize((10, 20), Image.NEAREST)
    icon.paste(face, (12, 8), face)
    icon.paste(nose, (27, 34), nose)
    icon = icon.resize((256, 256), Image.NEAREST)
    for pack in ("BP", "RP"):
        icon.convert("RGB").save(os.path.join(ROOT, pack, "pack_icon.png"))


if __name__ == "__main__":
    main()
