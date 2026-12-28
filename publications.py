"""Build publications.html from OpenAlex (open data; Google Scholar has no API and blocks scripts).

    python3 publications.py            # download, clean, write publications.json and publications.html
    python3 publications.py --offline  # rebuild the page from publications.json

Corrections go in publications-overrides.json, never in the generated files:
    hide:   list of DOIs or OpenAlex ids to leave out
    add:    list of DOIs that OpenAlex has but does not link to the author
"""
import difflib
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
SCHOLAR = "https://scholar.google.com/citations?user=sX0ZypwAAAAJ&hl=en&sortby=pubdate"
ORCID = "https://orcid.org/0000-0002-2206-9098"
# The profile linked to the ORCID, and the stray profiles OpenAlex keeps for the same person.
AUTHORS = ["A5074794877", "A5076682427", "A5159439682", "A5036776873", "A5011523033"]
KEEP = {"article", "preprint", "conference-paper", "book-chapter", "review", "book", "editorial", "data-paper"}
REPOSITORY = re.compile(r"arxiv|biorxiv|medrxiv|psyarxiv|research square|repository|pure|zenodo|hal |publons", re.I)
NOT_A_PAPER = re.compile(r"^(author response|correction|corrigendum|erratum|tutorials$|decision letter)", re.I)


