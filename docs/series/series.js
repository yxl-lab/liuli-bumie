// The chapter picker and the mobile navigation share the masthead.
(() => {
  const picker = document.querySelector('.diptych');
  const trigger = picker.querySelector('summary');
  const nav = document.querySelector('button[aria-controls="nav"]');
  function dismiss(event) {
    if (!picker.contains(event.target)) picker.open = false;
  }
  picker.addEventListener('toggle', () => {
    if (picker.open && nav?.getAttribute('aria-expanded') === 'true') nav.click();
  });
  document.addEventListener('click', dismiss);
  document.addEventListener('focusin', dismiss);
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && picker.open) {
      picker.open = false;
      trigger.focus();
    }
  });
  window.addEventListener('pagehide', () => { picker.open = false; });

  // Invite the viewer only at the end of the feature. No redirect or autoplay.
  const viewer = document.querySelector('#viewer');
  function reset() { viewer.querySelector('.after-film')?.remove(); }
  viewer.addEventListener('ended', event => {
    const clip = event.target;
    if (clip instanceof HTMLVideoElement && /\/media\/(film|liuli)\.mp4$/.test(clip.currentSrc)) {
      reset();
      const invitation = document.querySelector('main .companion').cloneNode(true);
      invitation.classList.add('after-film');
      invitation.querySelector('.chapter-note').remove();
      invitation.querySelector('img').loading = 'eager';
      viewer.append(invitation);
    }
  }, true);
  for (const name of ['play', 'seeking', 'emptied', 'close']) {
    viewer.addEventListener(name, reset, true);
  }
})();
