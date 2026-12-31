"""Build the public dashboard in docs/ from dashboard/index.html and the tables in data/.

The page asks for its data through a small `dash` object. This script supplies one that reads local CSV files,
so docs/ works on any static host. Pass --inline PATH to write the page with its images embedded instead.
"""
import base64
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "dashboard/assets"
TABLES = {"scorecard": "scorecard", "instagram": "instagram_scorecard", "platforms": "platforms",
          "views_tracker": "views_tracker", "comment_curve": "comment_curve", "reach": "reach_timepoints",
          "creative_scores": "creative_scores", "scenes": "scene_mentions", "titles": "titles",
          "women_channel": "women_channel", "themes": "themes", "sentiment": "sentiment", "ai_stance": "ai_stance",
          "brands": "brand_cases", "opportunities": "opportunities", "aa": "attention_affinity",
          "cohorts": "cohort_return", "journey": "journey", "fanvids": "fan_videos", "drivers": "drivers",
          "audit": "audit_agreement_random", "cta": "cta_terms", "ctau": "cta_uptake", "ctatl": "cta_timeline", "ctaplat": "cta_platform", "likew": "like_weighted"}
SHELL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mission 3PEAT campaign dashboard</title>
<meta name="description" content="A consumer insights study of RCB's AI film, Mission 3PEAT.">
<link rel="icon" href="assets/rcb.webp">
<style>body{margin:0;background:#e9e2da}main{max-width:1180px;margin:0 auto;padding:20px}@media(max-width:640px){main{padding:0}.mp{border-radius:0!important}}</style>
<script src="assets/d3.min.js"></script>
</head>
<body>
<main>
%s
</main>
<script type="module">
const tables = %s;
const loaded = Object.fromEntries(await Promise.all(tables.map(async (id) => {
  try { return [id, { status: 'ok', data: await d3.csv(`data/${id}.csv`) }]; }
  catch { return [id, { status: 'error', data: [] }]; }
})));
const draws = {};
const run = (name) => document.querySelectorAll(`[data-draw="${name}"]`).forEach((el) => {
  if (!el.closest('[hidden]')) draws[name](el);
});
const dash = {
  data: (id) => loaded[id] || { status: 'error', data: [] },
  draw(name, fn) { if (fn) draws[name] = fn; run(name); },
  setLink(id) { history.replaceState(null, '', '#' + id); Object.keys(draws).forEach(run); },
};
let width = innerWidth;
addEventListener('resize', () => { if (innerWidth !== width) { width = innerWidth; Object.keys(draws).forEach(run); } });
%s
Object.keys(draws).forEach(run);
</script>
</body>
</html>
"""


def fill(page, link):
    return re.sub(r"\{\{([\w.-]+)\}\}", lambda m: link(ASSETS / m[1]), page)


def embed(path):
    kind = {"webp": "image/webp", "woff2": "font/woff2"}[path.suffix[1:]]
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


if __name__ == "__main__":
    page = (ROOT / "dashboard/index.html").read_text()
    if "--inline" in sys.argv:
        Path(sys.argv[sys.argv.index("--inline") + 1]).write_text(fill(page, embed))
        sys.exit()
    body, script = fill(page, lambda p: f"assets/{p.name}").split("<script>")
    body = re.sub(r'<meta name="dash[^>]*>\n?', "", body)
    docs = ROOT / "docs"
    shutil.rmtree(docs, ignore_errors=True)
    shutil.copytree(ASSETS, docs / "assets")
    (docs / "data").mkdir()
    for name, table in TABLES.items():
        shutil.copy(ROOT / f"data/{table}.csv", docs / f"data/{name}.csv")
    (docs / ".nojekyll").touch()
    (docs / "index.html").write_text(SHELL % (body.strip(), list(TABLES), script.split("</script>")[0].strip()))
