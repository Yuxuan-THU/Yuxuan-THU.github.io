(() => {
  'use strict';
  const progress = document.querySelector('.reading-progress');
  const topButton = document.querySelector('.back-top');
  let scheduled = false;
  function update() {
    const maximum = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.width = `${maximum > 0 ? Math.min(100, Math.max(0, window.scrollY / maximum * 100)) : 0}%`;
    if (topButton) topButton.classList.toggle('is-visible', window.scrollY > 480);
    scheduled = false;
  }
  function schedule() {
    if (!scheduled) { scheduled = true; window.requestAnimationFrame(update); }
  }
  window.addEventListener('scroll', schedule, { passive: true });
  window.addEventListener('resize', schedule);
  window.addEventListener('pageshow', schedule);
  if (topButton) topButton.addEventListener('click', () => {
    window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' });
    // Move keyboard focus back to the article after using the floating button.
    document.querySelector('#main-content')?.focus({ preventScroll: true });
  });
  update();
})();
