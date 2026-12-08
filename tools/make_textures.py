#!/usr/bin/env python3
"""Regenerates the guard texture (64x64) and both pack icons. Requires Pillow."""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN, SKIN_D = (201, 150, 112), (170, 120, 88)
NOSE = (178, 128, 96)
BLUE, BLUE_D = (52, 74, 120), (38, 55, 92)
GOLD, LEATHER = (201, 162, 39), (92, 62, 38)
GREY, GREY_D = (140, 144, 150), (110, 114, 120)
HAIR = (70, 52, 40)


def box(d, u, v, w, h, dp, color, shade=None):
    """Paint all six faces of a box net starting at (u, v)."""
    faces = {
        "top": (u + dp, v, w, dp), "bottom": (u + dp + w, v, w, dp),
        "right": (u, v + dp, dp, h), "front": (u + dp, v + dp, w, h),
        "left": (u + dp + w, v + dp, dp, h), "back": (u + 2 * dp + w, v + dp, w, h),
    }
    for name, (x, y, fw, fh) in faces.items():
        c = shade if (shade and name in ("bottom", "left", "back")) else color
        d.rectangle([x, y, x + fw - 1, y + fh - 1], fill=c)
    return faces


def main():
    im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # head 8x8x8 at (0,0): skin, hair on top/back/sides, villager face
    f = box(d, 0, 0, 8, 8, 8, SKIN, SKIN_D)
    d.rectangle([8, 0, 15, 7], fill=HAIR)            # top
    d.rectangle([24, 8, 31, 12], fill=HAIR)          # back upper
    d.rectangle([0, 8, 7, 10], fill=HAIR)            # right side
    d.rectangle([16, 8, 23, 10], fill=HAIR)          # left side
    d.rectangle([8, 8, 15, 9], fill=HAIR)            # front hair line
    d.rectangle([9, 11, 10, 12], fill=(255, 255, 255)); d.point((10, 12), fill=(40, 120, 60))
    d.rectangle([13, 11, 14, 12], fill=(255, 255, 255)); d.point((13, 12), fill=(40, 120, 60))
    d.rectangle([9, 10, 14, 10], fill=HAIR)          # unibrow
    # nose 2x4x2 at (48,0)
    box(d, 48, 0, 2, 4, 2, NOSE, SKIN_D)
    # body: tunic under, tabard overlay
    box(d, 16, 16, 8, 12, 4, GREY, GREY_D)
    box(d, 16, 32, 8, 12, 4, BLUE, BLUE_D)
    d.rectangle([20, 42, 27, 43], fill=LEATHER)      # belt (front)
    d.rectangle([23, 42, 24, 43], fill=GOLD)         # buckle
    d.rectangle([32, 42, 39, 43], fill=LEATHER)      # belt (back)
    d.rectangle([22, 36, 25, 41], fill=GOLD)         # chest emblem
    d.rectangle([23, 37, 24, 40], fill=BLUE)
    # arms: skin hands, grey sleeves, blue shoulder cuffs
    box(d, 40, 16, 4, 12, 4, GREY, GREY_D)
    box(d, 40, 32, 4, 12, 4, BLUE, BLUE_D)
    d.rectangle([44, 42, 47, 43], fill=SKIN)         # hand on front (approx)
    # legs
    box(d, 0, 16, 4, 12, 4, BLUE_D, (30, 44, 74))
    box(d, 0, 32, 4, 12, 4, LEATHER, (70, 46, 28))
    d.rectangle([0, 26, 15, 27], fill=(50, 50, 55)) # boots on side/front strips
    im.save(os.path.join(ROOT, "RP/textures/entity/guard_villager/guard_villager.png"))

    # pack icons: the guard's face on a blue field
    icon = Image.new("RGBA", (64, 64), BLUE)
    face = im.crop((8, 8, 16, 16)).resize((40, 40), Image.NEAREST)
    nose = Image.new("RGBA", (6, 14), NOSE)
    icon.paste(face, (12, 12), face)
    icon.paste(nose, (29, 28))
    icon = icon.resize((256, 256), Image.NEAREST)
    for pack in ("BP", "RP"):
        icon.convert("RGB").save(os.path.join(ROOT, pack, "pack_icon.png"))


if __name__ == "__main__":
    main()
