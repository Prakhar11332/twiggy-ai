const ALLERGENS = ["dairy", "egg", "gluten", "peanut", "shellfish", "soy", "tree_nut"];
const ORDER_STEPS = ["PLACED", "ACCEPTED", "PREPARING", "OUT_FOR_DELIVERY", "DELIVERED"];

const CATEGORIES = [
  { id: "", name: "All", img: "/web/images/cat-all.jpg" },
  { id: "Biryani", name: "Biryani", img: "/web/images/cat-biryani.jpg" },
  { id: "Chinese", name: "Chinese", img: "/web/images/cat-chinese.jpg" },
  { id: "Desserts", name: "Desserts", img: "/web/images/cat-desserts.jpg" },
  { id: "Healthy", name: "Healthy", img: "/web/images/cat-healthy.jpg" },
  { id: "North Indian", name: "North Indian", img: "/web/images/cat-north-indian.jpg" },
  { id: "Seafood", name: "Seafood", img: "/web/images/cat-seafood.jpg" },
  { id: "South Indian", name: "South Indian", img: "/web/images/cat-south-indian.jpg" },
  { id: "Street Food", name: "Street Food", img: "/web/images/cat-street-food.jpg" },
];

const CUISINE_IMAGES = Object.fromEntries(CATEGORIES.filter(c => c.id).map(c => [c.id, c.img]));

/* Lucide-style crisp inline SVG icons */
const ICONS = {
  mapPin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/></svg>',
  chevronDown: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>',
  search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>',
  tag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2H2v10l9.29 9.29c.94.94 2.48.94 3.42 0l6.58-6.58c.94-.94.94-2.48 0-3.42L12 2Z"/><path d="M7 7h.01"/></svg>',
  user: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
  logOut: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" x2="9" y1="12" y2="12"/></svg>',
  shieldCheck: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><path d="m9 12 2 2 4-4"/></svg>',
  flame: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>',
  star: '<svg viewBox="0 0 24 24" fill="currentColor" stroke="currentColor" stroke-width="1.5"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
  clock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
  shoppingBag: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
  trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/></svg>',
  alertTriangle: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
  arrowLeft: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m12 19-7-7 7-7"/><path d="M19 12H5"/></svg>',
  messageSquare: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>',
  check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
  utensils: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2v0a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/></svg>',
};

function hydrateIcons(root = document) {
  for (const el of root.querySelectorAll("[data-icon]")) {
    const svg = ICONS[el.dataset.icon];
    if (svg) el.innerHTML = svg;
  }
}
hydrateIcons();

let authMode = "login";
let token = localStorage.getItem("twiggy_token") || "";
let sessionId = localStorage.getItem("twiggy_session") || crypto.randomUUID();
localStorage.setItem("twiggy_session", sessionId);

let userProfile = null;
let selectedCuisine = "";
let selectedRestaurant = null;
let restaurantCache = [];
let currentCart = { items: [], total: 0 };
let previewState = { active: false };
let activeOrder = null;
let trackerTimer = null;

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function renderInlineMd(escaped) {
  return escaped
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*]+)\*/g, "<em>$1</em>");
}

function renderSafeMarkdown(rawText) {
  const escaped = escapeHtml(rawText || "");
  const lines = escaped.split(/\r?\n/);
  const out = [];
  let inList = false;
  for (const line of lines) {
    const bullet = line.match(/^\s*[-*]\s+(.*)$/);
    if (bullet) {
      if (!inList) { out.push("<ul>"); inList = true; }
      out.push(`<li>${renderInlineMd(bullet[1])}</li>`);
    } else {
      if (inList) { out.push("</ul>"); inList = false; }
      if (line.trim() === "") continue;
      out.push(`<p>${renderInlineMd(line)}</p>`);
    }
  }
  if (inList) out.push("</ul>");
  return out.join("") || "<p></p>";
}

function getDishImageUrl(dishId) {
  const file = window.DISH_IMAGE_BY_ID && window.DISH_IMAGE_BY_ID[dishId];
  return file ? `${window.DISH_IMAGE_BASE || "/web/images/dishes/"}${file}` : null;
}

function renderDishFallback(container, compact = false) {
  container.innerHTML = compact
    ? `<div class="img-fallback"><span class="icon-slot icon-sm" data-icon="utensils"></span></div>`
    : `<div class="img-fallback"><span class="icon-slot" data-icon="utensils"></span><span>Image unavailable</span></div>`;
  hydrateIcons(container);
}

function mountDishImage(container, dishId, dishName, imgClass = "", compact = false) {
  const url = getDishImageUrl(dishId);
  if (!url) {
    renderDishFallback(container, compact);
    return;
  }
  const img = document.createElement("img");
  if (imgClass) img.className = imgClass;
  img.src = url;
  img.alt = dishName || "Dish";
  img.loading = "lazy";
  img.addEventListener("load", () => img.classList.add("loaded"));
  img.addEventListener("error", () => renderDishFallback(container, compact));
  container.innerHTML = "";
  container.appendChild(img);
  if (img.complete && img.naturalWidth > 0) img.classList.add("loaded");
}

