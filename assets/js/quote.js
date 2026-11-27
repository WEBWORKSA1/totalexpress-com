/* TotalExpress.com — 5-step quote request funnel */
(function () {
  "use strict";
  var doc = document, TX = window.TX || {};
  var form = doc.getElementById("quote-form"); if (!form) return;
  var steps = Array.prototype.slice.call(form.querySelectorAll(".step")), prog = Array.prototype.slice.call(doc.querySelectorAll(".steps li")), cur = 0;
  var KEY = "tx-quote";
  var LABEL = { parcel: "Parcel / courier", ltl: "LTL freight", ftl: "Full truckload", ocean: "Ocean freight", air: "Air freight", vehicle: "Vehicle shipping", moving: "Household move", fulfillment: "Fulfillment / 3PL", customs: "Customs brokerage" };

  function mode() { var m = form.querySelector("[name=Mode]:checked"); return m ? m.value : ""; }
  function syncModes() {
    var m = mode();
    form.querySelectorAll("[data-modes]").forEach(function (b) {
      var show = b.getAttribute("data-modes").split(" ").indexOf(m) >= 0;
      b.hidden = !show;
      b.querySelectorAll("input,select,textarea").forEach(function (el) { el.disabled = !show; });
    });
    var t = doc.querySelector("[data-mode-label]"); if (t) t.textContent = LABEL[m] || "your shipment";
  }
  function go(i) {
    cur = Math.max(0, Math.min(steps.length - 1, i));
    steps.forEach(function (s, n) { s.hidden = n !== cur; });
    prog.forEach(function (p, n) { p.className = n === cur ? "on" : n < cur ? "done" : ""; if (n === cur) p.setAttribute("aria-current", "step"); else p.removeAttribute("aria-current"); });
    if (cur === steps.length - 1) review();
    var h = steps[cur].querySelector("legend,h2"); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    var top = form.getBoundingClientRect().top + window.pageYOffset - 90; if (window.pageYOffset > top) window.scrollTo(0, top);
  }
  function valid(step) {
    var els = step.querySelectorAll("input,select,textarea");
    for (var i = 0; i < els.length; i++) { var el = els[i]; if (el.disabled || el.closest("[hidden]")) continue; if (!el.checkValidity()) { el.reportValidity(); return false; } }
    if (step.getAttribute("data-step") === "1" && !mode()) { var first = step.querySelector("[name=Mode]"); first.setCustomValidity("Choose what you're shipping"); first.reportValidity(); first.setCustomValidity(""); return false; }
    return true;
  }
  function save() {
    var o = {}; Array.prototype.forEach.call(form.elements, function (el) { if (!el.name || el.name.charAt(0) === "_") return; if (el.type === "radio" || el.type === "checkbox") { if (el.checked) o[el.name] = (o[el.name] ? o[el.name] + ", " : "") + el.value; } else o[el.name] = el.value; });
    o.__step = cur; if (TX.store) TX.store.set(KEY, o);
  }
  function restore(o) {
    Object.keys(o).forEach(function (k) {
      if (k === "__step") return;
      var els = form.querySelectorAll('[name="' + k.replace(/"/g, '\\"') + '"]');
      els.forEach(function (el) { if (el.type === "radio" || el.type === "checkbox") el.checked = String(o[k]).split(", ").indexOf(el.value) >= 0; else el.value = o[k]; });
    });
  }
  function set(name, v) { var el = form.querySelector('[name="' + name + '"]'); if (el && v !== null && v !== undefined && v !== "") el.value = v; }
  function fromQuery() {
    var q = new URLSearchParams(location.search); if (!q.toString()) return false;
    var m = q.get("mode"); if (m) { var r = form.querySelector('[name=Mode][value="' + m + '"]'); if (r) r.checked = true; }
    var metric = q.get("u") === "metric" || q.get("kgs");
    set("Unit system", metric ? "Metric (cm, kg)" : (q.get("u") ? "Imperial (in, lb)" : null));
    set("Length", q.get("l")); set("Width", q.get("w")); set("Height", q.get("h"));
    set("Total weight", q.get("wt") || q.get("kgs"));
    set("Pieces", q.get("qty") || q.get("pcs") || q.get("cartons"));
    if (q.get("units")) set("Pieces", q.get("units")); var fc = form.querySelector("[name='Freight class']"); if (fc && q.get("class")) fc.value = String(q.get("class"));
    set("Volume (CBM)", q.get("cbm")); set("Declared value", q.get("value")); set("Currency", q.get("cur"));
    return true;
  }
  function review() {
    var box = doc.querySelector("[data-review]"); if (!box) return;
    var fd = new FormData(form), rows = [];
    fd.forEach(function (v, k) { if (k.charAt(0) === "_" || !String(v).trim() || /^(Consent|Updates)$/.test(k)) return; rows.push("<tr><td>" + esc(k) + "</td><td>" + esc(v) + "</td></tr>"); });
    box.innerHTML = '<table class="out-table">' + rows.join("") + "</table>";
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }

  form.addEventListener("click", function (e) {
    var n = e.target.closest("[data-next]"), b = e.target.closest("[data-back]");
    if (n) { e.preventDefault(); if (valid(steps[cur])) { go(cur + 1); save(); } }
    if (b) { e.preventDefault(); go(cur - 1); }
  });
  form.addEventListener("change", function (e) { if (e.target.name === "Mode") { syncModes(); if (cur === 0) setTimeout(function () { go(1); save(); }, 160); } save(); });
  form.addEventListener("input", save);
  prog.forEach(function (p, n) { p.addEventListener("click", function () { if (n < cur) go(n); }); });

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    for (var i = 0; i < steps.length; i++) if (!valid(steps[i])) { go(i); return; }
    var btn = form.querySelector("[type=submit]"), status = form.querySelector(".form-status");
    btn.disabled = true; btn.textContent = "Sending…"; status.className = "form-status"; status.textContent = "";
    var d = new Date(), ref = "TX-" + String(d.getFullYear()).slice(2) + String(d.getMonth() + 1).padStart(2, "0") + String(d.getDate()).padStart(2, "0") + "-" + Math.random().toString(36).slice(2, 6).toUpperCase();
    var from = (form.querySelector("[name='Origin city or postal code']") || {}).value || "", to = (form.querySelector("[name='Destination city or postal code']") || {}).value || "";
    TX.sendForm(form, { subjectTail: (LABEL[mode()] || "Shipment") + ": " + from + " to " + to + " (" + ref + ")", fields: { Reference: ref, "Lead type": LABEL[mode()] || mode() } }).then(function (res) {
      btn.disabled = false; btn.textContent = "Send my quote request";
      if (res.ok) {
        if (TX.store) TX.store.del(KEY);
        form.hidden = true; doc.querySelector(".steps").hidden = true;
        var ok = doc.getElementById("quote-done"); ok.hidden = false;
        ok.querySelector("[data-ref]").textContent = ref;
        ok.setAttribute("tabindex", "-1"); ok.focus(); window.scrollTo(0, ok.getBoundingClientRect().top + window.pageYOffset - 100);
      } else {
        status.className = "form-status err";
        status.textContent = res.network ? "Couldn't reach the form service. Check your connection and send again. Your answers are saved." : "The form service didn't accept that. Wait a minute and send again. Your answers are saved.";
      }
    });
  });

  var saved = TX.store ? TX.store.get(KEY, null) : null;
  var hadQuery = fromQuery();
  if (!hadQuery && saved) restore(saved);
  var dt = form.querySelector("[name='Ready date']"); if (dt && !dt.value) { var t = new Date(); t.setDate(t.getDate() + 2); dt.value = t.toISOString().slice(0, 10); }
  syncModes();
  go(hadQuery && mode() ? 1 : (saved && !hadQuery ? Math.min(saved.__step || 0, steps.length - 1) : 0));
})();
