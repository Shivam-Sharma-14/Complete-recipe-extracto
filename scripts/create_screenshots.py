from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


INK = "#182027"
MUTED = "#5b6570"
LINE = "#d9e1e6"
SURFACE = "#f5f7f8"
ACCENT = "#1f7a67"
WHITE = "#ffffff"


def card(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], title: str, lines: list[str]) -> None:
    draw.rounded_rectangle(xy, radius=8, fill=WHITE, outline=LINE, width=1)
    x1, y1, _, _ = xy
    draw.text((x1 + 18, y1 + 14), title, fill=INK, font=font(22, True))
    y = y1 + 52
    for line in lines:
        draw.text((x1 + 18, y), line, fill=MUTED, font=font(17))
        y += 28


def base(title: str, active: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (1440, 940), SURFACE)
    draw = ImageDraw.Draw(img)
    draw.text((60, 40), "DeepKlarity Assignment", fill=ACCENT, font=font(16, True))
    draw.text((60, 65), title, fill=INK, font=font(38, True))
    draw.rounded_rectangle((1250, 52, 1368, 92), radius=20, fill=WHITE, outline=LINE)
    draw.text((1285, 61), "Ready", fill=MUTED, font=font(18, True))
    tabs = [("Extract Recipe", 60), ("Saved Recipes", 210)]
    for label, x in tabs:
        draw.text((x, 132), label, fill=INK if label == active else MUTED, font=font(19, True))
        if label == active:
            draw.line((x, 164, x + 130, 164), fill=ACCENT, width=4)
    return img, draw


def extraction_page() -> None:
    img, draw = base("Recipe Extractor & Meal Planner", "Extract Recipe")
    draw.rounded_rectangle((60, 185, 1380, 875), radius=8, fill=WHITE, outline=LINE)
    draw.rounded_rectangle((90, 215, 1095, 265), radius=8, fill="#fbfcfc", outline=LINE)
    draw.text((110, 228), "https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/", fill=MUTED, font=font(18))
    draw.rounded_rectangle((1115, 215, 1350, 265), radius=8, fill=ACCENT)
    draw.text((1165, 228), "Extract Recipe", fill=WHITE, font=font(18, True))
    card(draw, (90, 295, 850, 475), "Classic Grilled Cheese Sandwich", [
        "Cuisine: American        Difficulty: easy",
        "Prep: 5 mins             Cook: 10 mins",
        "Total: 15 mins           Servings: 2",
    ])
    card(draw, (880, 295, 1350, 475), "Nutrition / Serving", [
        "Calories: 350            Protein: 12g",
        "Carbs: 30g               Fat: 20g",
    ])
    card(draw, (90, 500, 850, 710), "Ingredients", [
        "4 slices white bread",
        "2 slices cheddar cheese",
        "2 tbsp butter",
    ])
    card(draw, (880, 500, 1350, 710), "Substitutions", [
        "Replace butter with olive oil",
        "Use whole wheat bread",
        "Swap cheddar with mozzarella",
    ])
    card(draw, (90, 735, 1350, 850), "Instructions", [
        "Butter bread, assemble sandwich, cook 3-4 minutes per side, slice and serve hot.",
    ])
    img.save(OUT / "tab1_recipe_extraction.png")


def history_page() -> None:
    img, draw = base("Recipe Extractor & Meal Planner", "Saved Recipes")
    draw.rounded_rectangle((60, 185, 1380, 875), radius=8, fill=WHITE, outline=LINE)
    draw.rounded_rectangle((90, 215, 195, 255), radius=8, fill=ACCENT)
    draw.text((116, 224), "Refresh", fill=WHITE, font=font(16, True))
    draw.rounded_rectangle((215, 215, 405, 255), radius=8, fill=ACCENT)
    draw.text((238, 224), "Generate Meal Plan", fill=WHITE, font=font(16, True))
    headers = ["Select", "Title", "Cuisine", "Difficulty", "Date Extracted", "Details"]
    xs = [100, 220, 620, 780, 965, 1240]
    y = 305
    for header, x in zip(headers, xs):
        draw.text((x, y), header.upper(), fill=MUTED, font=font(15, True))
    rows = [
        ["[x]", "Classic Grilled Cheese Sandwich", "American", "easy", "05-05-2026 23:58", "Details"],
        ["[x]", "Paneer Butter Masala", "Indian", "medium", "05-05-2026 23:59", "Details"],
        ["[x]", "Pasta Primavera", "Italian", "easy", "05-05-2026 23:59", "Details"],
    ]
    y = 365
    for row in rows:
        draw.line((90, y - 18, 1350, y - 18), fill=LINE)
        for value, x in zip(row, xs):
            if value == "Details":
                draw.rounded_rectangle((x, y - 8, x + 88, y + 28), radius=8, fill=ACCENT)
                draw.text((x + 15, y), value, fill=WHITE, font=font(15, True))
            else:
                draw.text((x, y), value, fill=INK, font=font(17))
        y += 72
    img.save(OUT / "tab2_history_view.png")


def details_modal() -> None:
    img, draw = history_page_base()
    draw.rectangle((0, 0, 1440, 940), fill=(24, 32, 39))
    draw.rounded_rectangle((235, 90, 1205, 850), radius=8, fill=WHITE, outline=LINE)
    draw.text((270, 125), "Recipe Details", fill=INK, font=font(30, True))
    draw.rounded_rectangle((1090, 120, 1165, 158), radius=8, fill=ACCENT)
    draw.text((1108, 129), "Close", fill=WHITE, font=font(15, True))
    card(draw, (270, 185, 890, 365), "Classic Grilled Cheese Sandwich", [
        "Cuisine: American        Difficulty: easy",
        "Prep: 5 mins             Cook: 10 mins",
        "Total: 15 mins           Servings: 2",
    ])
    card(draw, (915, 185, 1170, 365), "Nutrition", ["350 kcal", "12g protein", "30g carbs", "20g fat"])
    card(draw, (270, 390, 710, 610), "Ingredients", ["4 slices white bread", "2 slices cheddar cheese", "2 tbsp butter"])
    card(draw, (735, 390, 1170, 610), "Shopping List", ["Dairy: cheese, butter", "Bakery: white bread"])
    card(draw, (270, 635, 1170, 805), "Instructions", [
        "Butter one side of each bread slice.",
        "Cook sandwich until golden brown and cheese is melted.",
        "Slice and serve hot.",
    ])
    img.save(OUT / "details_modal.png")


def history_page_base() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    return base("Recipe Extractor & Meal Planner", "Saved Recipes")


if __name__ == "__main__":
    extraction_page()
    history_page()
    details_modal()
    print(f"Screenshots written to {OUT}")

