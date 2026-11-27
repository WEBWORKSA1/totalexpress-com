"""Tool pages: UI markup + explanatory content."""
from core import e, layout, page_head, faq_html, faq_schema, related_list

UNIT = '<div class="unit-toggle" role="group" aria-label="Units"><button type="button" data-unit="imperial" aria-pressed="true">in / lb</button><button type="button" data-unit="metric" aria-pressed="false">cm / kg</button></div>'


def handoff(text="Want real prices for this shipment?"):
    return f'<div class="handoff no-print"><p>{e(text)}</p><a class="btn btn-primary" data-handoff href="../quote.html">Get quotes with these details</a></div>'


def row_tpl(fields):
    cells = "".join(f'<label class="field"><span class="lab">{lab}</span><input type="number" name="{n}" min="0" step="any" inputmode="decimal" value="{v}"></label>' for n, lab, v in fields)
    return f'<div data-row class="dims" style="grid-template-columns:repeat({len(fields)},minmax(0,1fr)) auto;align-items:end;margin-bottom:.6rem">{cells}<button type="button" class="btn btn-sm" data-del-row aria-label="Remove row">✕</button></div>'


TOOLS = []


def tool(slug, title, short, desc, ui, body, faq, mode_hint=None):
    TOOLS.append(dict(slug=slug, title=title, short=short, desc=desc, ui=ui, body=body, faq=faq))


# ---------------------------------------------------------------- DIM weight
tool("dimensional-weight-calculator", "Dimensional weight calculator", "DIM weight",
     "See the billable weight UPS, FedEx, USPS, DHL and air freight will charge for your box, and how small the box must be to stop paying for air.",
     f'''<div class="tool" data-tool="dimweight">
  <div class="tool-in"><div class="sec-head" style="margin-bottom:1rem"><h2 class="mt-0" style="font-size:1.6rem">Your box</h2>{UNIT}</div>
    <div class="dims">
      <div class="field"><label for="d-l">Length (<span data-u-len>in</span>)</label><input id="d-l" type="number" name="l" min="0" step="any" inputmode="decimal" value="18"></div>
      <div class="field"><label for="d-w">Width (<span data-u-len>in</span>)</label><input id="d-w" type="number" name="w" min="0" step="any" inputmode="decimal" value="14"></div>
      <div class="field"><label for="d-h">Height (<span data-u-len>in</span>)</label><input id="d-h" type="number" name="h" min="0" step="any" inputmode="decimal" value="10"></div>
    </div>
    <div class="dims" style="grid-template-columns:1fr 1fr;margin-top:.8rem">
      <div class="field"><label for="d-wt">Actual weight (<span data-u-wt>lb</span>)</label><input id="d-wt" type="number" name="wt" min="0" step="any" inputmode="decimal" value="8"></div>
      <div class="field"><label for="d-q">Number of boxes</label><input id="d-q" type="number" name="qty" min="1" step="1" value="1"></div>
    </div>
    <p class="note">Measure the longest points, including bulges. US carriers round each side to the nearest inch; DHL works in centimetres and half kilos.</p>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Billable weight</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="advice"></p><table class="out-table" data-out="table"></table></div>
</div>''',
     '''<h2>How dimensional weight works</h2>
<p>Carriers sell space in trucks and aircraft as well as weight capacity. A large, light box fills space without paying for it, so carriers bill the greater of the actual weight and a <em>dimensional</em> weight worked out from the box size.</p>
<p><b>DIM weight = length × width × height ÷ DIM divisor.</b> The divisor depends on the carrier and the unit system:</p>
<table><tr><th>Rule</th><th>Imperial divisor</th><th>Metric divisor</th></tr>
<tr><td>UPS and FedEx daily rates</td><td>139 in³ per lb</td><td>5,000 cm³ per kg</td></tr>
<tr><td>USPS (boxes larger than 1 cubic foot)</td><td>166 in³ per lb</td><td>—</td></tr>
<tr><td>DHL Express</td><td>139 in³ per lb</td><td>5,000 cm³ per kg</td></tr>
<tr><td>International air freight (IATA)</td><td>166 in³ per lb</td><td>6,000 cm³ per kg</td></tr></table>
<p>Negotiated contracts can use a different divisor. A divisor of 166 or 194 instead of 139 is one of the most valuable things a growing shipper can negotiate.</p>
<h2>Three ways to lower billable weight</h2>
<ol><li><b>Right-size the box.</b> The calculator tells you the tallest box that still bills at actual weight. Most savings come from cutting height.</li>
<li><b>Use poly mailers for soft goods.</b> Mailers that measure under one cubic foot avoid USPS dimensional pricing entirely.</li>
<li><b>Consolidate.</b> Two items in one box usually bill lower than two separate DIM-priced boxes.</li></ol>''',
     [("What is dimensional weight?", "It's a weight calculated from package size: length × width × height divided by the carrier's DIM divisor. Carriers charge whichever is higher, the actual or the dimensional weight."),
      ("Does USPS use dimensional weight?", "Yes, for Priority Mail, Priority Mail Express and Ground Advantage parcels larger than one cubic foot (1,728 cubic inches), using a divisor of 166."),
      ("Why does my DIM weight differ between carriers?", "Each carrier uses its own divisor and rounding rules. UPS and FedEx daily rates divide by 139, USPS by 166, and international air freight by 6,000 cm³/kg.")])

