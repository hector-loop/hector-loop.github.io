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
        alt: chapter.alt, caption: chapter.caption, credit: labels.imageCredit, notes: chapter.coverNotes },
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

  function recordExtras(article, record, labels) {
    for (const block of record.blocks || []) {
      if (!block) continue;
      let content;
      if (block.type === "text") content = element("p", "chapter-text", block.text);
      if (block.type === "image") content = figure(block.src, block.alt, block.caption, "chapter-media");
      if (block.type === "youtube") content = video(block, labels);
      if (content) article.append(content);
    }
    for (const resource of record.links || []) {
      const url = safeURL(resource.href);
      if (!url) continue;
      const link = element("a", "chapter-resource", resource.label || labels.resource);
      link.href = url;
      article.append(link);
    }
  }

  // Brand marks for links beside a records heading; a link without a known icon shows its label.
  const linkIcons = {
    linkedin: '<svg class="heading-link-icon" aria-hidden="true" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>',
  };

  // Links beside a records heading: group.links, or chapter.recordsLinks for a
  // chapter with one group. Each is { href, label, icon?, rel? }.
  function headingLinks(links) {
    const row = element("div", "heading-links");
    for (const item of links || []) {
      const url = safeURL(item.href);
      if (!url) continue;
      const label = item.label || url;
      const link = element("a", "heading-link");
      link.href = url;
      if (item.rel) link.rel = item.rel;
      if (Object.hasOwn(linkIcons, item.icon)) {
        link.innerHTML = linkIcons[item.icon];
        link.setAttribute("aria-label", label);
        link.title = label;
      } else {
        link.textContent = label;
      }
      row.append(link);
    }
    return row.childElementCount ? row : null;
  }

  function recordPoints(record) {
    const points = (record.points || []).filter(Boolean);
    if (!points.length) return null;
    const list = element("ul", "record-points");
    for (const point of points) list.append(element("li", "", point));
    return list;
  }

  // Every record, in a list or on a timeline, is the same card: period, title
  // (or role), organization, summary, points, other fields, then blocks and links.
  function recordCard(record, fields, labels, className) {
    const card = element("article", "record-card" + (className ? " " + className : ""));
    const heading = record.title || record.role;
    const where = record.organization || record.institution;
    if (record.period) card.append(element("p", "record-period", record.period));
    card.append(element("h3", "record-title", heading));
    if (where) card.append(element("p", "record-org", where));
    if (record.summary) card.append(element("p", "record-summary", record.summary));
    const points = recordPoints(record);
    if (points) card.append(points);
    const skip = new Set(["period", "organization", "institution"]);
    for (const key of Object.keys(fields)) if (record[key] === heading) skip.add(key);
    const details = recordDetails(record, fields, skip);
    if (details) {
      details.classList.add("record-meta");
      card.append(details);
    }
    recordExtras(card, record, labels);
    return card;
  }

  // Tabs: a list of short labels beside one open record. The label is
  // record.tab, or else its institution, organization or title.
  function tabPanel(record, group, labels) {
    const panel = element("div", "tabs-panel");
    const heading = element("h3", "tabs-title", record.title);
    const where = record.institution || record.organization;
    if (where) heading.append(" ", element("span", "tabs-where", "@ " + where));
    panel.append(heading);
    const when = record.period || record.year;
    if (when) panel.append(element("p", "record-period tabs-period", String(when)));
    if (record.summary) panel.append(element("p", "record-summary", record.summary));
    const points = recordPoints(record);
    if (points) panel.append(points);
    const skip = new Set(["institution", "organization", record.period ? "period" : "year"]);
    for (const key of Object.keys(group.fields)) if (record[key] === record.title) skip.add(key);
    const details = recordDetails(record, group.fields, skip);
    if (details) {
      details.classList.add("record-meta");
      panel.append(details);
    }
    recordExtras(panel, record, labels);
    return panel;
  }

  function recordTabs(group, idBase, labels) {
    const wrap = element("div", "tabs");
    const list = element("div", "tabs-list");
    const panels = element("div", "tabs-panels");
    list.setAttribute("role", "tablist");
    list.setAttribute("aria-label", group.title);
    const tabs = group.records.map((record, index) => {
      const tab = element("button", "tabs-tab", record.tab || record.institution || record.organization || record.title);
      const panel = tabPanel(record, group, labels);
      tab.type = "button";
      tab.id = idBase + "-tab-" + index;
      panel.id = idBase + "-panel-" + index;
      tab.setAttribute("role", "tab");
      tab.setAttribute("aria-controls", panel.id);
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", tab.id);
      panel.tabIndex = 0;
      list.append(tab);
      panels.append(panel);
      return { tab, panel };
    });
    function select(index, focus) {
      tabs.forEach(({ tab, panel }, i) => {
        tab.setAttribute("aria-selected", String(i === index));
        tab.tabIndex = i === index ? 0 : -1;
        panel.hidden = i !== index;
      });
      if (focus) tabs[index].tab.focus();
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
    select(0, false);
    wrap.append(list, panels);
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

  window.renderChapter = function renderChapter(slug, locale = "en", ui = {}, selectedMedia = "photo") {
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
    const groups = chapter.groups || [{ title: chapter.recordsTitle, empty: chapter.empty, fields: chapter.fields, records: chapter.records, links: chapter.recordsLinks }];
    groups.forEach((group, groupIndex) => {
      const block = element("div", "chapter-group");
      const heading = element("h2", "chapter-subheading", group.title);
      const links = headingLinks(group.links);
      if (links) {
        const head = element("div", "chapter-group-head");
        head.append(heading, links);
        block.append(head);
      } else {
        block.append(heading);
      }
      if (group.records.length && tabbed) {
        block.classList.add("chapter-group--tabs");
        block.append(recordTabs(group, slug + "-" + groupIndex, labels));
      } else if (group.records.length && timeline) {
        block.classList.add("chapter-group--timeline");
        const list = element("ol", "timeline");
        for (const record of group.records) list.append(timelineItem(record, group, labels));
        block.append(list);
      } else if (group.records.length) {
        const list = element("div", "record-list");
        for (const record of group.records) list.append(recordCard(record, group.fields, labels));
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
