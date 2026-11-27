/* TotalExpress.com — shared behaviour: nav, theme, search, forms, embeds */
(function () {
  "use strict";
  var doc = document, body = doc.body;
  var ROOT = body.getAttribute("data-root") || "";

  /* ---------- safe storage ---------- */
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    del: function (k) { try { localStorage.removeItem(k); } catch (e) {} }
  };

  /* ---------- toast ---------- */
  var toastEl, toastT;
  function toast(msg) {
    if (!toastEl) { toastEl = doc.createElement("div"); toastEl.className = "toast"; toastEl.setAttribute("role", "status"); body.appendChild(toastEl); }
    toastEl.textContent = msg; toastEl.classList.add("show");
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove("show"); }, 2600);
  }

  /* ---------- clipboard ---------- */
  function copy(text) {
    if (navigator.clipboard && window.isSecureContext) { return navigator.clipboard.writeText(text).then(function () { return true; }, function () { return fallback(); }); }
    return Promise.resolve(fallback());
    function fallback() {
      try { var t = doc.createElement("textarea"); t.value = text; t.style.position = "fixed"; t.style.opacity = "0"; body.appendChild(t); t.select(); var ok = doc.execCommand("copy"); body.removeChild(t); return ok; } catch (e) { return false; }
    }
  }

  /* ---------- the single inbox (assembled at runtime, never in markup) ---------- */
  function inbox() {
    var c = [96, 62, 101, 77, 120, 41, 108, 73, 118, 106, 71, 93, 122, 58, 110, 86, 57, 56, 104, 87], k = [23, 91, 7, 58], s = "";
    for (var i = 0; i < c.length; i++) s += String.fromCharCode(c[i] ^ k[i % 4]);
    return s;
  }
  function endpoint() { return "https://formsubmit.co/ajax/" + inbox(); }

  /* ---------- forms ---------- */
  function sendForm(form, extra) {
    var fd = new FormData(form);
    if (fd.get("_honey")) return Promise.resolve({ ok: true, spam: true });
    var subject = (form.getAttribute("data-subject") || "TotalExpress.com form") + (extra && extra.subjectTail ? " — " + extra.subjectTail : "");
    fd.set("_subject", subject);
    fd.set("_template", "table");
    fd.set("_captcha", "false");
    fd.set("Form", form.getAttribute("data-form") || "form");
    fd.set("Page", location.href);
    fd.set("Submitted", new Date().toISOString());
    if (extra && extra.fields) Object.keys(extra.fields).forEach(function (k) { fd.set(k, extra.fields[k]); });
    fd.delete("_honey");
    return fetch(endpoint(), { method: "POST", headers: { "Accept": "application/json" }, body: fd })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok && String(j.success) !== "false", data: j }; }); })
      .catch(function () { return { ok: false, network: true }; });
  }

  function bindForms() {
    doc.querySelectorAll("form[data-form]").forEach(function (form) {
      if (form.hasAttribute("data-custom")) return;
      if (!form.querySelector("[name=_honey]")) {
        var hp = doc.createElement("input"); hp.type = "text"; hp.name = "_honey"; hp.className = "hp"; hp.tabIndex = -1; hp.autocomplete = "off"; hp.setAttribute("aria-hidden", "true"); form.appendChild(hp);
      }
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        if (!form.checkValidity()) { form.reportValidity(); return; }
        var btn = form.querySelector("[type=submit]"), status = form.querySelector(".form-status");
        if (btn) { btn.disabled = true; btn.dataset.label = btn.textContent; btn.textContent = "Sending…"; }
        if (status) { status.className = "form-status"; status.textContent = ""; }
        sendForm(form).then(function (res) {
          if (btn) { btn.disabled = false; btn.textContent = btn.dataset.label; }
          if (res.ok) {
            var target = form.getAttribute("data-success");
            var panel = target ? doc.querySelector(target) : null;
            if (panel) { form.hidden = true; panel.hidden = false; panel.setAttribute("tabindex", "-1"); panel.focus(); }
            else if (status) { status.className = "form-status ok"; status.textContent = form.getAttribute("data-ok") || "Sent. Thank you!"; form.reset(); }
          } else if (status) {
            status.className = "form-status err";
            status.textContent = res.network ? "Couldn't reach the form service. Check your connection and send again." : "The form service didn't accept that. Wait a minute and send again.";
          }
        });
      });
    });
  }

  /* ---------- theme ---------- */
  function setTheme(t) { doc.documentElement.setAttribute("data-theme", t); store.set("tx-theme", t); }
  function bindTheme() {
    var b = doc.querySelector("[data-theme-toggle]"); if (!b) return;
    b.addEventListener("click", function () {
      var cur = doc.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
      setTheme(cur); b.setAttribute("aria-label", cur === "dark" ? "Switch to light theme" : "Switch to dark theme");
    });
  }

  /* ---------- nav ---------- */
  function bindNav() {
    var nav = doc.getElementById("site-nav"), open = doc.querySelector("[data-menu-open]"), close = doc.querySelector("[data-menu-close]");
    function setOpen(v) { if (!nav) return; nav.classList.toggle("open", v); if (open) open.setAttribute("aria-expanded", v ? "true" : "false"); body.style.overflow = v ? "hidden" : ""; if (v && close) close.focus(); }
    if (open) open.addEventListener("click", function () { setOpen(true); });
    if (close) close.addEventListener("click", function () { setOpen(false); if (open) open.focus(); });
    doc.querySelectorAll(".more").forEach(function (m) {
      var btn = m.querySelector(".more-btn");
      btn.addEventListener("click", function (e) { e.stopPropagation(); var v = !m.classList.contains("open"); m.classList.toggle("open", v); btn.setAttribute("aria-expanded", v ? "true" : "false"); });
    });
    doc.addEventListener("click", function (e) { doc.querySelectorAll(".more.open").forEach(function (m) { if (!m.contains(e.target)) { m.classList.remove("open"); m.querySelector(".more-btn").setAttribute("aria-expanded", "false"); } }); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape") { setOpen(false); doc.querySelectorAll(".more.open").forEach(function (m) { m.classList.remove("open"); }); } });
  }

  /* ---------- search palette ---------- */
  var idx = null, pal, palInput, palList, active = 0, results = [];
  function loadIndex() {
    if (idx) return Promise.resolve(idx);
    return fetch(ROOT + "search-index.json").then(function (r) { return r.json(); }).then(function (j) { idx = j; return j; }).catch(function () { idx = []; return idx; });
  }
  function score(item, terms) {
    var hay = (item.t + " " + (item.k || "")).toLowerCase(), s = 0;
    for (var i = 0; i < terms.length; i++) { var p = hay.indexOf(terms[i]); if (p < 0) return -1; s += p === 0 ? 3 : (item.t.toLowerCase().indexOf(terms[i]) >= 0 ? 2 : 1); }
    return s + (item.w || 0);
  }
  function renderPalette() {
    var q = palInput.value.trim().toLowerCase();
    var terms = q.split(/\s+/).filter(Boolean);
    results = (idx || []).map(function (it) { return { it: it, s: terms.length ? score(it, terms) : (it.w || 0) }; }).filter(function (x) { return x.s >= 0; }).sort(function (a, b) { return b.s - a.s; }).slice(0, 12).map(function (x) { return x.it; });
    active = 0;
    palList.innerHTML = "";
    if (!results.length) { palList.innerHTML = '<li class="palette-empty">No matches. Paste a tracking number on the tracker instead.</li>'; return; }
    results.forEach(function (r, i) {
      var li = doc.createElement("li"), a = doc.createElement("a");
      a.href = ROOT + r.u; a.innerHTML = "<b></b><span></span>"; a.firstChild.textContent = r.t; a.lastChild.textContent = r.y;
      if (i === 0) a.className = "active";
      li.appendChild(a); palList.appendChild(li);
    });
  }
  function openPalette() {
    if (!pal) return;
    pal.classList.add("open"); palInput.value = ""; palInput.focus();
    loadIndex().then(renderPalette);
  }
  function closePalette() { if (pal) pal.classList.remove("open"); }
  function bindPalette() {
    pal = doc.getElementById("palette"); if (!pal) return;
    palInput = pal.querySelector("input"); palList = pal.querySelector(".palette-list");
    doc.querySelectorAll("[data-search-open]").forEach(function (b) { b.addEventListener("click", openPalette); });
    pal.addEventListener("click", function (e) { if (e.target === pal) closePalette(); });
    palInput.addEventListener("input", renderPalette);
    palInput.addEventListener("keydown", function (e) {
      var links = palList.querySelectorAll("a");
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault(); if (!links.length) return;
        links[active].classList.remove("active");
        active = (active + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links[active].classList.add("active"); links[active].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter") {
        var q = palInput.value.trim();
        if (/^[A-Za-z0-9 .\-]{8,40}$/.test(q) && /\d{4}/.test(q) && (!links.length || /^\d/.test(q) || /^1Z/i.test(q))) { location.href = ROOT + "track.html?n=" + encodeURIComponent(q); return; }
        if (links[active]) location.href = links[active].href;
      } else if (e.key === "Escape") closePalette();
    });
    doc.addEventListener("keydown", function (e) {
      if ((e.key === "k" || e.key === "K") && (e.metaKey || e.ctrlKey)) { e.preventDefault(); pal.classList.contains("open") ? closePalette() : openPalette(); }
      else if (e.key === "/" && !/input|textarea|select/i.test((doc.activeElement || {}).tagName || "")) { e.preventDefault(); openPalette(); }
    });
  }

  /* ---------- cookie notice ---------- */
  function bindCookie() {
    var c = doc.getElementById("cookie"); if (!c) return;
    if (!store.get("tx-cookie", false)) c.classList.add("show");
    c.querySelectorAll("[data-cookie]").forEach(function (b) { b.addEventListener("click", function () { store.set("tx-cookie", b.getAttribute("data-cookie")); c.classList.remove("show"); }); });
  }

  /* ---------- lite YouTube ---------- */
  function bindVideos() {
    doc.querySelectorAll("button.yt[data-id]").forEach(function (b) {
      var id = b.getAttribute("data-id");
      b.style.backgroundImage = "url(https://i.ytimg.com/vi/" + id + "/hqdefault.jpg)";
      b.addEventListener("click", function () {
        var f = doc.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0";
        f.title = b.getAttribute("aria-label") || "Video";
        f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
        f.allowFullscreen = true; f.loading = "lazy";
        b.innerHTML = ""; b.appendChild(f); b.style.cursor = "default";
      }, { once: true });
    });
  }

  /* ---------- small helpers ---------- */
  function bindCopy() {
    doc.querySelectorAll("[data-copy]").forEach(function (b) {
      b.addEventListener("click", function () { copy(b.getAttribute("data-copy")).then(function (ok) { toast(ok ? "Copied" : "Copy failed. Select and copy manually"); }); });
    });
  }
  function bindDonate() {
    var cfg = window.TX_CONFIG || {}, links = cfg.donate || {};
    doc.querySelectorAll("[data-donate-link]").forEach(function (a) {
      var key = a.getAttribute("data-donate-link");
      if (links[key]) { a.href = links[key]; a.hidden = false; a.rel = "noopener"; a.target = "_blank"; }
    });
    var anyLink = Object.keys(links).some(function (k) { return !!links[k]; });
    doc.querySelectorAll("[data-donate-links-wrap]").forEach(function (w) { w.hidden = !anyLink; });
  }

  /* ---------- list filters (carriers, glossary, news) ---------- */
  function bindFilters() {
    doc.querySelectorAll("[data-filter]").forEach(function (inp) {
      var table = doc.querySelector(inp.getAttribute("data-filter")), sel = doc.querySelector('[data-filter-region="' + inp.getAttribute("data-filter") + '"]');
      function run() {
        var q = inp.value.trim().toLowerCase(), r = sel ? sel.value : "";
        table.querySelectorAll("tbody tr").forEach(function (tr) { tr.hidden = !((!q || tr.textContent.toLowerCase().indexOf(q) >= 0) && (!r || tr.getAttribute("data-region") === r)); });
      }
      inp.addEventListener("input", run); if (sel) sel.addEventListener("change", run);
    });
    doc.querySelectorAll("[data-filter-terms]").forEach(function (inp) {
      var list = doc.querySelector(inp.getAttribute("data-filter-terms"));
      inp.addEventListener("input", function () { var q = inp.value.trim().toLowerCase(); list.querySelectorAll("[data-term]").forEach(function (d) { d.hidden = q && d.textContent.toLowerCase().indexOf(q) < 0; }); });
    });
    doc.querySelectorAll("[data-cat-filter]").forEach(function (wrap) {
      var list = doc.querySelector(wrap.getAttribute("data-cat-filter"));
      wrap.addEventListener("click", function (e) {
        var b = e.target.closest("[data-cat-btn]"); if (!b) return;
        var c = b.getAttribute("data-cat-btn");
        wrap.querySelectorAll("[data-cat-btn]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        list.querySelectorAll("li[data-cat]").forEach(function (li) { li.hidden = c && li.getAttribute("data-cat") !== c; });
      });
    });
  }

  window.TX = { root: ROOT, store: store, toast: toast, copy: copy, sendForm: sendForm, openSearch: openPalette };

  bindNav(); bindTheme(); bindPalette(); bindForms(); bindCookie(); bindVideos(); bindCopy(); bindDonate(); bindFilters();
})();