# ---------------------------------------------------------------- Freight class
tool("freight-class-calculator", "Freight class calculator", "Freight class",
     "Work out density and the estimated NMFC freight class for LTL shipments using the 13-tier density scale that took effect in July 2025.",
     f'''<div class="tool" data-tool="freightclass">
  <div class="tool-in"><div class="sec-head" style="margin-bottom:1rem"><h2 class="mt-0" style="font-size:1.6rem">Handling units</h2>{UNIT}</div>
    <div data-rows>{row_tpl([("l", "Length (<span data-u-len>in</span>)", "48"), ("w", "Width (<span data-u-len>in</span>)", "40"), ("h", "Height (<span data-u-len>in</span>)", "48"), ("wt", "Weight each (<span data-u-wt>lb</span>)", "600"), ("count", "Count", "1")])}</div>
    <template>{row_tpl([("l", "Length", ""), ("w", "Width", ""), ("h", "Height", ""), ("wt", "Weight each", ""), ("count", "Count", "1")])}</template>
    <button type="button" class="btn btn-sm" data-add-row>Add a handling unit</button>
    <p class="note">Include the pallet in height and weight. Measure the full stack at its widest points.</p>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Estimated class</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="meta"></p><table class="out-table" data-out="tiers"></table></div>
</div>''',
     '''<h2>Density drives LTL class</h2>
<p>US less-than-truckload carriers price freight using the National Motor Freight Classification (NMFC). Each commodity has a class from 50 (dense, easy to handle) to 500 (light and bulky). The higher the class, the higher the rate per hundredweight.</p>
<p>Under Docket 2025-1, which took effect on 19 July 2025, many items moved to a standard <b>13-subprovision density scale</b> that adds classes 55 and 50 for very dense freight:</p>
<ol><li>Weigh each handling unit including the pallet and wrap.</li><li>Multiply length × width × height in inches and divide by 1,728 for cubic feet.</li><li>Divide total pounds by total cubic feet to get pounds per cubic foot (PCF).</li><li>Find the PCF on the scale.</li></ol>
<h2>When the estimate isn't the answer</h2>
<p>Some commodities still have their own NMFC item with a fixed class or special handling, stowability or liability provisions. If your bill comes back reclassed, the carrier's inspection used either a different density measurement or a commodity-specific item. Always quote using the class on your bill of lading, and keep photos of measured pallets.</p>''',
     [("How do I calculate freight class?", "Divide total weight in pounds by total volume in cubic feet to get density, then match it to the NMFC density scale. For example, 600 lb on a 48 × 40 × 48 in pallet is 11.25 PCF, which is class 92.5."),
      ("What changed in the 2025 NMFC update?", "The standard density scale expanded from 11 to 13 subprovisions. Freight from 30 to under 35 PCF is class 60, 35 to under 50 PCF is class 55, and 50 PCF or more is class 50."),
      ("Is the calculated class final?", "No. It's an estimate based on density. Some commodities have their own NMFC items, and carriers can reclass freight after inspection.")])

# ---------------------------------------------------------------- CBM
tool("cbm-calculator", "CBM calculator and container fit", "CBM & containers",
     "Total cubic metres for your cartons, LCL W/M, and how full a 20′, 40′ or 40′ high-cube container would be.",
     f'''<div class="tool" data-tool="cbm">
  <div class="tool-in"><div class="sec-head" style="margin-bottom:1rem"><h2 class="mt-0" style="font-size:1.6rem">Cartons</h2><div class="unit-toggle" role="group" aria-label="Units"><button type="button" data-unit="metric" aria-pressed="true">cm / kg</button><button type="button" data-unit="imperial" aria-pressed="false">in / lb</button></div></div>
    <div data-rows>{row_tpl([("l", "L (<span data-u-len>cm</span>)", "60"), ("w", "W (<span data-u-len>cm</span>)", "40"), ("h", "H (<span data-u-len>cm</span>)", "40"), ("wt", "Kg each", "12"), ("qty", "Qty", "120")])}</div>
    <template>{row_tpl([("l", "L", ""), ("w", "W", ""), ("h", "H", ""), ("wt", "Weight each", ""), ("qty", "Qty", "1")])}</template>
    <button type="button" class="btn btn-sm" data-add-row>Add a carton size</button>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Total volume</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="meta"></p><table class="out-table" data-out="table"></table><p class="mb-0" data-out="advice"></p></div>
</div>''',
     '''<h2>CBM in one line</h2>
<p><b>CBM = length × width × height in metres × number of cartons.</b> A 60 × 40 × 40 cm carton is 0.6 × 0.4 × 0.4 = 0.096 m³.</p>
<h2>LCL: weight or measure</h2>
<p>Less-than-container-load freight is billed per <em>revenue ton</em>, the greater of cubic metres and metric tonnes (W/M). Two cubic metres weighing 600 kg bills as 2 W/M; one cubic metre weighing 1,800 kg bills as 1.8 W/M.</p>
<h2>Container sizes</h2>
<table><tr><th>Container</th><th>Internal volume</th><th>Practical load</th></tr><tr><td>20′ standard</td><td>~33 m³</td><td>~25–28 m³</td></tr><tr><td>40′ standard</td><td>~67 m³</td><td>~55–58 m³</td></tr><tr><td>40′ high cube</td><td>~76 m³</td><td>~65–68 m³</td></tr></table>
<p>Practical loads are lower than internal volume because cartons never tessellate perfectly. Payload limits vary by container and by road weight limits in the destination country, so check them before you book.</p>''',
     [("How do I calculate CBM?", "Multiply length, width and height in metres, then multiply by the number of identical cartons. Add up each carton size for the total."),
      ("When is FCL cheaper than LCL?", "As a rule of thumb, once you pass about 13–15 m³ a full 20′ container often costs the same as or less than LCL, and it moves faster with less handling."),
      ("How many CBM fit in a 40-foot container?", "About 67 m³ internally, with 55–58 m³ practical for mixed cartons. A 40′ high cube adds roughly 9 m³.")])

