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
  '.focus-brand img, .focus-hero-media img, .focus-page-media img, .focus-service-media img, .focus-capabilities-photo img, .focus-award-photo img, .focus-contact-map img',
);
for (const image of customImages) {
  image.addEventListener('error', () => { image.hidden = true; }, { once: true });
  if (image.complete && image.naturalWidth === 0) image.hidden = true;
}

const motionPreference = window.matchMedia('(prefers-reduced-motion: reduce)');
const logos = document.querySelector('.focus-organizations');
if (logos) {
  const updateLogoMotion = () => {
    if (motionPreference.matches) {
      delete logos.dataset.logoMotion;
    } else {
      logos.dataset.logoMotion = 'playing';
    }
  };
  motionPreference.addEventListener('change', updateLogoMotion);
  updateLogoMotion();
}

for (const carousel of document.querySelectorAll('[data-services-carousel]')) {
  const track = carousel.querySelector('[data-services-track]');
  const cards = [...track.children];
  const previous = carousel.querySelector('[data-carousel-prev]');
  const next = carousel.querySelector('[data-carousel-next]');
  const dots = [...carousel.querySelectorAll('[data-carousel-dot]')];
  let activeIndex = 0;
  let swipeStartX = null;
  let swipeStartY = null;
  let swipePointerId = null;
  let suppressClick = false;

  const render = () => {
    const style = window.getComputedStyle(track);
    const gap = parseFloat(style.columnGap) || 0;
    const cardWidth = cards[0]?.getBoundingClientRect().width || 0;
    const step = cardWidth + gap;
    const visibleCount = window.matchMedia('(max-width: 42rem)').matches ? 1
      : window.matchMedia('(max-width: 65rem)').matches ? 2 : 3;
    const lastStart = Math.max(0, cards.length - visibleCount);
    activeIndex = Math.min(activeIndex, lastStart);
    track.style.transform = `translateX(${-activeIndex * step}px)`;
    previous.disabled = activeIndex === 0;
    next.disabled = activeIndex >= lastStart;
    dots.forEach((dot, index) => {
      dot.hidden = index > lastStart;
      if (index === activeIndex) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
  };

  previous.addEventListener('click', () => {
    activeIndex = Math.max(0, activeIndex - 1);
    render();
  });
  next.addEventListener('click', () => {
    activeIndex += 1;
    render();
  });
  dots.forEach((dot, index) => dot.addEventListener('click', () => {
    activeIndex = index;
    render();
  }));
  carousel.addEventListener('pointerdown', (event) => {
    if (!['touch', 'pen'].includes(event.pointerType)) return;
    swipeStartX = event.clientX;
    swipeStartY = event.clientY;
    swipePointerId = event.pointerId;
    suppressClick = false;
    carousel.setPointerCapture(event.pointerId);
  });
  carousel.addEventListener('pointerup', (event) => {
    if (event.pointerId !== swipePointerId || swipeStartX === null) return;
    const deltaX = event.clientX - swipeStartX;
    const deltaY = event.clientY - swipeStartY;
    const threshold = Math.max(40, (cards[0]?.getBoundingClientRect().width || 0) * .15);
    if (Math.abs(deltaX) > threshold && Math.abs(deltaX) > Math.abs(deltaY)) {
      activeIndex += deltaX < 0 ? 1 : -1;
      activeIndex = Math.max(0, Math.min(activeIndex, cards.length - 1));
      suppressClick = true;
      render();
    }
    swipeStartX = null;
    swipeStartY = null;
    swipePointerId = null;
  });
  carousel.addEventListener('pointercancel', () => {
    swipeStartX = null;
    swipeStartY = null;
    swipePointerId = null;
  });
  carousel.addEventListener('click', (event) => {
    if (!suppressClick) return;
    event.preventDefault();
    event.stopPropagation();
    suppressClick = false;
  }, true);
  window.addEventListener('resize', render);
  render();
}

const sectionNavigation = document.querySelector('.focus-section-nav');
if (sectionNavigation) {
  const sections = [...document.querySelectorAll('[data-scroll-section]')];
  const control = sectionNavigation.querySelector('[data-scroll-control]');

  if (sections.length > 1) {
    let animationFrame = 0;
    let settleFrame = 0;
    let pendingIndex = null;
    let direction = 'down';

    const sectionTitle = (section) => (
      section.dataset.scrollLabel
      || section.querySelector('h1, h2')?.innerText.replace(/\s+/g, ' ').trim()
      || 'section'
    );

    const setControlDirection = (index) => {
      direction = index === sections.length - 1 ? 'up' : 'down';
      const targetIndex = index + (direction === 'down' ? 1 : -1);
      const action = direction === 'down' ? 'Next' : 'Previous';
      const label = `${action} section: ${sectionTitle(sections[targetIndex])}`;
      control.dataset.direction = direction;
      control.setAttribute('aria-label', label);
      control.title = label;
    };

    const currentIndex = () => {
      const threshold = Math.min(window.innerHeight * .4, window.innerHeight - 80);
      let index = 0;
      for (let candidate = 1; candidate < sections.length; candidate += 1) {
        const targetThreshold = sections[candidate].matches('.focus-footer') ? 96 : threshold;
        if (sections[candidate].getBoundingClientRect().top > targetThreshold) break;
        index = candidate;
      }
      if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) {
        return sections.length - 1;
      }
      return index;
    };

    const updateControls = () => {
      animationFrame = 0;
      setControlDirection(currentIndex());
      sectionNavigation.hidden = false;
    };

    const scheduleUpdate = () => {
      if (!animationFrame) animationFrame = window.requestAnimationFrame(updateControls);
    };

    const move = () => {
      const index = pendingIndex === null ? currentIndex() : pendingIndex;
      direction = index === sections.length - 1 ? 'up' : 'down';
      const offset = direction === 'down' ? 1 : -1;
      const targetIndex = Math.max(0, Math.min(sections.length - 1, index + offset));
      pendingIndex = targetIndex;
      const target = sections[targetIndex];
      const targetMargin = parseFloat(window.getComputedStyle(target).scrollMarginTop) || 0;
      target.scrollIntoView({
        behavior: motionPreference.matches ? 'auto' : 'smooth',
        block: 'start',
      });
      scheduleUpdate();

      if (settleFrame) window.cancelAnimationFrame(settleFrame);
      const startedAt = performance.now();
      const releasePendingTarget = () => {
        const atDocumentBottom = window.scrollY + window.innerHeight
          >= document.documentElement.scrollHeight - 2;
        const targetAligned = Math.abs(target.getBoundingClientRect().top - targetMargin) <= 3;
        const targetReached = targetAligned
          || (targetIndex === sections.length - 1 && atDocumentBottom);
        if (targetReached || performance.now() - startedAt >= 3000) {
          pendingIndex = null;
          settleFrame = 0;
          scheduleUpdate();
          return;
        }
        settleFrame = window.requestAnimationFrame(releasePendingTarget);
      };
      settleFrame = window.requestAnimationFrame(releasePendingTarget);
    };

    control.addEventListener('click', move);
    window.addEventListener('scroll', scheduleUpdate, { passive: true });
    window.addEventListener('scrollend', () => {
      pendingIndex = null;
      scheduleUpdate();
    });
    window.addEventListener('resize', scheduleUpdate);
    window.addEventListener('pageshow', scheduleUpdate);
    window.addEventListener('hashchange', scheduleUpdate);
    updateControls();
  }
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
      const staggered = entry.target.matches('.focus-service, .focus-capabilities-list li');
      const cardOffset = staggered ? Array.from(siblings).indexOf(entry.target) : 0;
      const heading = entry.target.matches('.focus-organizations h2, .focus-capabilities-content');
      const animation = entry.target.animate(
        heading
          ? [{ opacity: 0, transform: 'translateX(-28px)' }, { opacity: 1, transform: 'translateX(0)' }]
          : [{ opacity: 0.35, transform: 'translateY(24px)' }, { opacity: 1, transform: 'translateY(0)' }],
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
    '.focus-section-heading, .focus-organizations h2, .focus-service, .focus-capabilities-photo, .focus-capabilities-content, .focus-capabilities-list li, .focus-award-photo, .focus-award-copy, .focus-contact-panel > .focus-wrap, .focus-contact-map',
  )) {
    observer.observe(section);
  }

  motionPreference.addEventListener('change', (event) => {
    if (!event.matches) return;
    observer.disconnect();
    for (const animation of runningReveals) animation.cancel();
  });
}

