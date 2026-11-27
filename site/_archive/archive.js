(() => {
  // The captured site has HTML for each route, so use the browser's normal
  // navigation instead of asking a production Next.js server for route data.
  window.addEventListener('click', (event) => {
    const link = event.target instanceof Element && event.target.closest('a[href]');
    if (link && link.origin === location.origin) {
      event.stopPropagation();
    }
  }, true);

  window.addEventListener('submit', (event) => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement)) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (form.querySelector('[data-archive-status]')) return;
    const notice = document.createElement('p');
    notice.dataset.archiveStatus = '';
    notice.setAttribute('role', 'status');
    notice.textContent = 'This form is a preview. Submissions are disabled in the local archive.';
    form.append(notice);
  }, true);

  function replaceText(element, value) {
    if (!element || element.textContent === value) return;
    element.textContent = value;
  }

  function addStaffLink() {
    const footer = document.querySelector('footer');
    if (!footer || footer.querySelector('[data-staff-link]')) return;
    const link = document.createElement('a');
    link.href = '/admin';
    link.dataset.staffLink = '';
    link.className = 'mx-auto block w-fit px-4 py-3 text-sm underline underline-offset-4';
    link.textContent = 'Staff sign-in';
    footer.append(link);
  }

  function updateImage(image, record) {
    if (!image) return;
    if (!record.image) {
      if (!image.hidden) image.hidden = true;
      return;
    }
    image.hidden = false;
    if (image.getAttribute('src') !== record.image) {
      image.removeAttribute('srcset');
      image.removeAttribute('sizes');
      image.src = record.image;
    }
    if (image.alt !== record.alt) image.alt = record.alt || '';
  }

  function showServiceEdits(records, path) {
    if (!records.length) return;
    const anchors = [...document.querySelectorAll('main [data-slot="card-title"] a[href^="/services/"]')];
    const collection = anchors[0]?.closest('section');
    for (const item of records) {
      const originals = anchors.filter((anchor) => anchor.pathname === item.destination);
      for (const anchor of originals) {
        const card = anchor.closest('[data-slot="card"]');
        if (!card) continue;
        const gridItem = card.parentElement?.classList.contains('reveal') ? card.parentElement : card;
        if (item.status !== 'Published') {
          gridItem.style.display = 'none';
          continue;
        }
        gridItem.style.removeProperty('display');
        replaceText(anchor, item.title);
        replaceText(card.querySelector('[data-slot="card-description"]'), item.body);
        updateImage(card.querySelector('img'), item);
      }
      if (originals.length || path !== '/' || !collection || item.status !== 'Published') continue;
      let newServices = collection.querySelector('[data-cms-new-services]');
      if (!newServices) {
        newServices = document.createElement('div');
        newServices.dataset.cmsNewServices = '';
        newServices.className = 'mx-auto mt-8 grid max-w-7xl gap-6 px-6 sm:grid-cols-2 lg:grid-cols-3';
        collection.append(newServices);
      }
      if ([...newServices.children].some((card) => card.dataset.cmsService === item.key)) continue;
      const card = document.createElement('article');
      card.dataset.cmsService = item.key;
      card.className = 'overflow-hidden rounded-xl border border-steel-200 bg-white';
      if (item.image) {
        const image = document.createElement('img');
        image.className = 'aspect-video w-full object-cover';
        image.loading = 'lazy';
        updateImage(image, item);
        card.append(image);
      }
      const copy = document.createElement('div');
      copy.className = 'space-y-2 p-5';
      const heading = document.createElement('h3');
      const link = document.createElement('a');
      link.href = item.destination;
      link.className = 'font-semibold text-navy-950 underline-offset-4 hover:underline';
      link.textContent = item.title;
      heading.append(link);
      const text = document.createElement('p');
      text.textContent = item.body;
      copy.append(heading, text);
      card.append(copy);
      newServices.append(card);
    }
  }

  function showStatistics(records) {
    if (!records.length) return;
    const oldCard = document.querySelector('main [class*="group/stat"]');
    const original = oldCard?.parentElement;
    if (!original || original.nextElementSibling?.matches('[data-cms-statistics]')) return;
    const replacement = document.createElement('div');
    replacement.dataset.cmsStatistics = '';
    replacement.className = 'grid gap-4 sm:grid-cols-2 lg:grid-cols-4';
    for (const record of records.filter((item) => item.status === 'Published')) {
      const card = document.createElement('div');
      card.className = 'rounded-xl border border-steel-200 bg-white p-5 font-semibold text-navy-950';
      card.textContent = record.title;
      replacement.append(card);
    }
    original.hidden = true;
    original.style.display = 'none';
    original.after(replacement);
  }

  function showNavigation(records) {
    const header = document.querySelector('header');
    const sheet = document.querySelector('[data-slot="sheet-content"]');
    const desktop = header?.querySelector('nav ul');
    const mobile = sheet?.querySelector('nav ul, nav') || sheet?.querySelector('a[href="/about"]')?.closest('ul');
    applyNavigation(records, desktop, header);
    applyNavigation(records, mobile, null);
  }

  function applyNavigation(records, list, header) {
    if (!list) return;
    for (const edit of records) {
      const oldPath = edit.original_destination || edit.destination;
      const labels = [...list.querySelectorAll('a')].filter((node) =>
        node.dataset.cmsNav === edit.key || node.getAttribute('href') === oldPath);
      const trigger = oldPath === '/services' ? header?.querySelector('[data-slot="navigation-menu-trigger"]') : null;
      if (trigger) {
        if (oldPath === edit.destination) labels.push(trigger);
        else trigger.style.display = 'none';
      }
      if (!labels.length && (!edit.original_destination || trigger) && edit.status !== 'Hidden') {
        const item = document.createElement('a');
        item.href = edit.destination;
        item.className = 'inline-flex px-2 py-2 text-sm font-medium text-navy-900';
        item.dataset.cmsNav = edit.key;
        item.textContent = edit.title;
        if (list.matches('ul')) {
          const entry = document.createElement('li');
          entry.append(item);
          list.append(entry);
        } else list.append(item);
      }
      for (const label of labels) {
        label.dataset.cmsNav = edit.key;
        const visibility = edit.status === 'Hidden' ? 'none' : '';
        if (label.style.display !== visibility) label.style.display = visibility;
        if (edit.status === 'Hidden') continue;
        if (label instanceof HTMLAnchorElement && label.getAttribute('href') !== edit.destination) label.href = edit.destination;
        const text = [...label.childNodes].find((node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim());
        if (text && text.textContent.trim() !== edit.title) text.textContent = edit.title;
      }
    }
  }

  function showPublicEdits(config) {
    addStaffLink();
    const path = location.pathname.replace(/\/$/, '') || '/';
    const [hero] = config.hero;
    if (hero && path === '/') {
      const headline = document.querySelector('main h1');
      if (headline) {
        replaceText(headline, hero.title);
        headline.style.whiteSpace = 'pre-line';
        replaceText(headline.nextElementSibling, hero.body);
        updateImage(headline.closest('section')?.querySelector('img'), hero);
      }
    }

    showServiceEdits(config.services, path);
    if (path === '/') showStatistics(config.statistics);

    const seo = config.seo.find((item) => item.destination === path);
    if (seo) {
      if (document.title !== seo.title) document.title = seo.title;
      const description = document.querySelector('meta[name="description"]');
      if (description && description.content !== seo.body) description.content = seo.body;
    }

    showNavigation(config.navigation);
  }

  window.addEventListener('DOMContentLoaded', async () => {
    const config = { hero: [], navigation: [], seo: [], services: [], statistics: [] };
    try {
      const response = await fetch('/_archive/site-content.json');
      if (response.ok) Object.assign(config, await response.json());
    } catch {
      // The captured pages still work if the archive is served as static files.
    }
    showPublicEdits(config);
    const observer = new MutationObserver(() => showPublicEdits(config));
    observer.observe(document.body, { childList: true, subtree: true });
  }, { once: true });
})();
