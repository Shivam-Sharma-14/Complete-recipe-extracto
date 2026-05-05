# Company and Assignment Notes

## DeepKlarity Context

The company brief describes DeepKlarity Technologies as a Generative AI company focused on transforming business processes, increasing productivity, enabling rapid prototyping, deploying tailored AI systems, and supporting efficient data-driven decision making for enterprises.

The job description emphasizes backend web development with Python, server-side logic, API development, database integration, scalable and reusable code, debugging, performance awareness, AI coding tools, REST APIs, OpenAI/open-source LLM exposure, Git, cloud, and CI/CD awareness.

## How This Submission Aligns

- Uses Python and FastAPI for server-side API development.
- Uses SQLAlchemy with PostgreSQL-compatible configuration for persistent database storage.
- Uses BeautifulSoup for HTML scraping, as required.
- Provides LangChain/Gemini integration points and prompt templates for LLM-based recipe extraction and generation.
- Includes deterministic fallback logic so the project can still be reviewed locally without an API key.
- Keeps backend modules separated by responsibility: configuration, database, schemas, models, scraping, LLM/generation, and routes.
- Provides a clean UI with the required Extract Recipe and Saved Recipes tabs.
- Includes the optional meal planner mode for selecting saved recipes and generating a combined shopping list.
- Adds sample URLs, sample JSON outputs, and screenshot evidence required by the assignment.

## Assignment Coverage Checklist

- Backend FastAPI application: complete.
- Frontend UI: complete.
- Recipe URL scraping: implemented with BeautifulSoup.
- LLM prompt templates: included in `prompts/`.
- Structured recipe output: implemented.
- Nutrition estimate: implemented.
- Ingredient substitutions: implemented.
- Shopping list grouped by category: implemented.
- Related recipe suggestions: implemented.
- PostgreSQL persistence: supported through `DATABASE_URL`.
- History table: implemented.
- Details modal: implemented.
- Optional meal planner: implemented.
- Sample data folder: included.
- Screenshots folder: included.
- README with setup, endpoints, and testing: included.