# ---------------------------------------------------------------- Chargeable weight
tool("chargeable-weight-calculator", "Air freight chargeable weight calculator", "Air chargeable weight",
     "Compare gross and volumetric weight for air cargo and see the chargeable weight airlines and forwarders bill.",
     f'''<div class="tool" data-tool="chargeable">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Pieces (cm, kg)</h2>
    <div data-rows>{row_tpl([("l", "L (cm)", "120"), ("w", "W (cm)", "80"), ("h", "H (cm)", "100"), ("wt", "Kg each", "140"), ("qty", "Qty", "2")])}</div>
    <template>{row_tpl([("l", "L (cm)", ""), ("w", "W (cm)", ""), ("h", "H (cm)", ""), ("wt", "Kg each", ""), ("qty", "Qty", "1")])}</template>
    <button type="button" class="btn btn-sm" data-add-row>Add pieces</button>
    <div class="field" style="margin-top:1rem;max-width:320px"><label for="c-div">Volumetric divisor</label><select id="c-div" name="div"><option value="6000">6,000 cm³/kg (IATA air cargo)</option><option value="5000">5,000 cm³/kg (express couriers)</option></select></div>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Chargeable weight</span><div class="out-big" data-out="big">—</div><table class="out-table" data-out="table"></table></div>
</div>''',
     '''<h2>Gross versus volume</h2>
<p>Air cargo is limited by both weight and space. Airlines compare the <b>gross weight</b> with the <b>volumetric weight</b> (L × W × H in cm ÷ 6,000) and charge the higher figure, the chargeable weight. The ratio of 6,000 cm³ per kg means 1 m³ equals 166.67 kg.</p>
<p>Express couriers (DHL Express, FedEx and UPS international) typically use 5,000, which makes volume count for more. Chargeable weight is usually rounded up to the next half kilo.</p>
<h2>Why it matters for your quote</h2>
<p>A pallet of pillows can bill at three times its scale weight. Forwarders quote per chargeable kilo, so cutting pallet height or packing denser is often the fastest way to cut an air bill.</p>''',
     [("What is chargeable weight in air freight?", "It's the greater of the shipment's gross weight and its volumetric weight (length × width × height in cm ÷ 6,000)."),
      ("Why do couriers use 5,000 instead of 6,000?", "Express networks are more space-constrained, so they use a smaller divisor that gives a higher volumetric weight.")])