function showToast(message, type = "") {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => el.remove(), 2800);
}

/* Category Strip Rendering */
function renderCategories() {
  const strip = document.getElementById("category-strip");
  strip.innerHTML = "";
  for (const cat of CATEGORIES) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `cat-card${selectedCuisine === cat.id ? " active" : ""}`;
    btn.dataset.cuisine = cat.id;
    btn.innerHTML = `
      <div class="cat-thumb"><img src="${cat.img}" alt="${escapeHtml(cat.name)}" loading="lazy" /></div>
      <span class="cat-name">${escapeHtml(cat.name)}</span>`;
    btn.addEventListener("click", () => {
      selectedCuisine = cat.id;
      selectedRestaurant = null;
      renderCategories();
      document.getElementById("active-category-label").textContent =
        cat.id ? `Filtered by ${cat.name}` : "Showing all cuisines";
      loadDiscovery();
    });
    strip.appendChild(btn);
  }
}
renderCategories();

/* Auth & Profile */
function renderAllergenChecks(containerId, selected = []) {
  const el = document.getElementById(containerId);
  el.innerHTML = ALLERGENS.map(a =>
    `<label class="check-item"><input type="checkbox" value="${a}" ${selected.includes(a) ? "checked" : ""}> ${escapeHtml(a)}</label>`
  ).join("");
}
renderAllergenChecks("auth-allergens");
renderAllergenChecks("prof-allergens");

function getChecked(containerId) {
  return [...document.querySelectorAll(`#${containerId} input:checked`)].map(i => i.value);
}

function setAuthMode(mode) {
  authMode = mode;
  document.getElementById("tab-login").classList.toggle("active", mode === "login");
  document.getElementById("tab-signup").classList.toggle("active", mode === "signup");
  document.getElementById("signup-fields").classList.toggle("hidden", mode === "login");
  document.getElementById("auth-submit").textContent = mode === "login" ? "Login" : "Create Account";
  document.getElementById("auth-error").textContent = "";
}

