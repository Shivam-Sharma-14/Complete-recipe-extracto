from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.llm import build_meal_plan, generate_recipe_payload
from app.models import Recipe
from app.schemas import ExtractRecipeRequest, MealPlanRequest, RecipeHistoryItem, RecipePayload
from app.scraper import ScrapingError, scrape_recipe_page


ROOT = Path(__file__).resolve().parents[1]
STATIC_DIR = ROOT / "static"

app = FastAPI(title="Recipe Extractor & Meal Planner", version="1.0.0")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/recipes/extract", response_model=RecipePayload)
def extract_recipe(request: ExtractRecipeRequest, db: Session = Depends(get_db)) -> dict:
    try:
        page = scrape_recipe_page(str(request.url))
        payload = generate_recipe_payload(page)
    except ScrapingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Recipe extraction failed: {exc}") from exc

    recipe = Recipe(
        url=str(request.url),
        title=payload["title"],
        cuisine=payload["cuisine"],
        difficulty=payload["difficulty"],
        scraped_text=page.text,
        payload=payload,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)

    payload["id"] = recipe.id
    recipe.payload = payload
    db.commit()
    return payload


@app.get("/api/recipes", response_model=list[RecipeHistoryItem])
def list_recipes(db: Session = Depends(get_db)) -> list[Recipe]:
    return db.query(Recipe).order_by(Recipe.created_at.desc()).all()


@app.get("/api/recipes/{recipe_id}", response_model=RecipePayload)
def get_recipe(recipe_id: int, db: Session = Depends(get_db)) -> dict:
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe.payload


@app.post("/api/meal-plan")
def meal_plan(request: MealPlanRequest, db: Session = Depends(get_db)) -> dict:
    recipes = db.query(Recipe).filter(Recipe.id.in_(request.recipe_ids)).all()
    if len(recipes) != len(set(request.recipe_ids)):
        raise HTTPException(status_code=404, detail="One or more recipes were not found")
    return build_meal_plan([recipe.payload for recipe in recipes])