# ---------------------------------------------------------------- Landed cost
tool("landed-cost-calculator", "Landed cost and import duty calculator", "Landed cost",
     "Estimate duty, import VAT/GST, fees and total landed cost for an international shipment, with live exchange rates.",
     '''<div class="tool" data-tool="landed">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Shipment</h2>
    <div class="form-grid">
      <div class="field"><label for="l-dest">Importing into</label><select id="l-dest" name="dest"></select></div>
      <div class="field"><label for="l-cur">Values entered in</label><select id="l-cur" name="cur"></select></div>
      <div class="field"><label for="l-g">Goods value</label><input id="l-g" type="number" name="goods" min="0" step="any" value="5000"></div>
      <div class="field"><label for="l-q">Units (for per-unit cost)</label><input id="l-q" type="number" name="qty" min="1" step="1" value="100"></div>
      <div class="field"><label for="l-f">Freight to destination</label><input id="l-f" type="number" name="freight" min="0" step="any" value="650"></div>
      <div class="field"><label for="l-i">Insurance</label><input id="l-i" type="number" name="ins" min="0" step="any" value="0"><button type="button" class="btn btn-sm" data-est-ins style="margin-top:.4rem">Estimate at 0.5%</button></div>
      <div class="field"><label for="l-d">Duty rate (%)</label><input id="l-d" type="number" name="duty" min="0" step="any" value="4"><span class="hint">Look up the rate for your HS code in the destination tariff.</span></div>
      <div class="field"><label for="l-t">Import VAT / GST (%)</label><input id="l-t" type="number" name="tax" min="0" step="any" value="0"></div>
      <div class="field"><label for="l-b">Duty charged on</label><select id="l-b" name="basis"><option value="CIF">CIF (goods + freight + insurance)</option><option value="FOB">FOB / transaction value (goods only)</option></select></div>
      <div class="field"><label for="l-to">Tax charged on</label><select id="l-to" name="taxon"><option value="cif+duty">CIF + duty</option><option value="value+duty">Goods value + duty</option><option value="none">No import tax</option></select></div>
      <div class="field"><label for="l-fe">Other fees (broker, processing)</label><input id="l-fe" type="number" name="fees" min="0" step="any" value="85"></div>
      <div class="field"><label for="l-s">Also show total in</label><select id="l-s" name="show"></select></div>
    </div>
    <p class="note small" data-out="pnote"></p>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Estimated landed cost</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="conv"></p><p class="mb-0" data-out="share"></p><table class="out-table" data-out="table"></table><p class="small muted mb-0" data-out="src"></p></div>
</div>''',
     '''<h2>The landed cost formula</h2>
<p>Landed cost is everything you pay to get goods to your door: the product, freight, insurance, duty, import taxes and fees. Most customs authorities follow the same four steps:</p>
<ol><li><b>Classify</b> the product with its HS code. The first six digits are the same worldwide.</li><li><b>Find the duty rate</b> for that code and the country of origin, including any free-trade-agreement rate you qualify for.</li><li><b>Apply it to the customs value.</b> Most countries use CIF (goods + freight + insurance); the US, Canada and Australia use the transaction or FOB value.</li><li><b>Add import tax</b> (VAT or GST), which is usually charged on the customs value plus duty.</li></ol>
<p>Example: a $13,500 CIF shipment with 5% duty and 19% VAT pays $675 duty and ($13,500 + $675) × 19% = $2,693.25 VAT, a landed cost of $16,868.25 before fees.</p>
<h2>What this estimate leaves out</h2>
<p>Anti-dumping and countervailing duties, product-specific excise, de minimis exemptions, and recent tariff actions change often and vary by product and origin. Use this tool to compare scenarios, then confirm the rate with a customs broker or the official tariff before you price the product.</p>''',
     [("What is landed cost?", "It's the total cost of getting goods to the buyer: product value, freight, insurance, duties, import taxes and fees."),
      ("Is duty charged on freight?", "In most countries, yes. Duty is charged on the CIF value, which includes freight and insurance. The United States, Canada and Australia base duty on the goods' transaction or FOB value instead."),
      ("Where do the exchange rates come from?", "Reference rates are loaded live from public sources (the European Central Bank via Frankfurter, with ExchangeRate-API as a backup) and refreshed daily by the site's update job.")])

# ---------------------------------------------------------------- Package size
tool("package-size-checker", "Package size and weight checker", "Size checker",
     "Check length, girth and weight against UPS, FedEx and USPS maximums, and spot oversize surcharges before you buy a label.",
     f'''<div class="tool" data-tool="size">
  <div class="tool-in"><div class="sec-head" style="margin-bottom:1rem"><h2 class="mt-0" style="font-size:1.6rem">Your package</h2>{UNIT}</div>
    <div class="dims">
      <div class="field"><label for="s-l">Side 1 (<span data-u-len>in</span>)</label><input id="s-l" type="number" name="l" min="0" step="any" value="40"></div>
      <div class="field"><label for="s-w">Side 2 (<span data-u-len>in</span>)</label><input id="s-w" type="number" name="w" min="0" step="any" value="24"></div>
      <div class="field"><label for="s-h">Side 3 (<span data-u-len>in</span>)</label><input id="s-h" type="number" name="h" min="0" step="any" value="20"></div>
    </div>
    <div class="field" style="margin-top:.8rem;max-width:240px"><label for="s-wt">Weight (<span data-u-wt>lb</span>)</label><input id="s-wt" type="number" name="wt" min="0" step="any" value="45"></div>
    <p class="note">Enter the sides in any order. The longest one is treated as length.</p>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Measurements</span><p class="mb-0" data-out="meta"></p><table class="out-table" data-out="table"></table></div>
</div>''',
     '''<h2>Length plus girth</h2>
<p>Girth is the distance around the thickest part of the box: 2 × width + 2 × height. Carriers cap <b>length + girth</b> as well as length and weight.</p>
<table><tr><th>Carrier</th><th>Max weight</th><th>Max length</th><th>Max length + girth</th></tr>
<tr><td>UPS</td><td>150 lb</td><td>108 in</td><td>165 in</td></tr>
<tr><td>FedEx</td><td>150 lb</td><td>108 in</td><td>165 in</td></tr>
<tr><td>USPS (most services)</td><td>70 lb</td><td>—</td><td>108 in</td></tr>
<tr><td>USPS Ground Advantage</td><td>70 lb</td><td>—</td><td>130 in (oversized price above 108)</td></tr></table>
<p>Packages that are over a carrier's maximum are refused or charged steep over-maximum fees. Anything over 150 lb, or bigger than parcel limits, should move as LTL freight on a pallet instead.</p>
<p class="small muted">Limits are the carriers' published general maximums. Specific services, international lanes and contracts can differ, so confirm with the carrier before shipping.</p>''',
     [("How do I calculate length plus girth?", "Measure the longest side (length), then add twice the width and twice the height. A 40 × 24 × 20 in box has 88 in of girth and a length plus girth of 128 in."),
      ("What is the largest box UPS will take?", "UPS accepts packages up to 150 lb, 108 inches long and 165 inches in combined length and girth. Large Package Surcharges apply above 96 inches in length or 130 inches in length plus girth.")])

