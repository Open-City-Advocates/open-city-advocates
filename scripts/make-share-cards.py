"""Make the pictures shown when a link to the site is shared (1200 x 630).

A page that has a picture of its own shares that picture:
  - `image` (news posts, including the annual report covers),
  - `newsImage` (Policy & Advocacy entries),
  - `photo` (staff bios),
  - otherwise the first of its `videos` (YouTube's thumbnail).
Wide pictures are cropped to 1200 x 630. Tall or square ones (covers,
headshots) are set beside the logo, with the page's name under the logo,
so apps don't crop them.

Every other page shares a logo card named for its part of the site
(src/lib/share.ts says which); the homepage card has the logo alone.
Section list pages (/news-updates, /policy-advocacy, /join-us) always use
their logo card. A page's `shareImage` front matter overrides all of this.

Run it again after adding or changing a page picture, the logo, or a
section name, and commit what it writes:

    pip install pillow fonttools brotli
    python3 scripts/make-share-cards.py

It writes static/images/share-<card>.jpg, static/images/share/<page>.jpg,
and src/lib/share-images.json (page id -> picture).
"""

from pathlib import Path
import json
import re
import tempfile

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "static"
CONTENT = ROOT / "content"
MANIFEST = ROOT / "src" / "lib" / "share-images.json"

# Section logo cards: key -> the label under the logo (None: logo alone).
# Keep the keys in step with src/lib/share.ts.
CARDS = {
    "home": None,
    "news-advocacy": "News & Advocacy",
    "policy-advocacy": "Policy & Advocacy Library",
    "our-team": "Our Team",
    "join-us": "Join Us",
    "post-disposition-defense": "Post-Disposition Defense",
}

W, H = 1200, 630
BAND = 24  # the brown-and-yellow band along the bottom
BROWN, ORANGE, YELLOW = "#4f4540", "#c5521f", "#fdb51c"
TRACKING = 6  # letter spacing of the label, px
WIDE = 1.6  # pictures at least this wide for their height are cropped, not set beside the logo


def label_font(size: int) -> ImageFont.FreeTypeFont:
    # The site's Nunito Sans 600, unpacked from its web font.
    font = TTFont(STATIC / "fonts" / "nunito-sans-600.woff2")
    font.flavor = None
    tmp = Path(tempfile.gettempdir()) / "nunito-sans-600.ttf"
    font.save(tmp)
    return ImageFont.truetype(str(tmp), size)


def logo(width: int) -> Image.Image:
    img = Image.open(STATIC / "images" / "logo.png").convert("RGBA")
    return img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)


def band(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle([0, H - BAND, W, H - BAND + 6], fill=YELLOW)
    draw.rectangle([0, H - BAND + 6, W, H], fill=BROWN)


def logo_block(img: Image.Image, cx: int, logo_w: int, label: str | None, font: ImageFont.FreeTypeFont) -> None:
    """The logo, and under it an orange rule and the label, centred on cx in the white area."""
    draw = ImageDraw.Draw(img)
    mark = logo(logo_w)
    if label:
        text = label.upper()
        size = font.size
        # Shrink a long label until it fits under the logo.
        while True:
            f = font.font_variant(size=size)
            width = sum(draw.textlength(ch, font=f) for ch in text) + TRACKING * (len(text) - 1)
            if width <= max(logo_w, 440) or size <= 18:
                break
            size -= 1
    block = mark.height + (125 if label else 0)
    y = (H - BAND - block) // 2
    img.paste(mark, (cx - logo_w // 2, y), mark)
    if label:
        rule_y = y + mark.height + 48
        draw.rectangle([cx - 60, rule_y, cx + 60, rule_y + 3], fill=ORANGE)
        x = cx - width / 2
        for ch in text:
            draw.text((x, rule_y + 32), ch, font=f, fill=BROWN)
            x += draw.textlength(ch, font=f) + TRACKING


def section_card(label: str | None, font: ImageFont.FreeTypeFont) -> Image.Image:
    img = Image.new("RGB", (W, H), "#ffffff")
    logo_block(img, W // 2, 760, label, font)
    band(ImageDraw.Draw(img))
    return img


def side_card(picture: Image.Image, label: str, font: ImageFont.FreeTypeFont) -> Image.Image:
    """A tall or square picture on the right, the logo and label on the left."""
    img = Image.new("RGB", (W, H), "#ffffff")
    draw = ImageDraw.Draw(img)
    margin = 40
    box_w, box_h = 520, H - BAND - 2 * margin
    pic = ImageOps.contain(picture, (box_w, box_h), Image.LANCZOS)
    x = W - 90 - pic.width
    y = margin + (box_h - pic.height) // 2
    draw.rectangle([x + 8, y + 8, x + pic.width + 8, y + pic.height + 8], fill="#e6e2df")  # soft shadow
    img.paste(pic, (x, y))
    left_w = x - 60
    logo_block(img, 30 + left_w // 2, min(560, left_w - 80), label, font)
    band(draw)
    return img


def wide_card(picture: Image.Image) -> Image.Image:
    return ImageOps.fit(picture, (W, H), Image.LANCZOS)


def front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}
    fm = text.split("---", 2)[1]
    data = {k: v.strip().strip("'\"") for k, v in re.findall(r"^(\w+):[ \t]*(.+)$", fm, re.M)}
    videos = re.findall(r"^\s*-?\s*id:\s*['\"]?([A-Za-z0-9_-]{11})", fm, re.M)
    if videos:
        data["video"] = videos[0]
    return data


def page_label(page_id: str, data: dict[str, str]) -> str:
    title = data.get("title", "")
    if re.search(r"\bannual report$", title, re.I):
        return re.sub(r"^Our\s+", "", title)  # "2026 Annual Report"
    if data.get("photo"):
        return title.split(",")[0].strip()  # a bio: the person's name
    if page_id.startswith("policy-advocacy/"):
        return "Policy & Advocacy Library"
    return "News & Advocacy"


def main() -> None:
    font = label_font(30)
    for key, label in CARDS.items():
        out = STATIC / "images" / f"share-{key}.jpg"
        section_card(label, font).save(out, quality=90)
        print(out.relative_to(ROOT))

    out_dir = STATIC / "images" / "share"
    out_dir.mkdir(exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    manifest: dict[str, str] = {}
    for md in sorted(CONTENT.rglob("*.md")):
        page_id = md.relative_to(CONTENT).with_suffix("").as_posix()
        data = front_matter(md)
        if data.get("draft") == "true" or md.name == "_index.md" or data.get("shareImage"):
            continue
        own = data.get("image") or data.get("newsImage") or data.get("photo")
        if own:
            picture = ImageOps.exif_transpose(Image.open(STATIC / own.lstrip("/"))).convert("RGB")
            name = page_id.replace("/", "--")
            wide = picture.width / picture.height >= WIDE
            card = wide_card(picture) if wide else side_card(picture, page_label(page_id, data), font)
            out = out_dir / f"{name}.jpg"
            card.save(out, quality=88)
            manifest[page_id] = f"images/share/{name}.jpg"
            print(out.relative_to(ROOT))
        elif data.get("video"):
            manifest[page_id] = f"https://i.ytimg.com/vi/{data['video']}/maxresdefault.jpg"
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(MANIFEST.relative_to(ROOT), f"({len(manifest)} pages)")


if __name__ == "__main__":
    main()