const typewriter = document.querySelector('.focus-capabilities-type-line');
if (typewriter && 'IntersectionObserver' in window) {
  const parts = Array.from(typewriter.querySelectorAll('.focus-typewriter-part'));
  const text = parts.map((part) => part.textContent || '');
  const characterCount = text.reduce((count, part) => count + part.length, 0);
  let timer;
  const observer = new IntersectionObserver((entries) => {
    if (!entries.some((entry) => entry.isIntersecting)) return;
    observer.disconnect();
    if (motionPreference.matches) return;

    parts.forEach((part) => { part.textContent = ''; });
    typewriter.classList.add('is-typing');
    let index = 0;
    timer = window.setInterval(() => {
      index += 1;
      let remaining = index;
      parts.forEach((part, partIndex) => {
        part.textContent = text[partIndex].slice(0, Math.max(0, Math.min(remaining, text[partIndex].length)));
        remaining -= text[partIndex].length;
      });
      if (index >= characterCount) {
        window.clearInterval(timer);
        typewriter.classList.remove('is-typing');
      }
    }, 45);
  }, { threshold: 0.6 });

  observer.observe(typewriter);
  motionPreference.addEventListener('change', (event) => {
    if (!event.matches) return;
    observer.disconnect();
    window.clearInterval(timer);
    parts.forEach((part, index) => { part.textContent = text[index]; });
    typewriter.classList.remove('is-typing');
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
}
