(() => {
  const header = document.querySelector('#portfolio-header');
  const toggle = header.querySelector('button');
  const nav = header.querySelector('nav');
  const mobile = matchMedia('(max-width: 52rem)');

  function setOpen(open) {
    nav.hidden = mobile.matches && !open;
    toggle.setAttribute('aria-expanded', String(open));
    toggle.textContent = open ? 'Close menu' : 'Menu';
  }

  function sync() {
    const focusInNav = nav.contains(document.activeElement);
    toggle.hidden = !mobile.matches;
    setOpen(false);
    if (mobile.matches && focusInNav) toggle.focus();
  }

  header.dataset.enhanced = '';
  sync();
  mobile.addEventListener('change', sync);
  toggle.addEventListener('click', () => setOpen(nav.hidden));
  header.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mobile.matches && !nav.hidden) {
      setOpen(false);
      toggle.focus();
    }
  });
})();