# ---------------------------------------------------------------- Currency
tool("currency-converter", "Currency converter for shipping and imports", "Currency converter",
     "Convert between 38 currencies at today's mid-market reference rates. Handy for duty values, freight quotes and supplier invoices.",
     '''<div class="tool" data-tool="currency">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Convert</h2>
    <div class="form-grid">
      <div class="field full"><label for="x-a">Amount</label><input id="x-a" type="number" name="amt" min="0" step="any" value="1000"></div>
      <div class="field"><label for="x-f">From</label><select id="x-f" name="from"></select></div>
      <div class="field"><label for="x-t">To</label><select id="x-t" name="to"></select></div>
    </div>
    <button type="button" class="btn btn-sm" data-swap style="margin-top:.8rem">Swap currencies</button>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Result</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="rate"></p><table class="out-table" data-out="table"></table><p class="small muted mb-0" data-out="src"></p></div>
</div>''',
     '''<h2>Which rate customs uses</h2>
<p>Customs authorities convert invoice values using an official rate. That can be a weekly or monthly rate published by the customs service, which differs slightly from today's market rate. For duty planning, a reference rate is close enough. For a formal entry, your broker uses the official one.</p>
<p>Banks, card networks and carriers add a margin to the mid-market rate shown here. When a courier collects duties on delivery, its exchange rate and disbursement fee can add a few percent.</p>''',
     [("Are these live exchange rates?", "They're daily reference rates loaded in your browser from public sources and refreshed by the site's update job. They're mid-market rates without bank margins.")])

# ---------------------------------------------------------------- Delivery date
tool("delivery-date-calculator", "Delivery date calculator", "Delivery date",
     "Count business days in transit, skipping weekends and US federal or major carrier holidays, to get a realistic delivery date.",
     '''<div class="tool" data-tool="delivery">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Shipment</h2>
    <div class="form-grid">
      <div class="field"><label for="t-s">Ship date</label><input id="t-s" type="date" name="ship"></div>
      <div class="field"><label for="t-d">Transit time (business days)</label><input id="t-d" type="number" name="days" min="0" step="1" value="3"></div>
      <div class="field"><label for="t-h">Holidays</label><select id="t-h" name="hol"><option value="federal">US federal holidays (USPS)</option><option value="major">Major holidays (UPS, FedEx)</option><option value="none">No holidays</option></select></div>
      <div class="field"><label for="t-c">Extra closed dates</label><input id="t-c" type="text" name="custom" placeholder="2026-12-26, 2027-01-02"><span class="hint">YYYY-MM-DD, separated by commas.</span></div>
    </div>
    <div class="checks" style="margin-top:.8rem"><label class="check"><input type="checkbox" name="sat"> Saturday delivery counts</label><label class="check"><input type="checkbox" name="cut"> Shipped after today's cut-off</label></div>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Estimated delivery</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="meta"></p></div>
</div>''',
     '''<h2>How transit days are counted</h2>
<p>Carriers quote transit in <b>business days</b> starting the day after pickup. A Friday pickup with 2-day service arrives Tuesday unless the service delivers on Saturday. Packages dropped off after the day's cut-off time are treated as shipped the next business day.</p>
<p>USPS observes all US federal holidays. UPS and FedEx close on New Year's Day, Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas, and may run modified service on other holidays. Peak season adds risk, so build in a day of buffer from late November through December.</p>''',
     [("Do weekends count as transit days?", "Usually not. Most parcel services count Monday to Friday; some deliver on Saturday, and USPS and some regional carriers deliver on Sunday in parts of the US."),
      ("Which holidays does UPS observe?", "UPS normally doesn't pick up or deliver on New Year's Day, Memorial Day, Independence Day, Labor Day, Thanksgiving and Christmas Day.")])

