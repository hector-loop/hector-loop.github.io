"use strict";

(() => {
  const editions = window.fieldnotesEditions;
  const chapters = window.fieldnotesChapters;
  const query = new URLSearchParams(location.search);
  const requestedLang = query.get("lang") || "en";
  const available = key => Object.hasOwn(editions, key) && Object.hasOwn(chapters, key);
  const locale = available(requestedLang) ? requestedLang : "en";
  const ui = editions[locale];
  const themes = chapters[locale];
  document.documentElement.lang = locale;

  const icons = {
    signature: '<path d="M2 19.85C2.64 19.21 3.34 18.64 4.01 18.05C6.09 16.2 8.22 14.35 10.02 12.22C11.11 10.92 12.18 9.51 12.84 7.93C15.37 1.8 6.5 3.96 5.68 8.66C5.49 9.75 5.81 10.87 6.58 11.66C8.15 13.27 10.71 13.63 12.84 13.28C13.61 13.15 14.37 12.79 15.15 12.71C15.32 12.7 15.3 12.71 15.41 12.81C15.14 13.6 13.08 15.04 12.42 17.67C12.32 18.09 12.2 18.59 12.44 18.99C13.08 20.06 17.29 19.82 18.19 19.83C19.2 19.84 21 19.84 22 19.84"/>',
    globe: '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4.1" ry="9"/><path d="M3 12h18"/>',
    down: '<path d="m7 10 5 5 5-5"/>',
    grid: '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    list: '<path d="M9 6h12M9 12h12M9 18h12"/><circle cx="4" cy="6" r=".8"/><circle cx="4" cy="12" r=".8"/><circle cx="4" cy="18" r=".8"/>',
    camera: '<path d="m8 6 1.5-2h5L16 6h4a1 1 0 0 1 1 1v12H3V7a1 1 0 0 1 1-1z"/><circle cx="12" cy="12" r="3.5"/>',
    expand: '<path d="M8 3H3v5m13-5h5v5M3 16v5h5m13-5v5h-5"/>',
    arrow: '<path d="M4 12h16m-6-6 6 6-6 6"/>',
    "education-research": '<path d="m2 9 10-5 10 5-10 5zM6 11.5V16c3 3 9 3 12 0v-4.5M21 10v6"/>',
    work: '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2M3 12c6 3 12 3 18 0M10 13v3h4v-3"/>',
    volunteering: '<path d="M12 21V11m0 5C5 16 3 12 3 7c5 0 9 2 9 9zm0-5C12 5 16 3 21 3c0 5-3 9-9 9"/>',
    "personal-life": '<path d="M4 10h12v5a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM16 11h2a3 3 0 0 1 0 6h-3M7 6V3m4 3V3M3 21h16"/>',
    close: '<path d="m6 6 12 12M18 6 6 18"/>',
    check: '<path d="m4 12 5 5L20 6"/>'
  };
  // Brand marks, filled, for the footer's contact links (ui.contacts).
  const brandMarks = {
    gmail: '<path d="M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"/>',
    linkedin: '<path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>'
  };
  const brandMark = name => '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor">' + brandMarks[name] + '</svg>';
  const icon = name => '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">' + icons[name] + '</svg>';
  const esc = value => String(value).replace(/[&<>"']/g, character => ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" })[character]);
  const main = document.getElementById("main");
  const viewer = document.getElementById("viewer");
  let layout = query.get("view") === "list" ? "list" : "grid";
  let atHome = false;
  const navItems = [["overview", ui.home], ["collection", ui.collection]];
  const brand = '<span class="brand-icon">' + icon("signature") + '</span><span>' + esc(ui.brand) + '</span>';

  function editionURL(key) {
    const url = new URL(location.href);
    url.searchParams.set("lang", key);
    if (layout === "list") url.searchParams.set("view", layout);
    else url.searchParams.delete("view");
    return url.href;
  }
  const languageRows = window.fieldnotesLanguages.filter(language => available(language.key)).map(language => {
    const key = esc(language.key);
    return '<a class="lang-option" href="' + esc(editionURL(language.key)) + '" hreflang="' + key + '" data-edition="' + key + '"' + (language.key === locale ? ' aria-current="true"' : '') + '><span lang="' + key + '">' + esc(language.name) + '</span>' + (language.key === locale ? icon("check") : '') + '</a>';
  }).join("");
  const skip = document.getElementById("skip");
  skip.textContent = ui.skip;
  skip.addEventListener("click", event => {
    // On a chapter, navigating to #main would replace the current article URL and render home.
    if (atHome) return;
    event.preventDefault();
    main.focus({preventScroll: true});
    main.scrollIntoView({block: "start"});
  });
  document.getElementById("masthead").innerHTML = '<div class="shell mast-inner"><a class="brand" href="#overview">' + brand + '</a><nav class="primary-nav" aria-label="' + esc(ui.navigation) + '">' + navItems.map(([id, name]) => '<a href="#' + id + '" data-nav="' + id + '">' + esc(name) + '</a>').join("") + '</nav><details class="language"><summary aria-label="' + esc(ui.languageMenu) + '"><span>' + icon("globe") + esc(ui.short) + icon("down") + '</span></summary><div class="language-options">' + languageRows + '</div></details></div>';
  // ui.contacts: [{ href, label, icon }], icon one of brandMarks; only https: and mailto: links are shown.
  const contacts = (ui.contacts || []).filter(item => /^(https:|mailto:)/.test(item.href) && Object.hasOwn(brandMarks, item.icon));
  const contactLinks = contacts.length ? '<div class="footer-contacts">' + contacts.map(item => '<a class="footer-contact" href="' + esc(item.href) + '" aria-label="' + esc(item.label) + '" title="' + esc(item.label) + '">' + brandMark(item.icon) + '</a>').join("") + '</div>' : '';
  document.getElementById("footer").innerHTML = '<div class="shell footer-inner"><a class="brand" href="#overview">' + brand + '</a>' + (ui.footer ? '<span>' + esc(ui.footer) + '</span>' : '') + contactLinks + '<a href="#overview">' + esc(ui.restart) + '</a></div>';
  function refreshEditionLinks() {
    document.querySelectorAll("[data-edition]").forEach(link => {
      link.href = editionURL(link.dataset.edition);
    });
  }
  document.addEventListener("click", event => {
    if (!event.target.closest(".language")) document.querySelector(".language").open = false;
  });
  document.addEventListener("keydown", event => {
    const menu = document.querySelector(".language");
    if (event.key === "Escape" && menu.open) {
      menu.open = false;
      menu.querySelector("summary").focus();
    }
  });

  function showPhoto(button) {
    const image = button.querySelector("img") || document.querySelector(".hero-photo img");
    const title = button.dataset.title || ui.photoTitle;
    const credit = button.dataset.credit || ui.photoCredit;
    viewer.innerHTML = '<div class="viewer-inner"><button class="icon-button viewer-close" aria-label="' + esc(ui.close) + '">' + icon("close") + '</button><img src="' + esc(image.src) + '" alt="' + esc(image.alt) + '"><div class="viewer-caption"><h2 id="viewer-title">' + esc(title) + '</h2>' + (credit ? '<p>' + esc(credit) + '</p>' : '') + '</div></div>';
    viewer.querySelector("button").onclick = () => viewer.close();
    viewer.showModal();
  }
  // Changes the address without a new history entry or a hashchange.
  function setHash(hash) {
    if (location.hash === hash) return;
    history.replaceState(history.state, "", hash);
    refreshEditionLinks();
  }
  // While a gallery record with an id is open, the address points to it (#chapter/<slug>/<id>),
  // the address its share page opens; closing it returns to the chapter's address.
  let recordHash = null;
  viewer.addEventListener("click", event => { if (event.target === viewer) viewer.close(); });
  viewer.addEventListener("close", () => {
    // The close event comes later: by then a link may have opened the viewer again.
    if (viewer.open) return;
    viewer.replaceChildren();
    if (recordHash && location.hash === recordHash) setHash(recordHash.slice(0, recordHash.lastIndexOf("/")));
    recordHash = null;
  });
  // A gallery tile (chapters.js) opens its whole record in the viewer.
  main.addEventListener("record-open", event => {
    const { card, id } = event.detail;
    viewer.innerHTML = '<div class="viewer-inner viewer-record"><button class="icon-button viewer-close" aria-label="' + esc(ui.close) + '">' + icon("close") + '</button></div>';
    const title = card.querySelector(".record-title");
    if (title) title.id = "viewer-title";
    viewer.firstChild.append(card);
    viewer.querySelector("button").onclick = () => viewer.close();
    viewer.showModal();
    const chapter = location.hash.match(/^#chapter\/[\w-]+/);
    recordHash = id && chapter ? chapter[0] + "/" + id : null;
    if (recordHash) setHash(recordHash);
  });

  function renderCards() {
    const cards = document.getElementById("theme-cards");
    cards.className = "theme-cards " + layout;
    cards.innerHTML = Object.entries(themes).map(([slug, chapter]) => '<a class="theme-card" href="#chapter/' + esc(slug) + '"><div class="card-photo"><img src="' + esc(chapter.image) + '" alt="' + esc(chapter.alt) + '"></div><div class="card-text"><span class="theme-icon">' + icon(slug) + '</span><h3>' + esc(chapter.title) + '</h3><p>' + esc(chapter.summary) + '</p></div></a>').join("");
    document.querySelectorAll("[data-layout]").forEach(button => button.setAttribute("aria-pressed", String(button.dataset.layout === layout)));
  }

  // The print on the home page's graph paper: one record, chosen here by its chapter and id
  // (the same in both languages). It shows the record's first photo, its chapter, date and
  // title, and opens the record. New articles of "Exploring with AI" do not change it.
  // The coastal photograph stands in when the record or its photo is missing.
  const homeRecord = { chapter: "volunteering", id: "icrt-radio" };
  function heroPrint() {
    const chapter = Object.hasOwn(themes, homeRecord.chapter) ? themes[homeRecord.chapter] : null;
    const record = chapter?.records?.find(item => item.id === homeRecord.id);
    const photo = record?.blocks?.find(block => block.type === "image");
    if (photo) {
      return '<a class="hero-print hero-record" href="#chapter/' + esc(homeRecord.chapter) + '/' + esc(record.id) + '"><span class="tape" aria-hidden="true"></span><img src="' + esc(photo.src) + '" fetchpriority="high" alt=""><span class="hero-record-caption"><span class="hero-record-text"><span class="hero-record-label">' + esc(chapter.title) + (record.period ? ' · ' + esc(record.period) : '') + '</span><span class="hero-record-title">' + esc(record.title) + '</span></span>' + icon("arrow") + '</span></a>';
    }
    return '<figure class="hero-print"><span class="tape" aria-hidden="true"></span><button data-enlarge class="hero-photo" aria-label="' + esc(ui.enlarge) + '"><img src="media/evening-sea.jpg" fetchpriority="high" width="2000" height="1500" alt="' + esc(ui.photoAlt) + '"></button><figcaption><span>' + icon("camera") + esc(ui.photoTitle) + '</span><button class="expand-photo" data-enlarge aria-label="' + esc(ui.enlarge) + '">' + icon("expand") + '</button></figcaption></figure>';
  }

  function home() {
    main.className = "";
    main.innerHTML = '<section class="hero shell" id="overview" aria-labelledby="hero-title"><div class="hero-copy"><h1 id="hero-title">' + esc(ui.heroTitle) + '<br><em>' + esc(ui.heroEmphasis) + '</em></h1><p class="intro">' + esc(ui.intro) + '</p><a href="#collection" class="browse-button">' + icon("grid") + esc(ui.browse) + '</a></div><div class="photo-mount"><div class="graph-paper" aria-hidden="true"></div>' + heroPrint() + '</div></section>' +
    '<section class="collection framed" id="collection" aria-labelledby="collection-title"><div class="shell"><div class="section-heading"><div><h2 id="collection-title">' + esc(ui.collectionTitle) + '</h2></div><div class="layout-switch" role="group" aria-label="' + esc(ui.layout) + '">' + ["grid","list"].map(key => '<button class="icon-button" data-layout="' + key + '" title="' + esc(ui[key]) + '" aria-label="' + esc(ui[key]) + '">' + icon(key) + '</button>').join("") + '</div></div><div id="theme-cards"></div></div></section>';
    renderCards();
    atHome = true;
  }

  main.addEventListener("click", event => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.hasAttribute("data-enlarge")) showPhoto(button);
    if (button.dataset.layout) { layout = button.dataset.layout; renderCards(); refreshEditionLinks(); }
  });

  function markNav(active) {
    document.querySelectorAll("[data-nav]").forEach(link => {
      if (link.dataset.nav === active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  function syncMediaSelection() {
    const url = new URL(location.href);
    const selected = main.querySelector(".chapter-notebook")?.dataset.selection;
    if (selected && selected !== "photo") url.searchParams.set("media", selected);
    else url.searchParams.delete("media");
    if (url.href !== location.href) history.replaceState(history.state, "", url.href);
    refreshEditionLinks();
  }
  function route(initial) {
    // A link inside the viewer (such as a record's organization) leaves it.
    if (viewer.open) viewer.close();
    const url = new URL(location.href);
    if (url.hash === "#media") {
      const film = url.searchParams.get("media") === "film";
      url.hash = film ? "chapter/education-research" : "chapter/personal-life";
      url.searchParams.set("media", film ? "film" : "coast");
      history.replaceState(history.state, "", url.href);
    }
    if (["#chapter/education", "#chapter/research"].includes(url.hash)) {
      url.hash = "chapter/education-research";
      history.replaceState(history.state, "", url.href);
    }
    const hash = url.hash.slice(1);
    // #chapter/<slug> opens a chapter; #chapter/<slug>/<id> also scrolls to the record with that id.
    const [slug, recordId] = hash.startsWith("chapter/") ? hash.slice(8).split("/") : [];
    if (slug && Object.hasOwn(themes, slug)) {
      main.className = "chapter-page shell";
      let opening = false;
      main.replaceChildren(window.renderChapter(slug, locale, ui, url.searchParams.get("media"), id => {
        // Opening the tab of a linked article keeps the article's address.
        if (!opening) setHash("#chapter/" + slug + "/" + id);
      }));
      syncMediaSelection();
      atHome = false;
      markNav("collection");
      document.title = themes[slug].title + " — " + ui.brand;
      document.querySelector('meta[name="description"]').content = themes[slug].intro;
      const selection = main.querySelector(".chapter-notebook")?.dataset.selection;
      let record = recordId && document.getElementById("record-" + recordId);
      // A record in tabs is a tab panel: open its tab first. An article of Exploring with AI, or a
      // category in its list, is opened by that list (chapters.js), which names the article it shows.
      const tabbed = record?.getAttribute("role") === "tabpanel";
      opening = true;
      if (tabbed) main.querySelector('[role="tab"][aria-controls="' + record.id + '"]')?.click();
      else if (record) {
        const reveal = new CustomEvent("record-reveal", { bubbles: true, detail: {} });
        record.dispatchEvent(reveal);
        record = reveal.detail.record || record;
      }
      opening = false;
      // On a timeline, scroll to the whole entry so a year shown above the card stays in view;
      // in tabs, to the whole group so its heading and list stay in view.
      const inTabs = record?.closest(".chapter-group--tabs");
      const target = record?.closest(".timeline-item") || inTabs || record || (selection && selection !== "photo" && document.getElementById("media-" + selection));
      if (target) target.scrollIntoView({block: "start"});
      else window.scrollTo(0, 0);
      // A gallery record opens in the viewer, which returns focus to its tile when it closes.
      const tile = record?.classList.contains("gallery-item") && record.querySelector(".gallery-tile");
      if (tile) {
        tile.focus({preventScroll:true});
        tile.click();
      } else if (record) {
        if (!tabbed) {
          record.tabIndex = -1;
          if (!inTabs) record.classList.add("record-card--target");
        }
        record.focus({preventScroll:true});
      } else if (!initial) main.querySelector("h1").focus({preventScroll:true});
      return;
    }
    if (!atHome) home();
    syncMediaSelection();
    document.title = ui.siteTitle;
    document.querySelector('meta[name="description"]').content = ui.description;
    const target = ["overview", "collection", "main"].includes(hash) ? hash : "overview";
    markNav(target === "main" ? "overview" : target);
    const section = document.getElementById(target);
    if (target === "overview" || target === "main") window.scrollTo(0, 0);
    else section.scrollIntoView();
    if (!initial) {
      const heading = section.querySelector("h1, h2") || section;
      heading.tabIndex = -1;
      heading.focus({preventScroll:true});
    }
  }
  window.addEventListener("hashchange", () => route(false));
  route(true);
})();
