(() => {
  const viewer = document.querySelector('.card-view');
  if (!viewer) return;
  const tabs = [...document.querySelectorAll('.edition-picker a')];
  const cards = [...document.querySelectorAll('.edition')];
  function select(hash) {
    const current = tabs.find(tab => tab.hash === hash) || tabs[0] || {hash: '#classic'};
    tabs.forEach(tab => tab.setAttribute('aria-current', String(tab === current)));
    cards.forEach(card => { card.hidden = '#' + card.id !== current.hash; });
  }
  select(location.hash);
  tabs.forEach(tab => tab.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    history.replaceState(null, '', tab.hash);
    select(tab.hash);
  }));
  window.addEventListener('hashchange', () => select(location.hash));
  if (!viewer.showModal) return;
  document.querySelectorAll('.zoom-card').forEach(link => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey) return;
    event.preventDefault();
    const image = viewer.querySelector('img');
    image.src = link.href;
    image.alt = link.querySelector('img').alt;
    viewer.showModal();
  }));
  viewer.addEventListener('click', () => viewer.close());
})();
