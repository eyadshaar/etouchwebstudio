/* ETouch Web Studio — nav, scroll reveal, FAQ */
(function () {
  'use strict';

  // Gate the reveal on JS so the page is never blank without it.
  document.documentElement.classList.add('js');

  /* ---------- mobile nav ---------- */
  function initNav() {
    var nav = document.getElementById('site-nav');
    var toggle = document.querySelector('.nav-toggle');
    if (!nav || !toggle) return;

    function close() {
      nav.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
    }

    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });

    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') close();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
    });

    window.addEventListener('resize', function () {
      if (window.innerWidth > 760) close();
    });
  }

  /* ---------- scroll reveal: rect sweep, NOT IntersectionObserver ---------- */
  function initReveal() {
    var els = Array.prototype.slice.call(document.querySelectorAll('.reveal'));
    if (!els.length) return;

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      els.forEach(function (el) { el.classList.add('in'); });
      return;
    }

    var last = 0;

    function sweep(now) {
      if (now - last < 80) { requestAnimationFrame(sweep); return; }
      last = now;

      var vh = window.innerHeight || document.documentElement.clientHeight;
      for (var i = 0; i < els.length; i++) {
        var el = els[i];
        if (el.classList.contains('in')) continue;
        var r = el.getBoundingClientRect();
        // No r.bottom test: an anchor jump would skip elements forever.
        if (r.top < vh * 0.92) el.classList.add('in');
      }
    }

    var ticking = false;
    function onScroll() {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        sweep(performance.now());
        ticking = false;
      });
    }

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    onScroll();
  }

  /* ---------- FAQ: one open at a time ---------- */
  function initFaq() {
    var items = Array.prototype.slice.call(document.querySelectorAll('.faq details'));
    if (!items.length) return;
    items.forEach(function (d) {
      d.addEventListener('toggle', function () {
        if (!d.open) return;
        items.forEach(function (o) { if (o !== d) o.open = false; });
      });
    });
  }

  /* ---------- project reels: seamless hover-scroll ---------- */
  function initReels() {
    var reels = Array.prototype.slice.call(document.querySelectorAll('.reel'));
    if (!reels.length) return;

    reels.forEach(function (reel) {
      var strip = reel.querySelector('.reel__strip');
      var track = reel.querySelector('.reel__track');
      if (!strip || !track) return;

      // Clone the strip so the loop has a seam. Same image URLs ->
      // the browser serves them from cache, so no extra bytes.
      var clone = strip.cloneNode(true);
      clone.setAttribute('aria-hidden', 'true');
      clone.classList.add('reel__strip--loop');
      // The clone is decorative: its images must not be announced twice.
      Array.prototype.forEach.call(clone.querySelectorAll('img'), function (img) {
        img.setAttribute('alt', '');
        img.setAttribute('loading', 'eager');
        img.setAttribute('aria-hidden', 'true');
      });
      track.appendChild(clone);

      // The track holds two strips of N frames = 2N frames tall.
      // Animating translateY(-50%) then travels exactly N frames,
      // which is one full cycle with no blank seam.
      var frames = strip.querySelectorAll('img').length;
      if (frames > 0) {
        track.style.setProperty('--reel-frames', frames);
        track.style.height = (frames * 2 * 100) + '%';
      }
    });
  }

  /* ---------- showcase tabs ---------- */
  function initShowcase() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll('.showcase__tab'));
    if (!tabs.length) return;

    function select(tab, focus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) {
          panel.classList.toggle('is-active', on);
          if (on) {
            panel.removeAttribute('hidden');
          } else {
            panel.setAttribute('hidden', '');
          }
        }
      });
      if (focus) tab.focus();
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab, false); });

      tab.addEventListener('keydown', function (e) {
        var next = null;
        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') next = tabs[(i + 1) % tabs.length];
        else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') next = tabs[(i - 1 + tabs.length) % tabs.length];
        else if (e.key === 'Home') next = tabs[0];
        else if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) {
          e.preventDefault();
          select(next, true);
        }
      });
    });

    // Normalise initial state from the markup.
    select(tabs.filter(function (t) { return t.getAttribute('aria-selected') === 'true'; })[0] || tabs[0], false);
  }

  function init() {
    initNav();
    initReveal();
    initFaq();
    initShowcase();
    initReels();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