# ---------------------------------------------------------------- Unit converter
tool("unit-converter", "Shipping unit converter", "Unit converter",
     "Convert kilograms, pounds, ounces, tonnes, centimetres, inches, feet, cubic metres, cubic feet, litres and gallons.",
     '''<div class="tool" data-tool="units">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Convert</h2>
    <div class="form-grid">
      <div class="field"><label for="u-c">Measure</label><select id="u-c" name="cat"><option value="weight">Weight</option><option value="length">Length</option><option value="volume">Volume</option></select></div>
      <div class="field"><label for="u-v">Value</label><input id="u-v" type="number" name="val" step="any" value="1"></div>
      <div class="field"><label for="u-f">From</label><select id="u-f" name="from"></select></div>
      <div class="field"><label for="u-t">To</label><select id="u-t" name="to"></select></div>
    </div>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Result</span><div class="out-big" data-out="big">—</div><table class="out-table" data-out="table"></table></div>
</div>''',
     '''<h2>The conversions that matter in shipping</h2>
<ul><li>1 kg = 2.2046 lb, and 1 lb = 0.4536 kg</li><li>1 in = 2.54 cm</li><li>1 m³ = 35.315 ft³</li><li>1 metric tonne = 1,000 kg = 2,204.6 lb; a US short ton is 2,000 lb</li></ul>
<p>Always convert before rounding. Carriers round dimensions and weights up after conversion, and rounding twice can push a package into the next weight break.</p>''',
     [("How many pounds are in a kilogram?", "One kilogram is 2.20462 pounds."), ("How many cubic feet are in a cubic metre?", "One cubic metre is 35.3147 cubic feet.")])

# ---------------------------------------------------------------- Pallet
tool("pallet-calculator", "Pallet calculator", "Pallet calculator",
     "How many cartons fit on a pallet, per layer and in total, with height and weight limits, plus a top-down layer plan.",
     f'''<div class="tool" data-tool="pallet">
  <div class="tool-in"><div class="sec-head" style="margin-bottom:1rem"><h2 class="mt-0" style="font-size:1.6rem">Pallet and cartons</h2>{UNIT}</div>
    <div class="form-grid">
      <div class="field full"><label for="p-p">Pallet type</label><select id="p-p" name="preset"><option value="gma">48 × 40 in (North American GMA)</option><option value="eur">120 × 80 cm (EUR)</option><option value="uk">120 × 100 cm (UK / ISO)</option><option value="sq42">42 × 42 in</option><option value="sq48">48 × 48 in</option><option value="custom">Custom</option></select></div>
      <div class="field"><label for="p-pl">Pallet length (<span data-u-len>in</span>)</label><input id="p-pl" type="number" name="pl" step="any" value="48"></div>
      <div class="field"><label for="p-pw">Pallet width (<span data-u-len>in</span>)</label><input id="p-pw" type="number" name="pw" step="any" value="40"></div>
      <div class="field"><label for="p-ph">Pallet deck height (<span data-u-len>in</span>)</label><input id="p-ph" type="number" name="ph" step="any" value="6"></div>
      <div class="field"><label for="p-mh">Max load height incl. pallet (<span data-u-len>in</span>)</label><input id="p-mh" type="number" name="mh" step="any" value="60"></div>
      <div class="field"><label for="p-l">Carton length (<span data-u-len>in</span>)</label><input id="p-l" type="number" name="l" step="any" value="16"></div>
      <div class="field"><label for="p-w">Carton width (<span data-u-len>in</span>)</label><input id="p-w" type="number" name="w" step="any" value="12"></div>
      <div class="field"><label for="p-h">Carton height (<span data-u-len>in</span>)</label><input id="p-h" type="number" name="h" step="any" value="10"></div>
      <div class="field"><label for="p-cw">Carton weight (<span data-u-wt>lb</span>)</label><input id="p-cw" type="number" name="cw" step="any" value="18"></div>
      <div class="field"><label for="p-mw">Max gross weight (<span data-u-wt>lb</span>)</label><input id="p-mw" type="number" name="maxw" step="any" value="2500"></div>
      <div class="field"><label for="p-t">Pallet tare weight (<span data-u-wt>lb</span>)</label><input id="p-t" type="number" name="tare" step="any" value="40"></div>
    </div>
  </div>
  <div class="tool-out" aria-live="polite"><span class="out-k">Fits</span><div class="out-big" data-out="big">—</div><p class="mb-0" data-out="meta"></p><svg data-out="svg" role="img" aria-label="Top-down layer plan" style="width:100%;max-width:360px;height:auto;color:var(--ink)"></svg></div>
</div>''',
     '''<h2>Getting more cartons on a pallet</h2>
<p>The calculator tests both carton orientations and split patterns, with one block in each direction, and keeps the layer with the most cartons. Column stacking (cartons directly on top of each other) keeps the most compression strength. Interlocked layers are more stable but can cut box strength by a third or more.</p>
<ul><li>Avoid overhang. Even an inch past the deck edge sharply reduces carton compression strength.</li><li>Many LTL carriers and warehouses cap pallets around 72 in tall and 2,000–2,500 lb; check yours.</li><li>Standard pallet decks are about 5–6 in (13–15 cm) tall.</li></ul>''',
     [("How many boxes fit on a pallet?", "Divide the pallet's length and width by the carton's (trying both orientations) to get cartons per layer, then multiply by the number of layers that fit under your height limit."),
      ("What size is a standard pallet?", "In North America, 48 × 40 in (the GMA pallet). In Europe, the EUR pallet is 120 × 80 cm, and 120 × 100 cm is common in the UK and Asia.")])

