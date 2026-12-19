"use strict";

(() => {
  function element(tag, className, value) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (value) node.textContent = value;
    return node;
  }

  function safeURL(value) {
    if (typeof value !== "string" || !value.trim()) return null;
    try {
      const url = new URL(value, document.baseURI);
      const localFile = location.protocol === "file:" && url.protocol === "file:";
      return ["https:", "http:"].includes(url.protocol) || localFile ? url.href : null;
    } catch {
      return null;
    }
  }

  function figure(src, alt, caption, className, loading = "lazy") {
    const url = safeURL(src);
    if (!url) return null;
    const frame = element("figure", className);
    const img = element("img");
    img.src = url;
    img.alt = alt || "";
    img.loading = loading;
    img.decoding = "async";
    frame.append(img);
    if (caption) frame.append(element("figcaption", "chapter-caption", caption));
    return frame;
  }

  function video(block, labels) {
    if (!/^[a-zA-Z0-9_-]{11}$/.test(block.videoId || "")) return null;
    const frame = element("figure", "chapter-video");
    const player = element("iframe", "chapter-player");
    const start = Number.isInteger(block.start) && block.start > 0 ? block.start : 0;
    const params = new URLSearchParams();
    if (start) params.set("start", String(start));
    const embed = "https://www.youtube-nocookie.com/embed/" + block.videoId;
    player.src = embed + (start ? "?" + params : "");
    player.title = block.title || labels.video;
    player.loading = "lazy";
    player.width = "560";
    player.height = "315";
    player.allow = "encrypted-media; picture-in-picture; fullscreen";
    player.allowFullscreen = true;
    player.referrerPolicy = "strict-origin-when-cross-origin";
    const poster = safeURL(block.poster);
    if (poster) {
      const button = element("button", "film-poster");
      button.type = "button";
      const thumbnail = element("img");
      thumbnail.src = poster;
      thumbnail.alt = "";
      button.setAttribute("aria-label", labels.play + " — " + player.title);
      button.append(thumbnail, element("span", "play-disc", "▶"));
      button.addEventListener("click", () => {
        player.loading = "eager";
        player.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        params.set("autoplay", "1");
        player.src = embed + "?" + params;
        button.replaceWith(player);
        player.focus();
      });
      frame.append(button);
    } else frame.append(player);
    if (block.showCaption === false) return frame;
    const caption = element("figcaption", "chapter-caption");
    if (block.caption) caption.append(element("p", "", block.caption));
    const watch = element("a", "chapter-external", labels.externalVideo);
    watch.href = "https://www.youtube.com/watch?v=" + block.videoId + (start ? "&t=" + start + "s" : "");
    caption.append(watch);
    const source = safeURL(block.source);
    if (source) {
      const link = element("a", "chapter-external", block.sourceLabel || labels.resource);
      link.href = source;
      caption.append(" · ", link);
    }
    frame.append(caption);
    return frame;
  }

  function chapterNotebook(chapter, labels, selected) {
    const section = element("section", "chapter-notebook");
    const showLabel = chapter.showMediaLabel !== false;
    const heading = element("h2", "eyebrow", labels.notebook);
    heading.id = "chapter-media-heading";
    if (showLabel) section.setAttribute("aria-labelledby", heading.id);
    else section.setAttribute("aria-label", labels.notebook);
    const toolbar = element("div", "notebook-toolbar");
    toolbar.append(heading);
    const stack = element("div", "notebook-stack");
    const items = [
      { id: "photo", type: "image", label: chapter.coverLabel || labels.photo, src: chapter.image,
        alt: chapter.alt, caption: chapter.caption, credit: chapter.imageCredit, notes: chapter.coverNotes },
      ...(chapter.media || [])
    ];

    function render(item) {
      const panel = element("div", "notebook-panel");
      panel.id = "media-" + item.id;
      panel.dataset.mediaType = item.type;
      if (item.type === "youtube") {
        const frame = video(item, labels);
        if (frame) {
          const caption = frame.querySelector("figcaption");
          if (item.title && caption) caption.prepend(element("h3", "notebook-item-title", item.title));
          panel.append(frame);
        }
      } else if (item.type === "image") {
        const caption = [item.caption, item.credit].filter(Boolean).join(" · ");
        const frame = figure(item.src, item.alt, caption, "chapter-cover", item.id === "photo" ? "eager" : "lazy");
        if (frame) {
          const image = frame.querySelector("img");
          const zoom = element("button", "chapter-photo");
          zoom.type = "button";
          zoom.setAttribute("aria-label", labels.enlarge + " — " + item.caption);
          zoom.dataset.enlarge = "";
          zoom.dataset.title = item.caption;
          zoom.dataset.credit = item.credit || "";
          image.replaceWith(zoom);
          zoom.append(image);
          panel.append(frame);
        }
      }
      for (const note of item.notes || []) panel.append(element("p", "chapter-text", note));
      return panel;
    }

    for (const item of items) {
      const panel = render(item);
      if (panel.childElementCount) stack.append(panel);
    }
    if (items.some(item => item.id === selected)) section.dataset.selection = selected;
    if (showLabel) section.append(toolbar);
    section.append(stack);
    return section;
  }

  function recordDetails(record, fields, skip = new Set()) {
    const details = element("dl", "chapter-meta");
    for (const [key, label] of Object.entries(fields)) {
      if (!record[key] || skip.has(key)) continue;
      const pair = element("div", "chapter-meta-pair");
      const value = element("dd");
      if (key === "doi" && /^10\.\d{4,9}\/\S+$/i.test(record[key])) {
        const link = element("a", "chapter-external", record[key]);
        link.href = "https://doi.org/" + record[key];
        value.append(link);
      } else {
        value.textContent = record[key];
      }
      pair.append(element("dt", "", label), value);
      details.append(pair);
    }
    return details.childElementCount ? details : null;
  }

  // A podcast (block.type "audio"): its caption above the browser's own player.
  // Only the length is fetched until it plays.
  function podcast(block) {
    const url = safeURL(block.src);
    if (!url) return null;
    const frame = element("figure", "chapter-audio");
    if (block.caption) frame.append(element("figcaption", "chapter-caption", block.caption));
    const player = element("audio");
    player.controls = true;
    player.preload = "metadata";
    player.src = url;
    frame.append(player);
    return frame;
  }

  // A record's photo as a button that opens it in the viewer, titled with its
  // caption or the record's title, and the organization and dates underneath.
  function enlargeable(frame, block, record, labels) {
    const image = frame.querySelector("img");
    const zoom = element("button", "chapter-photo");
    zoom.type = "button";
    zoom.dataset.enlarge = "";
    zoom.dataset.title = block.caption || record.title || record.role || "";
    zoom.dataset.credit = [record.organization || record.institution, record.period].filter(Boolean).join(" · ");
    zoom.setAttribute("aria-label", labels.enlarge + " — " + zoom.dataset.title);
    image.replaceWith(zoom);
    zoom.append(image);
    return frame;
  }

  // Blocks and links go at the end of the card. With an aside (side layout),
  // photos and videos go there instead, and photos can be enlarged unless
  // enlarge is false; links go in their own box, so on a phone they still come
  // after the photos.
  function recordExtras(article, record, labels, aside, links = article, enlarge = true) {
    for (const block of record.blocks || []) {
      if (!block) continue;
      let content;
      if (block.type === "text") content = element("p", "chapter-text", block.text);
      if (block.type === "image") {
        content = figure(block.src, block.alt, block.caption, "chapter-media");
        if (content && block.width > 0) content.style.maxWidth = block.width + "px";
        if (content && aside && enlarge) content = enlargeable(content, block, record, labels);
      }
      if (block.type === "youtube") content = video(block, labels);
      if (block.type === "audio") content = podcast(block);
      if (content) (aside && block.type !== "text" ? aside : article).append(content);
    }
    for (const resource of record.links || []) {
      const url = safeURL(resource.href);
      if (!url) continue;
      const link = element("a", "chapter-resource", resource.label || labels.resource);
      link.href = url;
      links.append(link);
    }
  }

  function recordPoints(record) {
    const points = (record.points || []).filter(Boolean);
    if (!points.length) return null;
    const list = element("ul", "record-points");
    for (const point of points) list.append(element("li", "", point));
    return list;
  }

  // A link's href: a page address such as "#chapter/work/nogle", or a web address.
  function linkHref(href) {
    return /^#[\w/-]+$/.test(href || "") ? href : safeURL(href);
  }

  // The organization line, as a link when the record has organizationLink:
  // { href, label? }. href is as in linkHref; label is shown as the link's tooltip.
  function recordOrg(record, where) {
    const line = element("p", "record-org");
    const link = record.organizationLink;
    const href = link && linkHref(link.href);
    if (!href) {
      line.textContent = where;
      return line;
    }
    const anchor = element("a", "", where);
    anchor.href = href;
    if (link.label) anchor.title = link.label;
    line.append(anchor);
    return line;
  }

  // The summary paragraph. summaryLinks: [{ text, href }] makes the first place
  // each text appears in the summary a link (href as in linkHref). A gallery
  // tile, being a button, still shows the summary as plain text.
  function recordSummary(record) {
    const line = element("p", "record-summary");
    const summary = record.summary;
    const found = (record.summaryLinks || [])
      .map(link => ({ text: link?.text, href: link && linkHref(link.href), at: link?.text ? summary.indexOf(link.text) : -1 }))
      .filter(link => link.at >= 0 && link.href)
      .sort((a, b) => a.at - b.at);
    let from = 0;
    for (const link of found) {
      if (link.at < from) continue;
      const anchor = element("a", "", link.text);
      anchor.href = link.href;
      line.append(summary.slice(from, link.at), anchor);
      from = link.at + link.text.length;
    }
    line.append(summary.slice(from));
    return line;
  }

  // Every record, in a list or on a timeline, is the same card: period, title
  // (or role), organization, summary, points, other fields, then blocks, links
  // and its share link (record.share, labeled labels.shareRecord).
  // A record with an id can be opened directly at #chapter/<chapter>/<id>.
  // Options: side (chapter.recordMedia "side") puts the text and links in a
  // column on the left and the photos and videos in a narrower one on the
  // right; enlarge (default: side) lets those photos open in the viewer;
  // anchor (default: true) gives the card its #chapter/<chapter>/<id> id.
  function recordCard(record, fields, labels, className, { side = false, enlarge = side, anchor = true } = {}) {
    const card = element("article", "record-card" + (className ? " " + className : ""));
    if (record.id && anchor) card.id = "record-" + record.id;
    const text = side ? element("div", "record-text") : card;
    const aside = side ? element("div", "record-aside") : null;
    const links = side ? element("div", "record-links") : card;
    const heading = record.title || record.role;
    const where = record.organization || record.institution;
    if (record.period) text.append(element("p", "record-period", record.period));
    text.append(element("h3", "record-title", heading));
    if (where) text.append(recordOrg(record, where));
    if (record.summary) text.append(recordSummary(record));
    const points = recordPoints(record);
    if (points) text.append(points);
    const skip = new Set(["period", "organization", "institution"]);
    for (const key of Object.keys(fields)) if (record[key] === heading) skip.add(key);
    const details = recordDetails(record, fields, skip);
    if (details) {
      details.classList.add("record-meta");
      text.append(details);
    }
    recordExtras(text, record, labels, aside, links, enlarge);
    const share = shareLink(record, labels, labels.shareRecord);
    if (share) links.append(share);
    if (side) {
      card.append(text);
      if (aside.childElementCount) {
        card.classList.add("record-card--side");
        card.append(aside);
      }
      if (links.childElementCount) card.append(links);
    }
    return card;
  }

  // A long body (group.collapseLines: n) shows its first n lines of paragraph
  // text, fading out, above a "Read more" button that opens the rest and then
  // closes it again; a body with n lines or fewer has no button. The lines are
  // counted again whenever their width or font changes, and on a hidden tab
  // when it is first shown. Tabbing into the hidden part opens it.
  function readMore(content, lines, labels, id) {
    const wrap = element("div", "read-more");
    const clip = element("div", "read-more-clip");
    const toggle = element("button", "read-more-toggle");
    clip.id = id;
    // The fade covers the last line or two: less of a short preview.
    clip.style.setProperty("--read-more-fade", Math.min(3.4, lines / 2) + "em");
    toggle.type = "button";
    toggle.hidden = true;
    toggle.setAttribute("aria-controls", id);
    clip.append(content);
    wrap.append(clip, toggle);
    let open = false;
    // How far below the top of the content the nth line ends, or null if it all fits.
    function cutoff() {
      const rows = [...content.querySelectorAll(".chapter-text")].map(paragraph => {
        const box = paragraph.getBoundingClientRect();
        const height = parseFloat(getComputedStyle(paragraph).lineHeight);
        return { top: box.top, height, count: Math.round(box.height / height) };
      });
      if (rows.reduce((sum, row) => sum + row.count, 0) <= lines) return null;
      const origin = content.getBoundingClientRect().top;
      let left = lines;
      for (const row of rows) {
        if (row.count >= left) return row.top - origin + left * row.height;
        left -= row.count;
      }
    }
    function show(value) {
      open = value;
      wrap.classList.toggle("read-more--closed", !open && !toggle.hidden);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? labels.readLess : labels.readMore;
    }
    function measure() {
      if (!content.offsetWidth) return;
      const height = cutoff();
      toggle.hidden = height == null;
      if (height != null) clip.style.setProperty("--read-more-height", Math.ceil(height) + "px");
      show(open);
    }
    toggle.addEventListener("click", () => {
      show(!open);
      if (!open) toggle.scrollIntoView({ block: "nearest" });
    });
    clip.addEventListener("focusin", event => {
      if (open || toggle.hidden) return;
      show(true);
      event.target.scrollIntoView({ block: "nearest" });
    });
    new ResizeObserver(measure).observe(content);
    return wrap;
  }

  // A record with a share page (record.share, such as "ai/2026-12-13/en/") gets
  // a link to it, labeled text (default labels.share). A click opens the device's
  // share sheet, or else copies the address; the link itself works too, for a
  // right click or without script.
  const shareIcon = '<svg class="icon" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="m8.2 10.8 7.6-4.4m-7.6 6.8 7.6 4.4"/></svg>';
  function shareLink(record, labels, text = labels.share) {
    const url = safeURL(record.share);
    if (!url) return null;
    const link = element("a", "share-link");
    link.href = url;
    link.innerHTML = shareIcon;
    const label = element("span", "", text);
    label.setAttribute("aria-live", "polite");
    link.append(label);
    let reset;
    async function copy() {
      try {
        await navigator.clipboard.writeText(url);
      } catch {
        location.href = url;
        return;
      }
      label.textContent = labels.copied;
      clearTimeout(reset);
      reset = setTimeout(() => { label.textContent = text; }, 2500);
    }
    link.addEventListener("click", async event => {
      const data = { title: record.title, url };
      if (navigator.share && (!navigator.canShare || navigator.canShare(data))) {
        event.preventDefault();
        try {
          await navigator.share(data);
        } catch (error) {
          if (error.name !== "AbortError" && navigator.clipboard) copy();
        }
      } else if (navigator.clipboard) {
        event.preventDefault();
        copy();
      }
    });
    return link;
  }

  // Tabs: a list of short labels beside one open record. The label is
  // record.tab, or else its institution, organization or title.
  function tabPanel(record, group, labels, id) {
    const panel = element("div", "tabs-panel");
    panel.id = id;
    const heading = element("h3", "tabs-title", record.title);
    const where = record.institution || record.organization;
    if (where) heading.append(" ", element("span", "tabs-where", "@ " + where));
    panel.append(heading);
    const when = record.period || record.year;
    if (when) panel.append(element("p", "record-period tabs-period", String(when)));
    if (record.summary) panel.append(recordSummary(record));
    const points = recordPoints(record);
    if (points) panel.append(points);
    const skip = new Set(["institution", "organization", record.period ? "period" : "year"]);
    for (const key of Object.keys(group.fields)) if (record[key] === record.title) skip.add(key);
    const details = recordDetails(record, group.fields, skip);
    if (details) {
      details.classList.add("record-meta");
      panel.append(details);
    }
    if (group.collapseLines > 0) {
      const body = element("div", "read-more-content");
      recordExtras(body, record, labels);
      panel.append(readMore(body, group.collapseLines, labels, id + "-more"));
    } else {
      recordExtras(panel, record, labels);
    }
    const share = shareLink(record, labels);
    if (share) panel.append(share);
    return panel;
  }

  function recordTabs(group, idBase, labels, onSelect) {
    return tabSet(group.records.map((record, index) => ({
      id: record.id,
      label: record.tab || record.institution || record.organization || record.title,
      // A record with an id opens directly at #chapter/<chapter>/<id>, on its own tab.
      panel: tabPanel(record, group, labels, record.id ? "record-" + record.id : idBase + "-panel-" + index),
    })), group.title, idBase, onSelect);
  }

  // The categories an article carries, its main one first. Older archives name one "category".
  function filedUnder(record) {
    return record.categories || (record.category ? [record.category] : []);
  }

  // One article of "Exploring with AI": title, then its date beside a tag for each of its categories,
  // body (folded after group.collapseLines lines), share link. An article is listed on the tab of each
  // of its categories; the copy on its main category's tab keeps its id, so a link to the article opens
  // that tab, and the others get the category in theirs. Each tag links to its category's tab.
  function aiArticle(record, group, labels, categories, slug, tab) {
    const article = element("article", "ai-article");
    const filed = filedUnder(record);
    article.id = "record-" + record.id + (tab === filed[0] ? "" : "-in-" + tab);
    article.append(element("h3", "tabs-title", record.title));
    const meta = element("div", "ai-meta tabs-period");
    if (record.period) meta.append(element("p", "record-period", record.period));
    const tags = element("ul", "ai-tags");
    tags.setAttribute("aria-label", labels.categories);
    for (const key of filed) {
      const category = categories.find(item => item.key === key);
      if (!category) continue;
      const tag = element("a", "ai-tag", category.label);
      tag.href = "#chapter/" + slug + "/ai-category-" + key;
      tag.dataset.category = key;
      const item = element("li");
      item.append(tag);
      tags.append(item);
    }
    if (tags.childElementCount) meta.append(tags);
    if (meta.childElementCount) article.append(meta);
    const body = element("div", "read-more-content");
    recordExtras(body, record, labels);
    // The podcast loads ahead only once, on the main category's tab.
    if (tab !== filed[0]) for (const player of body.querySelectorAll("audio")) player.preload = "none";
    article.append(group.collapseLines > 0 ? readMore(body, group.collapseLines, labels, article.id + "-more") : body);
    const share = shareLink(record, labels);
    if (share) article.append(share);
    return article;
  }

  // "Exploring with AI" by category: group.categories (ai-categories.js) lists the categories, each a
  // tab that lists the articles carrying it, newest first. A category shows once an article carries
  // it, and the main category of the newest article opens first. A tab opens directly at
  // #chapter/<chapter>/ai-category-<key>, and an article at #chapter/<chapter>/<its id>, on the tab
  // of its main category. A tag opens its category's tab in place.
  function categoryTabs(group, idBase, labels, locale, onSelect, slug) {
    const categories = group.categories.map(category => ({ key: category.key, label: category[locale] || category.en }));
    const entries = categories.filter(category => group.records.some(record => filedUnder(record).includes(category.key))).map(category => {
      const panel = element("div", "tabs-panel ai-category");
      panel.id = "record-ai-category-" + category.key;
      for (const record of group.records) {
        if (filedUnder(record).includes(category.key)) panel.append(aiArticle(record, group, labels, categories, slug, category.key));
      }
      return { id: "ai-category-" + category.key, label: category.label, panel };
    });
    const newest = entries.findIndex(entry => entry.id === "ai-category-" + filedUnder(group.records[0] || {})[0]);
    const tabs = tabSet(entries, group.title, idBase, onSelect, Math.max(newest, 0));
    tabs.addEventListener("click", event => {
      const tag = event.target.closest(".ai-tag");
      const tab = tag && tabs.querySelector('[role="tab"][aria-controls="record-ai-category-' + tag.dataset.category + '"]');
      // A click with a modifier key opens the tab's address as usual, e.g. in a new browser tab.
      if (!tab || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      tab.click();
      (tabs.closest(".chapter-group--tabs") || tabs).scrollIntoView({ block: "start" });
      tab.focus({ preventScroll: true });
    });
    return tabs;
  }

  // Tabs from entries: { id, label, panel }. The tab at index initial opens first.
  function tabSet(entries, title, idBase, onSelect, initial = 0) {
    const wrap = element("div", "tabs");
    const list = element("div", "tabs-list");
    const panels = element("div", "tabs-panels");
    list.setAttribute("role", "tablist");
    list.setAttribute("aria-label", title);
    const tabs = entries.map((entry, index) => {
      const tab = element("button", "tabs-tab", entry.label);
      const panel = entry.panel;
      tab.type = "button";
      tab.id = idBase + "-tab-" + index;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      panel.tabIndex = 0;
      list.append(tab);
      panels.append(panel);
      return { tab, panel };
    });
    // On narrow screens the labels form one row that scrolls sideways. Arrows
    // over its ends show which way more labels are hidden and page the row
    // by tap, which works even where a swipe does not. Keyboard and screen
    // reader users reach every tab through the tab list itself.
    const bar = element("div", "tabs-bar");
    const arrows = [-1, 1].map(direction => {
      const arrow = element("button", "tabs-scroll " + (direction < 0 ? "tabs-scroll--back" : "tabs-scroll--ahead"));
      arrow.type = "button";
      arrow.tabIndex = -1;
      arrow.hidden = true;
      arrow.setAttribute("aria-hidden", "true");
      arrow.addEventListener("click", () => {
        list.scrollBy({ left: direction * Math.max(list.clientWidth - 2 * arrow.offsetWidth, list.clientWidth / 2), behavior: motion() });
      });
      return arrow;
    });
    bar.append(list, ...arrows);
    function motion() {
      return matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
    }
    function edges() {
      const room = list.scrollWidth - list.clientWidth;
      arrows[0].hidden = list.scrollLeft <= 1;
      arrows[1].hidden = list.scrollLeft >= room - 1;
    }
    list.addEventListener("scroll", edges, { passive: true });
    const resize = new ResizeObserver(edges);
    resize.observe(list);
    for (const { tab } of tabs) resize.observe(tab);
    // Bring the chosen label to the middle of the row, so a label cut off at
    // an edge comes fully into view along with the start of its neighbors.
    function reveal(tab) {
      if (list.scrollWidth <= list.clientWidth) return;
      const left = tab.getBoundingClientRect().left - list.getBoundingClientRect().left + list.scrollLeft;
      list.scrollTo({ left: left - (list.clientWidth - tab.offsetWidth) / 2, behavior: motion() });
    }
    function select(index, focus, notify = true) {
      tabs.forEach(({ tab, panel }, i) => {
        tab.setAttribute("aria-selected", String(i === index));
        tab.tabIndex = i === index ? 0 : -1;
        panel.hidden = i !== index;
      });
      if (focus) tabs[index].tab.focus();
      reveal(tabs[index].tab);
      if (notify && onSelect) onSelect(entries[index].id);
    }
    list.addEventListener("click", event => {
      const index = tabs.findIndex(({ tab }) => tab === event.target.closest('[role="tab"]'));
      if (index >= 0) select(index, false);
    });
    list.addEventListener("keydown", event => {
      const current = tabs.findIndex(({ tab }) => tab === document.activeElement);
      const last = tabs.length - 1;
      const next = { ArrowDown: current + 1, ArrowRight: current + 1, ArrowUp: current - 1, ArrowLeft: current - 1, Home: 0, End: last }[event.key];
      if (current < 0 || next === undefined) return;
      event.preventDefault();
      select((next + tabs.length) % tabs.length, true);
    });
    select(initial, false, false);
    wrap.append(bar, panels);
    return wrap;
  }

  // One entry of a timeline: the card sits on alternating sides of the rail,
  // with its year on the other side. The year comes from record.year or the
  // first four-digit number in record.period.
  function timelineItem(record, group, labels) {
    const item = element("li", "timeline-item");
    const year = record.year || (String(record.period || "").match(/\d{4}/) || [])[0];
    const marker = element("span", "timeline-year", year ? String(year) : "");
    const dot = element("span", "timeline-dot");
    marker.setAttribute("aria-hidden", "true");
    dot.setAttribute("aria-hidden", "true");
    item.append(marker, dot, recordCard(record, group.fields, labels, "timeline-card"));
    return item;
  }

  // One tile of a gallery (chapter.layout "gallery"): the record's first photo
  // (or video poster, marked ▶) as a square, with its title and the start of its summary
  // along the bottom edge. A click builds the whole record, photo beside text,
  // and hands it to app.js in a "record-open" event ({ card, id }) to show in the viewer.
  // An image block's position (CSS object-position, e.g. "70% 40%") picks
  // which part of the photo the square keeps.
  function galleryTile(record, group, labels) {
    const item = element("li", "gallery-item");
    if (record.id) item.id = "record-" + record.id;
    const tile = element("button", "gallery-tile");
    tile.type = "button";
    tile.setAttribute("aria-haspopup", "dialog");
    const cover = (record.blocks || []).find(block => block && (block.type === "image" || (block.type === "youtube" && block.poster)));
    const src = cover && safeURL(cover.type === "image" ? cover.src : cover.poster);
    if (src) {
      const photo = element("img", "gallery-photo");
      photo.src = src;
      photo.alt = "";
      photo.loading = "lazy";
      photo.decoding = "async";
      if (cover.position) photo.style.objectPosition = cover.position;
      tile.append(photo);
      if (cover.type === "youtube") {
        const badge = element("span", "gallery-badge", "▶");
        badge.setAttribute("aria-hidden", "true");
        tile.append(badge);
      }
    } else {
      tile.classList.add("gallery-tile--text");
    }
    const text = element("span", "gallery-text");
    text.append(element("span", "gallery-title", record.title || record.role));
    if (record.summary) text.append(element("span", "gallery-summary", record.summary));
    tile.append(text);
    tile.addEventListener("click", () => {
      const card = recordCard(record, group.fields, labels, "record-detail", { side: true, enlarge: false, anchor: false });
      tile.dispatchEvent(new CustomEvent("record-open", { bubbles: true, detail: { card, id: record.id } }));
    });
    item.append(tile);
    return item;
  }

  window.renderChapter = function renderChapter(slug, locale = "en", ui = {}, selectedMedia = "photo", onRecordSelect) {
    const result = document.createDocumentFragment();
    const edition = window.fieldnotesChapters[locale] || window.fieldnotesChapters.en;
    const labels = ui.chapter || window.fieldnotesChapterLabels[locale] || window.fieldnotesChapterLabels.en;
    const back = element("a", "chapter-back", labels.back);
    back.href = "#collection";
    result.append(back);
    if (!Object.hasOwn(edition, slug)) return result;
    const chapter = edition[slug];
    const article = element("article", "chapter");
    const header = element("header", "chapter-header");
    const title = element("h1", "chapter-title", chapter.title);
    title.tabIndex = -1;
    header.append(title);
    if (chapter.showIntro !== false && chapter.intro) header.append(element("p", "chapter-intro", chapter.intro));
    if (chapter.showMedia !== false) header.append(chapterNotebook(chapter, labels, selectedMedia));
    article.append(header);

    const timeline = chapter.layout === "timeline";
    const tabbed = chapter.layout === "tabs";
    const showEssay = chapter.showEssay !== false && (chapter.essay || []).length > 0;
    const showRecords = chapter.showRecords !== false;
    if (!showEssay && !showRecords) {
      result.append(article);
      return result;
    }
    const body = element("div", timeline || tabbed ? "chapter-body chapter-body--wide" : "chapter-body");
    // The rule above the body separates it from the photos; without photos it goes.
    if (chapter.showMedia === false) body.classList.add("chapter-body--flush");
    if (showEssay) {
      const essay = element("section", "chapter-essay");
      essay.append(element("h2", "chapter-subheading", chapter.essayTitle));
      for (const paragraph of chapter.essay) essay.append(element("p", "chapter-text", paragraph));
      body.append(essay);
    } else {
      body.classList.add("chapter-body--solo");
    }
    const records = element("section", "chapter-records");
    // chapter.shareRecords: each record with an id has a share page at <chapter>/<id>/<locale>/,
    // written by scripts/share-pages.mjs.
    const shared = group => !chapter.shareRecords ? group : { ...group, records: group.records.map(record =>
      record.id ? { ...record, share: slug + "/" + record.id + "/" + locale + "/" } : record) };
    const groups = (chapter.groups || [{ title: chapter.recordsTitle, empty: chapter.empty, fields: chapter.fields, records: chapter.records }]).map(shared);
    groups.forEach((group, groupIndex) => {
      const block = element("div", "chapter-group");
      block.append(element("h2", "chapter-subheading", group.title));
      if (group.records.length && tabbed) {
        block.classList.add("chapter-group--tabs");
        const onSelect = group.linkTabs && onRecordSelect;
        block.append(group.categories
          ? categoryTabs(group, slug + "-" + groupIndex, labels, locale, onSelect, slug)
          : recordTabs(group, slug + "-" + groupIndex, labels, onSelect));
      } else if (group.records.length && timeline) {
        block.classList.add("chapter-group--timeline");
        const list = element("ol", "timeline");
        for (const record of group.records) list.append(timelineItem(record, group, labels));
        block.append(list);
      } else if (group.records.length && chapter.layout === "gallery") {
        const list = element("ul", "gallery");
        for (const record of group.records) list.append(galleryTile(record, group, labels));
        block.append(list);
      } else if (group.records.length) {
        const list = element("div", "record-list");
        const side = chapter.recordMedia === "side";
        for (const record of group.records) list.append(recordCard(record, group.fields, labels, "", { side }));
        block.append(list);
      } else {
        block.append(element("p", "chapter-empty", group.empty));
      }
      records.append(block);
    });
    if (showRecords) body.append(records);
    article.append(body);
    result.append(article);
    return result;
  };
})();
