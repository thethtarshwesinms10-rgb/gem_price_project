// Gem detail page: read the id from the URL (/gem/3) and load /api/gems/3.
document.getElementById("logout").addEventListener("click", logout);

(async () => {
  const id = location.pathname.split("/").pop();
  try {
    const gem = await api(`/api/gems/${encodeURIComponent(id)}`);
    document.title = `${gem.name} · Gems' Paradise`;
    document.getElementById("gem-name").textContent = gem.name;
    document.getElementById("gem-mm").textContent = gem.myanmar_name;
    document.getElementById("gem-desc").textContent = gem.description;

    const facts = [
      ["Mineral family", gem.family],
      ["Colour", gem.color],
      ["Hardness (Mohs)", gem.hardness],
      ["Chemical formula", gem.formula],
      ["Main sources", gem.origins],
      ["Indicative price", `${priceRange(gem)} per carat`],
    ];
    const list = document.getElementById("facts");
    for (const [label, value] of facts) {
      const item = el("div");
      item.append(el("dt", null, label), el("dd", null, value));
      list.append(item);
    }
    list.lastChild.querySelector("dd").classList.add("gem-price");
    document.getElementById("gem").hidden = false;
  } catch (err) {
    showAlert(err.message);
  }
})();