# ---------------------------------------------------------------- Commercial invoice
inv_line = '<tr><td><input name="ln_d" placeholder="Cotton T-shirts, men\'s"></td><td><input name="ln_h" placeholder="6109.10"></td><td><input name="ln_o" placeholder="India"></td><td><input name="ln_q" type="number" min="0" placeholder="50"></td><td><input name="ln_u" type="number" min="0" step="any" placeholder="6.50"></td><td><input name="ln_w" type="number" min="0" step="any" placeholder="10"></td><td><button type="button" class="btn btn-sm" data-del-line aria-label="Remove line">✕</button></td></tr>'
tool("commercial-invoice-generator", "Commercial invoice generator", "Commercial invoice",
     "Fill in a commercial invoice for an international shipment, preview it, and print or save it as a PDF. Your data stays in your browser.",
     f'''<div class="tool" data-tool="invoice">
  <div class="tool-in"><form onsubmit="return false"><h2 class="mt-0" style="font-size:1.6rem">Invoice details</h2>
    <div class="form-grid">
      <div class="field"><label for="i-no">Invoice number</label><input id="i-no" name="no" value="INV-1001"></div>
      <div class="field"><label for="i-d">Date</label><input id="i-d" type="date" name="date"></div>
      <div class="field full"><label for="i-ex">Exporter (name, address, tax/EORI no.)</label><textarea id="i-ex" name="exporter" rows="3" placeholder="Company name&#10;Street, City, Postal code, Country&#10;Tax ID"></textarea></div>
      <div class="field full"><label for="i-im">Importer / consignee (name, address, tax ID)</label><textarea id="i-im" name="importer" rows="3"></textarea></div>
      <div class="field"><label for="i-inc">Incoterm</label><select id="i-inc" name="incoterm"><option>DAP</option><option>DDP</option><option>EXW</option><option>FCA</option><option>FOB</option><option>CIF</option><option>CPT</option><option>CIP</option><option>DPU</option><option>CFR</option><option>FAS</option></select></div>
      <div class="field"><label for="i-r">Reason for export</label><select id="i-r" name="reason"><option>Sale</option><option>Gift</option><option>Sample</option><option>Repair or return</option><option>Personal effects</option></select></div>
      <div class="field"><label for="i-c">Currency</label><input id="i-c" name="currency" value="USD"></div>
      <div class="field"><label for="i-o">Country of origin</label><input id="i-o" name="origin"></div>
      <div class="field"><label for="i-p">Number of packages</label><input id="i-p" name="pkgs" value="1"></div>
      <div class="field"><label for="i-a">Tracking / AWB</label><input id="i-a" name="awb"></div>
      <div class="field full"><label for="i-s">Signer's name and title</label><input id="i-s" name="signer"></div>
    </div>
    <h3 style="margin-top:1.2rem">Line items</h3>
    <div style="overflow-x:auto"><table class="inv-lines"><thead><tr><th>Description</th><th>HS code</th><th>Origin</th><th>Qty</th><th>Unit value</th><th>Kg</th><th></th></tr></thead><tbody data-lines>{inv_line}</tbody></table></div>
    <template>{inv_line}</template>
    <div class="btn-row" style="margin-top:.8rem"><button type="button" class="btn btn-sm" data-add-line>Add a line</button><button type="button" class="btn btn-sm" data-reset>Start over</button><button type="button" class="btn btn-sm btn-primary" data-print>Print or save as PDF</button></div>
  </form></div>
  <div class="tool-out" data-out="preview"></div>
</div>''',
     '''<h2>What customs needs on a commercial invoice</h2>
<ul><li><b>Parties:</b> exporter and importer with full addresses and tax or EORI numbers.</li><li><b>Plain-language descriptions:</b> "cotton men's T-shirts", not "apparel" or "samples".</li><li><b>HS code, quantity, unit value and total</b> for each line, in one currency.</li><li><b>Country of origin</b> (where the goods were made, not shipped from).</li><li><b>Incoterm and reason for export</b>, plus a signed declaration.</li></ul>
<p>Vague descriptions and undervaluation are the two most common causes of customs holds. Print three copies for courier shipments: one attached in a document pouch and two for the carrier.</p>''',
     [("Do I need a commercial invoice for a gift?", "Yes for most courier shipments. Mark the reason as gift and give a fair value. Gifts may still be taxed above the destination's gift allowance."),
      ("Is my invoice data uploaded anywhere?", "No. The generator runs entirely in your browser, and the draft is saved only in this browser's local storage.")])

