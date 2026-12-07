"""Inline a static snapshot of the default map into index.html.

The snapshot shows the colored map, state labels and headline figures as soon as
the HTML and CSS arrive; js/app.js removes it after its first live draw. Re-run
after the data or the default view changes:

    python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium
    .venv/bin/python scripts/prerender.py
"""
import re, sys
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
VIEWS = {"desktop": (1440, 900), "phone": (390, 844)}

SNAPSHOT_JS = r"""
() => {
  const NS = "http://www.w3.org/2000/svg";
  const base = document.getElementById("map-base");
  const labels = document.querySelector("#map .labels");
  const out = document.createElementNS(NS, "svg");
  out.setAttribute("viewBox", base.getAttribute("viewBox"));
  out.setAttribute("preserveAspectRatio", "xMidYMid meet");
  const PROPS = ["fill", "stroke", "stroke-width", "opacity", "fill-opacity", "stroke-opacity", "font-size", "font-weight", "paint-order", "stroke-linejoin"];
  function copy(src) {
    if (src.nodeType !== 1) return src.nodeType === 3 ? document.createTextNode(src.textContent) : null;
    const cs = getComputedStyle(src);
    if (cs.display === "none" || src.getAttribute("display") === "none") return null;
    const tag = src.tagName.toLowerCase();
    if (!["g", "path", "text", "circle", "line", "tspan"].includes(tag)) return null;
    const el = document.createElementNS(NS, tag);
    // Whole pixels are plenty for a placeholder: round geometry only, never text.
    const round = (v) => v.replace(/-?\d+\.\d+/g, (m) => String(Math.round(parseFloat(m))));
    for (const a of ["d", "x", "y", "cx", "cy", "r", "x1", "y1", "x2", "y2", "transform", "text-anchor", "dy"]) {
      if (src.hasAttribute(a)) el.setAttribute(a, a === "text-anchor" ? src.getAttribute(a) : round(src.getAttribute(a)));
    }
    if (tag !== "g") {
      for (const p of PROPS) {
        let v = cs.getPropertyValue(p);
        if (!v || v === "normal" || v === "auto") continue;
        if (v.startsWith("url(")) v = "#e7e4df";
        if (p === "opacity" && v === "1") continue;
        el.setAttribute(p, v);
      }
    }
    for (const child of src.childNodes) { const c = copy(child); if (c) el.append(c); }
    return el;
  }
  // Borders come from a stroke on each state instead of the separate mesh layer.
  for (const layer of [...base.children, labels]) {
    if (layer.classList && (layer.classList.contains("meshes") || layer.classList.contains("origins"))) continue;
    const c = copy(layer);
    if (!c) continue;
    if (layer.classList && layer.classList.contains("fills")) {
      for (const path of c.querySelectorAll("path")) { path.setAttribute("stroke", "#b9bdb9"); path.setAttribute("stroke-width", "0.8"); }
    }
    out.append(c);
  }
  return {
    svg: out.outerHTML,
    stat: document.getElementById("stat-value").textContent,
    coverage: document.getElementById("stat-coverage").textContent,
    subtotals: document.getElementById("stat-subtotals").textContent,
    headline: document.getElementById("headline").textContent,
  };
}
"""

def serve(route):
    path = urlsplit(route.request.url).path.lstrip("/") or "index.html"
    f = ROOT / path
    route.fulfill(path=f) if f.is_file() else route.fulfill(status=404)

def main():
    html = INDEX.read_text()
    # Snapshot the live render, not a previous snapshot.
    clean = re.sub(r"<!--prerender:start-->.*?<!--prerender:end-->", "<!--prerender:start--><!--prerender:end-->", html, flags=re.S)
    INDEX.write_text(clean)
    shots = {}
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for name, (w, h) in VIEWS.items():
            page = browser.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce", has_touch=name == "phone")
            page.route("http://map.test/**", serve)
            page.goto("http://map.test/?lang=en&theme=light")
            page.wait_for_selector('#map .hit[data-state="TX"][d]', state="attached")
            page.wait_for_timeout(500)
            shots[name] = page.evaluate(SNAPSHOT_JS)
            page.close()
        browser.close()
    for shot in shots.values():
        # Rounding leaves runs of identical points; drop the repeats.
        svg = shot["svg"]
        prev = None
        while prev != svg:
            prev = svg
            svg = re.sub(r"L(-?\d+),(-?\d+)L\1,\2(?=[LZ\"])", r"L\1,\2", svg)
        shot["svg"] = svg
    desk, phone = shots["desktop"], shots["phone"]
    block = ("<!--prerender:start-->" +
             desk["svg"].replace("<svg ", '<svg class="pre-desktop" ', 1) +
             phone["svg"].replace("<svg ", '<svg class="pre-phone" ', 1) +
             "<!--prerender:end-->")
    html = clean.replace("<!--prerender:start--><!--prerender:end-->", block)
    html = re.sub(r'(<span class="stat-value" id="stat-value">)[^<]*(</span>)', r"\g<1>" + desk["stat"] + r"\2", html)
    html = re.sub(r'(<span class="stat-coverage" id="stat-coverage">)[^<]*(</span>)', r"\g<1>" + desk["coverage"] + r"\2", html)
    html = re.sub(r'(<span class="stat-coverage" id="stat-subtotals">)[^<]*(</span>)', r"\g<1>" + desk["subtotals"] + r"\2", html)
    html = re.sub(r'(<p class="headline" id="headline">)[^<]*(</p>)', r"\g<1>" + desk["headline"] + r"\2", html)
    INDEX.write_text(html)
    print("snapshot bytes: desktop", len(desk["svg"]), "phone", len(phone["svg"]), "index.html", len(html))

if __name__ == "__main__":
    sys.exit(main())
