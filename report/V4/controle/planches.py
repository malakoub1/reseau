"""Planche PDF paginée des images produites par pdftoppm."""

from pathlib import Path
import re

from PIL import Image, ImageDraw, ImageFont


report = Path(__file__).resolve().parents[1]
review = report / "controle/v4"
text_pages = (review / "texte.txt").read_text(encoding="utf-8").rstrip("\f").split("\f")
sources = sorted(review.glob("page-*.png"))[:len(text_pages)]
assert len(text_pages) == len(sources)

panels = []
font_path = "C:/Windows/Fonts/segoeui.ttf"
title_font = ImageFont.truetype(font_path, 25)
subtitle_font = ImageFont.truetype(font_path, 17)
page_font = ImageFont.truetype(font_path, 16)
for start in range(0, len(sources), 8):
    batch = sources[start:start + 8]
    rows = (len(batch) + 3) // 4
    sheet = Image.new("RGB", (1320, 82 + rows * 464), "#e9edf3")
    draw = ImageDraw.Draw(sheet)
    draw.text((24, 18), "AI-WiNet · Rapport V4", fill="#17233c", font=title_font)
    draw.text((24, 49), f"Contrôle visuel · Pages physiques {start + 1}–{start + len(batch)} sur {len(sources)}",
              fill="#3e419b", font=subtitle_font)
    for index, source in enumerate(batch):
        page = int(re.search(r"\d+$", source.stem).group())
        assert page == start + index + 1
        with Image.open(source) as image:
            thumbnail = image.convert("RGB")
        thumbnail.thumbnail((292, 420), Image.Resampling.LANCZOS)
        x = 18 + 325 * (index % 4)
        y = 81 + 464 * (index // 4)
        sheet.paste(thumbnail, (x + (292 - thumbnail.width) // 2, y))
        draw.text((x, y + 428), f"Page {page:02d}", fill="#17233c", font=page_font)
    panels.append(sheet)
    sheet.save(review / f"planche-{len(panels)}.png")

panels[0].save(report / "AI-WiNet_Rapport_V4_PLANCHE.pdf", save_all=True,
               append_images=panels[1:], resolution=135, title="AI-WiNet V4 — contrôle visuel")
print(f"{len(sources)} pages réparties sur {len(panels)} planches.")
