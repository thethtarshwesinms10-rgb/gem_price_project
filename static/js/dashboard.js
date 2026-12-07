// Dashboard: greet the user, search gems through /api/gems and show result cards.
const results = document.getElementById("results");
const countLine = document.getElementById("result-count");
const searchInput = document.getElementById("q");

function renderGems(gems, query) {
  results.replaceChildren();
  countLine.replaceChildren();

  if (query) {
    countLine.append(`${gems.length} result${gems.length === 1 ? "" : "s"} for “${query}” · `);
    const showAll = el("a", null, "show all");
    showAll.href = "/dashboard";
    countLine.append(showAll);
  }

  if (gems.length === 0) {
    results.append(el("div", "empty", `No gems match “${query}”. Try another name.`));
    return;
  }

  for (const gem of gems) {
    const card = el("a", "gem-card");
    card.href = `/gem/${gem.id}`;
    card.append(
      el("span", "gem-name", gem.name),
      el("span", "gem-mm", gem.myanmar_name),
      el("span", "gem-meta", `${gem.family} · Mohs ${gem.hardness}`),
      el("span", "gem-price", `${priceRange(gem)} / ct`),
    );
    results.append(card);
  }
}

async function search(query) {
  hideAlert();
  try {
    const gems = await api("/api/gems?q=" + encodeURIComponent(query));
    renderGems(gems, query);
  } catch (err) {
    showAlert(err.message);
  }
}

document.getElementById("search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const query = searchInput.value.trim();
  history.replaceState(null, "", query ? `/dashboard?q=${encodeURIComponent(query)}` : "/dashboard");
  search(query);
});

document.getElementById("logout").addEventListener("click", logout);

(async () => {
  const me = await api("/api/me");
  document.getElementById("username").textContent = me.username;
  const query = new URLSearchParams(location.search).get("q") || "";
  searchInput.value = query;
  search(query);
})();
