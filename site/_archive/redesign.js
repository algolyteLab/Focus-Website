const header = document.querySelector('.focus-header-row');
const menuButton = header.querySelector('.focus-toggle');
const groups = [...header.querySelectorAll('.focus-group')];
header.dataset.interactive = '';

if (document.querySelector('.focus-hero')) {
  const homepageHeader = header.closest('.focus-header');
  const updateHeader = () => homepageHeader.toggleAttribute('data-scrolled', window.scrollY > 16);
  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });
  window.addEventListener('pageshow', updateHeader);
}

function closeGroups(except) {
  for (const group of groups) {
    if (group !== except && group.open) group.open = false;
  }
}

menuButton.addEventListener('click', () => {
  const wasOpen = menuButton.getAttribute('aria-expanded') === 'true';
  menuButton.setAttribute('aria-expanded', String(!wasOpen));
  if (wasOpen) closeGroups();
});

for (const group of groups) {
  group.addEventListener('toggle', () => {
    if (group.open) closeGroups(group);
  });
}

document.addEventListener('click', (event) => {
  if (!header.contains(event.target)) {
    closeGroups();
    menuButton.setAttribute('aria-expanded', 'false');
  }
});

header.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const activeGroup = event.target.closest('.focus-group[open]');
  if (activeGroup) {
    activeGroup.open = false;
    activeGroup.querySelector('summary').focus();
  } else if (menuButton.getAttribute('aria-expanded') === 'true') {
    menuButton.setAttribute('aria-expanded', 'false');
    menuButton.focus();
  }
});

const customImages = document.querySelectorAll(
  '.focus-brand img, .focus-hero-media img, .focus-page-media img, .focus-service-media img, .focus-award-photo img',
);
for (const image of customImages) {
  image.addEventListener('error', () => { image.hidden = true; }, { once: true });
  if (image.complete && image.naturalWidth === 0) image.hidden = true;
}

const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
const cargoVideo = document.getElementById('focus-cargo-video');
if (cargoVideo && !motionPreference.matches && 'IntersectionObserver' in window) {
  const videoObserver = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    videoObserver.disconnect();
    if (!motionPreference.matches) cargoVideo.play().catch(() => {});
  }, { threshold: 0.25 });
  videoObserver.observe(cargoVideo);
}
const logoMotionButton = document.querySelector('.focus-logo-motion');
if (logoMotionButton) {
  const logos = logoMotionButton.closest('.focus-organizations');
  let paused = false;
  const updateLogoMotion = () => {
    logoMotionButton.hidden = motionPreference.matches;
    if (motionPreference.matches) {
      delete logos.dataset.logoMotion;
    } else {
      logos.dataset.logoMotion = paused ? 'paused' : 'playing';
    }
    logoMotionButton.textContent = paused ? 'Resume logo scrolling' : 'Pause logo scrolling';
  };
  logoMotionButton.addEventListener('click', () => {
    paused = !paused;
    updateLogoMotion();
  });
  motionPreference.addEventListener('change', updateLogoMotion);
  updateLogoMotion();
}

if (!motionPreference.matches && 'IntersectionObserver' in window && Element.prototype.animate) {
  const runningReveals = new Set();
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      observer.unobserve(entry.target);
      if (motionPreference.matches || entry.target.matches(':focus-within')) continue;

      // Elements already visible on load remain steady while the hero enters.
      if (entry.boundingClientRect.top < window.innerHeight * .75) continue;
      const siblings = entry.target.parentElement.children;
      const cardOffset = entry.target.matches('.focus-service')
        ? Array.from(siblings).slice(0, 8).indexOf(entry.target) : 0;
      const animation = entry.target.animate(
        [{ opacity: 0.35, transform: 'translateY(24px)' }, { opacity: 1, transform: 'translateY(0)' }],
        { duration: 680, delay: Math.max(0, cardOffset % 3) * 70, easing: 'cubic-bezier(.22, 1, .36, 1)', fill: 'backwards' },
      );
      const cancelOnFocus = () => animation.cancel();
      runningReveals.add(animation);
      animation.onfinish = animation.oncancel = () => {
        runningReveals.delete(animation);
        entry.target.removeEventListener('focusin', cancelOnFocus);
      };
      entry.target.addEventListener('focusin', cancelOnFocus);
    }
  }, { rootMargin: '0px 0px -32px 0px' });

  for (const section of document.querySelectorAll(
    '.focus-section-heading, .focus-service, .focus-award-photo, .focus-award-copy, .focus-metrics, .focus-contact-panel > .focus-wrap, .focus-world-map, .focus-contact-video',
  )) {
    observer.observe(section);
  }

  motionPreference.addEventListener('change', (event) => {
    if (!event.matches) return;
    observer.disconnect();
    for (const animation of runningReveals) animation.cancel();
  });
}

for (const form of document.querySelectorAll('main form')) {
  if (form.matches('.focus-enquiry-form')) {
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      const fields = new FormData(form);
      const subject = 'Focus CFS enquiry: ' + fields.get('service');
      const body = [
        'Name: ' + fields.get('name'),
        'Email: ' + fields.get('email'),
        'Phone: ' + fields.get('phone'),
        '',
        fields.get('message'),
      ].join('\r\n');
      window.location.href = 'mailto:info@focus.co.ke?subject=' + encodeURIComponent(subject)
        + '&body=' + encodeURIComponent(body);
    });
    form.hidden = false;
    continue;
  }
  const notice = document.createElement('p');
  notice.className = 'focus-form-notice';
  notice.tabIndex = -1;
  notice.textContent = 'Local preview. To reach Focus CFS, email info@focus.co.ke or call +254 020 217 1576.';
  form.before(notice);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    notice.focus();
  });
}
