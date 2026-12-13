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
  {label:'Facilities', href:'/facilities'},
  {label:'FAQs', href:'/faqs'},
  {label:'News', href:'/news'},
  {label:'Contact', href:'/contact'},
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
  // Redesign header
  const headerRow = document.querySelector('.focus-header-row');
  if(headerRow && !headerRow.querySelector('.focus-mobile-burger')){
    const btn = document.createElement('button');
    btn.type='button'; btn.className='focus-mobile-burger'; btn.setAttribute('aria-label','Open menu'); btn.setAttribute('aria-expanded','false');
    btn.innerHTML='<span></span>';
    btn.addEventListener('click', ()=>{
      const open = btn.getAttribute('aria-expanded') === 'true';
      window.__focusSetMobileOpen(!open);
    });
    // place before nav if exists, else at end
    const nav = headerRow.querySelector('.focus-nav');
    if(nav) headerRow.insertBefore(btn, nav); else headerRow.appendChild(btn);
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
}

if(document.readyState==='loading') document.addEventListener('DOMContentLoaded', addBurger); else addBurger();
window.addEventListener('pageshow', addBurger);
