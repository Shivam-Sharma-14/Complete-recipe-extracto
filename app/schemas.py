from datetime import datetime
from pydantic import BaseModel, Field, HttpUrl


class ExtractRecipeRequest(BaseModel):
    url: HttpUrl


class Ingredient(BaseModel):
    quantity: str = ""
    unit: str = ""
    item: str


class NutritionEstimate(BaseModel):
    calories: int | str
    protein: str
    carbs: str
    fat: str


class RecipePayload(BaseModel):
    id: int | None = None
    url: str
    title: str
    cuisine: str
    prep_time: str
    cook_time: str
    total_time: str
    servings: int | str
    difficulty: str = Field(pattern="^(easy|medium|hard)$")
    ingredients: list[Ingredient]
    instructions: list[str]
    nutrition_estimate: NutritionEstimate
    substitutions: list[str]
    shopping_list: dict[str, list[str]]
    related_recipes: list[str]


class RecipeHistoryItem(BaseModel):
    id: int
    url: str
    title: str
    cuisine: str
    difficulty: str
    created_at: datetime


class MealPlanRequest(BaseModel):
    recipe_ids: list[int] = Field(min_length=3, max_length=5)