async function api(path, opts = {}) {
  const headers = { "Content-Type": "application/json", ...(opts.headers || {}) };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(path, { ...opts, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

document.getElementById("tab-login").addEventListener("click", () => setAuthMode("login"));
document.getElementById("tab-signup").addEventListener("click", () => setAuthMode("signup"));
document.getElementById("auth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  document.getElementById("auth-error").textContent = "";
  const email = document.getElementById("auth-email").value.trim();
  const password = document.getElementById("auth-password").value;
  try {
    let res;
    if (authMode === "login") {
      res = await api("/api/login", { method: "POST", body: JSON.stringify({ email, password }) });
    } else {
      const budgetVal = document.getElementById("auth-budget").value;
      res = await api("/api/signup", {
        method: "POST",
        body: JSON.stringify({
          email,
          password,
          profile: {
            city: document.getElementById("auth-city").value,
            diet: document.getElementById("auth-diet").value,
            allergens: getChecked("auth-allergens"),
            budget: budgetVal ? Number(budgetVal) : 1000,
            address: document.getElementById("auth-address").value.trim(),
          },
        }),
      });
    }
    token = res.token;
    localStorage.setItem("twiggy_token", token);
    await enterApp();
  } catch (err) {
    document.getElementById("auth-error").textContent = err.message;
  }
});

function formatDietLabel(diet = "") {
  if (!diet) return "";
  return diet.charAt(0).toUpperCase() + diet.slice(1);
}

async function enterApp() {
  try {
    userProfile = await api("/api/profile");
    document.getElementById("location-label").textContent = `${userProfile.city} (${formatDietLabel(userProfile.diet)})`;
    document.getElementById("btn-location").classList.remove("hidden");
    document.getElementById("auth-view").classList.add("hidden");
    document.getElementById("app-view").classList.remove("hidden");
    document.getElementById("nav-actions").classList.remove("hidden");
    document.getElementById("btn-open-genie").classList.remove("hidden");
    document.getElementById("mobile-cart-bar").classList.remove("hidden");

    updateDrawerTimeContext();
    const cart = await api("/api/cart");
    renderCart(cart);
    await loadDiscovery();
  } catch {
    logout();
  }
}

function logout() {
  token = "";
  userProfile = null;
  selectedRestaurant = null;
  previewState = { active: false };
  stopOrderPolling();
  closeGenie();
  closeMobileCart();
  localStorage.removeItem("twiggy_token");
  document.getElementById("btn-location").classList.add("hidden");
  document.getElementById("app-view").classList.add("hidden");
  document.getElementById("nav-actions").classList.add("hidden");
  document.getElementById("btn-open-genie").classList.add("hidden");
  document.getElementById("mobile-cart-bar").classList.add("hidden");
  document.getElementById("auth-view").classList.remove("hidden");
}

document.getElementById("btn-logout").addEventListener("click", logout);

/* Header Navigation Actions */
document.getElementById("btn-location").addEventListener("click", openProfile);
document.getElementById("btn-nav-search").addEventListener("click", () => {
  const input = document.getElementById("filter-query");
  input.scrollIntoView({ behavior: "smooth", block: "center" });
  input.focus();
});
document.getElementById("btn-nav-offers").addEventListener("click", () => {
  const cb = document.getElementById("filter-under-300");
  cb.checked = !cb.checked;
  document.getElementById("btn-nav-offers").classList.toggle("active", cb.checked);
  selectedRestaurant = null;
  loadDiscovery();
  document.querySelector(".workspace").scrollIntoView({ behavior: "smooth" });
});
document.getElementById("btn-promo-deals").addEventListener("click", () => {
  document.getElementById("filter-under-300").checked = true;
  document.getElementById("btn-nav-offers").classList.add("active");
  selectedRestaurant = null;
  loadDiscovery();
  document.querySelector(".workspace").scrollIntoView({ behavior: "smooth" });
});

/* Search Suggestions & Filter Controls */
document.getElementById("btn-hero-search").addEventListener("click", () => {
  selectedRestaurant = null;
  loadDiscovery();
  document.querySelector(".workspace").scrollIntoView({ behavior: "smooth" });
});

document.getElementById("search-suggestions").addEventListener("click", (e) => {
  const chip = e.target.closest(".suggest-chip");
  if (!chip) return;
  if (chip.dataset.query) {
    document.getElementById("filter-query").value = chip.dataset.query;
  }
  if (chip.dataset.spice) {
    document.getElementById("filter-spice").value = chip.dataset.spice;
  }
  if (chip.dataset.maxPrice) {
    document.getElementById("filter-under-300").checked = true;
  }
  selectedRestaurant = null;
  loadDiscovery();
  document.querySelector(".workspace").scrollIntoView({ behavior: "smooth" });
});

let filterTimer = null;
document.getElementById("filter-query").addEventListener("input", () => {
  clearTimeout(filterTimer);
  selectedRestaurant = null;
  filterTimer = setTimeout(loadDiscovery, 220);
});
document.getElementById("filter-spice").addEventListener("change", () => {
  selectedRestaurant = null;
  loadDiscovery();
});
document.getElementById("filter-veg").addEventListener("change", () => {
  selectedRestaurant = null;
  loadDiscovery();
});
document.getElementById("filter-under-300").addEventListener("change", () => {
  document.getElementById("btn-nav-offers").classList.toggle("active", document.getElementById("filter-under-300").checked);
  selectedRestaurant = null;
  loadDiscovery();
});
document.getElementById("btn-clear-filters").addEventListener("click", () => {
  document.getElementById("filter-query").value = "";
  document.getElementById("filter-spice").value = "1";
  document.getElementById("filter-veg").checked = false;
  document.getElementById("filter-under-300").checked = false;
  document.getElementById("btn-nav-offers").classList.remove("active");
  selectedCuisine = "";
  selectedRestaurant = null;
  renderCategories();
  document.getElementById("active-category-label").textContent = "Showing all cuisines";
  loadDiscovery();
});

function updateResetVisibility() {
  const dirty = Boolean(
    document.getElementById("filter-query").value.trim() ||
    document.getElementById("filter-spice").value !== "1" ||
    document.getElementById("filter-veg").checked ||
    document.getElementById("filter-under-300").checked ||
    selectedCuisine
  );
  document.getElementById("btn-clear-filters").classList.toggle("hidden", !dirty);
}

/* Discovery & Restaurant Detail Rendering */
async function loadDiscovery() {
  updateResetVisibility();
  document.getElementById("restaurant-detail-view").classList.add("hidden");
  document.getElementById("discovery-view").classList.remove("hidden");

  const params = new URLSearchParams();
  const q = document.getElementById("filter-query").value.trim();
  const minSpice = document.getElementById("filter-spice").value;
  const vegOnly = document.getElementById("filter-veg").checked;
  const under300 = document.getElementById("filter-under-300").checked;
  if (q) params.set("query", q);
  if (selectedCuisine) params.set("cuisine", selectedCuisine);
  if (minSpice) params.set("min_spice", minSpice);
  if (vegOnly) params.set("veg_only", "true");
  if (under300) params.set("max_price", "300");
  params.set("limit", "12");

  const restGrid = document.getElementById("restaurant-grid");
  const dishGrid = document.getElementById("discovery-dish-grid");
  restGrid.innerHTML = `<div class="skeleton-card"></div><div class="skeleton-card"></div><div class="skeleton-card"></div>`;
  dishGrid.innerHTML = `<div class="skeleton-card"></div><div class="skeleton-card"></div><div class="skeleton-card"></div>`;

  try {
    const rests = await api(`/api/restaurants?${params.toString()}`);
    restaurantCache = rests;
    document.getElementById("restaurants-count").textContent = `${rests.length} open in ${userProfile.city}`;

    if (!rests.length) {
      restGrid.innerHTML = `<div class="notice-info">No safe restaurants match your active filters in ${escapeHtml(userProfile.city)}.</div>`;
      dishGrid.innerHTML = "";
      document.getElementById("dishes-count").textContent = "0 dishes";
      return;
    }

    restGrid.innerHTML = "";
    const allDishes = [];

    for (const r of rests) {
      const cuisine = r.cuisine || "Multi-cuisine";
      const coverImg = CUISINE_IMAGES[cuisine] || "/web/images/cat-all.jpg";
      const etas = (r.dishes || []).map(d => d.eta_minutes).filter(Boolean);
      const prices = (r.dishes || []).map(d => d.price).filter(Boolean);
      const etaLabel = etas.length ? `${Math.min(...etas)}-${Math.max(...etas)} min` : "30 min";
      const minPrice = prices.length ? `From Rs ${Math.min(...prices)}` : "";
      const priceBand = r.price_band ? "₹".repeat(r.price_band) : "";

      const card = document.createElement("article");
      card.className = "rest-card";
      card.innerHTML = `
        <div class="rest-cover">
          <img src="${coverImg}" alt="${escapeHtml(r.name)}" loading="lazy" />
          <span class="rest-rating-badge">
            <span class="icon-slot icon-sm" data-icon="star"></span>
            <span>${escapeHtml(r.rating)}</span>
          </span>
        </div>
        <div class="rest-body">
          <h3 class="rest-title">${escapeHtml(r.name)}</h3>
          <div class="rest-cuisine">${escapeHtml(cuisine)}${priceBand ? ` · ${priceBand}` : ""}</div>
          <div class="rest-meta">
            <span class="rest-meta-item"><span class="icon-slot icon-sm" data-icon="clock"></span>${escapeHtml(etaLabel)}</span>
            <span>${escapeHtml(minPrice)}</span>
          </div>
        </div>`;
      hydrateIcons(card);
      card.addEventListener("click", () => openRestaurantDetail(r));
      restGrid.appendChild(card);

      for (const d of r.dishes || []) {
        allDishes.push({ ...d, _cuisine: cuisine });
      }
    }

    document.getElementById("dishes-count").textContent = `${allDishes.length} safe dish${allDishes.length === 1 ? "" : "es"}`;
    renderDishGrid(dishGrid, allDishes, true);
  } catch (err) {
    restGrid.innerHTML = `<div class="notice-error">${escapeHtml(err.message)}</div>`;
    dishGrid.innerHTML = "";
  }
}

async function openRestaurantDetail(restMeta) {
  selectedRestaurant = restMeta;
  document.getElementById("discovery-view").classList.add("hidden");
  document.getElementById("restaurant-detail-view").classList.remove("hidden");

  const cuisine = restMeta.cuisine || "";
  const coverImg = CUISINE_IMAGES[cuisine] || "/web/images/cat-all.jpg";
  document.getElementById("detail-banner").innerHTML = `
    <img src="${coverImg}" alt="${escapeHtml(restMeta.name)}" />
    <div class="detail-info">
      <h2>${escapeHtml(restMeta.name)}</h2>
      <div class="muted">${escapeHtml(cuisine || "Menu")}</div>
      <div class="detail-meta">
        <span class="rest-meta-item"><span class="icon-slot icon-sm" data-icon="star"></span> Rating ${escapeHtml(restMeta.rating)}</span>
        ${restMeta.open_hours ? `<span class="rest-meta-item"><span class="icon-slot icon-sm" data-icon="clock"></span> Open ${escapeHtml(restMeta.open_hours)}</span>` : ""}
      </div>
    </div>`;
  hydrateIcons(document.getElementById("detail-banner"));

  const grid = document.getElementById("detail-dish-grid");
  grid.innerHTML = `<div class="skeleton-card"></div><div class="skeleton-card"></div>`;

  try {
    const dishes = await api(`/api/restaurants/${encodeURIComponent(restMeta.restaurant_id)}/menu`);
    const enriched = dishes.map(d => ({ ...d, _cuisine: cuisine }));
    document.getElementById("detail-menu-title").textContent = `${restMeta.name} Menu`;
    document.getElementById("detail-menu-count").textContent = `${enriched.length} safe dishes`;
    renderDishGrid(grid, enriched, false);
    document.getElementById("restaurant-detail-view").scrollIntoView({ behavior: "smooth" });
  } catch (err) {
    grid.innerHTML = `<div class="notice-error">${escapeHtml(err.message)}</div>`;
  }
}

document.getElementById("btn-back-restaurants").addEventListener("click", () => {
  selectedRestaurant = null;
  document.getElementById("restaurant-detail-view").classList.add("hidden");
  document.getElementById("discovery-view").classList.remove("hidden");
});

function renderDishGrid(container, dishes, showRestaurant) {
  container.innerHTML = "";
  if (!dishes.length) {
    container.innerHTML = `<div class="notice-info">No safe dishes available here for your dietary profile.</div>`;
    return;
  }
  for (const d of dishes) {
    const vegClass = d.veg_type === "veg" ? "veg" : d.veg_type === "egg" ? "egg" : "nonveg";
    const spiceLabel = d.spice_level > 0 ? `Spice ${d.spice_level}/5` : "Mild";
    const allergenNote = d.allergens && d.allergens.length
      ? `Contains: ${d.allergens.join(", ")}`
      : "No listed allergens";
    const subLine = showRestaurant ? `${d.restaurant} · ${allergenNote}` : allergenNote;

    const inCart = currentCart.items.find(i => i.dish_id === d.dish_id);
    const qty = inCart ? inCart.qty : 0;

    const card = document.createElement("article");
    card.className = "dish-card";
    card.dataset.dishId = d.dish_id;
    card.innerHTML = `
      <div class="dish-media"></div>
      <div class="dish-content">
        <div class="dish-title-row">
          <span class="veg-mark ${vegClass}" title="${escapeHtml(d.veg_type)}"></span>
          <h3 class="dish-title">${escapeHtml(d.name)}</h3>
        </div>
        <p class="dish-desc">${escapeHtml(subLine)}</p>
        <div class="dish-stats">
          <span class="dish-stat"><span class="icon-slot icon-sm" data-icon="star"></span>${escapeHtml(d.rating)}</span>
          <span class="dish-stat"><span class="icon-slot icon-sm" data-icon="clock"></span>${escapeHtml(d.eta_minutes)} min</span>
          <span class="dish-stat"><span class="icon-slot icon-sm" data-icon="flame"></span>${escapeHtml(spiceLabel)}</span>
        </div>
        <div class="dish-footer">
          <span class="dish-price">Rs ${escapeHtml(d.price)}</span>
          <div class="dish-action-slot"></div>
        </div>
      </div>`;
    hydrateIcons(card);
    mountDishImage(card.querySelector(".dish-media"), d.dish_id, d.name, "", false);
    renderDishActionSlot(card.querySelector(".dish-action-slot"), d.dish_id, qty, false);
    container.appendChild(card);
  }
}

function renderDishActionSlot(slot, dishId, qty, justAdded) {
  slot.innerHTML = "";
  if (qty > 0) {
    const stepper = document.createElement("div");
    stepper.className = "dish-stepper";
    stepper.innerHTML = `<button type="button" aria-label="Decrease">-</button><span>${qty}</span><button type="button" aria-label="Increase">+</button>`;
    const [decBtn, incBtn] = stepper.querySelectorAll("button");
    decBtn.addEventListener("click", () => setQty(dishId, qty - 1));
    incBtn.addEventListener("click", () => setQty(dishId, qty + 1));
    slot.appendChild(stepper);
  } else {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `btn btn-sm ${justAdded ? "btn-added" : "btn-primary"}`;
    btn.textContent = justAdded ? "Added" : "Add";
    btn.addEventListener("click", async () => {
      const ok = await setQty(dishId, 1);
      if (ok) {
        showToast("Added to cart", "success");
      }
    });
    slot.appendChild(btn);
  }
}

function syncDishCardSteppers() {
  for (const card of document.querySelectorAll(".dish-card[data-dish-id]")) {
    const dishId = card.dataset.dishId;
    const item = currentCart.items.find(i => i.dish_id === dishId);
    renderDishActionSlot(card.querySelector(".dish-action-slot"), dishId, item ? item.qty : 0, false);
  }
}

/* Cart & Budget Progress */
function renderCart(cart) {
  currentCart = cart || { items: [], total: 0 };
  const items = currentCart.items || [];
  const count = items.reduce((s, i) => s + i.qty, 0);
  const label = `${count} item${count === 1 ? "" : "s"}`;

  document.getElementById("cart-count").textContent = label;
  document.getElementById("cart-subtotal").textContent = `Rs ${currentCart.total || 0}`;
  document.getElementById("cart-total").textContent = `Rs ${currentCart.total || 0}`;
  document.getElementById("mobile-cart-count").textContent = label;
  document.getElementById("mobile-cart-total").textContent = `Rs ${currentCart.total || 0}`;

  const budget = userProfile && userProfile.budget ? Number(userProfile.budget) : 1000;
  const total = Number(currentCart.total || 0);
  document.getElementById("cart-budget-label").textContent = `Rs ${total} / Rs ${budget}`;
  const pct = budget > 0 ? Math.min(100, Math.round((total / budget) * 100)) : 0;
  const fill = document.getElementById("budget-fill");
  fill.style.width = `${pct}%`;
  fill.classList.remove("warn", "over");
  if (total > budget) fill.classList.add("over");
  else if (pct >= 80) fill.classList.add("warn");
  document.getElementById("budget-warning").classList.toggle("hidden", !(budget > 0 && total > budget));

  const itemsEl = document.getElementById("cart-items");
  if (!items.length) {
    itemsEl.innerHTML = `
      <div class="cart-empty">
        <div class="cart-empty-icon"><span class="icon-slot" data-icon="shoppingBag"></span></div>
        <strong>Your cart is empty</strong>
        <p>Add dishes from any restaurant menu or ask Genie for suggestions.</p>
      </div>`;
    hydrateIcons(itemsEl);
    previewState = { active: false };
  } else {
    itemsEl.innerHTML = "";
    for (const i of items) {
      const row = document.createElement("div");
      row.className = "cart-item";
      row.innerHTML = `
        <div class="cart-thumb-wrap"></div>
        <div class="cart-item-info">
          <div class="cart-item-name">${escapeHtml(i.name)}</div>
          <div class="cart-item-price">Rs ${escapeHtml(i.price)} x ${escapeHtml(i.qty)} = Rs ${escapeHtml(i.price * i.qty)}</div>
        </div>
        <div class="cart-item-controls">
          <button type="button" class="qty-btn" aria-label="Decrease">-</button>
          <button type="button" class="qty-btn" aria-label="Increase">+</button>
          <button type="button" class="trash-btn" aria-label="Remove"><span class="icon-slot icon-sm" data-icon="trash"></span></button>
        </div>`;
      hydrateIcons(row);
      mountDishImage(row.querySelector(".cart-thumb-wrap"), i.dish_id, i.name, "cart-item-thumb", true);
      const [decBtn, incBtn, remBtn] = row.querySelectorAll("button");
      decBtn.addEventListener("click", () => setQty(i.dish_id, i.qty - 1));
      incBtn.addEventListener("click", () => setQty(i.dish_id, i.qty + 1));
      remBtn.addEventListener("click", () => setQty(i.dish_id, 0));
      itemsEl.appendChild(row);
    }
  }
  syncDishCardSteppers();
  updateConfirmButton();
}

function updateConfirmButton() {
  const btn = document.getElementById("btn-confirm-order");
  const banner = document.getElementById("preview-banner");
  if (!currentCart.items.length) {
    btn.classList.add("hidden");
    banner.classList.add("hidden");
    return;
  }
  btn.classList.remove("hidden");
  if (!previewState.active) {
    banner.classList.add("hidden");
    btn.textContent = "Checkout & Confirm Order";
  } else if (previewState.needs_large_order_confirmation && previewState.large_confirmed) {
    banner.classList.remove("hidden");
    banner.textContent = `Order total is Rs ${previewState.total} (above Rs 2000). Click again to confirm large order.`;
    btn.textContent = "Confirm Large Order";
  } else if (previewState.needs_large_order_confirmation) {
    banner.classList.remove("hidden");
    banner.textContent = `Preview ready (${previewState.restaurant || "Restaurant"}, ~${previewState.eta_minutes || "--"} min). Above Rs 2000 requires two confirmations.`;
    btn.textContent = "Confirm Order";
  } else {
    banner.classList.remove("hidden");
    banner.textContent = `Preview ready (${previewState.restaurant || "Restaurant"}, ~${previewState.eta_minutes || "--"} min).`;
    btn.textContent = "Confirm Order";
  }
}

async function setQty(dish_id, quantity) {
  document.getElementById("cart-error").textContent = "";
  try {
    const cart = await api("/api/cart", { method: "POST", body: JSON.stringify({ dish_id, quantity }) });
    previewState = { active: false };
    renderCart(cart);
    return true;
  } catch (err) {
    document.getElementById("cart-error").textContent = err.message;
    showToast(err.message, "error");
    return false;
  }
}

document.getElementById("btn-confirm-order").addEventListener("click", async () => {
  if (!currentCart.items.length) return;
  closeMobileCart();
  openGenie();
  if (!previewState.active) {
    await sendChatMessage("preview my order");
  } else {
    await sendChatMessage("yes");
  }
});

/* Mobile Cart Drawer */
function openMobileCart() {
  const mount = document.getElementById("cart-panel-mount");
  document.getElementById("mobile-cart-body").appendChild(mount);
  document.getElementById("mobile-cart-backdrop").classList.remove("hidden");
  document.getElementById("mobile-cart-drawer").classList.remove("hidden");
}
function closeMobileCart() {
  const mount = document.getElementById("cart-panel-mount");
  const desktopCol = document.getElementById("desktop-cart-col");
  if (mount && desktopCol && mount.parentElement !== desktopCol) {
    desktopCol.appendChild(mount);
  }
  document.getElementById("mobile-cart-backdrop").classList.add("hidden");
  document.getElementById("mobile-cart-drawer").classList.add("hidden");
}
document.getElementById("btn-open-mobile-cart").addEventListener("click", openMobileCart);
document.getElementById("btn-close-mobile-cart").addEventListener("click", closeMobileCart);
document.getElementById("mobile-cart-backdrop").addEventListener("click", closeMobileCart);

/* Order Tracker */
function renderOrderTracker(order) {
  activeOrder = order;
  const card = document.getElementById("order-tracker-card");
  card.classList.remove("hidden");
  document.getElementById("order-id-badge").textContent = order.order_id;
  document.getElementById("tracker-error").textContent = "";

  const summaryEl = document.getElementById("order-summary");
  summaryEl.innerHTML = `<div><strong>Total: Rs ${escapeHtml(order.total)}</strong></div>`;
  for (const it of order.items || []) {
    const r = document.createElement("div");
    r.className = "order-item-row";
    r.innerHTML = `<div class="cart-thumb-wrap order-item-thumb"></div><span>${escapeHtml(it.qty)}x ${escapeHtml(it.name)} (Rs ${escapeHtml(it.price * it.qty)})</span>`;
    mountDishImage(r.querySelector(".cart-thumb-wrap"), it.dish_id, it.name, "cart-item-thumb", true);
    summaryEl.appendChild(r);
  }

  const cancelled = order.status === "CANCELLED";
  document.getElementById("order-cancelled-banner").classList.toggle("hidden", !cancelled);
  const idx = ORDER_STEPS.indexOf(order.status);

  for (const li of document.querySelectorAll("#tracker-steps li")) {
    const stepIdx = ORDER_STEPS.indexOf(li.dataset.step);
    li.classList.remove("done", "active");
    if (!cancelled && idx >= 0) {
      if (stepIdx < idx || order.status === "DELIVERED") li.classList.add("done");
      else if (stepIdx === idx) li.classList.add("active");
    }
  }

  const canCancel = order.status === "PLACED" || order.status === "ACCEPTED";
  document.getElementById("btn-cancel-order").classList.toggle("hidden", !canCancel);

  if (cancelled || order.status === "DELIVERED") {
    stopOrderPolling();
  } else {
    startOrderPolling(order.order_id);
  }
}

function startOrderPolling(orderId) {
  stopOrderPolling();
  trackerTimer = setInterval(async () => {
    try {
      const updated = await api(`/api/orders/${encodeURIComponent(orderId)}`);
      renderOrderTracker(updated);
    } catch {
      stopOrderPolling();
    }
  }, 5000);
}

function stopOrderPolling() {
  if (trackerTimer) { clearInterval(trackerTimer); trackerTimer = null; }
}

document.getElementById("btn-cancel-order").addEventListener("click", async () => {
  if (!activeOrder) return;
  document.getElementById("tracker-error").textContent = "";
  try {
    const cancelled = await api(`/api/orders/${encodeURIComponent(activeOrder.order_id)}/cancel`, { method: "POST" });
    renderOrderTracker(cancelled);
    showToast("Order cancelled");
  } catch (err) {
    document.getElementById("tracker-error").textContent = err.message;
  }
});

/* Profile Modal */
function openProfile() {
  if (!userProfile) return;
  document.getElementById("prof-address").value = userProfile.address || "";
  document.getElementById("prof-diet").value = userProfile.diet;
  document.getElementById("prof-budget").value = userProfile.budget ?? 1000;
  renderAllergenChecks("prof-allergens", userProfile.allergens || []);
  document.getElementById("prof-error").textContent = "";
  document.getElementById("profile-modal").classList.remove("hidden");
}
function closeProfile() { document.getElementById("profile-modal").classList.add("hidden"); }

document.getElementById("btn-profile").addEventListener("click", openProfile);
document.getElementById("btn-close-profile").addEventListener("click", closeProfile);
document.getElementById("btn-close-profile-x").addEventListener("click", closeProfile);

document.getElementById("profile-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const b = document.getElementById("prof-budget").value;
    userProfile = await api("/api/profile", {
      method: "PATCH",
      body: JSON.stringify({
        address: document.getElementById("prof-address").value.trim(),
        diet: document.getElementById("prof-diet").value,
        allergens: getChecked("prof-allergens"),
        budget: b === "" ? null : Number(b),
      }),
    });
    document.getElementById("location-label").textContent = `${userProfile.city} (${formatDietLabel(userProfile.diet)})`;
    closeProfile();
    renderCart(currentCart);
    showToast("Profile updated", "success");
    if (selectedRestaurant) openRestaurantDetail(selectedRestaurant);
    else loadDiscovery();
  } catch (err) {
    document.getElementById("prof-error").textContent = err.message;
  }
});

