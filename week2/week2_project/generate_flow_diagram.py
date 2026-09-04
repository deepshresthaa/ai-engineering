from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = PROJECT_DIR / "flow_diagram.png"
WIDTH, HEIGHT = 1800, 2070


def font(size, bold=False):
    name = "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
    return ImageFont.truetype(name, size)


def centered_text(draw, box, lines, text_font, fill):
    left, top, right, bottom = box
    line_gap = 8
    heights = [draw.textbbox((0, 0), line, font=text_font)[3] for line in lines]
    total = sum(heights) + line_gap * (len(lines) - 1)
    y = top + (bottom - top - total) / 2
    for line, line_height in zip(lines, heights):
        width = draw.textbbox((0, 0), line, font=text_font)[2]
        draw.text(((left + right - width) / 2, y), line, font=text_font, fill=fill)
        y += line_height + line_gap


def box(draw, coordinates, fill, outline, title, details):
    draw.rounded_rectangle(coordinates, radius=18, fill=fill, outline=outline, width=3)
    left, top, right, bottom = coordinates
    draw.text((left + 24, top + 20), title, font=font(27, bold=True), fill="#17202a")
    draw.line((left + 24, top + 64, right - 24, top + 64), fill=outline, width=2)
    centered_text(draw, (left + 25, top + 78, right - 25, bottom - 18), details, font(21), "#33404d")


def arrow(draw, start, end, label=None, label_offset=(0, 0)):
    draw.line((*start, *end), fill="#506273", width=5)
    x1, y1 = start
    x2, y2 = end
    if abs(y2 - y1) >= abs(x2 - x1):
        points = [(x2 - 11, y2 - 18 if y2 > y1 else y2 + 18), (x2 + 11, y2 - 18 if y2 > y1 else y2 + 18), (x2, y2)]
    else:
        points = [(x2 - 18 if x2 > x1 else x2 + 18, y2 - 11), (x2 - 18 if x2 > x1 else x2 + 18, y2 + 11), (x2, y2)]
    draw.polygon(points, fill="#506273")
    if label:
        lx = (x1 + x2) / 2 + label_offset[0]
        ly = (y1 + y2) / 2 + label_offset[1]
        label_box = draw.textbbox((0, 0), label, font=font(18, bold=True))
        draw.rounded_rectangle((lx - 10, ly - 5, lx + label_box[2] + 10, ly + label_box[3] + 5), radius=8, fill="#f7f9fb")
        draw.text((lx, ly), label, font=font(18, bold=True), fill="#506273")


def main():
    image = Image.new("RGB", (WIDTH, HEIGHT), "#f3f6f8")
    draw = ImageDraw.Draw(image)
    draw.text((90, 55), "Deep, virtually", font=font(48, bold=True), fill="#17202a")
    draw.text((92, 120), "Grounded interview assistant | request and response flow", font=font(24), fill="#61717e")

    user_in = (700, 205, 1100, 305)
    frontend = (625, 380, 1175, 520)
    flask_api = (575, 595, 1225, 755)
    cv_pdf = (170, 875, 700, 1045)
    github_api = (1100, 875, 1630, 1045)
    groq = (575, 1160, 1225, 1320)
    controls = (575, 1415, 1225, 1575)
    streaming = (575, 1670, 1225, 1830)
    user_out = (700, 1870, 1100, 1970)

    box(draw, user_in, "#e2f0f1", "#2d7c82", "1. User", ["Interview question"])
    box(draw, frontend, "#e9e5f5", "#68549a", "2. React frontend", ["Chat UI + local history", "Send question to backend"])
    box(draw, flask_api, "#e9e5f5", "#68549a", "3. Flask API", ["Validate request", "Coordinate context and model call"])
    box(draw, cv_pdf, "#f8ead8", "#b87538", "4a. CV / PDF", ["deepshrestha_cv.pdf", "Extract text with pypdf"])
    box(draw, github_api, "#f8ead8", "#b87538", "4b. GitHub API", ["Public repositories", "Verified project URLs"])
    box(draw, groq, "#f5e3e8", "#a34f6b", "5. Groq LLM", ["openai/gpt-oss-20b", "Generate grounded answer"])
    box(draw, controls, "#eee8d9", "#9a7744", "6. Prompt controls", ["System rules + factual context", "Professional-scope guardrails"])
    box(draw, streaming, "#e2f0f1", "#2d7c82", "7. Streaming", ["Groq tokens -> Flask NDJSON", "Final done + full reply"])
    box(draw, user_out, "#e2f0f1", "#2d7c82", "8. User", ["Rendered response"])

    arrow(draw, (900, 305), (900, 380))
    arrow(draw, (900, 520), (900, 595))
    arrow(draw, (900, 755), (435, 875), "context", label_offset=(-15, -22))
    arrow(draw, (900, 755), (1365, 875), "context", label_offset=(-35, -22))
    arrow(draw, (435, 1045), (900, 1160), "merge", label_offset=(-40, -18))
    arrow(draw, (1365, 1045), (900, 1160), "merge", label_offset=(20, -18))
    arrow(draw, (900, 1320), (900, 1415), "answer")
    arrow(draw, (900, 1575), (900, 1670), "tokens")
    arrow(draw, (900, 1830), (900, 1870), "response")

    draw.text((90, 2015), "Startup loads the resume and public GitHub repository list; each chat request stays scoped to its browser.", font=font(19), fill="#61717e")
    image.save(OUTPUT_PATH, "PNG", optimize=True)
    print(f"Created {OUTPUT_PATH} ({WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
