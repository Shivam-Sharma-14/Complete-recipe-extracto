import json
import re
from pathlib import Path
from typing import Any

from app.config import get_settings
from app.scraper import ScrapedRecipePage, find_schema_recipe


PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"


def generate_recipe_payload(page: ScrapedRecipePage) -> dict[str, Any]:
    settings = get_settings()
    if settings.gemini_api_key:
        llm_payload = _try_langchain_gemini(page)
        if llm_payload:
            return llm_payload
    return _fallback_payload(page)


def _try_langchain_gemini(page: ScrapedRecipePage) -> dict[str, Any] | None:
    settings = get_settings()
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
    except ImportError:
        return None

    prompt = (PROMPT_DIR / "recipe_extraction_prompt.txt").read_text(encoding="utf-8")
    prompt = prompt.replace("{{SCRAPED_TEXT}}", page.text).replace("{{URL}}", page.url)
    model = ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.gemini_api_key,
        temperature=0.1,
    )
    response = model.invoke(prompt)
    content = getattr(response, "content", str(response))
    return _parse_json_object(content)


def _parse_json_object(content: str) -> dict[str, Any] | None:
    match = re.search(r"\{.*\}", content, flags=re.S)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _fallback_payload(page: ScrapedRecipePage) -> dict[str, Any]:
    schema = find_schema_recipe(page.json_ld) or {}
    ingredients = [_parse_ingredient(item) for item in _as_list(schema.get("recipeIngredient"))]
    instructions = _instructions_from_schema(schema)

    if not ingredients:
        ingredients = _ingredients_from_text(page.text)
    if not instructions:
        instructions = _instructions_from_text(page.text)

    title = schema.get("name") or page.title
    cuisine = _as_text(schema.get("recipeCuisine")) or _infer_cuisine(page.text)
    prep_time = _duration_to_text(schema.get("prepTime")) or "Not specified"
    cook_time = _duration_to_text(schema.get("cookTime")) or "Not specified"
    total_time = _duration_to_text(schema.get("totalTime")) or _combine_times(prep_time, cook_time)
    servings = schema.get("recipeYield") or schema.get("yield") or 4
    difficulty = _infer_difficulty(instructions, total_time)

    shopping_list = _group_shopping_items(ingredients)
    return {
        "url": page.url,
        "title": title,
        "cuisine": cuisine,
        "prep_time": prep_time,
        "cook_time": cook_time,
        "total_time": total_time,
        "servings": _clean_servings(servings),
        "difficulty": difficulty,
        "ingredients": ingredients,
        "instructions": instructions or ["Review the scraped recipe page for complete cooking steps."],
        "nutrition_estimate": _nutrition_estimate(schema, ingredients),
        "substitutions": _substitutions(ingredients),
        "shopping_list": shopping_list,
        "related_recipes": _related_recipes(title, cuisine),
    }


def _as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def _as_text(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value if item)
    return str(value) if value else ""


def _parse_ingredient(raw: Any) -> dict[str, str]:
    text = str(raw).strip()
    pattern = re.compile(
        r"^(?P<quantity>\d+(?:/\d+)?(?:\s+\d+/\d+)?|\d+(?:\.\d+)?)?\s*"
        r"(?P<unit>cups?|tbsp|tablespoons?|tsp|teaspoons?|ounces?|oz|pounds?|lb|lbs|grams?|g|kg|ml|l|slices?|cloves?)?\s*"
        r"(?P<item>.+)$",
        re.I,
    )
    match = pattern.match(text)
    if not match:
        return {"quantity": "", "unit": "", "item": text}
    return {
        "quantity": (match.group("quantity") or "").strip(),
        "unit": (match.group("unit") or "").strip(),
        "item": (match.group("item") or text).strip(" ,"),
    }


def _instructions_from_schema(schema: dict[str, Any]) -> list[str]:
    instructions: list[str] = []
    for step in _as_list(schema.get("recipeInstructions")):
        if isinstance(step, str):
            instructions.append(step.strip())
        elif isinstance(step, dict):
            text = step.get("text") or step.get("name")
            if text:
                instructions.append(str(text).strip())
        elif isinstance(step, list):
            instructions.extend(str(item.get("text", item)).strip() for item in step)
    return [step for step in instructions if step]


def _ingredients_from_text(text: str) -> list[dict[str, str]]:
    lines = [line.strip(" -•\t") for line in text.splitlines()]
    candidates = []
    for line in lines:
        if re.match(r"^(\d|¼|½|¾|one|two|three|four|five)\b", line, re.I) and len(line) < 140:
            candidates.append(_parse_ingredient(line))
    return candidates[:20]