# ---------------------------------------------------------------- Incoterms
tool("incoterms", "Incoterms 2020 explorer", "Incoterms 2020",
     "Pick an Incoterm and see who handles and pays for each step, and where risk passes from seller to buyer.",
     '''<div class="tool" data-tool="incoterms">
  <div class="tool-in"><h2 class="mt-0" style="font-size:1.6rem">Choose a term</h2><div class="btn-row" data-term></div>
    <p class="note" data-out="risk" aria-live="polite"></p>
    <p class="small muted">Any mode: EXW, FCA, CPT, CIP, DAP, DPU, DDP. Sea and inland waterway only: FAS, FOB, CFR, CIF.</p></div>
  <div class="tool-out"><table class="out-table" data-out="table"></table></div>
</div>''',
     '''<h2>Incoterms in one paragraph</h2>
<p>Incoterms are the International Chamber of Commerce's standard trade terms. The current version is Incoterms 2020. Each three-letter term answers three questions: who arranges and pays for each leg, who clears customs on each side, and where <em>risk</em> moves from seller to buyer. They don't settle ownership or payment terms; the sales contract does that.</p>
<h2>Common pitfalls</h2>
<ul><li><b>FOB for containers:</b> FOB transfers risk when goods are on board, but container freight is handed over at a terminal earlier. FCA usually fits containerised cargo better.</li><li><b>DDP into countries where you can't register:</b> the seller must act as importer of record, which isn't always possible.</li><li><b>EXW and export clearance:</b> the buyer is responsible on paper, but many countries need the exporter's own data to file.</li></ul>
<p class="small muted">This table summarises the usual split of costs; the ICC rules and your contract govern the details.</p>''',
     [("What is the difference between FOB and FCA?", "Under FOB, the seller delivers on board the vessel at the port of shipment, for sea freight only. Under FCA, the seller hands the goods to the buyer's carrier at a named place, which works for any mode, including containers."),
      ("Which Incoterm is best for e-commerce imports?", "Retailers shipping parcels to consumers often use DDP so buyers pay nothing on delivery. B2B importers often prefer FCA or FOB to control freight.")])


def build_tools(write):
    related = [(f"tools/{t['slug']}.html", t['title'], t['desc']) for t in TOOLS]
    for t in TOOLS:
        path = f"tools/{t['slug']}.html"
        crumbs = [("tools/", "Tools"), (path, t["short"])]
        others = [r for r in related if r[0] != path][:4]
        body = page_head("../", crumbs, e(t["title"]), e(t["desc"])) + f'''
<section class="section-tight"><div class="wrap">{t["ui"]}{handoff() if t["slug"] not in ("incoterms", "unit-converter", "commercial-invoice-generator") else ""}</div></section>
<section class="section-tight"><div class="wrap grid-2"><div class="prose">{t["body"]}</div><div><h2>Questions</h2>{faq_html(t["faq"])}</div></div></section>
<section class="section-tight"><div class="wrap"><h2>More free tools</h2>{related_list("../", [(h[0].replace('tools/', 'tools/'), h[1], h[2]) for h in others])}</div></section>'''
        schema = [faq_schema(t["faq"]), {"@context": "https://schema.org", "@type": "WebApplication", "name": t["title"], "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "url": f"https://totalexpress.com/{path}", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": t["desc"]}]
        write(path, layout(path, t["title"], t["desc"], body, active="tools/", crumbs=crumbs, schema=schema, scripts=["assets/js/tools.js"]))
    # hub
    rows = '<tr><td><a href="../track.html">Universal tracker</a></td><td>Which carrier has my parcel, container or air waybill, and where do I track it?</td><td><a class="btn btn-sm" href="../track.html">Open</a></td></tr>' + "".join(
        f'<tr><td><a href="{t["slug"]}.html">{e(t["short"])}</a></td><td>{e(t["desc"])}</td><td><a class="btn btn-sm" href="{t["slug"]}.html">Open</a></td></tr>' for t in TOOLS)
    path = "tools/index.html"
    crumbs = [("tools/", "Tools")]
    body = page_head("../", crumbs, "Free shipping tools", "Thirteen calculators that answer the questions every shipper asks. They run in your browser, need no account, and hand their numbers straight into a quote request.") + f'''
<section class="section-tight"><div class="wrap"><div class="manifest"><table><thead><tr><th>Tool</th><th>What it answers</th><th></th></tr></thead><tbody>{rows}</tbody></table></div></div></section>'''
    write(path, layout(path, "Free shipping calculators and tools", "Dimensional weight, freight class, CBM, landed cost, package size, pallet, currency and more: free shipping calculators that run in your browser.", body, active="tools/", crumbs=crumbs))
    return TOOLS
