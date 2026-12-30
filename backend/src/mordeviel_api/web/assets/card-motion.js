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
  const titles = new IntersectionObserver(entries => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      const el = e.target;
      titles.unobserve(el);
      if (reduced.matches) continue;
      const letters = Array.from(el.textContent);
      const ink = document.createElement('span');
      ink.setAttribute('aria-hidden','true');
      const original = document.createElement('span');
      original.textContent = el.textContent;
      el.classList.add('writing-card');
      el.replaceChildren(original, ink);
      const start = performance.now();
      function write(now) {
        const count = Math.floor((now-start)/Math.min(48,1100/letters.length));
        if (count >= letters.length || reduced.matches || !el.isConnected) {
          el.classList.remove('writing-card');
          el.textContent = original.textContent;
          return;
        }
        ink.textContent = letters.slice(0,count).join('');
        requestAnimationFrame(write);
      }
      requestAnimationFrame(write);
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
