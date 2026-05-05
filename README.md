# Recipe Extractor and Meal Planner

This is my submission for the DeepKlarity AI assignment.

The project takes a recipe blog URL, scrapes the page content, extracts recipe information in a structured format, generates extra details like nutrition, substitutions, shopping list and related recipes, and stores the result so it can be viewed later from the history tab.

## What I Built

- A FastAPI backend for recipe extraction and history APIs
- A simple frontend using HTML, CSS and JavaScript
- Recipe scraping using BeautifulSoup
- Database storage using SQLAlchemy
- PostgreSQL support using `DATABASE_URL`
- SQLite fallback for local testing
- Prompt templates for LangChain/Gemini
- Saved recipes history page
- Details modal for each saved recipe
- Optional meal planner for combining shopping lists from 3 to 5 saved recipes

## Folder Structure

- `main.py` - starts the FastAPI application
- `app/main.py` - API routes and frontend serving
- `app/scraper.py` - recipe page scraping logic
- `app/llm.py` - LLM prompt call and fallback extraction logic
- `app/models.py` - database table model
- `app/database.py` - database connection setup
- `app/schemas.py` - request and response schemas
- `static/` - frontend files
- `prompts/` - prompt templates used for extraction and meal planning
- `sample_data/` - sample tested URLs and JSON outputs
- `screenshots/` - screenshots of required screens

## Tech Stack

- Backend: FastAPI
- Frontend: HTML, CSS, JavaScript
- Database: PostgreSQL / SQLite for local testing
- ORM: SQLAlchemy
- Scraping: BeautifulSoup
- LLM: Gemini through LangChain

## How To Run

Open this folder in VS Code:

```text
DeepKlarity_Recipe_Extractor_Assignment
```

Create and activate virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run the project:

```powershell
python main.py
```

Open in browser:

```text
http://127.0.0.1:8000
```

If PowerShell does not activate the virtual environment, run directly with:

```powershell
.\.venv\Scripts\python.exe main.py
```

## Environment Variables

For local testing, the project can run without setting anything because it uses SQLite by default.

For PostgreSQL, create a `.env` file from `.env.example` and set:

```text
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/recipe_extractor
```

For Gemini/LangChain, set:

```text
GEMINI_API_KEY=your_api_key_here
```

If `GEMINI_API_KEY` is not provided, the app still works using the fallback extraction and generation logic.

## API Endpoints

### Extract Recipe

```http
POST /api/recipes/extract
```

Example request:

```json
{
  "url": "https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/"
}
```

### Get Saved Recipes

```http
GET /api/recipes
```

### Get Recipe Details

```http
GET /api/recipes/{recipe_id}
```

### Generate Meal Plan

```http
POST /api/meal-plan
```

Example request:

```json
{
  "recipe_ids": [1, 2, 3]
}
```

## Testing Done

I added sample data for multiple recipe URLs and included screenshots for:

- Recipe extraction page
- Saved recipes history page
- Recipe details modal

The sample JSON outputs are available inside the `sample_data/` folder.

## Notes

The assignment asked for PostgreSQL, so the project supports PostgreSQL through `DATABASE_URL`. I also added SQLite fallback because it makes local testing easier without needing to set up a database first.

The prompt templates are kept separately in the `prompts/` folder so they can be reviewed and improved independently.
