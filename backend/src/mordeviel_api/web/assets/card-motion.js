(() => {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if (!window.IntersectionObserver || !Element.prototype.animate || reduced.matches) return;
  const visible = new Set();
  const active = new Set();
  let timer;
  function turn() {
    if (!visible.size || document.hidden || reduced.matches) return;
    const img = visible.values().next().value;
    visible.delete(img);
    visible.add(img);
    if (img.complete && img.naturalWidth && !img.closest('a:focus-visible')) {
      const base = getComputedStyle(img).transform;
      const pose = base === 'none' ? '' : base;
      const spin = img.animate([0, 368, 360].map((angle, i) => ({
        transform: `${pose} perspective(950px) rotateY(${angle}deg)`,
        offset: [0, .83, 1][i],
        easing: 'ease-in-out'
      })), {duration: 1350});
      active.add(spin);
      spin.onfinish = spin.oncancel = () => active.delete(spin);
    }
    timer = setTimeout(turn, 4900);
  }
  function schedule() {
    clearTimeout(timer);
    if (visible.size && !document.hidden && !reduced.matches) timer = setTimeout(turn, 1150);
    else active.forEach(a => a.cancel());
  }
  const cards = new IntersectionObserver(entries => {
    const wasEmpty = !visible.size;
    for (const e of entries) {
      if (e.intersectionRatio >= .35) visible.add(e.target);
      else visible.delete(e.target);
    }
    if (wasEmpty || !visible.size) schedule();
  }, {threshold: .35});
  const seen = new WeakSet();
  const titles = new IntersectionObserver(entries => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target;
      titles.unobserve(el);
      if (reduced.matches || seen.has(el) || !el.isConnected) continue;
      seen.add(el);
      const text = el.textContent;
      if (!text) continue;
      // Each letter occupies its final position, even before it appears.
      const letters = Array.from(text, char => {
        const span = document.createElement('span');
        span.textContent = char;
        return span;
      });
      el.replaceChildren(...letters);
      const interval = Math.min(48, 1100 / letters.length);
      const effects = letters.map((letter, i) => letter.animate(
        [{opacity: 0}, {opacity: 1}],
        {duration: 75, delay: i * interval, fill: 'backwards'}
      ));
      const finish = () => effects.forEach(effect => effect.finish());
      reduced.addEventListener('change', finish, {once: true});
      Promise.allSettled(effects.map(effect => effect.finished)).then(() => {
        reduced.removeEventListener('change', finish);
        if (el.firstChild === letters[0]) el.textContent = text;
      });
    }
  });
  function watch(root) {
    root.querySelectorAll('.shelf img,.portrait img,.role-cards img,.gallery-card img,.lesson img').forEach(i => cards.observe(i));
    root.querySelectorAll('.shelf a > span,.book article h1,.gallery-card h3,.lesson h3').forEach(t => titles.observe(t));
  }
  watch(document);
  const gallery = document.getElementById('gallery-cards');
  if (gallery) new MutationObserver(records => {
    for (const record of records) for (const node of record.removedNodes) {
      node.querySelectorAll?.('img').forEach(i => {cards.unobserve(i);visible.delete(i);});
      node.querySelectorAll?.('h3').forEach(t => titles.unobserve(t));
    }
    watch(gallery);
    schedule();
  }).observe(gallery,{childList:true});
  reduced.addEventListener('change',schedule);
  document.addEventListener('visibilitychange',schedule);
})();
