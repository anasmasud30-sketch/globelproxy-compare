/* =================================================================
   GLOBAL PROXY COMPARE — script.js
   Vanilla JS only. Front-end interactions:
   1. Mobile nav toggle
   2. Scroll progress bar
   3. Sticky "Global Value Pick" bar
   4. Back-to-top button
   5. Region/focus filter tabs
   6. FAQ accordion
   7. Smooth-scroll active section handling
   ================================================================= */
(function () {
  "use strict";

  /* ---------- helpers ---------- */
  var $ = function (sel, ctx) { return (ctx || document).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); };

  /* ============================================================
     0. PRELOADER (Onix Digital dot animation)
     ============================================================ */
  var preloader = $(".js-preloader");
  if (preloader) {
    var hidePreloader = function () { preloader.classList.add("loaded"); };
    if (document.readyState === "complete") {
      hidePreloader();
    } else {
      window.addEventListener("load", hidePreloader);
      // Failsafe in case the load event is missed for any reason.
      setTimeout(hidePreloader, 2600);
    }
  }

  /* ============================================================
     1. MOBILE NAV TOGGLE
     ============================================================ */
  var navToggle = $("#navToggle");
  var mainNav = $("#mainNav");

  if (navToggle && mainNav) {
    navToggle.addEventListener("click", function () {
      var open = mainNav.classList.toggle("open");
      navToggle.classList.toggle("open", open);
      navToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });

    // Close menu after clicking a link (mobile)
    $$("a", mainNav).forEach(function (a) {
      a.addEventListener("click", function () {
        mainNav.classList.remove("open");
        navToggle.classList.remove("open");
        navToggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ============================================================
     2 + 3 + 4. SCROLL-DRIVEN UI (progress, value bar, back-to-top)
     ============================================================ */
  var progress = $("#scrollProgress");
  var valueBar = $("#valueBar");
  var backToTop = $("#backToTop");
  var siteHeader = $(".site-header");
  var ticking = false;

  function onScroll() {
    var scrollTop = window.pageYOffset || document.documentElement.scrollTop;
    var docHeight = document.documentElement.scrollHeight - window.innerHeight;
    var pct = docHeight > 0 ? (scrollTop / docHeight) * 100 : 0;

    // 2. progress bar
    if (progress) { progress.style.width = pct + "%"; }

    // 2b. header solid shadow on scroll (Onix background-header)
    if (siteHeader) { siteHeader.classList.toggle("scrolled", scrollTop > 10); }

    // 3. sticky value bar — show after leaving the hero, hide near the footer
    if (valueBar) {
      var footer = $(".site-footer");
      var nearFooter = footer && (scrollTop + window.innerHeight > footer.offsetTop + 60);
      if (scrollTop > 620 && !nearFooter) {
        valueBar.classList.add("show");
      } else {
        valueBar.classList.remove("show");
      }
    }

    // 4. back-to-top
    if (backToTop) {
      backToTop.classList.toggle("show", scrollTop > 700);
    }

    ticking = false;
  }

  window.addEventListener("scroll", function () {
    if (!ticking) {
      window.requestAnimationFrame(onScroll);
      ticking = true;
    }
  }, { passive: true });
  onScroll();

  if (backToTop) {
    backToTop.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }

  /* ============================================================
     5. PROVIDER FILTER TABS
     ============================================================ */
  var tabs = $$(".filter-tab");
  var cards = $$("#providerGrid .provider-card");
  var emptyMsg = $("#filterEmpty");

  if (tabs.length && cards.length) {
    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        var filter = tab.getAttribute("data-filter");

        tabs.forEach(function (t) {
          var active = t === tab;
          t.classList.toggle("is-active", active);
          t.setAttribute("aria-selected", active ? "true" : "false");
        });

        var visible = 0;
        cards.forEach(function (card) {
          var tags = card.getAttribute("data-tags") || "";
          var show = filter === "all" || tags.indexOf(filter) !== -1;
          // The featured pick (Cheapest Proxies) always stays visible.
          if (card.classList.contains("is-featured")) { show = true; }
          card.style.display = show ? "" : "none";
          if (show) { visible++; }
        });

        if (emptyMsg) { emptyMsg.hidden = visible > 0; }
      });
    });
  }

  /* ============================================================
     6. FAQ ACCORDION
     ============================================================ */
  $$(".faq-item").forEach(function (item) {
    var btn = $(".faq-q", item);
    var answer = $(".faq-a", item);
    if (!btn || !answer) { return; }

    btn.addEventListener("click", function () {
      var isOpen = item.classList.contains("open");

      // Close any other open item (single-open accordion)
      $$(".faq-item.open").forEach(function (other) {
        if (other !== item) {
          other.classList.remove("open");
          var oa = $(".faq-a", other);
          var ob = $(".faq-q", other);
          if (oa) { oa.style.maxHeight = null; }
          if (ob) { ob.setAttribute("aria-expanded", "false"); }
        }
      });

      // Toggle current
      item.classList.toggle("open", !isOpen);
      btn.setAttribute("aria-expanded", !isOpen ? "true" : "false");
      answer.style.maxHeight = !isOpen ? answer.scrollHeight + "px" : null;
    });
  });

  // Recalculate open answer height on resize (responsive reflow)
  var resizeTimer;
  window.addEventListener("resize", function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      var openItem = $(".faq-item.open");
      if (openItem) {
        var a = $(".faq-a", openItem);
        if (a) { a.style.maxHeight = a.scrollHeight + "px"; }
      }
    }, 150);
  });

  /* ============================================================
     7. SMOOTH-SCROLL ACTIVE NAV HIGHLIGHT (optional polish)
     ============================================================ */
  var sections = $$("main section[id]");
  var navLinks = $$(".main-nav a");

  if (sections.length && navLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    navLinks.forEach(function (link) {
      var id = link.getAttribute("href");
      if (id && id.charAt(0) === "#") { byId[id.slice(1)] = link; }
    });

    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          navLinks.forEach(function (l) { l.classList.remove("active"); });
          var link = byId[entry.target.id];
          if (link) { link.classList.add("active"); }
        }
      });
    }, { rootMargin: "-45% 0px -50% 0px" });

    sections.forEach(function (s) { observer.observe(s); });
  }

})();
