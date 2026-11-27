/* TotalExpress.com — universal tracking-number detection
   Parcel patterns + UPU S10 (mod-11) + ISO 6346 containers + IATA air waybills (mod-7) */
(function () {
  "use strict";
  var D = window.TX_DATA; if (!D) return;
  var doc = document, TX = window.TX || {};
  var ROOT = TX.root || "";
  var BY = {}; D.carriers.forEach(function (c) { BY[c.slug] = c; });
  var COMPILED = D.carriers.map(function (c) { return { c: c, re: (c.patterns || []).map(function (p) { return [new RegExp(p[0]), p[1]]; }) }; });
  var SCORE = { high: 90, medium: 60, low: 30 };
  var OCEAN = {}; D.oceanLines.forEach(function (l) { l.prefixes.forEach(function (p) { OCEAN[p] = l; }); });
  var LESSOR = {}; (D.lessorPrefixes || []).forEach(function (p) { LESSOR[p] = 1; });

  function normalize(s) { return String(s || "").toUpperCase().replace(/[\s\-.\/]/g, "").replace(/[^A-Z0-9]/g, ""); }

  function s10Check(n) {
    var d = n.slice(2, 10), w = [8, 6, 4, 2, 3, 5, 9, 7], sum = 0;
    for (var i = 0; i < 8; i++) sum += (+d[i]) * w[i];
    var c = 11 - (sum % 11); if (c === 10) c = 0; if (c === 11) c = 5;
    return c === +n[10];
  }
  function isoCheck(n) {
    var map = {}, v = 10;
    for (var ch = 65; ch <= 90; ch++) { if (v % 11 === 0) v++; map[String.fromCharCode(ch)] = v; v++; }
    var sum = 0;
    for (var i = 0; i < 10; i++) { var x = n[i]; var val = /[A-Z]/.test(x) ? map[x] : +x; sum += val * Math.pow(2, i); }
    var c = sum % 11 % 10;
    return c === +n[10];
  }
  function awbCheck(n) { var serial = n.slice(3, 10); return (+serial % 7) === +n[10]; }

  function urlFor(c, n) { if (c.track) return c.track.replace("{n}", encodeURIComponent(n)); return c.trackPage || c.site; }
  function pageFor(slug) { return BY[slug] ? ROOT + "carriers/" + slug + ".html" : null; }

  function detect(raw) {
    var n = normalize(raw), out = [];
    if (n.length < 6) return { n: n, list: [] };
    function add(o) { var ex = out.filter(function (x) { return x.key === o.key; })[0]; if (ex) { if (o.score > ex.score) out[out.indexOf(ex)] = o; } else out.push(o); }

    /* UPU S10 postal */
    if (/^[A-Z]{2}[0-9]{9}[A-Z]{2}$/.test(n)) {
      var ok = s10Check(n), cc = n.slice(11), svc = (D.s10Services || {})[n[0]] || "Postal item", p = D.postal[cc];
      if (p) {
        var c = p.slug ? BY[p.slug] : { name: p.name, short: cc + " POST", site: p.site, trackPage: p.site, country: p.country };
        add({ key: p.slug || ("post-" + cc), name: c.name, short: c.short || cc, score: ok ? 95 : 40, conf: ok ? "high" : "low", url: urlFor(c, n), page: p.slug ? pageFor(p.slug) : null,
          meta: svc + " posted in " + (c.country || cc) + ". UPU S10 format.", check: ok ? "Check digit valid" : "Check digit doesn't match. Re-check the number", checkOk: ok, kind: "postal", cc: cc });
      } else {
        add({ key: "post-" + cc, name: "National post (" + cc + ")", short: cc, score: ok ? 70 : 30, conf: ok ? "medium" : "low", url: null, page: null,
          meta: svc + ". Country code " + cc + " isn't in our postal list yet; use that country's postal website.", check: ok ? "Check digit valid" : "Check digit doesn't match", checkOk: ok, kind: "postal", cc: cc });
      }
    }

    /* ISO 6346 container */
    if (/^[A-Z]{3}[UJZ][0-9]{7}$/.test(n)) {
      var okc = isoCheck(n), pre = n.slice(0, 4), line = OCEAN[pre];
      if (line) add({ key: "ocean-" + line.slug, name: line.name, short: line.name.split(" ")[0].toUpperCase().slice(0, 6), score: okc ? 95 : 45, conf: okc ? "high" : "low", url: line.track ? line.track.replace("{n}", n) : line.site, page: null,
        meta: "Ocean container. Owner code " + pre + " belongs to " + line.name + ".", check: okc ? "ISO 6346 check digit valid" : "Check digit doesn't match", checkOk: okc, kind: "ocean" });
      else add({ key: "ocean-" + pre, name: LESSOR[pre] ? "Leased container (" + pre + ")" : "Ocean container (" + pre + ")", short: pre, score: okc ? 70 : 30, conf: okc ? "medium" : "low", url: null, page: null,
        meta: LESSOR[pre] ? "This container belongs to a leasing company, so the number doesn't say which shipping line carries it. Track with your booking or bill of lading number on the line's website." : "Owner code " + pre + " isn't mapped yet. Track with your booking or bill of lading number on the shipping line's website.",
        check: okc ? "ISO 6346 check digit valid" : "Check digit doesn't match", checkOk: okc, kind: "ocean" });
    }

    /* IATA air waybill: 3-digit airline prefix + 8 digits */
    if (/^[0-9]{11}$/.test(n) && D.airlines[n.slice(0, 3)] && awbCheck(n)) {
      var al = D.airlines[n.slice(0, 3)];
      add({ key: "awb-" + n.slice(0, 3), name: al.name, short: "AWB " + n.slice(0, 3), score: 80, conf: "high", url: al.site, page: null,
        meta: "Air waybill " + n.slice(0, 3) + "-" + n.slice(3) + ". Prefix " + n.slice(0, 3) + " is " + al.name + ".", check: "Mod-7 check digit valid", checkOk: true, kind: "air" });
    }

    /* parcel carrier patterns */
    COMPILED.forEach(function (x) {
      for (var i = 0; i < x.re.length; i++) {
        if (x.re[i][0].test(n)) {
          var c = x.c;
          add({ key: c.slug, name: c.name, short: c.short, score: SCORE[x.re[i][1]] || 30, conf: x.re[i][1], url: urlFor(c, n), page: pageFor(c.slug), meta: c.type + ", " + c.country + ".", kind: "parcel" });
          break;
        }
      }
    });

    out.sort(function (a, b) { return b.score - a.score; });
    return { n: n, list: out };
  }

  /* ---------- barcode (decorative, deterministic) ---------- */
  function barcode(svg, text) {
    if (!svg) return;
    var s = text || "TOTALEXPRESS", bars = [2, 1, 1, 2, 3, 1], x = 0, parts = [];
    for (var i = 0; i < s.length; i++) {
      var h = (s.charCodeAt(i) * 2654435761) >>> 0;
      for (var j = 0; j < 6; j++) bars.push(1 + ((h >>> (j * 4)) & 3));
    }
    bars = bars.concat([2, 3, 3, 1, 1, 1, 2]);
    for (var k = 0; k < bars.length; k++) { if (k % 2 === 0) parts.push('<rect x="' + x + '" y="0" width="' + bars[k] + '" height="60"/>'); x += bars[k]; }
    svg.setAttribute("viewBox", "0 0 " + x + " 60");
    svg.setAttribute("preserveAspectRatio", "none");
    svg.innerHTML = '<g fill="currentColor">' + parts.join("") + "</g>";
  }

  /* ---------- history (local only) ---------- */
  function history() { return (TX.store && TX.store.get("tx-history", [])) || []; }
  function remember(n, cand) {
    if (!TX.store) return;
    var h = history().filter(function (x) { return x.n !== n; });
    h.unshift({ n: n, c: cand ? cand.name : "Unknown", u: cand ? cand.url : null, t: Date.now() });
    TX.store.set("tx-history", h.slice(0, 30));
  }

  function openCand(n, cand) {
    if (!cand || !cand.url) { TX.toast && TX.toast("No direct tracking page for this one. See the notes below"); return; }
    remember(n, cand);
    if (TX.copy) TX.copy(n);
    var a = doc.createElement("a"); a.href = cand.url; a.target = "_blank"; a.rel = "noopener noreferrer";
    doc.body.appendChild(a); a.click(); doc.body.removeChild(a);
    TX.toast && TX.toast("Number copied. Opening " + cand.name + "…");
  }

  function escapeHtml(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  function candHtml(n, c, i) {
    var a = '<div class="cand"><div><span class="cand-name">' + escapeHtml(c.name) + '</span><span class="conf conf-' + c.conf + '">' + (c.conf === "high" ? "Strong match" : c.conf === "medium" ? "Likely" : "Possible") + "</span></div>";
    a += '<div class="btn-row">';
    if (c.url) a += '<button type="button" class="btn btn-sm btn-primary" data-open="' + i + '">Track on ' + escapeHtml(c.name.split(" (")[0]) + "</button>";
    if (c.page) a += '<a class="btn btn-sm" href="' + c.page + '">Carrier guide</a>';
    a += "</div>";
    a += '<div class="cand-meta">' + escapeHtml(c.meta || "") + (c.check ? ' <span class="' + (c.checkOk ? "check-ok" : "check-bad") + '">' + escapeHtml(c.check) + ".</span>" : "") + "</div></div>";
    return a;
  }

  function destinationHint(res) {
    var top = res.list[0]; if (!top || top.kind !== "postal") return "";
    var home = (TX.store && TX.store.get("tx-home", "")) || "";
    if (!home || home === top.cc) return "";
    var p = D.postal[home]; if (!p) return "";
    var c = p.slug ? BY[p.slug] : { name: p.name, site: p.site, trackPage: p.site };
    return '<p class="note small">Once it reaches you, the same number also tracks with <a href="' + escapeHtml(urlFor(c, res.n)) + '" target="_blank" rel="noopener">' + escapeHtml(c.name) + "</a>.</p>";
  }

  /* ---------- the label widget (home + carrier pages) ---------- */
  function bindLabel(root) {
    var form = root.querySelector("form"), input = root.querySelector(".track-input"), svg = root.querySelector(".barcode svg"),
      code = root.querySelector(".route-code"), meta = root.querySelector(".route-meta b"), stamp = root.querySelector(".stamp"),
      list = root.parentNode.querySelector("[data-results]"), lastTop = null, prefer = root.getAttribute("data-prefer");
    barcode(svg, "");
    function update() {
      var res = detect(input.value);
      barcode(svg, res.n || "");
      var top = res.list[0];
      if (prefer && res.n.length >= 6 && BY[prefer] && !res.list.some(function (x) { return x.key === prefer; })) {
        var c = BY[prefer], pc = { key: prefer, name: c.name, short: c.short, score: 50, conf: "low", url: urlFor(c, res.n), page: null, meta: "The format doesn't match " + c.name + "'s usual numbers, but you can still try it there.", kind: "parcel" };
        if (top && top.score >= 90) res.list.push(pc); else { res.list.unshift(pc); top = pc; }
      }
      code.textContent = top ? top.short : (res.n.length ? "…" : "TRACK");
      if (meta) meta.textContent = res.list.length ? String(res.list.length) : "0";
      if (stamp) {
        if (top && top.score >= 60) {
          stamp.innerHTML = "<small>Detected</small>" + escapeHtml(top.name.split(" (")[0].split(" / ")[0].replace(/ (SkyCargo|Cargo|Logistics)$/, ""));
          stamp.hidden = false;
          if (lastTop !== top.key) { stamp.classList.remove("landed"); void stamp.offsetWidth; stamp.classList.add("landed"); }
          lastTop = top.key;
        } else { stamp.hidden = true; lastTop = null; }
      }
      if (list) {
        if (!res.n) list.innerHTML = "";
        else if (!res.list.length) list.innerHTML = res.n.length < 6 ? "" : '<p class="note">No carrier format matched <span class="mono">' + escapeHtml(res.n) + '</span>. Check your shipping email for the carrier name, then pick it from the <a href="' + ROOT + 'carriers/">carrier directory</a>.</p>';
        else list.innerHTML = res.list.slice(0, 5).map(function (c, i) { return candHtml(res.n, c, i); }).join("") + destinationHint(res);
        list.querySelectorAll("[data-open]").forEach(function (b) { b.addEventListener("click", function () { openCand(res.n, res.list[+b.getAttribute("data-open")]); }); });
      }
      root._res = res;
    }
    input.addEventListener("input", update);
    form.addEventListener("submit", function (e) {
      e.preventDefault(); update();
      var res = root._res;
      if (!res || !res.n) { input.focus(); return; }
      var t = res.list[0], second = res.list[1];
      var clear = t && t.url && t.score >= 80 && (!second || second.score <= t.score - 25);
      if (root.hasAttribute("data-to-tracker") && !clear) { location.href = ROOT + "track.html?n=" + encodeURIComponent(res.n); return; }
      if (t) openCand(res.n, t);
    });
    var qp = new URLSearchParams(location.search).get("n");
    if (qp && root.hasAttribute("data-read-query")) { input.value = qp; }
    if (input.value) update();
  }

  /* ---------- batch tracker page ---------- */
  function bindBatch(root) {
    var ta = root.querySelector("textarea"), out = root.querySelector("[data-batch-out]"), btn = root.querySelector("[data-batch-run]"),
      clear = root.querySelector("[data-batch-clear]"), homeSel = root.querySelector("[data-home]");
    if (homeSel && TX.store) { homeSel.value = TX.store.get("tx-home", ""); homeSel.addEventListener("change", function () { TX.store.set("tx-home", homeSel.value); run(); }); }
    function run() {
      var nums = ta.value.split(/[\s,;]+/).map(normalize).filter(function (x) { return x.length >= 6; });
      var seen = {}; nums = nums.filter(function (x) { if (seen[x]) return false; seen[x] = 1; return true; }).slice(0, 40);
      if (!nums.length) { out.innerHTML = '<p class="muted">Paste one or more tracking numbers above, one per line.</p>'; return; }
      out.innerHTML = nums.map(function (n, idx) {
        var r = detect(n);
        var head = '<h3 class="mono" style="margin:1.2rem 0 .5rem">' + escapeHtml(n) + "</h3>";
        if (!r.list.length) return head + '<p class="note">No format matched. Check the carrier on your receipt and use the <a href="' + ROOT + 'carriers/">carrier directory</a>.</p>';
        return head + '<div class="results" data-row="' + idx + '">' + r.list.slice(0, 4).map(function (c, i) { return candHtml(n, c, i); }).join("") + "</div>" + destinationHint(r);
      }).join("");
      out.querySelectorAll("[data-row]").forEach(function (row) {
        var n = nums[+row.getAttribute("data-row")], r = detect(n);
        row.querySelectorAll("[data-open]").forEach(function (b) { b.addEventListener("click", function () { openCand(n, r.list[+b.getAttribute("data-open")]); renderHistory(); }); });
      });
    }
    btn.addEventListener("click", run);
    if (clear) clear.addEventListener("click", function () { ta.value = ""; run(); ta.focus(); });
    var qp = new URLSearchParams(location.search).get("n");
    if (qp) { ta.value = qp; }
    run();
    renderHistory();
  }

  function renderHistory() {
    var box = doc.querySelector("[data-history]"); if (!box) return;
    var h = history();
    if (!h.length) { box.innerHTML = '<p class="muted small">Numbers you track appear here. They stay on this device only.</p>'; return; }
    box.innerHTML = '<ul class="list-plain">' + h.map(function (x, i) {
      return '<li style="display:flex;justify-content:space-between;gap:.6rem;align-items:center;border-bottom:1px solid var(--soft);padding:.45rem 0"><span><span class="mono">' + escapeHtml(x.n) + '</span><br><span class="small muted">' + escapeHtml(x.c) + "</span></span>" +
        (x.u ? '<a class="btn btn-sm" href="' + escapeHtml(x.u) + '" target="_blank" rel="noopener">Open</a>' : "") + "</li>";
    }).join("") + '</ul><button type="button" class="btn btn-sm" data-history-clear style="margin-top:.6rem">Clear history</button>';
    var c = box.querySelector("[data-history-clear]");
    c.addEventListener("click", function () { TX.store.del("tx-history"); renderHistory(); });
  }

  window.TXTrack = { detect: detect, normalize: normalize, s10Check: s10Check, isoCheck: isoCheck, awbCheck: awbCheck };
  doc.querySelectorAll("[data-label]").forEach(bindLabel);
  doc.querySelectorAll("[data-batch]").forEach(bindBatch);
  renderHistory();
})();
