const NAV = [
  {label:'Home', href:'/'},
  {label:'About', href:'/about'},
  {label:'Services', href:'/services', children:[
    ['Container Handling','/services/container-handling'],
    ['Motor Vehicle Transfer','/services/motor-vehicle-transfer'],
    ['Reefer Handling','/services/reefer-handling'],
    ['Project Cargo','/services/project-cargo'],
    ['Out-of-Gauge Cargo','/services/out-of-gauge-cargo'],
    ['Warehousing','/services/warehousing'],
    ['Loose Cargo Handling','/services/loose-cargo'],
    ['Export Cargo Handling','/services/export-cargo'],
  ]},
  {label:'Shipment enquiry', href:'/tracking'},
];

function buildDrawer(){
  if(document.querySelector('.focus-mobile-drawer')) return;
  const overlay = document.createElement('div');
  overlay.className='focus-mobile-overlay';
  const drawer = document.createElement('aside');
  drawer.className='focus-mobile-drawer';
  drawer.setAttribute('aria-hidden','true');
  const here = location.pathname.replace(/\/+$/,'') || '/';
  const items = NAV.map(item=>{
    if(item.children){
      const open = here.startsWith('/services') ? ' open' : '';
      const links = item.children.map(([t,h])=>`<a href="${h}"${(here===h?' aria-current="page"':'')}>${t}</a>`).join('');
      return `<details${open}><summary>${item.label}</summary><div class="focus-mobile-sub">${links}<a href="/services">All services</a></div></details>`;
    }
    return `<a href="${item.href}"${(here===item.href?' aria-current="page"':'')}>${item.label}</a>`;
  }).join('');
  drawer.innerHTML = `
    <div class="focus-mobile-drawer-head">
      <span class="focus-mobile-drawer-title">Menu</span>
      <button type="button" class="focus-mobile-close" aria-label="Close menu">×</button>
    </div>
    <nav class="focus-mobile-nav" aria-label="Mobile navigation">
      ${items}
      <a class="focus-mobile-cta" href="/quote">Request a Quote</a>
    </nav>`;
  document.body.append(overlay, drawer);

  function setOpen(open){
    drawer.classList.toggle('open', open);
    overlay.classList.toggle('open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    document.body.style.overflow = open ? 'hidden' : '';
    const btn = document.querySelector('.focus-mobile-burger');
    if(btn) btn.setAttribute('aria-expanded', String(open));
  }
  overlay.addEventListener('click', ()=>setOpen(false));
  drawer.querySelector('.focus-mobile-close').addEventListener('click', ()=>setOpen(false));
  drawer.addEventListener('click', (e)=>{ if(e.target.closest('a')) setOpen(false); });
  document.addEventListener('keydown', (e)=>{ if(e.key==='Escape') setOpen(false); });
  window.__focusSetMobileOpen = setOpen;
}

function addBurger(){
  buildDrawer();
  const header = document.querySelector('header');
  const headerRow = header && (header.querySelector('.focus-header-row') ||
    Array.from(header.querySelectorAll('.shell')).find(node =>
      node.querySelector('[data-slot="sheet-trigger"]')));
  if(headerRow){
    headerRow.classList.add('focus-next-header-row');
    const brand = headerRow.querySelector(':scope > a');
    const sheet = headerRow.querySelector('[data-slot="sheet-trigger"]');
    if(brand) brand.classList.add('focus-next-header-brand');
    if(sheet?.parentElement) sheet.parentElement.classList.add('focus-next-header-controls');
  }
  // Redesign header
  const redesignRow = document.querySelector('.focus-header-row');
  if(redesignRow && !redesignRow.querySelector('.focus-mobile-burger')){
    const btn = document.createElement('button');
    btn.type='button'; btn.className='focus-mobile-burger'; btn.setAttribute('aria-label','Open menu'); btn.setAttribute('aria-expanded','false');
    btn.innerHTML='<span></span>';
    btn.addEventListener('click', ()=>{
      const open = btn.getAttribute('aria-expanded') === 'true';
      window.__focusSetMobileOpen(!open);
    });
    // place before nav if exists, else at end
    const nav = redesignRow.querySelector('.focus-nav');
    if(nav) redesignRow.insertBefore(btn, nav); else redesignRow.appendChild(btn);
  }

  // Static Next.js header: replace sheet trigger behavior
  const sheetBtn = document.querySelector('[data-slot="sheet-trigger"]');
  if(sheetBtn && !sheetBtn.dataset.focusBound){
    sheetBtn.dataset.focusBound='1';
    sheetBtn.classList.add('focus-replaced-burger');
    sheetBtn.addEventListener('click', (e)=>{
      e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
      const open = document.querySelector('.focus-mobile-drawer')?.classList.contains('open');
      window.__focusSetMobileOpen(!open);
    }, true);
  }

  addThemeToggle();
}

function currentTheme(){
  return document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
}

function updateThemeToggle(button){
  const dark = currentTheme() === 'dark';
  const label = dark ? 'Switch to light mode' : 'Switch to dark mode';
  button.setAttribute('aria-label', label);
  button.setAttribute('title', label);
  button.setAttribute('aria-pressed', String(dark));
  button.innerHTML = dark
    ? '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"></path></svg>'
    : '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.2 15.3A8.5 8.5 0 0 1 8.7 3.8 8.5 8.5 0 1 0 20.2 15.3Z"></path></svg>';
}

function setTheme(theme){
  document.documentElement.dataset.theme = theme;
  try { localStorage.setItem('focus-theme', theme); } catch (_) {}
  document.querySelectorAll('.focus-theme-toggle').forEach(updateThemeToggle);
}

function addThemeToggle(){
  const header = document.querySelector('header');
  const row = header && (header.querySelector('.focus-header-row') ||
    Array.from(header.querySelectorAll('.shell')).find(node =>
      node.querySelector('.focus-brand, [data-slot="navigation-menu"], [data-slot="sheet-trigger"], .focus-nav')));
  if(!row || row.querySelector('.focus-theme-toggle')) return;
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'focus-theme-toggle';
  button.addEventListener('click', ()=>setTheme(currentTheme() === 'dark' ? 'light' : 'dark'));
  updateThemeToggle(button);
  row.appendChild(button);
}

if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', addBurger); else addBurger();
window.addEventListener('pageshow', addBurger);
