const statusBadge = document.querySelector("#statusBadge");
const extractForm = document.querySelector("#extractForm");
const recipeUrl = document.querySelector("#recipeUrl");
const recipeResult = document.querySelector("#recipeResult");
const historyBody = document.querySelector("#historyBody");
const modal = document.querySelector("#detailsModal");
const modalContent = document.querySelector("#modalContent");
const mealPlanResult = document.querySelector("#mealPlanResult");

document.querySelectorAll(".tab").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((tab) => tab.classList.remove("active"));
    button.classList.add("active");
    document.querySelector("#extractTab").classList.toggle("hidden", button.dataset.tab !== "extract");
    document.querySelector("#historyTab").classList.toggle("hidden", button.dataset.tab !== "history");
    if (button.dataset.tab === "history") loadHistory();
  });
});

extractForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  setStatus("Extracting");
  recipeResult.className = "recipe-layout empty-state";
  recipeResult.textContent = "Scraping page and generating structured recipe data...";

  try {
    const response = await fetch("/api/recipes/extract", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: recipeUrl.value }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Extraction failed");
    renderRecipe(data, recipeResult);
    setStatus("Saved");
  } catch (error) {
    recipeResult.className = "empty-state error";
    recipeResult.textContent = error.message;
    setStatus("Error");
  }
});

document.querySelector("#refreshHistory").addEventListener("click", loadHistory);
document.querySelector("#closeModal").addEventListener("click", () => modal.close());
document.querySelector("#generateMealPlan").addEventListener("click", generateMealPlan);

async function loadHistory() {
  setStatus("Loading");
  const response = await fetch("/api/recipes");
  const rows = await response.json();
  historyBody.innerHTML = rows
    .map(
      (row) => `
        <tr>
          <td><input type="checkbox" class="recipe-select" value="${row.id}" /></td>
          <td>${escapeHtml(row.title)}</td>
          <td>${escapeHtml(row.cuisine)}</td>
          <td><span class="difficulty">${escapeHtml(row.difficulty)}</span></td>
          <td>${new Date(row.created_at).toLocaleString()}</td>
          <td><button data-details="${row.id}">Details</button></td>
        </tr>
      `,
    )
    .join("");

  historyBody.querySelectorAll("[data-details]").forEach((button) => {
    button.addEventListener("click", () => openDetails(button.dataset.details));
  });
  setStatus("Ready");
}

async function openDetails(id) {
  const response = await fetch(`/api/recipes/${id}`);
  const data = await response.json();
  renderRecipe(data, modalContent);
  modal.showModal();
}

async function generateMealPlan() {
  const ids = [...document.querySelectorAll(".recipe-select:checked")].map((input) => Number(input.value));
  if (ids.length < 3 || ids.length > 5) {
    mealPlanResult.innerHTML = `<div class="empty-state error">Select 3 to 5 recipes for meal planning.</div>`;
    return;
  }

  const response = await fetch("/api/meal-plan", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ recipe_ids: ids }),
  });
  const data = await response.json();
  mealPlanResult.innerHTML = `
    <div class="card full">
      <h3>Combined Shopping List</h3>
      ${renderShoppingList(data.combined_shopping_list)}
      <p>${escapeHtml(data.planning_note)}</p>
    </div>
  `;
}

function renderRecipe(recipe, target) {
  target.className = "recipe-layout";
  target.innerHTML = `
    <article class="card wide">
      <h2>${escapeHtml(recipe.title)}</h2>
      <div class="meta-grid">
        ${metric("Cuisine", recipe.cuisine)}
        ${metric("Difficulty", recipe.difficulty)}
        ${metric("Prep Time", recipe.prep_time)}
        ${metric("Cook Time", recipe.cook_time)}
        ${metric("Total Time", recipe.total_time)}
        ${metric("Servings", recipe.servings)}
      </div>
    </article>
    <article class="card">
      <h3>Nutrition / Serving</h3>
      <div class="nutrition-grid">
        ${metric("Calories", recipe.nutrition_estimate.calories)}
        ${metric("Protein", recipe.nutrition_estimate.protein)}
        ${metric("Carbs", recipe.nutrition_estimate.carbs)}
        ${metric("Fat", recipe.nutrition_estimate.fat)}
      </div>
    </article>
    <article class="card wide">
      <h3>Ingredients</h3>
      <ul>${recipe.ingredients.map((item) => `<li>${escapeHtml([item.quantity, item.unit, item.item].filter(Boolean).join(" "))}</li>`).join("")}</ul>
    </article>
    <article class="card">
      <h3>Substitutions</h3>
      <ul>${recipe.substitutions.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
    </article>
    <article class="card full">
      <h3>Instructions</h3>
      <ol>${recipe.instructions.map((step) => `<li>${escapeHtml(step)}</li>`).join("")}</ol>
    </article>
    <article class="card">
      <h3>Shopping List</h3>
      ${renderShoppingList(recipe.shopping_list)}
    </article>
    <article class="card">
      <h3>Related Recipes</h3>
      <ul>${recipe.related_recipes.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
    </article>
  `;
}

function metric(label, value) {
  return `<div class="metric"><span class="label">${escapeHtml(label)}</span>${escapeHtml(String(value ?? "N/A"))}</div>`;
}

function renderShoppingList(list) {
  return Object.entries(list)
    .map(([category, items]) => `<h3>${escapeHtml(category)}</h3><ul>${items.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>`)
    .join("");
}

function setStatus(text) {
  statusBadge.textContent = text;
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

loadHistory();

