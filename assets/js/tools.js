/* TotalExpress.com — calculators. Each tool lives in [data-tool="name"]. */
(function () {
  "use strict";
  var doc = document, TX = window.TX || {}, ROOT = TX.root || "";
  function $(s, r) { return (r || doc).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); }
  function num(el) { if (!el) return 0; var v = parseFloat(String(el.value).replace(/,/g, "")); return isFinite(v) ? v : 0; }
  function f(n, d) { if (!isFinite(n)) return "—"; d = d === undefined ? 2 : d; return n.toLocaleString(undefined, { minimumFractionDigits: d, maximumFractionDigits: d }); }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function on(root, fn) { root.addEventListener("input", fn); root.addEventListener("change", fn); fn(); }
  var IN_PER_CM = 1 / 2.54, LB_PER_KG = 2.2046226218;

  function unitToggle(root, cb) {
    var btns = $$("[data-unit]", root), unit = (btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; })[0] || btns[0] || {}).getAttribute ? (btns.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; })[0] || btns[0]).getAttribute("data-unit") : "imperial";
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        unit = b.getAttribute("data-unit");
        btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        $$("[data-u-len]", root).forEach(function (s) { s.textContent = unit === "metric" ? "cm" : "in"; });
        $$("[data-u-wt]", root).forEach(function (s) { s.textContent = unit === "metric" ? "kg" : "lb"; });
        cb();
      });
    });
    return function () { return unit; };
  }
  function handoff(root, params) {
    var a = $("[data-handoff]", root.closest("main") || doc); if (!a) return;
    var q = Object.keys(params).filter(function (k) { return params[k] !== "" && params[k] !== null && params[k] !== undefined && !(typeof params[k] === "number" && !isFinite(params[k])); })
      .map(function (k) { return encodeURIComponent(k) + "=" + encodeURIComponent(params[k]); }).join("&");
    a.href = ROOT + "quote.html" + (q ? "?" + q : "");
  }
  function rowsOf(root, sel) { return $$(sel || "[data-row]", root); }
  function bindRows(root, tplSel, listSel, update) {
    var tpl = $(tplSel, root), list = $(listSel, root), add = $("[data-add-row]", root);
    if (add) add.addEventListener("click", function () { var n = tpl.content.firstElementChild.cloneNode(true); list.appendChild(n); update(); });
    list.addEventListener("click", function (e) { var b = e.target.closest("[data-del-row]"); if (b && list.children.length > 1) { b.closest("[data-row]").remove(); update(); } });
  }

  /* ---------- dimensional weight ---------- */
  var tools = {};
  tools.dimweight = function (root) {
    var unit = unitToggle(root, calc);
    var rows = [
      { n: "UPS & FedEx (daily rates)", i: 139, m: 5000 },
      { n: "USPS (boxes over 1 cubic foot)", i: 166, m: 6000, minIn3: 1728 },
      { n: "DHL Express", i: 139, m: 5000 },
      { n: "International air freight (IATA)", i: 166, m: 6000 }
    ];
    function calc() {
      var L = num($("[name=l]", root)), W = num($("[name=w]", root)), H = num($("[name=h]", root)), wt = num($("[name=wt]", root)), qty = Math.max(1, num($("[name=qty]", root)) || 1);
      var met = unit() === "metric", tb = $("[data-out=table]", root), big = $("[data-out=big]", root), adv = $("[data-out=advice]", root);
      if (!(L && W && H)) { big.innerHTML = "—"; tb.innerHTML = ""; adv.textContent = "Enter the box size to see billable weight."; return; }
      var html = "<tr><th>Carrier rule</th><th>DIM weight</th><th>Billable</th></tr>", worst = 0, worstRow = null;
      rows.forEach(function (r) {
        var dim, act, bill, u = met ? "kg" : "lb";
        if (met) {
          dim = Math.ceil((Math.round(L) * Math.round(W) * Math.round(H)) / r.m * 2) / 2;
          act = Math.ceil(wt * 2) / 2;
        } else {
          var vol = Math.round(L) * Math.round(W) * Math.round(H);
          dim = (r.minIn3 && vol <= r.minIn3) ? 0 : Math.ceil(vol / r.i);
          act = Math.ceil(wt);
        }
        bill = Math.max(dim, act) * qty;
        var dimWins = dim > act;
        if (bill > worst) { worst = bill; worstRow = r; }
        html += "<tr" + (dimWins ? ' class="hl"' : "") + "><td>" + r.n + "<br><span class=\"small muted\">÷ " + (met ? r.m + " cm³/kg" : r.i + " in³/lb") + "</span></td><td>" + (dim ? f(dim, met ? 1 : 0) + " " + u : "not applied") + "</td><td>" + f(bill, met ? 1 : 0) + " " + u + (dimWins ? " (DIM)" : "") + "</td></tr>";
      });
      tb.innerHTML = html;
      var u2 = met ? "kg" : "lb";
      big.innerHTML = f(worst, met ? 1 : 0) + "<small>" + u2 + " billable, worst case</small>";
      var div = met ? 5000 : 139, area = Math.round(L) * Math.round(W);
      var act1 = met ? Math.ceil(wt * 2) / 2 : Math.ceil(wt);
      var hMax = act1 * div / area;
      if (act1 && hMax < Math.round(H)) adv.innerHTML = "You're paying for air. At this length and width, a box under <b>" + f(Math.floor(hMax * 10) / 10, 1) + " " + (met ? "cm" : "in") + "</b> tall would bill at actual weight with UPS, FedEx and DHL.";
      else if (act1) adv.textContent = "Actual weight wins at UPS, FedEx and DHL, so the box size isn't costing you extra.";
      else adv.textContent = "Add the actual weight to compare.";
      handoff(root, { mode: "parcel", l: L, w: W, h: H, wt: wt, u: unit(), qty: qty });
    }
    on(root, calc);
  };

  /* ---------- freight class (2025 NMFC 13-tier density scale) ---------- */
  var TIERS = [[1, 400], [2, 300], [4, 250], [6, 175], [8, 125], [10, 100], [12, 92.5], [15, 85], [22.5, 70], [30, 65], [35, 60], [50, 55], [Infinity, 50]];
  function classFor(d) { for (var i = 0; i < TIERS.length; i++) if (d < TIERS[i][0]) return TIERS[i][1]; return 50; }
  tools.freightclass = function (root) {
    var unit = unitToggle(root, calc);
    bindRows(root, "template", "[data-rows]", calc);
    function calc() {
      var met = unit() === "metric", ft3 = 0, lb = 0, units = 0;
      rowsOf(root).forEach(function (r) {
        var L = num($("[name=l]", r)), W = num($("[name=w]", r)), H = num($("[name=h]", r)), wt = num($("[name=wt]", r)), c = Math.max(1, num($("[name=count]", r)) || 1);
        if (met) { L *= IN_PER_CM; W *= IN_PER_CM; H *= IN_PER_CM; wt *= LB_PER_KG; }
        if (L && W && H) { ft3 += (L * W * H / 1728) * c; lb += wt * c; units += c; }
      });
      var big = $("[data-out=big]", root), meta = $("[data-out=meta]", root), tb = $("[data-out=tiers]", root);
      if (!ft3 || !lb) { big.innerHTML = "—"; meta.textContent = "Enter dimensions and weight for each handling unit."; tb.innerHTML = tierRows(null); return; }
      var d = lb / ft3, cls = classFor(d);
      big.innerHTML = "Class " + cls + "<small>estimated</small>";
      meta.innerHTML = "Density <b>" + f(d, 2) + " lb/ft³</b> from " + f(lb, 0) + " lb over " + f(ft3, 2) + " ft³ (" + units + " unit" + (units > 1 ? "s" : "") + ")." + (met ? " That's " + f(d * 16.0185, 1) + " kg/m³." : "");
      tb.innerHTML = tierRows(cls);
      handoff(root, { mode: "ltl", class: cls, wt: Math.round(lb), units: units, u: "imperial" });
    }
    function tierRows(cls) {
      var prev = 0, h = "<tr><th>Density (lb/ft³)</th><th>Class</th></tr>";
      TIERS.forEach(function (t) { h += "<tr" + (t[1] === cls ? ' class="hl"' : "") + "><td>" + (t[0] === Infinity ? prev + " or more" : (prev ? prev + " to under " + t[0] : "under " + t[0])) + "</td><td>" + t[1] + (t[1] === cls ? " ◀" : "") + "</td></tr>"; prev = t[0]; });
      return h;
    }
    on(root, calc);
  };

  /* ---------- CBM & container fit ---------- */
  var BOXES = [["20′ standard", 33.2, 28, 28200], ["40′ standard", 67.7, 58, 26700], ["40′ high cube", 76.3, 68, 26500]];
  tools.cbm = function (root) {
    var unit = unitToggle(root, calc);
    bindRows(root, "template", "[data-rows]", calc);
    function calc() {
      var met = unit() === "metric", m3 = 0, kg = 0, cartons = 0;
      rowsOf(root).forEach(function (r) {
        var L = num($("[name=l]", r)), W = num($("[name=w]", r)), H = num($("[name=h]", r)), wt = num($("[name=wt]", r)), q = Math.max(1, num($("[name=qty]", r)) || 1);
        if (!met) { L /= IN_PER_CM; W /= IN_PER_CM; H /= IN_PER_CM; wt /= LB_PER_KG; }
        if (L && W && H) { m3 += (L * W * H / 1e6) * q; kg += wt * q; cartons += q; }
      });
      var big = $("[data-out=big]", root), meta = $("[data-out=meta]", root), tb = $("[data-out=table]", root), adv = $("[data-out=advice]", root);
      if (!m3) { big.innerHTML = "—"; meta.textContent = "Add carton sizes and quantities."; tb.innerHTML = ""; adv.textContent = ""; return; }
      big.innerHTML = f(m3, 3) + "<small>m³ (CBM)</small>";
      var wm = Math.max(m3, kg / 1000);
      meta.innerHTML = f(m3 * 35.3147, 1) + " ft³ across " + cartons + " carton" + (cartons > 1 ? "s" : "") + ", " + f(kg, 0) + " kg gross. LCL bills <b>" + f(wm, 2) + " W/M</b> (CBM or tonnes, whichever is greater). As air freight this would be " + f(m3 * 166.667, 0) + " kg volumetric.";
      var h = "<tr><th>Container</th><th>Practical fill</th><th>Weight</th></tr>";
      BOXES.forEach(function (b) { var pct = m3 / b[2] * 100, wp = kg / b[3] * 100; h += "<tr" + (pct <= 100 && pct > 40 ? ' class="hl"' : "") + "><td>" + b[0] + "<br><span class=\"small muted\">" + b[1] + " m³ internal, ~" + b[2] + " m³ usable</span></td><td>" + f(pct, 0) + "%</td><td>" + f(wp, 0) + "%</td></tr>"; });
      tb.innerHTML = h;
      adv.textContent = m3 < 13 ? "Under about 13–15 m³, LCL (shared container) is usually cheaper than a full 20′." : m3 <= 28 ? "This fits a 20′ container. Compare a 20′ FCL quote with LCL; FCL often wins from about 15 m³." : m3 <= 58 ? "This needs a 40′ container (or two 20′s)." : m3 <= 68 ? "This needs a 40′ high cube." : "More than one 40′ high cube. Consider splitting the shipment.";
      handoff(root, { mode: "ocean", cbm: m3.toFixed(2), kgs: Math.round(kg), cartons: cartons });
    }
    on(root, calc);
  };

  /* ---------- air chargeable weight ---------- */
  tools.chargeable = function (root) {
    bindRows(root, "template", "[data-rows]", calc);
    function calc() {
      var div = num($("[name=div]", root)) || 6000, gross = 0, vol = 0, pcs = 0;
      rowsOf(root).forEach(function (r) {
        var L = num($("[name=l]", r)), W = num($("[name=w]", r)), H = num($("[name=h]", r)), wt = num($("[name=wt]", r)), q = Math.max(1, num($("[name=qty]", r)) || 1);
        if (L && W && H) { vol += (L * W * H / div) * q; gross += wt * q; pcs += q; }
      });
      var big = $("[data-out=big]", root), tb = $("[data-out=table]", root);
      if (!vol) { big.innerHTML = "—"; tb.innerHTML = ""; return; }
      var ch = Math.ceil(Math.max(gross, vol) * 2) / 2;
      big.innerHTML = f(ch, 1) + "<small>kg chargeable</small>";
      tb.innerHTML = "<tr><th>Measure</th><th>Value</th></tr><tr><td>Pieces</td><td>" + pcs + "</td></tr><tr" + (gross >= vol ? ' class="hl"' : "") + "><td>Gross weight</td><td>" + f(gross, 1) + " kg</td></tr><tr" + (vol > gross ? ' class="hl"' : "") + "><td>Volumetric weight (÷ " + div + ")</td><td>" + f(vol, 1) + " kg</td></tr><tr><td>Chargeable, rounded up to 0.5 kg</td><td>" + f(ch, 1) + " kg (" + f(ch * LB_PER_KG, 1) + " lb)</td></tr><tr><td>Road freight equivalent (333 kg/m³)</td><td>" + f(vol * div / 1e6 * 333, 1) + " kg</td></tr>";
      handoff(root, { mode: "air", kgs: ch, pcs: pcs });
    }
    on(root, calc);
  };

  /* ---------- FX ---------- */
  var fxP = null;
  function getFX() {
    if (fxP) return fxP;
    try { var c = JSON.parse(sessionStorage.getItem("tx-fx") || "null"); if (c && c.rates && Date.now() - c.at < 6 * 3600e3) { fxP = Promise.resolve(c); return fxP; } } catch (e) {}
    function j(u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
    fxP = Promise.all([
      j("https://api.frankfurter.dev/v1/latest?base=USD").catch(function () { return null; }),
      j("https://open.er-api.com/v6/latest/USD").catch(function () { return null; }),
      j(ROOT + "data/fx.json").catch(function () { return null; })
    ]).then(function (res) {
      var out = { base: "USD", rates: { USD: 1 }, date: null, src: [] };
      var file = res[2], er = res[1], fr = res[0];
      if (file && file.rates) { Object.assign(out.rates, file.rates); out.date = file.date; if (Object.keys(file.rates).length) out.src.push("site feed"); }
      if (er && er.rates) { Object.assign(out.rates, er.rates); out.date = (er.time_last_update_utc || "").slice(5, 16) || out.date; out.src.push("ExchangeRate-API"); }
      if (fr && fr.rates) { Object.assign(out.rates, fr.rates); out.date = fr.date || out.date; out.src.push("ECB via Frankfurter"); }
      out.at = Date.now();
      try { sessionStorage.setItem("tx-fx", JSON.stringify(out)); } catch (e) {}
      return out;
    });
    return fxP;
  }
  function convert(fx, amt, from, to) { if (!fx.rates[from] || !fx.rates[to]) return NaN; return amt / fx.rates[from] * fx.rates[to]; }
  var CUR = ["USD", "EUR", "GBP", "CAD", "AUD", "INR", "JPY", "CNY", "CHF", "SGD", "AED", "SAR", "MXN", "BRL", "HKD", "KRW", "NZD", "SEK", "NOK", "DKK", "PLN", "ZAR", "TRY", "THB", "MYR", "IDR", "PHP", "LKR", "PKR", "BDT", "NGN", "EGP", "KES", "ILS", "CZK", "HUF", "RON", "VND"];
  function fillCur(sel, def) { if (!sel || sel.options.length) return; CUR.forEach(function (c) { var o = doc.createElement("option"); o.value = o.textContent = c; sel.appendChild(o); }); sel.value = def; }
  function fxNote(el, fx) { if (el) el.textContent = fx.src.length ? "Rates: " + fx.src.join(" + ") + (fx.date ? ", " + fx.date : "") + ". Mid-market reference only; carriers and banks add margins." : "Live rates are unavailable right now. Enter your own rate below to convert."; }

  tools.currency = function (root) {
    var amt = $("[name=amt]", root), from = $("[name=from]", root), to = $("[name=to]", root), sw = $("[data-swap]", root);
    fillCur(from, "USD"); fillCur(to, "EUR");
    if (sw) sw.addEventListener("click", function () { var t = from.value; from.value = to.value; to.value = t; calc(); });
    function calc() {
      getFX().then(function (fx) {
        var a = num(amt), r = convert(fx, a, from.value, to.value);
        $("[data-out=big]", root).innerHTML = isFinite(r) ? f(r, 2) + "<small>" + to.value + "</small>" : "—";
        $("[data-out=rate]", root).textContent = isFinite(r) && a ? "1 " + from.value + " = " + f(convert(fx, 1, from.value, to.value), 4) + " " + to.value : "";
        var tb = $("[data-out=table]", root), h = "<tr><th>Currency</th><th>" + f(a, 2) + " " + from.value + " =</th></tr>";
        ["USD", "EUR", "GBP", "CAD", "AUD", "INR", "JPY", "CNY", "AED", "SGD"].forEach(function (c) { if (c !== from.value) h += "<tr><td>" + c + "</td><td>" + f(convert(fx, a, from.value, c), 2) + "</td></tr>"; });
        tb.innerHTML = h; fxNote($("[data-out=src]", root), fx);
      });
    }
    on(root, calc);
  };

  /* ---------- landed cost ---------- */
  var PRESETS = {
    US: ["United States", "FOB", 0, "none", "USD", "No federal VAT. Merchandise Processing Fee and Harbor Maintenance Fee can apply to formal entries, and state sales tax may apply to online orders."],
    CA: ["Canada", "FOB", 5, "value+duty", "CAD", "5% GST shown. Provinces with HST charge 13–15% instead; carriers add a brokerage fee."],
    GB: ["United Kingdom", "CIF", 20, "cif+duty", "GBP", "Standard VAT 20%. Reduced rates apply to some goods."],
    DE: ["Germany", "CIF", 19, "cif+duty", "EUR", "EU import VAT is charged on customs value plus duty."],
    FR: ["France", "CIF", 20, "cif+duty", "EUR", ""], IT: ["Italy", "CIF", 22, "cif+duty", "EUR", ""], ES: ["Spain", "CIF", 21, "cif+duty", "EUR", ""],
    NL: ["Netherlands", "CIF", 21, "cif+duty", "EUR", ""], BE: ["Belgium", "CIF", 21, "cif+duty", "EUR", ""], IE: ["Ireland", "CIF", 23, "cif+duty", "EUR", ""],
    AT: ["Austria", "CIF", 20, "cif+duty", "EUR", ""], PL: ["Poland", "CIF", 23, "cif+duty", "PLN", ""], SE: ["Sweden", "CIF", 25, "cif+duty", "SEK", ""],
    DK: ["Denmark", "CIF", 25, "cif+duty", "DKK", ""], FI: ["Finland", "CIF", 25.5, "cif+duty", "EUR", ""], PT: ["Portugal", "CIF", 23, "cif+duty", "EUR", ""], GR: ["Greece", "CIF", 24, "cif+duty", "EUR", ""],
    CH: ["Switzerland", "CIF", 8.1, "cif+duty", "CHF", "Swiss duties are mostly charged per 100 kg of gross weight, not by value. Enter an equivalent percentage, or 0."],
    NO: ["Norway", "CIF", 25, "cif+duty", "NOK", ""],
    AU: ["Australia", "FOB", 10, "cif+duty", "AUD", "Duty is on the FOB customs value; GST is on value + duty + transport and insurance."],
    NZ: ["New Zealand", "FOB", 15, "cif+duty", "NZD", "Duty is on FOB value; GST is on value + duty + freight and insurance."],
    JP: ["Japan", "CIF", 10, "cif+duty", "JPY", "Consumption tax 10% (8% for some foods)."],
    CN: ["China", "CIF", 13, "cif+duty", "CNY", "Standard import VAT 13%; some goods 9%."],
    KR: ["South Korea", "CIF", 10, "cif+duty", "KRW", ""],
    IN: ["India", "CIF", 18, "cif+duty", "INR", "IGST rates vary by product. India also adds a Social Welfare Surcharge on basic customs duty."],
    SG: ["Singapore", "CIF", 9, "cif+duty", "SGD", ""], AE: ["United Arab Emirates", "CIF", 5, "cif+duty", "AED", "GCC common customs tariff duty is commonly 5%."],
    SA: ["Saudi Arabia", "CIF", 15, "cif+duty", "SAR", ""], ZA: ["South Africa", "FOB", 15, "cif+duty", "ZAR", "South African VAT on imports includes a 10% uplift on customs value; this estimate leaves that out."],
    MX: ["Mexico", "CIF", 16, "cif+duty", "MXN", "A customs processing fee (DTA) is also charged."],
    LK: ["Sri Lanka", "CIF", 18, "cif+duty", "LKR", "Sri Lanka adds further levies on many imports; treat this as a floor."],
    XX: ["Custom (set your own)", "CIF", 0, "cif+duty", "USD", "Set valuation basis and rates yourself."]
  };
  tools.landed = function (root) {
    var dest = $("[name=dest]", root), cur = $("[name=cur]", root), show = $("[name=show]", root);
    if (dest && !dest.options.length) Object.keys(PRESETS).forEach(function (k) { var o = doc.createElement("option"); o.value = k; o.textContent = PRESETS[k][0]; dest.appendChild(o); });
    fillCur(cur, "USD"); fillCur(show, "USD");
    function applyPreset() {
      var p = PRESETS[dest.value]; if (!p) return;
      $("[name=basis]", root).value = p[1]; $("[name=tax]", root).value = p[2]; $("[name=taxon]", root).value = p[3]; show.value = p[4];
      $("[data-out=pnote]", root).textContent = p[5] || "";
      calc();
    }
    dest.addEventListener("change", applyPreset);
    var est = $("[data-est-ins]", root);
    if (est) est.addEventListener("click", function () { $("[name=ins]", root).value = ((num($("[name=goods]", root)) + num($("[name=freight]", root))) * 0.005).toFixed(2); calc(); });
    function calc() {
      var g = num($("[name=goods]", root)), fr = num($("[name=freight]", root)), ins = num($("[name=ins]", root)), dr = num($("[name=duty]", root)) / 100, tr = num($("[name=tax]", root)) / 100, fees = num($("[name=fees]", root)), qty = Math.max(1, num($("[name=qty]", root)) || 1);
      var basis = $("[name=basis]", root).value, taxon = $("[name=taxon]", root).value, c = cur.value;
      var cif = g + fr + ins, dutyBase = basis === "FOB" ? g : cif, duty = dutyBase * dr;
      var taxBase = taxon === "cif+duty" ? cif + duty : taxon === "value+duty" ? g + duty : 0, tax = taxBase * tr;
      var total = g + fr + ins + duty + tax + fees;
      var tb = $("[data-out=table]", root);
      $("[data-out=big]", root).innerHTML = g ? f(total, 2) + "<small>" + c + " landed</small>" : "—";
      var rows = [["Goods value", g], ["Freight", fr], ["Insurance", ins], ["Duty (" + f(dr * 100, 2) + "% on " + (basis === "FOB" ? "goods value" : "CIF") + ")", duty], ["Import VAT/GST (" + f(tr * 100, 2) + "%)", tax], ["Other fees", fees]];
      var h = "<tr><th>Line</th><th>" + c + "</th></tr>" + rows.map(function (r) { return "<tr><td>" + r[0] + "</td><td>" + f(r[1], 2) + "</td></tr>"; }).join("") + '<tr class="hl"><td>Total landed cost</td><td>' + f(total, 2) + "</td></tr>" + (qty > 1 ? '<tr><td>Per unit (' + qty + ")</td><td>" + f(total / qty, 2) + "</td></tr>" : "");
      tb.innerHTML = h;
      $("[data-out=share]", root).textContent = g ? "Duty and tax add " + f((duty + tax) / g * 100, 1) + "% to the goods value; total landed is " + f(total / g, 2) + "× the product cost." : "";
      getFX().then(function (fx) {
        var cv = $("[data-out=conv]", root);
        if (show.value !== c) { var x = convert(fx, total, c, show.value); cv.textContent = isFinite(x) ? "≈ " + f(x, 2) + " " + show.value + " at today's reference rate." : "No rate available for " + show.value + "."; }
        else cv.textContent = "";
        fxNote($("[data-out=src]", root), fx);
      });
      handoff(root, { mode: "customs", value: g, cur: c, dest: dest.value });
    }
    on(root, calc); applyPreset();
  };

  /* ---------- package size checker ---------- */
  tools.size = function (root) {
    var unit = unitToggle(root, calc);
    function calc() {
      var met = unit() === "metric";
      var d = [num($("[name=l]", root)), num($("[name=w]", root)), num($("[name=h]", root))].sort(function (a, b) { return b - a; }), wt = num($("[name=wt]", root));
      if (met) { d = d.map(function (x) { return x * IN_PER_CM; }); wt *= LB_PER_KG; }
      var tb = $("[data-out=table]", root), meta = $("[data-out=meta]", root);
      if (!d[0]) { tb.innerHTML = ""; meta.textContent = "Enter the three sides and the weight."; return; }
      var L = Math.ceil(d[0]), G = 2 * Math.ceil(d[1]) + 2 * Math.ceil(d[2]), LG = L + G;
      meta.innerHTML = "Length <b>" + L + " in</b>, girth <b>" + G + " in</b>, length + girth <b>" + LG + " in</b>, weight <b>" + f(wt, 1) + " lb</b>." + (met ? " (" + f(L * 2.54, 0) + " cm / " + f(LG * 2.54, 0) + " cm / " + f(wt / LB_PER_KG, 1) + " kg)" : "");
      function ok(b) { return b ? '<span class="limit-ok">Within limits</span>' : '<span class="limit-no">Over the limit</span>'; }
      var rows = [];
      var upsOk = wt <= 150 && L <= 108 && LG <= 165, upsLarge = L > 96 || LG > 130;
      rows.push(["UPS", "150 lb, 108 in long, 165 in length + girth", ok(upsOk) + (upsOk && upsLarge ? "<br><span class=\"small\">Large Package Surcharge likely (over 96 in long or 130 in L+G)</span>" : "")]);
      var fxOk = wt <= 150 && L <= 108 && LG <= 165, fxOver = L > 96 || LG > 130;
      rows.push(["FedEx", "150 lb, 108 in long, 165 in length + girth", ok(fxOk) + (fxOk && fxOver ? "<br><span class=\"small\">Oversize charges likely (over 96 in long or 130 in L+G)</span>" : "")]);
      var uOk = wt <= 70 && LG <= 108, ugaOk = wt <= 70 && LG <= 130;
      rows.push(["USPS Priority Mail", "70 lb, 108 in length + girth", ok(uOk)]);
      rows.push(["USPS Ground Advantage", "70 lb, 130 in length + girth", ok(ugaOk) + (ugaOk && LG > 108 ? "<br><span class=\"small\">Oversized price applies above 108 in</span>" : "")]);
      tb.innerHTML = "<tr><th>Service</th><th>Published maximum</th><th>Your box</th></tr>" + rows.map(function (r) { return "<tr><td><b>" + r[0] + "</b></td><td>" + r[1] + "</td><td>" + r[2] + "</td></tr>"; }).join("");
      handoff(root, { mode: (wt > 150 || LG > 165) ? "ltl" : "parcel", l: d[0].toFixed(1), w: d[1].toFixed(1), h: d[2].toFixed(1), wt: wt.toFixed(1), u: "imperial" });
    }
    on(root, calc);
  };

  /* ---------- delivery date ---------- */
  function nth(y, m, wd, n) { var d = new Date(y, m, 1), c = 0; while (true) { if (d.getDay() === wd && ++c === n) return d; d.setDate(d.getDate() + 1); } }
  function last(y, m, wd) { var d = new Date(y, m + 1, 0); while (d.getDay() !== wd) d.setDate(d.getDate() - 1); return d; }
  function obs(y, m, day) { var d = new Date(y, m, day), w = d.getDay(); if (w === 6) d.setDate(d.getDate() - 1); else if (w === 0) d.setDate(d.getDate() + 1); return d; }
  function usHolidays(y, set) {
    var all = { "New Year's Day": obs(y, 0, 1), "Martin Luther King Jr. Day": nth(y, 0, 1, 3), "Presidents' Day": nth(y, 1, 1, 3), "Memorial Day": last(y, 4, 1), "Juneteenth": obs(y, 5, 19), "Independence Day": obs(y, 6, 4), "Labor Day": nth(y, 8, 1, 1), "Columbus Day": nth(y, 9, 1, 2), "Veterans Day": obs(y, 10, 11), "Thanksgiving": nth(y, 10, 4, 4), "Christmas Day": obs(y, 11, 25) };
    var keep = set === "major" ? ["New Year's Day", "Memorial Day", "Independence Day", "Labor Day", "Thanksgiving", "Christmas Day"] : Object.keys(all);
    var out = {}; keep.forEach(function (k) { out[iso(all[k])] = k; }); return out;
  }
  function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  tools.delivery = function (root) {
    var sd = $("[name=ship]", root); if (sd && !sd.value) sd.value = iso(new Date());
    function calc() {
      var start = sd.value ? new Date(sd.value + "T12:00:00") : new Date(), days = Math.max(0, Math.round(num($("[name=days]", root)))), sat = $("[name=sat]", root).checked, cut = $("[name=cut]", root).checked, hs = $("[name=hol]", root).value;
      var custom = {}; ($("[name=custom]", root).value || "").split(/[\s,]+/).filter(Boolean).forEach(function (x) { custom[x] = "Your date"; });
      function hol(d) { var k = iso(d); if (custom[k]) return custom[k]; if (hs === "none") return null; return usHolidays(d.getFullYear(), hs)[k] || null; }
      function working(d) { var w = d.getDay(); if (w === 0) return false; if (w === 6 && !sat) return false; return !hol(d); }
      var d = new Date(start), skipped = [];
      if (cut || !working(d)) { do { d.setDate(d.getDate() + 1); if (!working(d)) { var h = hol(d); if (h) skipped.push(iso(d) + " " + h); } } while (!working(d)); }
      var left = days;
      while (left > 0) { d.setDate(d.getDate() + 1); if (working(d)) left--; else { var h2 = hol(d); if (h2) skipped.push(iso(d) + " " + h2); } }
      $("[data-out=big]", root).innerHTML = d.toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" }) + "<small>" + d.getFullYear() + "</small>";
      $("[data-out=meta]", root).innerHTML = days + " business day" + (days === 1 ? "" : "s") + " in transit, " + (sat ? "Saturdays count as delivery days" : "Monday to Friday") + "." + (skipped.length ? "<br>Skipped holidays: " + skipped.map(esc).join("; ") : "");
    }
    on(root, calc);
  };

  /* ---------- unit converter ---------- */
  var UNITS = {
    weight: { kg: 1, lb: 0.45359237, oz: 0.028349523125, g: 0.001, "metric ton (t)": 1000, "short ton (US)": 907.18474, "long ton (UK)": 1016.0469088 },
    length: { cm: 1, in: 2.54, m: 100, ft: 30.48, mm: 0.1, yd: 91.44 },
    volume: { "m³": 1, "ft³": 0.028316846592, "in³": 0.000016387064, litre: 0.001, "US gallon": 0.003785411784 }
  };
  tools.units = function (root) {
    var cat = $("[name=cat]", root), from = $("[name=from]", root), to = $("[name=to]", root);
    function fill() { var u = Object.keys(UNITS[cat.value]); [from, to].forEach(function (s, i) { s.innerHTML = u.map(function (x) { return "<option>" + x + "</option>"; }).join(""); s.selectedIndex = i === 0 ? 0 : 1; }); }
    cat.addEventListener("change", function () { fill(); calc(); });
    fill();
    function calc() {
      var t = UNITS[cat.value], v = num($("[name=val]", root)), base = v * t[from.value];
      $("[data-out=big]", root).innerHTML = f(base / t[to.value], 4) + "<small>" + esc(to.value) + "</small>";
      $("[data-out=table]", root).innerHTML = "<tr><th>Unit</th><th>Value</th></tr>" + Object.keys(t).map(function (k) { return "<tr><td>" + esc(k) + "</td><td>" + f(base / t[k], 4) + "</td></tr>"; }).join("");
    }
    on(root, calc);
  };

  /* ---------- pallet calculator ---------- */
  var PALLETS = { gma: [48, 40, "in"], eur: [120, 80, "cm"], uk: [120, 100, "cm"], sq42: [42, 42, "in"], sq48: [48, 48, "in"] };
  function bestLayer(PL, PW, l, w) {
    var best = { n: 0, plan: null };
    function test(n, plan) { if (n > best.n) best = { n: n, plan: plan }; }
    for (var i = 0; i <= Math.floor(PL / l); i++) { var rem = PL - i * l, n = i * Math.floor(PW / w) + Math.floor(rem / w) * Math.floor(PW / l); test(n, { axis: "L", i: i, a: [l, w], b: [w, l] }); }
    for (var j = 0; j <= Math.floor(PW / w); j++) { var rem2 = PW - j * w, n2 = j * Math.floor(PL / l) + Math.floor(rem2 / l) * Math.floor(PL / w); test(n2, { axis: "W", i: j, a: [l, w], b: [w, l] }); }
    return best;
  }
  tools.pallet = function (root) {
    var unit = unitToggle(root, calc), preset = $("[name=preset]", root);
    preset.addEventListener("change", function () {
      var p = PALLETS[preset.value]; if (!p) return;
      var met = unit() === "metric", L = p[0], W = p[1];
      if (p[2] === "in" && met) { L = Math.round(L * 2.54); W = Math.round(W * 2.54); }
      if (p[2] === "cm" && !met) { L = +(L * IN_PER_CM).toFixed(1); W = +(W * IN_PER_CM).toFixed(1); }
      $("[name=pl]", root).value = L; $("[name=pw]", root).value = W; calc();
    });
    function calc() {
      var PL = num($("[name=pl]", root)), PW = num($("[name=pw]", root)), PH = num($("[name=ph]", root)), MH = num($("[name=mh]", root)), l = num($("[name=l]", root)), w = num($("[name=w]", root)), h = num($("[name=h]", root)), cw = num($("[name=cw]", root)), maxW = num($("[name=maxw]", root)), tare = num($("[name=tare]", root));
      var met = unit() === "metric", lu = met ? "cm" : "in", wu = met ? "kg" : "lb";
      var big = $("[data-out=big]", root), meta = $("[data-out=meta]", root), svg = $("[data-out=svg]", root);
      if (!(PL && PW && l && w && h)) { big.innerHTML = "—"; meta.textContent = "Enter pallet and carton sizes."; svg.innerHTML = ""; return; }
      var layer = bestLayer(PL, PW, l, w), layers = Math.max(0, Math.floor((MH - PH) / h)), total = layer.n * layers, limited = "";
      if (cw && maxW && total * cw + tare > maxW) { var byW = Math.max(0, Math.floor((maxW - tare) / cw)); if (byW < total) { total = byW; limited = " Limited by weight."; } }
      big.innerHTML = total + "<small>cartons per pallet</small>";
      meta.innerHTML = layer.n + " per layer × " + layers + " layer" + (layers === 1 ? "" : "s") + "." + limited + " Load height " + f(PH + Math.ceil(total / Math.max(1, layer.n)) * h, 1) + " " + lu + (cw ? ", gross weight " + f(total * cw + tare, 0) + " " + wu : "") + ".";
      var s = 300 / Math.max(PL, PW), out = '<rect x="0" y="0" width="' + PL * s + '" height="' + PW * s + '" fill="none" stroke="currentColor" stroke-width="3"/>';
      if (layer.plan) {
        var p = layer.plan, rects = [];
        if (p.axis === "L") {
          for (var a = 0; a < p.i; a++) for (var b = 0; b < Math.floor(PW / w); b++) rects.push([a * l, b * w, l, w]);
          var x0 = p.i * l; for (var c = 0; c < Math.floor((PL - x0) / w); c++) for (var d = 0; d < Math.floor(PW / l); d++) rects.push([x0 + c * w, d * l, w, l]);
        } else {
          for (var a2 = 0; a2 < p.i; a2++) for (var b2 = 0; b2 < Math.floor(PL / l); b2++) rects.push([b2 * l, a2 * w, l, w]);
          var y0 = p.i * w; for (var c2 = 0; c2 < Math.floor((PW - y0) / l); c2++) for (var d2 = 0; d2 < Math.floor(PL / w); d2++) rects.push([d2 * w, y0 + c2 * l, w, l]);
        }
        rects.forEach(function (r) { out += '<rect x="' + (r[0] * s + 1.5) + '" y="' + (r[1] * s + 1.5) + '" width="' + (r[2] * s - 3) + '" height="' + (r[3] * s - 3) + '" fill="var(--kraft)" stroke="currentColor" stroke-width="1.5"/>'; });
      }
      svg.setAttribute("viewBox", "0 0 " + PL * s + " " + PW * s); svg.innerHTML = out;
      handoff(root, { mode: "ltl", units: 1, wt: cw ? Math.round(total * cw + tare) : "", u: unit() });
    }
    on(root, calc);
  };

  /* ---------- commercial invoice ---------- */
  tools.invoice = function (root) {
    var form = $("form", root), pv = $("[data-out=preview]", root), body = $("[data-lines]", root), tpl = $("template", root);
    var saved = TX.store ? TX.store.get("tx-invoice", null) : null;
    $("[data-add-line]", root).addEventListener("click", function () { body.appendChild(tpl.content.firstElementChild.cloneNode(true)); render(); });
    body.addEventListener("click", function (e) { var b = e.target.closest("[data-del-line]"); if (b && body.children.length > 1) { b.closest("tr").remove(); render(); } });
    $("[data-print]", root).addEventListener("click", function () { window.print(); });
    $("[data-reset]", root).addEventListener("click", function () { if (TX.store) TX.store.del("tx-invoice"); form.reset(); body.innerHTML = ""; body.appendChild(tpl.content.firstElementChild.cloneNode(true)); render(); });
    if (saved) {
      Object.keys(saved.f || {}).forEach(function (k) { var el = form.elements[k]; if (el) el.value = saved.f[k]; });
      body.innerHTML = ""; (saved.l && saved.l.length ? saved.l : [[]]).forEach(function (vals) { var tr = tpl.content.firstElementChild.cloneNode(true); $$("input", tr).forEach(function (i, n) { i.value = vals[n] || ""; }); body.appendChild(tr); });
    }
    function v(n) { var el = form.elements[n]; return el ? el.value : ""; }
    function render() {
      var lines = $$("tr", body).map(function (tr) { return $$("input", tr).map(function (i) { return i.value; }); });
      var total = 0, wt = 0, cur = v("currency") || "USD";
      var rows = lines.map(function (l) { var q = parseFloat(l[3]) || 0, u = parseFloat(l[4]) || 0, t = q * u; total += t; wt += parseFloat(l[5]) || 0; return "<tr><td>" + esc(l[0]) + "</td><td>" + esc(l[1]) + "</td><td>" + esc(l[2]) + "</td><td>" + esc(l[3]) + "</td><td>" + (u ? f(u, 2) : "") + "</td><td>" + (t ? f(t, 2) : "") + "</td><td>" + esc(l[5]) + "</td></tr>"; }).join("");
      pv.innerHTML = '<div class="invoice"><h3>Commercial invoice</h3><div class="inv-grid"><div><b>Invoice no.</b> ' + esc(v("no")) + "<br><b>Date</b> " + esc(v("date")) + "<br><b>Incoterm</b> " + esc(v("incoterm")) + "<br><b>Reason for export</b> " + esc(v("reason")) + "</div><div><b>Currency</b> " + esc(cur) + "<br><b>Country of origin</b> " + esc(v("origin")) + "<br><b>Packages</b> " + esc(v("pkgs")) + "<br><b>Tracking / AWB</b> " + esc(v("awb")) + '</div><div><b>Exporter</b><div class="box">' + esc(v("exporter")) + '</div></div><div><b>Importer / consignee</b><div class="box">' + esc(v("importer")) + "</div></div></div>" +
        "<table><thead><tr><th>Description</th><th>HS code</th><th>Origin</th><th>Qty</th><th>Unit value</th><th>Total</th><th>Weight (kg)</th></tr></thead><tbody>" + rows + '</tbody><tfoot><tr><th colspan="5">Total value (' + esc(cur) + ")</th><th>" + f(total, 2) + "</th><th>" + f(wt, 2) + "</th></tr></tfoot></table>" +
        "<p><b>Declaration:</b> I declare that the information on this invoice is true and correct, and that the contents of this shipment are as stated above.</p><p>Signature ______________________ &nbsp; Name " + esc(v("signer")) + "</p></div>";
      if (TX.store) { var fobj = {}; Array.prototype.forEach.call(form.elements, function (el) { if (el.name) fobj[el.name] = el.value; }); TX.store.set("tx-invoice", { f: fobj, l: lines }); }
    }
    root.addEventListener("input", render); render();
  };

  /* ---------- Incoterms 2020 explorer ---------- */
  var INCO = {
    order: ["EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP"],
    rows: ["Export packing", "Loading at seller's premises", "Export customs clearance", "Origin terminal / loading on main carrier", "Main carriage (freight)", "Insurance for main carriage", "Destination terminal / unloading", "Import customs and duties", "Delivery to buyer's door"],
    m: {
      EXW: "SBBBB-BBB", FCA: "SSSBB-BBB", FAS: "SSSBB-BBB", FOB: "SSSSB-BBB", CFR: "SSSSS-BBB", CIF: "SSSSSSBBB",
      CPT: "SSSSS-BBS", CIP: "SSSSSSBBS", DAP: "SSSSS-BBS", DPU: "SSSSS-SBS", DDP: "SSSSS-BSS"
    },
    risk: {
      EXW: "Risk passes when the goods are made available at the seller's premises, not loaded.",
      FCA: "Risk passes when the goods are handed to the buyer's carrier at the named place. If that place is the seller's premises, the seller loads.",
      FAS: "Risk passes when the goods are placed alongside the vessel at the port of shipment. Sea and inland waterway only.",
      FOB: "Risk passes when the goods are on board the vessel at the port of shipment. Sea and inland waterway only.",
      CFR: "The seller pays freight to the destination port, but risk passes once goods are on board at origin. Sea only.",
      CIF: "Like CFR, plus the seller buys minimum (Institute Cargo Clauses C) insurance. Risk passes on board at origin.",
      CPT: "The seller pays carriage to the named destination; risk passes when goods are handed to the first carrier.",
      CIP: "Like CPT, plus the seller buys all-risks (Institute Cargo Clauses A) insurance under Incoterms 2020.",
      DAP: "The seller bears risk until the goods arrive at the named place, ready for unloading. The buyer clears import.",
      DPU: "The seller bears risk until the goods are unloaded at the named place, the only term where the seller unloads at destination.",
      DDP: "The seller bears all costs and risks to the named place, including import clearance and duties."
    }
  };
  tools.incoterms = function (root) {
    var sel = $("[data-term]", root), tb = $("[data-out=table]", root), risk = $("[data-out=risk]", root), cur = "FOB";
    sel.innerHTML = INCO.order.map(function (t) { return '<button type="button" class="btn btn-sm" data-t="' + t + '" aria-pressed="' + (t === cur) + '">' + t + "</button>"; }).join("");
    sel.addEventListener("click", function (e) { var b = e.target.closest("[data-t]"); if (!b) return; cur = b.getAttribute("data-t"); render(); });
    function render() {
      $$("[data-t]", sel).forEach(function (b) { var on = b.getAttribute("data-t") === cur; b.setAttribute("aria-pressed", on); b.classList.toggle("btn-ink", on); });
      var s = INCO.m[cur];
      tb.innerHTML = "<tr><th>Step</th><th>" + cur + "</th></tr>" + INCO.rows.map(function (r, i) { var c = s[i]; return "<tr" + (c === "S" ? ' class="hl"' : "") + "><td>" + r + "</td><td>" + (c === "S" ? "Seller" : c === "B" ? "Buyer" : "Not required (buyer's choice)") + "</td></tr>"; }).join("");
      risk.textContent = INCO.risk[cur];
    }
    render();
  };

  /* ---------- freight class challenge (contests) ---------- */
  tools.quiz = function (root) {
    var items = [["Office chairs, boxed", 26, 26, 44, 38], ["Bagged cement mix on a pallet", 48, 40, 30, 2200], ["Mattress, queen, wrapped", 80, 60, 12, 150], ["Steel bolts in cartons, pallet", 40, 48, 36, 1950], ["Flat-pack bookcase", 72, 14, 4, 46], ["Bottled water, shrink-wrapped pallet", 48, 40, 60, 2050]];
    var i = 0, score = 0, q = $("[data-q]", root), opts = $("[data-opts]", root), fb = $("[data-fb]", root), nxt = $("[data-next]", root);
    function show() {
      if (i >= items.length) { q.innerHTML = "<b>You scored " + score + " of " + items.length + ".</b> Post your score with your Best Shipping Hack entry below."; opts.innerHTML = ""; fb.textContent = ""; nxt.hidden = true; return; }
      var it = items[i], ft3 = it[1] * it[2] * it[3] / 1728, d = it[4] / ft3, right = classFor(d);
      var choices = [right]; TIERS.map(function (t) { return t[1]; }).sort(function () { return Math.random() - .5; }).forEach(function (c) { if (choices.length < 4 && choices.indexOf(c) < 0) choices.push(c); });
      choices.sort(function (a, b) { return a - b; });
      q.innerHTML = "<b>" + (i + 1) + ". " + it[0] + "</b><br>" + it[1] + " × " + it[2] + " × " + it[3] + " in, " + it[4] + " lb. Which class?";
      opts.innerHTML = choices.map(function (c) { return '<button type="button" data-c="' + c + '">Class ' + c + "</button>"; }).join("");
      fb.textContent = ""; nxt.hidden = true;
      $$("button", opts).forEach(function (b) {
        b.addEventListener("click", function () {
          var c = +b.getAttribute("data-c"); $$("button", opts).forEach(function (x) { x.disabled = true; if (+x.getAttribute("data-c") === right) x.classList.add("right"); });
          if (c === right) { score++; fb.textContent = "Correct: " + f(d, 1) + " lb/ft³ is class " + right + "."; } else { b.classList.add("wrong"); fb.textContent = "Not quite: " + f(d, 1) + " lb/ft³ is class " + right + "."; }
          nxt.hidden = false; i++;
        });
      });
    }
    nxt.addEventListener("click", show); show();
  };

  $$("[data-tool]").forEach(function (el) { var t = tools[el.getAttribute("data-tool")]; if (t) { try { t(el); } catch (e) { if (window.console) console.error("tool " + el.getAttribute("data-tool"), e); } } });
})();