/* Genie Slide-Over Drawer & SSE Chat */
function updateDrawerTimeContext() {
  const hr = new Date().getHours();
  let greeting, suggestions;
  if (hr < 12) {
    greeting = "Good morning — breakfast ideas";
    suggestions = ["Light South Indian breakfast under 300", "Healthy veg breakfast"];
  } else if (hr < 16) {
    greeting = "Good afternoon — lunch ideas";
    suggestions = ["Quick lunch under 350", "Spicy biryani or curry"];
  } else if (hr < 20) {
    greeting = "Good evening — snack ideas";
    suggestions = ["Spicy street food under 300", "Dessert under 200"];
  } else {
    greeting = "Good evening — dinner ideas";
    suggestions = ["Spicy dinner under 350", "North Indian dinner"];
  }
  document.getElementById("drawer-greeting").textContent = greeting;
  const box = document.getElementById("drawer-suggestions");
  box.innerHTML = "";
  for (const s of suggestions) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "suggestion-btn";
    btn.textContent = s;
    btn.addEventListener("click", () => sendChatMessage(s));
    box.appendChild(btn);
  }
}

function openGenie() {
  document.getElementById("genie-backdrop").classList.remove("hidden");
  document.getElementById("genie-drawer").classList.remove("hidden");
  document.getElementById("chat-input").focus();
}
function closeGenie() {
  document.getElementById("genie-backdrop").classList.add("hidden");
  document.getElementById("genie-drawer").classList.add("hidden");
}
document.getElementById("btn-open-genie").addEventListener("click", openGenie);
document.getElementById("btn-close-genie").addEventListener("click", closeGenie);
document.getElementById("genie-backdrop").addEventListener("click", closeGenie);

