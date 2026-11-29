/* Filter the displayed research metadata; no scientific computation. */
(function () {
  'use strict';
  const form = document.querySelector('[data-research-filters]');
  if (!form) return;
  const entries = Array.from(document.querySelectorAll('[data-research-entry]'));
  const query = form.elements.query;
  const category = form.elements.category;
  const count = form.querySelector('[data-filter-count]');
  const empty = document.querySelector('[data-filter-empty]');
  const texts = new Map(entries.map(el => [el, el.textContent.toLocaleLowerCase()]));
  function update() {
    const words = query.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let visible = 0;
    entries.forEach(el => {
      const show = (!category.value || el.dataset.category === category.value) && words.every(word => texts.get(el).includes(word));
      el.hidden = !show;
      if (show) visible++;
    });
    count.textContent = visible + ' of ' + entries.length + ' records shown';
    empty.hidden = visible !== 0;
  }
  function revealHash() {
    let id;
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (_) { return; }
    const entry = document.getElementById(id);
    if (!entry || !entry.hasAttribute('data-research-entry')) return;
    if (entry.hidden) { form.reset(); update(); }
    const details = entry.querySelector('details');
    if (details) details.open = true;
  }
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('reset', () => setTimeout(update, 0));
  window.addEventListener('hashchange', revealHash);
  update();
  revealHash();
})();