def get(path, **query):
    query["select"] = "id,doi,title,type,publication_year,publication_date,authorships,primary_location,is_retracted"
    req = urllib.request.Request(f"https://api.openalex.org/works{path}?" + urllib.parse.urlencode(query),
                                 headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def page(n):
    return get("", **{"filter": "author.id:" + "|".join(AUTHORS), "per-page": 200, "page": n,
                      "sort": "publication_date:desc"})


def download(add=()):
    first = page(1)
    pages = range(2, -(-first["meta"]["count"] // 200) + 1)
    with ThreadPoolExecutor(3) as ex:
        rest = list(ex.map(page, pages))
    extra = [get("/doi:" + doi.removeprefix("https://doi.org/")) for doi in add]
    return [w for p in [first, *rest] for w in p["results"]] + extra


def clean(works, hide=()):
    out = []
    for w in works:
        title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(w["title"] or ""))).strip().rstrip(".")
        if not title or w["is_retracted"] or w["type"] not in KEEP or NOT_A_PAPER.match(title):
            continue
        if w["doi"] in hide or w["id"] in hide:
            continue
        venue = ((w["primary_location"] or {}).get("source") or {}).get("display_name") or ""
        out.append(dict(title=title, year=w["publication_year"], date=w["publication_date"], url=w["doi"] or w["id"],
                        venue=re.sub(r"\s*\((Cold Spring|Radboud|Max Planck).*\)", "", venue),
                        preprint=w["type"] == "preprint" or bool(REPOSITORY.search(venue)),
                        authors=[a["author"]["display_name"] for a in w["authorships"]]))
    # Published versions first, so a preprint or repository copy is dropped when its paper is already there.
    out.sort(key=lambda p: (p["preprint"], not p["venue"], p["date"]))
    kept, keys = [], []
    for p in out:
        key = re.sub(r"\W+", " ", p["title"].lower()).strip()
        last = {a.split()[-1].lower() for a in p["authors"]}
        dup = any(abs(p["year"] - q["year"]) <= 4 and (key == k or (
            len(last & l) >= 0.6 * min(len(last), len(l)) and difflib.SequenceMatcher(None, key, k).ratio() > 0.85))
            for q, k, l in keys)
        if not dup:
            kept.append(p)
            keys.append((p, key, last))
    return sorted(kept, key=lambda p: p["date"], reverse=True)


def people(names):
    if len(names) <= 7:
        return ", ".join(names)
    me = next((n for n in names[3:] if n.endswith("Gerven")), None)
    return ", ".join(names[:3]) + ", …" + (f", {me}" if me else "") + f" ({len(names)} authors)"


def render(pubs):
    e = html.escape
    home = (HERE / "index.html").read_text()
    css = re.search(r"<style>(.*?)</style>", home, re.S).group(1)
    header = re.search(r"<header>.*?</header>", home, re.S).group(0).replace('href="#', 'href="index.html#')
    header = header.replace('href="publications.html"', 'href="publications.html" aria-current="page"')
    footer = re.search(r"<footer>.*?</footer>", home, re.S).group(0)
    years = sorted({p["year"] for p in pubs}, reverse=True)
    blocks = []
    for y in years:
        rows = "\n".join(
            f'<li><a href="{e(p["url"])}">{e(p["title"])}</a>'
            f'<p>{e(people(p["authors"]))}</p>'
            f'<p>{e(p["venue"] or "")}{" (preprint)" if p["preprint"] and p["venue"] else "Preprint" if p["preprint"] else ""}</p></li>'
            for p in pubs if p["year"] == y)
        blocks.append(f'<section class="year" id="y{y}"><h2>{y}</h2><ul>{rows}</ul></section>')
    jump = " ".join(f'<a href="#y{y}">{y}</a>' for y in years[:8])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Publications, Artificial Cognitive Systems lab</title>
<meta name="description" content="Publications of the Artificial Cognitive Systems lab at Radboud University, by year.">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<style>{css}
.top {{ padding-block: clamp(28px, 4vw, 56px) 12px; display: grid; gap: 18px; }}
.top p {{ max-width: 62ch; }}
.tools {{ display: flex; flex-wrap: wrap; gap: 10px 20px; align-items: center; }}
.tools label {{ flex: 1 1 300px; max-width: 460px; }}
input {{ width: 100%; font: inherit; font-size: 16px; min-height: 44px; padding: 8px 14px; color: var(--ink); background: var(--bg); border: 1.5px solid var(--axis, var(--muted)); border-radius: 6px; }}
.jump {{ display: flex; flex-wrap: wrap; gap: 4px 16px; }}
.jump a {{ padding: 8px 0; }}
.year {{ display: grid; grid-template-columns: 130px minmax(0, 1fr); gap: 8px 40px; padding-block: 32px; border-top: 1px solid var(--grid); }}
.year h2 {{ font-size: 28px; }}
.year ul {{ display: grid; gap: 20px; }}
.year li {{ max-width: 80ch; }}
.year li a {{ font-weight: 600; }}
.year li p {{ font-size: 15.5px; line-height: 1.45; color: var(--muted); }}
[hidden] {{ display: none !important; }}
@media (max-width: 700px) {{ .year {{ grid-template-columns: minmax(0, 1fr); }} }}
</style>
</head>
<body>
{header}
<main id="main" class="wrap">
<div class="top">
<h1>Publications</h1>
<p class="soft">Also on <a href="{e(SCHOLAR)}">Google Scholar</a> and <a href="{ORCID}">ORCID</a>.</p>
<div class="tools"><label><input id="q" type="search" placeholder="Search title, author or venue" aria-label="Search publications"></label><span id="n" class="soft" aria-live="polite">{len(pubs)} publications</span></div>
<nav class="jump" aria-label="Years">{jump}</nav>
</div>
{chr(10).join(blocks)}
</main>
{footer}
<script>
{{
const items = [...document.querySelectorAll('.year li')].map(li => [li, li.textContent.toLowerCase()]);
const years = [...document.querySelectorAll('.year')], n = document.getElementById('n');
document.getElementById('q').addEventListener('input', e => {{
  const words = e.target.value.toLowerCase().split(/\\s+/).filter(Boolean); let c = 0;
  for (const [li, t] of items) {{ li.hidden = !words.every(w => t.includes(w)); c += !li.hidden; }}
  for (const y of years) y.hidden = !y.querySelector('li:not([hidden])');
  n.textContent = c + (c === 1 ? ' publication' : ' publications');
}});
}}
</script>
</body>
</html>
"""


def main():
    data, fix = HERE / "publications.json", HERE / "publications-overrides.json"
    if "--offline" in sys.argv:
        pubs = json.loads(data.read_text())
    else:
        fixes = json.loads(fix.read_text()) if fix.exists() else {}
        works = download(fixes.get("add", []))
        pubs = clean(works, set(fixes.get("hide", [])))
        print(f"{len(works)} records, {len(pubs)} publications after cleaning")
        data.write_text(json.dumps(pubs, indent=1, ensure_ascii=False) + "\n")
    (HERE / "publications.html").write_text(render(pubs))


if __name__ == "__main__":
    main()
