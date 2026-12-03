(() => {
  const input = document.getElementById("mkdocs-search-query");
  const defaultResults = document.getElementById("mkdocs-search-results");
  if (!input || !defaultResults) return;

  const chineseResults = document.createElement("div");
  chineseResults.className = defaultResults.className;
  chineseResults.setAttribute("aria-live", "polite");
  defaultResults.after(chineseResults);
  let index;
  let revision = 0;

  async function update() {
    const request = ++revision;
    const query = input.value.trim();
    // Keep MkDocs' normal search for command names and options. Its default tokenizer
    // does not segment Chinese prose, so look up Chinese phrases in the same index.
    const chinese = /\p{Script=Han}/u.test(query);
    defaultResults.hidden = chinese;
    chineseResults.hidden = !chinese;
    if (!chinese) return;

    chineseResults.textContent = "正在搜索…";
    try {
      index ??= fetch("search/search_index.json").then((response) => {
        if (!response.ok) throw new Error("Search index unavailable");
        return response.json();
      });
      const { docs } = await index;
      if (request !== revision) return;
      const terms = query.toLowerCase().split(/\s+/u);
      const matches = docs.filter(({ title, text }) =>
        terms.every((term) => `${title} ${text}`.toLowerCase().includes(term)));
      chineseResults.textContent = matches.length ? "" : "没有搜到结果";
      for (const { location: target, title, text } of matches.slice(0, 16)) {
        const article = document.createElement("article");
        const heading = document.createElement("h3");
        const link = document.createElement("a");
        const summary = document.createElement("p");
        link.href = target || "index.html";
        link.textContent = title;
        const start = Math.max(0, text.toLowerCase().indexOf(terms[0]) - 35);
        summary.textContent = text.slice(start, start + 150);
        heading.append(link);
        article.append(heading, summary);
        chineseResults.append(article);
      }
    } catch {
      index = undefined;
      if (request === revision) chineseResults.textContent = "搜索索引加载失败，请刷新页面重试。";
    }
  }

  if (!input.value) input.value = new URLSearchParams(location.search).get("q") || "";
  input.addEventListener("input", update);
  update();
})();
