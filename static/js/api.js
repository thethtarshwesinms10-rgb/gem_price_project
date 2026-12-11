// Shared helpers used by every page.

// Call the Python API. Sends/receives JSON and throws an Error with the
// server's message when the response is not OK.
async function api(path, { method = "GET", body } = {}) {
  const res = await fetch(path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
    credentials: "same-origin",
  });
  const data = await res.json().catch(() => ({}));
  if (res.status === 401 && path !== "/api/login") {
    window.location.href = "/login"; // session expired or not logged in
  }
  if (!res.ok) {
    const msg = typeof data.detail === "string" ? data.detail : "Something went wrong.";
    const err = new Error(msg);
    err.status = res.status;
    throw err;
  }
  return data;
}

// Show a red (error) or green (success) alert in the #alert box.
function showAlert(message, type = "error") {
  const box = document.getElementById("alert");
  box.textContent = message;
  box.className = `alert alert-${type}`;
  box.hidden = false;
}

function hideAlert() {
  document.getElementById("alert").hidden = true;
}

// Create an element with optional class and text (textContent = no HTML injection).
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
}

function priceRange(gem) {
  const fmt = (n) => "$" + Number(n).toLocaleString("en-US");
  return `${fmt(gem.price_min)} – ${fmt(gem.price_max)}`;
}

async function logout() {
  await api("/api/logout", { method: "POST" });
  window.location.href = "/login";
}

// Country dropdown for phone numbers (every country, from /api/countries).
// Remembers the last choice; otherwise guesses from the browser language
// (ja-JP -> Japan, my -> Myanmar); falls back to Myanmar.
async function setupCountrySelect(selectId) {
  const select = document.getElementById(selectId);
  if (!select) return;
  const countries = await api("/api/countries");
  const names = new Intl.DisplayNames(["en"], { type: "region" });

  const items = countries
    .map((c) => ({ ...c, name: names.of(c.code) || c.code }))
    .sort((a, b) => a.name.localeCompare(b.name));
  select.replaceChildren(
    ...items.map((c) => {
      // Dial code first, so it stays visible when the box is narrow: "+81 Japan".
      const option = el("option", null, `${c.dial} ${c.name}`);
      option.value = c.code;
      return option;
    }),
  );

  const known = new Set(items.map((c) => c.code));
  const fromLanguage = navigator.languages
    .map((lang) => (lang.split("-")[1] || (lang === "my" ? "MM" : "")).toUpperCase())
    .find((code) => known.has(code));
  const saved = localStorage.getItem("gp-country");
  select.value = known.has(saved) ? saved : fromLanguage || "MM";
  select.addEventListener("change", () => localStorage.setItem("gp-country", select.value));
}

// "Show password" checkbox: switch the given inputs between hidden and visible text.
function setupShowPassword(checkboxId, inputIds) {
  const box = document.getElementById(checkboxId);
  if (!box) return;
  box.addEventListener("change", () => {
    for (const id of inputIds) {
      document.getElementById(id).type = box.checked ? "text" : "password";
    }
  });
}
