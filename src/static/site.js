/* Shoaib Ahmad portfolio — shared behaviour for every page.
   Everything here is progressive enhancement: pages stay readable and
   navigable when this file fails to load. */
(() => {
  const root = document.documentElement;
  root.classList.add('js');
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------- Mobile navigation ---------- */
  const header = document.querySelector('[data-header]');
  const toggle = header?.querySelector('.nav-toggle');
  const nav = header?.querySelector('#site-nav');
  const mobile = matchMedia('(max-width: 52rem)');

  function setMenu(open, { focusToggle = false } = {}) {
    if (!header || !toggle) return;
    header.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.querySelector('.nav-toggle-label').textContent = open ? 'Close' : 'Menu';
    const use = toggle.querySelector('use');
    use.setAttribute('href', use.getAttribute('href').replace(/#.*$/, `#${open ? 'close' : 'menu'}`));
    if (focusToggle) toggle.focus();
  }

  if (header && toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      setMenu(open);
      if (open) nav.querySelector('a')?.focus();
    });
    header.addEventListener('keydown', event => {
      if (event.key === 'Escape' && header.classList.contains('is-open')) {
        setMenu(false, { focusToggle: true });
      }
    });
    nav.addEventListener('click', event => {
      if (event.target.closest('a') && mobile.matches) setMenu(false);
    });
    document.addEventListener('click', event => {
      if (header.classList.contains('is-open') && !header.contains(event.target)) setMenu(false);
    });
    header.addEventListener('focusout', event => {
      if (mobile.matches && header.classList.contains('is-open') && event.relatedTarget && !header.contains(event.relatedTarget)) {
        setMenu(false);
      }
    });
    mobile.addEventListener('change', () => setMenu(false));
  }

  /* ---------- Project filters ---------- */
  const filterGroup = document.querySelector('[data-filters]');
  if (filterGroup) {
    const buttons = [...filterGroup.querySelectorAll('[data-filter]')];
    const cards = [...document.querySelectorAll('[data-category]')];
    const count = document.querySelector('[data-project-count]');
    const empty = document.querySelector('[data-filter-empty]');
    const categoryUrl = value => {
      const url = new URL(location.href);
      if (value === 'All') url.searchParams.delete('category');
      else url.searchParams.set('category', value);
      return `${url.pathname}${url.search}${url.hash}`;
    };
    const apply = (value, push = false) => {
      let visible = 0;
      cards.forEach(card => {
        const show = value === 'All' || card.dataset.category === value;
        card.hidden = !show;
        if (show) visible += 1;
      });
      buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === value)));
      const label = value === 'All' ? 'all categories' : value;
      count.textContent = `Showing ${visible} of ${cards.length} projects (${label})`;
      if (empty) empty.hidden = visible > 0;
      const nextUrl = categoryUrl(value);
      if (push && nextUrl !== location.pathname + location.search + location.hash) {
        history.pushState({ category: value }, '', nextUrl);
      }
    };
    buttons.forEach(button => button.addEventListener('click', () => apply(button.dataset.filter, true)));
    const valid = ['All', ...new Set(cards.map(card => card.dataset.category))];
    const requested = new URL(location.href).searchParams.get('category');
    apply(valid.includes(requested) ? requested : 'All');
    addEventListener('popstate', () => {
      const value = new URL(location.href).searchParams.get('category') || 'All';
      apply(valid.includes(value) ? value : 'All');
    });
    filterGroup.hidden = false;
  }

  /* ---------- Email draft forms ---------- */
  document.querySelectorAll('[data-draft-form]').forEach(form => {
    const fields = form.querySelector('fieldset');
    const status = form.querySelector('[data-draft-status]');
    const address = form.dataset.address;
    fields.disabled = false;
    const copyButton = form.querySelector('[data-copy-draft]');
    let draft = '';
    const clearDraft = () => {
      if (!draft) return;
      draft = '';
      if (copyButton) copyButton.hidden = true;
      form.querySelector('[data-draft-copy-text]')?.remove();
      status.textContent = '';
    };
    form.addEventListener('input', clearDraft);
    form.addEventListener('change', clearDraft);
    const setError = (input, message) => {
      const id = `${input.id || input.name}-error`;
      let error = document.getElementById(id);
      const descriptions = (input.getAttribute('aria-describedby') || '').split(/\s+/).filter(item => item && item !== id);
      if (message) {
        if (!error) {
          error = document.createElement('p');
          error.id = id;
          error.dataset.inlineError = '';
          error.className = 'field-error';
          input.parentElement.append(error);
        }
        error.textContent = message;
        descriptions.push(id);
        input.setAttribute('aria-invalid', 'true');
      } else {
        error?.remove();
        input.removeAttribute('aria-invalid');
      }
      if (descriptions.length) input.setAttribute('aria-describedby', descriptions.join(' '));
      else input.removeAttribute('aria-describedby');
    };
    form.addEventListener('submit', event => {
      event.preventDefault();
      clearDraft();
      const data = new FormData(form);
      const name = String(data.get('name')).trim();
      const email = String(data.get('email')).trim();
      const topic = String(data.get('topic') || 'Project enquiry').trim();
      const message = String(data.get('message')).trim();
      setError(form.elements.name, name ? '' : 'Enter your name.');
      setError(form.elements.email, /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) ? '' : 'Enter a valid email address.');
      setError(form.elements.message, message.length >= 10 ? '' : 'Enter at least 10 characters.');
      if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || message.length < 10) {
        status.textContent = 'Please correct the marked fields.';
        form.querySelector('[aria-invalid="true"]')?.focus();
        return;
      }
      const subject = `${topic} — from ${name}`;
      const body = `Name: ${name}\nEmail: ${email}\nTopic: ${topic}\n\n${message}`;
      draft = `To: ${address}\nSubject: ${subject}\n\n${body}`;
      status.textContent = `Opening your email app with a draft to ${address}. Review it and press send there. If nothing opens, email ${address} directly.`;
      if (copyButton) copyButton.hidden = false;
      window.location.href = `mailto:${address}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
    });
    copyButton?.addEventListener('click', async () => {
      const currentDraft = draft;
      if (!currentDraft) return;
      try {
        await navigator.clipboard.writeText(currentDraft);
        if (currentDraft !== draft) return;
        status.textContent = 'Draft copied. Paste it into your email app.';
      } catch {
        if (currentDraft !== draft) return;
        status.textContent = 'Could not access the clipboard. Select and copy the draft below.';
        let textarea = form.querySelector('[data-draft-copy-text]');
        if (!textarea) {
          textarea = document.createElement('textarea');
          textarea.dataset.draftCopyText = '';
          textarea.readOnly = true;
          textarea.setAttribute('aria-label', 'Email draft');
          form.append(textarea);
        }
        textarea.value = draft;
        textarea.select();
      }
    });
  });

  /* ---------- Illustrative Oracle APEX LOV example ---------- */
  document.querySelectorAll('[data-lov-demo]').forEach(demo => {
    const employees = [
      ['KING', 'President', 10], ['CLARK', 'Manager', 10], ['MILLER', 'Clerk', 10],
      ['JONES', 'Manager', 20], ['SCOTT', 'Analyst', 20], ['ADAMS', 'Clerk', 20], ['FORD', 'Analyst', 20],
      ['BLAKE', 'Manager', 30], ['ALLEN', 'Salesman', 30], ['WARD', 'Salesman', 30], ['TURNER', 'Salesman', 30],
    ];
    const select = demo.querySelector('select');
    const list = demo.querySelector('[data-lov-rows]');
    const state = demo.querySelector('[data-lov-state]');
    const summary = demo.querySelector('[data-lov-summary]');
    const render = () => {
      const dept = Number(select.value);
      const rows = employees.filter(row => row[2] === dept);
      list.replaceChildren(...rows.map(([name, job]) => {
        const tr = document.createElement('tr');
        [name, job].forEach(text => {
          const td = document.createElement('td');
          td.textContent = text;
          tr.append(td);
        });
        return tr;
      }));
      state.textContent = `P10_DEPT_ID = ${dept}`;
      summary.textContent = `${rows.length} employees in ${select.selectedOptions[0].text}`;
    };
    select.addEventListener('change', render);
    render();
  });

  /* ---------- Footer year ---------- */
  document.querySelectorAll('[data-year]').forEach(el => { el.textContent = String(new Date().getFullYear()); });

  /* ---------- Scroll reveal (opacity/transform only) ---------- */
  const revealItems = document.querySelectorAll('[data-reveal]');
  if ('IntersectionObserver' in window && !reduceMotion.matches && revealItems.length) {
    root.classList.add('reveal-ready');
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          observer.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    revealItems.forEach(item => observer.observe(item));
    // Printing should never catch content mid-animation.
    addEventListener('beforeprint', () => revealItems.forEach(item => item.classList.add('is-visible')));
  }
})();