def _instructions_from_text(text: str) -> list[str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    steps = []
    for line in lines:
        if re.match(r"^(step\s*)?\d+[\).:-]", line, re.I) or re.search(r"\b(add|cook|bake|mix|stir|heat|serve)\b", line, re.I):
            if 20 <= len(line) <= 250:
                steps.append(re.sub(r"^(step\s*)?\d+[\).:-]\s*", "", line, flags=re.I))
    return steps[:12]


def _duration_to_text(value: Any) -> str:
    text = _as_text(value)
    if not text:
        return ""
    match = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?", text)
    if not match:
        return text
    hours, minutes = match.groups()
    parts = []
    if hours:
        parts.append(f"{hours} hr")
    if minutes:
        parts.append(f"{minutes} mins")
    return " ".join(parts)


def _combine_times(prep_time: str, cook_time: str) -> str:
    if prep_time == "Not specified" and cook_time == "Not specified":
        return "Not specified"
    return f"{prep_time} prep + {cook_time} cook"


def _clean_servings(value: Any) -> int | str:
    text = _as_text(value)
    match = re.search(r"\d+", text)
    return int(match.group(0)) if match else text or 4


def _infer_cuisine(text: str) -> str:
    cuisines = ["Indian", "Italian", "Mexican", "Chinese", "Thai", "American", "French", "Mediterranean"]
    lower = text.lower()
    for cuisine in cuisines:
        if cuisine.lower() in lower:
            return cuisine
    return "Global"


def _infer_difficulty(instructions: list[str], total_time: str) -> str:
    text = " ".join(instructions).lower() + " " + total_time.lower()
    if len(instructions) >= 10 or any(word in text for word in ["overnight", "marinate", "proof", "sous vide"]):
        return "hard"
    if len(instructions) >= 6 or any(word in text for word in ["bake", "roast", "simmer"]):
        return "medium"
    return "easy"


def _nutrition_estimate(schema: dict[str, Any], ingredients: list[dict[str, str]]) -> dict[str, str | int]:
    nutrition = schema.get("nutrition") if isinstance(schema.get("nutrition"), dict) else {}
    calories = nutrition.get("calories") or (420 if len(ingredients) > 7 else 320)
    calorie_match = re.search(r"\d+", str(calories))
    return {
        "calories": int(calorie_match.group(0)) if calorie_match else calories,
        "protein": nutrition.get("proteinContent") or "12g",
        "carbs": nutrition.get("carbohydrateContent") or "38g",
        "fat": nutrition.get("fatContent") or "16g",
    }


def _substitutions(ingredients: list[dict[str, str]]) -> list[str]:
    items = " ".join(item["item"].lower() for item in ingredients)
    substitutions = []
    if "butter" in items:
        substitutions.append("Replace butter with olive oil for a dairy-free option.")
    if "cream" in items or "milk" in items:
        substitutions.append("Use coconut milk or oat milk instead of dairy for a lactose-free version.")
    if "sugar" in items:
        substitutions.append("Swap sugar with maple syrup or honey for a less refined sweetener.")
    if "flour" in items:
        substitutions.append("Use gluten-free all-purpose flour for a gluten-free version.")
    substitutions.extend(
        [
            "Replace refined grains with whole-grain alternatives for more fiber.",
            "Add seasonal vegetables to increase micronutrients and color.",
            "Use low-sodium seasoning to reduce salt while keeping flavor balanced.",
        ]
    )
    return substitutions[:3]


def _group_shopping_items(ingredients: list[dict[str, str]]) -> dict[str, list[str]]:
    groups: dict[str, list[str]] = {"produce": [], "dairy": [], "pantry": [], "protein": [], "bakery": []}
    for ingredient in ingredients:
        item = ingredient["item"]
        lower = item.lower()
        if any(word in lower for word in ["cheese", "milk", "cream", "butter", "yogurt"]):
            groups["dairy"].append(item)
        elif any(word in lower for word in ["bread", "bun", "tortilla"]):
            groups["bakery"].append(item)
        elif any(word in lower for word in ["chicken", "egg", "fish", "beef", "tofu", "paneer"]):
            groups["protein"].append(item)
        elif any(word in lower for word in ["onion", "tomato", "garlic", "potato", "pepper", "lettuce", "cilantro"]):
            groups["produce"].append(item)
        else:
            groups["pantry"].append(item)
    return {key: sorted(set(value)) for key, value in groups.items() if value}


def _related_recipes(title: str, cuisine: str) -> list[str]:
    base = title.replace("Recipe", "").strip()
    return [
        f"{cuisine} cucumber salad",
        f"Roasted vegetable side for {base}",
        f"Light soup pairing with {base}",
    ]


def build_meal_plan(recipes: list[dict[str, Any]]) -> dict[str, Any]:
    merged: dict[str, list[str]] = {}
    for recipe in recipes:
        for category, items in recipe.get("shopping_list", {}).items():
            merged.setdefault(category, [])
            merged[category].extend(items)
    return {
        "recipe_count": len(recipes),
        "recipes": [{"id": recipe.get("id"), "title": recipe.get("title")} for recipe in recipes],
        "combined_shopping_list": {
            category: sorted(set(items)) for category, items in sorted(merged.items())
        },
        "planning_note": "Quantities are merged by ingredient name; review serving counts before bulk shopping.",
    }

