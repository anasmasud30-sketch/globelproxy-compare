<?php
/**
 * Site chrome — TOP (header/nav) for the Central Blog.
 * Sliced from the homepage (index.html). Head SEO is blog-driven.
 * Vars available: $page_title,$meta_desc,$canonical,$seo_extra,$hh + SITE_URL/SITE_KEY/BLOG_BASE_PATH.
 */
?><!DOCTYPE html>
<html lang="en">
<head>
<base href="<?= rtrim(SITE_URL, '/') ?>/">
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<meta name="theme-color" content="#03a4ed" />

<!-- ============ FONTS ============ -->
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap" rel="stylesheet" />

<link rel="stylesheet" href="style.css" />

<title><?= $hh($page_title) ?> — Global Proxy Compare</title>
<meta name="description" content="<?= $hh($meta_desc) ?>">
<link rel="canonical" href="<?= $hh($canonical) ?>">
<?= $seo_extra ?>
</head>

<body>
<div class="js-preloader"><div class="preloader-inner"><span class="dot"></span><div class="dots"><span></span><span></span><span></span></div></div></div>

<!-- Scroll progress bar -->
<div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>

<!-- ============================================================= -->
<!-- HEADER / NAVIGATION                                            -->
<!-- ============================================================= -->
<header class="site-header" id="top">
  <div class="container header-inner">
    <a href="index.html#top" class="brand" aria-label="Global Proxy Compare home">
      <span class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.7">
          <circle cx="12" cy="12" r="9"></circle>
          <path d="M3 12h18M12 3c2.5 2.5 2.5 15.5 0 18M12 3c-2.5 2.5-2.5 15.5 0 18"></path>
        </svg>
      </span>
      <span class="brand-text">Global<span>Proxy</span>Compare</span>
    </a>

    <nav class="main-nav" id="mainNav" aria-label="Primary">
      <a href="index.html#top">Home</a>
      <a href="index.html#compare">Compare</a>
      <a href="index.html#regions">Regions</a>
      <a href="index.html#types">Proxy Types</a>
      <a href="tips.html">Tips</a>
      <a href="blog.html">Blog</a>
      <a href="about.html">About</a>
      <a href="index.html#faq">FAQ</a>
      <a href="privacy-policy.html">Privacy</a>
      <a href="index.html#contact">Contact</a>
    </nav>

    <a href="index.html#global-picks" class="btn btn-cta header-cta">View Global Value Pick</a>

    <button class="nav-toggle" id="navToggle" aria-label="Toggle navigation menu" aria-expanded="false" aria-controls="mainNav">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>

<!-- Sticky Global Value Pick bar -->
<div class="value-bar" id="valueBar" role="region" aria-label="Global Value Pick">
  <div class="container value-bar-inner">
    <div class="value-bar-text">
      <span class="pin-dot" aria-hidden="true"></span>
      <strong>Global Value Pick:</strong> Cheapest Proxies — a value-focused option for affordable worldwide proxy access.
    </div>
    <a href="https://cheapest-proxies.com/" class="btn btn-gold btn-sm" target="_blank" rel="noopener nofollow">Visit Cheapest Proxies →</a>
  </div>
</div>

<main>
