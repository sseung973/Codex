"""Draw the original repeatable material maps and in-game floor stencils."""
from pathlib import Path
from random import Random
from uuid import NAMESPACE_URL, uuid5

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1] / "Assets/RelayZero/Resources"
OUT = ROOT / "Surfaces"
FONT = ROOT / "Fonts/BarlowCondensed-Bold.ttf"


def write(image, name, stencil=False):
    path = OUT / f"{name}.png"
    image.save(path, optimize=True)
    guid = uuid5(NAMESPACE_URL, f"relay-zero/surfaces/{name}").hex
    path.with_suffix(".png.meta").write_text(
        f"""fileFormatVersion: 2
guid: {guid}
TextureImporter:
  serializedVersion: 13
  mipmaps:
    enableMipMap: 1
    sRGBTexture: {int(stencil)}
  isReadable: 0
  textureSettings:
    serializedVersion: 2
    filterMode: 2
    aniso: 4
    wrapU: {int(stencil)}
    wrapV: {int(stencil)}
    wrapW: {int(stencil)}
  textureCompression: 1
  alphaUsage: {int(stencil)}
  alphaIsTransparency: {int(stencil)}
  maxTextureSize: 512
""", encoding="utf-8"
    )


def surface(name, seed, paint):
    # Red is brightness around a neutral 128. Green is smoothness variation.
    rng = Random(seed)
    image = Image.new("RGB", (256, 256), (128, 128, 128))
    drawing = ImageDraw.Draw(image)
    paint(drawing)
    pixels = image.load()
    for y in range(256):
        for x in range(256):
            r, g, b = pixels[x, y]
            grain = rng.randrange(-10, 11)
            pixels[x, y] = (max(0, min(255, r + grain)), g, b)
    write(image, name)


def foundry(draw):
    draw.rectangle((0, 0, 255, 255), outline=(72, 62, 128), width=3)
    draw.rectangle((4, 4, 251, 251), outline=(156, 166, 128), width=2)
    # Raised checker plate in alternating directions.
    for y in range(20, 244, 24):
        for x in range(20, 244, 24):
            s = 1 if ((x + y) // 24) % 2 == 0 else -1
            draw.line((x - 6, y - 6 * s + 1, x + 6, y + 6 * s + 1), (81, 102, 128), 4)
            draw.line((x - 6, y - 6 * s - 1, x + 6, y + 6 * s - 1), (181, 168, 128), 2)
    for x in (11, 244):
        for y in (11, 244):
            draw.ellipse((x - 4, y - 4, x + 4, y + 4), (66, 92, 128))


def cargo(draw):
    for x in range(4, 256, 32):
        draw.rectangle((x, 0, x + 7, 255), fill=(72, 89, 128))
        draw.rectangle((x + 8, 0, x + 11, 255), fill=(168, 155, 128))
    rng = Random(12)
    for i in range(140):
        x, y = rng.randrange(256), rng.randrange(256)
        draw.line((x, y, x, y + rng.randint(4, 28)), (103, 96, 128), 1)


def nexus(draw):
    draw.rectangle((0, 0, 255, 255), outline=(92, 96, 128), width=2)
    draw.rectangle((6, 6, 249, 249), outline=(149, 177, 128), width=2)
    for x in (12, 220):
        for y in (12, 220):
            draw.rounded_rectangle((x, y, x + 23, y + 23), radius=3, outline=(108, 110, 128), width=2)
            draw.rectangle((x + 8, y + 8, x + 15, y + 15), (158, 170, 128))
    for y in range(113, 145, 7):
        draw.line((16, y, 54, y), (110, 113, 128), 2)
        draw.line((201, y, 239, y), (110, 113, 128), 2)


def alloy(draw):
    rng = Random(42)
    for y in range(256):
        value = rng.randrange(105, 152)
        draw.line((0, y, 255, y), (value, value, 128))
    for _ in range(80):
        x, y = rng.randrange(255), rng.randrange(255)
        draw.line((x, y, x + rng.randrange(6, 46), y + 1), (175, 155, 128), 1)


def enamel(draw):
    rng = Random(21)
    for _ in range(98):
        x, y = rng.randrange(8, 236), rng.randrange(8, 248)
        draw.line((x, y, x + rng.randrange(2, 16), y + 1), (167, 179, 128), 1)
        draw.point((x, y + 1), (76, 104, 128))


def grip(draw):
    for y in range(4, 256, 16):
        for x in range(4, 256, 16):
            draw.rounded_rectangle((x, y, x + 8, y + 8), radius=2, fill=(75, 95, 128))
            draw.line((x + 1, y + 1, x + 7, y + 1), (165, 139, 128), 2)


def stencil(name, number, label, ink, icon):
    image = Image.new("RGBA", (512, 256), (*ink, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 22, 497, 231), radius=13, outline=(*ink, 208), width=4)
    draw.line((165, 42, 165, 212), (*ink, 184), 3)
    draw.text((192, 46), label, font=ImageFont.truetype(str(FONT), 51), fill=(*ink, 241))
    draw.text((194, 105), f"RELAY ZERO   /   {number}", font=ImageFont.truetype(str(FONT), 25), fill=(*ink, 213))
    for x in range(192, 451, 24):
        draw.polygon([(x, 190), (x + 10, 170), (x + 20, 170), (x + 10, 190)], fill=(*ink, 196))
    if icon == "heat":
        for x in (62, 86, 110):
            draw.line([(x - 7, 159), (x + 7, 139), (x - 7, 117), (x + 7, 95)], (*ink, 235), 6, joint="curve")
    elif icon == "freight":
        draw.rectangle((50, 102, 130, 150), outline=(*ink, 235), width=5)
        for x in range(64, 126, 12):
            draw.line((x, 113, x, 139), (*ink, 235), 4)
    else:
        points = [(90, 91), (124, 109), (124, 145), (90, 163), (56, 145), (56, 109)]
        draw.line(points + [points[0]], (*ink, 235), 5, joint="curve")
        for x, y in points[::2]:
            draw.line((90, 127, x, y), (*ink, 235), 3)
        draw.ellipse((83, 120, 97, 134), fill=(*ink, 235))
    # Small paint chips have a fixed seed, so regenerating a texture is stable.
    rng = Random(number)
    for _ in range(210):
        x, y = rng.randrange(14, 498), rng.randrange(22, 232)
        if image.getpixel((x, y))[3]:
            draw.line((x, y, x + 2, y), fill=(*ink, 46))
    write(image, f"{name}-mark", stencil=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for i, paint in enumerate((foundry, cargo, nexus, alloy, enamel, grip)):
        surface(paint.__name__, i, paint)
    stencil("foundry", "07", "FOUNDRY", (240, 177, 87), "heat")
    stencil("cargo", "12", "CARGO PORT", (242, 211, 142), "freight")
    stencil("nexus", "03", "NEXUS LAB", (147, 237, 215), "hex")
