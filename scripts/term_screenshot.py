"""Render terminal text as a dark-background screenshot PNG."""
import sys
from PIL import Image, ImageDraw, ImageFont

BG = (30, 30, 30)
FG = (204, 204, 204)
GREEN = (78, 201, 176)
YELLOW = (220, 220, 170)
RED = (244, 71, 71)
CYAN = (86, 182, 194)
BOLD_WHITE = (255, 255, 255)
PADDING = 40
LINE_HEIGHT = 22
FONT_SIZE = 16


def get_font(size=FONT_SIZE):
    for name in ["/System/Library/Fonts/SFNSMono.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
                 "/Library/Fonts/Arial Unicode.ttf",
                 "/System/Library/Fonts/Menlo.ttc"]:
        try:
            return ImageFont.truetype(name, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def render(lines, output_path, title="Terminal"):
    font = get_font()
    title_font = get_font(14)
    max_width = max((len(line) for line in lines), default=40) * 10 + PADDING * 2
    max_width = max(max_width, 800)
    height = len(lines) * LINE_HEIGHT + PADDING * 2 + 40  # 40 for title bar

    img = Image.new("RGB", (max_width, height), BG)
    draw = ImageDraw.Draw(img)

    # Title bar
    draw.rectangle([0, 0, max_width, 32], fill=(50, 50, 50))
    # Traffic lights
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        draw.ellipse([12 + i * 22, 9, 26 + i * 22, 23], fill=color)
    draw.text((max_width // 2 - 40, 7), title, fill=(160, 160, 160), font=title_font)

    y = 40 + PADDING // 2
    for line in lines:
        if line.startswith("---") or line.startswith("==="):
            draw.text((PADDING, y), line, fill=YELLOW, font=font)
        elif line.startswith("$") or line.startswith("❯"):
            draw.text((PADDING, y), line, fill=GREEN, font=font)
        elif "✓ Connected" in line:
            parts = line.split("✓ Connected")
            draw.text((PADDING, y), parts[0], fill=FG, font=font)
            w = draw.textlength(parts[0], font=font)
            draw.text((PADDING + w, y), "✓ Connected", fill=GREEN, font=font)
        elif "! Needs" in line:
            parts = line.split("!")
            draw.text((PADDING, y), parts[0], fill=FG, font=font)
            w = draw.textlength(parts[0], font=font)
            draw.text((PADDING + w, y), "!" + parts[1], fill=YELLOW, font=font)
        elif line.startswith("- **") or line.startswith("**"):
            draw.text((PADDING, y), line, fill=BOLD_WHITE, font=font)
        elif "denied" in line.lower() or "từ chối" in line.lower() or "không có" in line.lower():
            draw.text((PADDING, y), line, fill=RED, font=font)
        elif line.strip().startswith("-"):
            draw.text((PADDING, y), line, fill=CYAN, font=font)
        else:
            draw.text((PADDING, y), line, fill=FG, font=font)
        y += LINE_HEIGHT

    img.save(output_path)
    print(f"Saved {output_path} ({max_width}x{height})")


if __name__ == "__main__":
    output = sys.argv[1]
    title = sys.argv[2] if len(sys.argv) > 2 else "Terminal"
    lines = [l.rstrip() for l in sys.stdin.readlines()]
    render(lines, output, title)