document.getElementById("btn-new-chat").addEventListener("click", () => {
  sessionId = crypto.randomUUID();
  localStorage.setItem("twiggy_session", sessionId);
  previewState = { active: false };
  updateConfirmButton();
  document.getElementById("messages").innerHTML = `
    <div class="msg assistant">
      <div class="msg-body">
        <p>Started a new chat session. Ask me for dishes, set a budget like <em>under 300</em>, or tell me about any allergies.</p>
      </div>
    </div>`;
});

document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = document.getElementById("chat-input");
  const text = input.value.trim();
  if (!text) return;
  input.value = "";
  await sendChatMessage(text);
});

async function sendChatMessage(text) {
  const msgs = document.getElementById("messages");
  const uDiv = document.createElement("div");
  uDiv.className = "msg user";
  uDiv.textContent = text;
  msgs.appendChild(uDiv);

  const aDiv = document.createElement("div");
  aDiv.className = "msg assistant";

  const toolsDetails = document.createElement("details");
  toolsDetails.className = "genie-tools hidden";
  const toolsSummary = document.createElement("summary");
  toolsSummary.textContent = "What Genie did";
  const toolsList = document.createElement("div");
  toolsDetails.appendChild(toolsSummary);
  toolsDetails.appendChild(toolsList);

  const bodyDiv = document.createElement("div");
  bodyDiv.className = "msg-body";
  bodyDiv.textContent = "Checking options...";

  aDiv.appendChild(toolsDetails);
  aDiv.appendChild(bodyDiv);
  msgs.appendChild(aDiv);
  msgs.scrollTop = msgs.scrollHeight;

  const btn = document.getElementById("send-btn");
  const confirmBtn = document.getElementById("btn-confirm-order");
  btn.disabled = true;
  confirmBtn.disabled = true;

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json", "Authorization": `Bearer ${token}` },
      body: JSON.stringify({ message: text, session_id: sessionId }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = "";
    let stepCount = 0;
    const toolEntries = [];
    let fullText = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const frames = buf.split("\n\n");
      buf = frames.pop();
      for (const frame of frames) {
        let ev = "message", dataStr = "";
        for (const line of frame.split("\n")) {
          if (line.startsWith("event: ")) ev = line.slice(7).trim();
          else if (line.startsWith("data: ")) dataStr += line.slice(6);
        }
        if (!dataStr) continue;
        const data = JSON.parse(dataStr);

        if (ev === "tool_call") {
          stepCount += 1;
          toolsDetails.classList.remove("hidden");
          toolsSummary.textContent = `What Genie did (${stepCount} step${stepCount === 1 ? "" : "s"})`;
          const entry = document.createElement("div");
          entry.className = "tool-entry";
          entry.innerHTML = `<strong>${escapeHtml(data.name)}</strong> <code>${escapeHtml(JSON.stringify(data.arguments))}</code><pre>Running...</pre>`;
          toolsList.appendChild(entry);
          toolEntries.push({ name: data.name, pre: entry.querySelector("pre") });
        } else if (ev === "tool_result") {
          const match = [...toolEntries].reverse().find(t => t.name === data.name);
          if (match) {
            match.pre.textContent = JSON.stringify(data.result, null, 2);
          }
        } else if (ev === "cart") {
          renderCart(data);
        } else if (ev === "preview") {
          previewState = data;
          updateConfirmButton();
        } else if (ev === "order") {
          renderOrderTracker(data);
          showToast(`Order ${data.order_id} placed`, "success");
        } else if (ev === "delta") {
          fullText += data.text;
          bodyDiv.innerHTML = renderSafeMarkdown(fullText);
        } else if (ev === "done" && data.cart) {
          renderCart(data.cart);
        } else if (ev === "error") {
          bodyDiv.textContent = `Error: ${data.error}`;
        }
        msgs.scrollTop = msgs.scrollHeight;
      }
    }
  } catch (err) {
    bodyDiv.textContent = `Error: ${err.message}`;
  } finally {
    btn.disabled = false;
    confirmBtn.disabled = false;
  }
}

if (token) enterApp();
