const slides = document.querySelector('.mg-slides');
const tabs = document.querySelectorAll('.mg figcaption button');
function selectView() {
  const current = Math.round(slides.scrollLeft / slides.clientWidth);
  tabs.forEach((tab, index) => tab.setAttribute('aria-pressed', String(index === current)));
}
tabs.forEach((tab, index) => tab.addEventListener('click', () => {
  slides.scrollTo({left: index * slides.clientWidth,
    behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
}));
slides.addEventListener('scroll', selectView, {passive:true});
selectView();
