"""Compare existing standing references; no artwork is regenerated or recolored."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[2]
OUT = PROJECT / 'generated/wip/previews/council-palette/v001'
SOURCES = [
    ('Stability · 204', 'Ivory', 'council-living-stability-v003/image-204.png'),
    ('Expression · 206', 'Plum / teal / ochre', 'council-living-expression-v002/image-206.png'),
    ('Understanding · 207', 'Black', 'council-living-understanding-v001/image-207.png'),
]
font_path = '/System/Library/Fonts/Supplemental/Arial.ttf'
font = ImageFont.truetype(font_path, 27)
small = ImageFont.truetype(font_path, 20)
tile_width, tile_height, header = 660, 683, 76
canvas = Image.new('RGB', (tile_width * 3, header + tile_height + 38), '#272323')
draw = ImageDraw.Draw(canvas)
for i, (name, color, path) in enumerate(SOURCES):
    source = PROJECT / 'generated/character-development' / path
    with Image.open(source) as original:
        crop = original.crop((0, 0, 860, 890))
        crop = crop.resize((tile_width, tile_height), Image.Resampling.LANCZOS)
    x = i * tile_width
    canvas.paste(crop, (x, header))
    draw.text((x + 24, 10), name, font=font, fill='#f4eee5')
    draw.text((x + 24, 43), color, font=small, fill='#d1c6bc')
draw.text((24, header + tile_height + 9), 'Color comparison · existing artwork · not a shared height scale', font=small, fill='#d1c6bc')
OUT.mkdir(parents=True, exist_ok=True)
canvas.save(OUT / 'council-palette-204-206-207.jpg', quality=95)
(OUT / '.disposable').write_text('Reproduce from retained character references:\n./.venv/bin/python3 projects/open-up-the-secret-room/production/council-living-references-v001/render_palette.py\n')
print(OUT / 'council-palette-204-206-207.jpg')
