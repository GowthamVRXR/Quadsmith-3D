"""Builds the Quadsmith 3D website (GitHub Pages serves the generated .html files in this folder).

    python build_site.py

Pages live in _src/pages/*.html. Each starts with a header comment:
    <!-- title: Page title | description: One sentence for search engines | nav: guide -->
followed by the page body. _src/layout.html wraps every page. {{key}} is replaced with the value
from site.json; {{year}} with the current year. Placeholders still in [square brackets] are listed
at the end so nothing unfinished gets published by accident.
"""
import datetime
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    cfg = {k: v for k, v in json.load(open(os.path.join(HERE, "site.json"), encoding="utf-8")).items()
           if not k.startswith("_")}
    plans = cfg.pop("plans")
    cfg["pricing_cards"] = pricing_cards(plans, cfg)
    cfg["plan_table"] = plan_table(plans, cfg)
    monthly = plans[0]
    cfg["from_price"] = f'{cfg["currency"]} {min(p["price"] / p["months"] for p in plans):.2f}'.replace(".00", "")
    cfg["monthly_price"] = f'{cfg["currency"]} {monthly["price"]}'
    cfg["checkout_url"] = next((p["checkout_url"] for p in plans if p.get("badge")), monthly["checkout_url"])
    cfg["year"] = str(datetime.date.today().year)
    cfg["store_link"] = (f'<a class="btn ghost" href="{cfg["store_url"]}">Get it from Microsoft Store</a>'
                         if cfg.get("store_url") else "")
    cfg["third_party_table"] = third_party_table()
    layout = open(os.path.join(HERE, "_src", "layout.html"), encoding="utf-8").read()
    for path in sorted(glob.glob(os.path.join(HERE, "_src", "pages", "*.html"))):
        raw = open(path, encoding="utf-8").read()
        m = re.match(r"\s*<!--(.*?)-->", raw, re.S)
        meta = dict(part.split(":", 1) for part in re.split(r"\|\s*(?=\w+:)", m.group(1))) if m else {}
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = raw[m.end():] if m else raw
        page = layout.replace("{{body}}", body)
        name = os.path.basename(path)
        page = page.replace("{{page_title}}", meta.get("title", cfg["product"]))
        page = page.replace("{{page_description}}", meta.get("description", ""))
        page = page.replace("{{page_url}}", cfg["site_url"] + ("/" if name == "index.html" else "/" + name))
        nav = meta.get("nav", "")
        page = page.replace("{{body_class}}", ("theme-" + meta["theme"]) if meta.get("theme") else "")
        for key in ("features", "showcase", "guide", "pricing", "support"):
            page = page.replace("{{nav_" + key + "}}", ' aria-current="page"' if nav == key else "")

        def fill(mt):
            return cfg.get(mt.group(1), mt.group(0))

        page = re.sub(r"\{\{(\w+)\}\}", fill, page)
        left = re.findall(r"\{\{\w+\}\}", page)
        if left:
            raise SystemExit(f"{name}: unknown keys {sorted(set(left))}")
        open(os.path.join(HERE, name), "w", encoding="utf-8", newline="\n").write(page)
        print("built", name)
    todo = [k for k, v in cfg.items() if str(v).startswith("[")]
    todo += [f"plan {p['id']} checkout_url" for p in plans if "REPLACE" in p["checkout_url"]]
    if todo:
        print("\nStill placeholders in site.json (fill in before publishing):", ", ".join(todo))


def _money(cfg, x):
    return f'{cfg["currency"]} {x:,.2f}'.replace(".00", "")


def pricing_cards(plans, cfg) -> str:
    """One card per subscription length; savings are against paying monthly."""
    base = plans[0]["price"] / plans[0]["months"]
    out = []
    for p in plans:
        per_month = p["price"] / p["months"]
        save = round(100 * (1 - per_month / base))
        badge = f'<span class="badge">{p["badge"]}</span>' if p.get("badge") else ""
        saving = f'<span class="save">Save {save}%</span>' if save > 0 else '<span class="save muted">Cancel any time</span>'
        billed = "billed monthly" if p["months"] == 1 else f'{_money(cfg, p["price"])} billed every {p["name"]}'
        out.append(f"""      <div class="card plan{' main' if p.get('badge') else ''}">
        {badge}<h3>{p["name"]}</h3>
        <div class="amt"><span class="cur">{cfg["currency"]}</span>{f"{per_month:,.2f}".replace(".00", "")}<small>/month</small></div>
        <div class="per">{billed}</div>
        {saving}
        <a class="btn{'' if p.get('badge') else ' ghost'}" href="{p["checkout_url"]}">Start {cfg["trial_days"]}-day free trial</a>
      </div>""")
    return "\n".join(out)


def plan_table(plans, cfg) -> str:
    rows = [f'<tr><td>{p["name"]}</td><td>{_money(cfg, p["price"])}</td><td>{_money(cfg, p["price"] / p["months"])}</td></tr>'
            for p in plans]
    return "\n".join(rows)


def third_party_table() -> str:
    """Rows for the open-source credits page, read from third-party-notices.txt (copy it from
    build/THIRD_PARTY_NOTICES.txt after every release build)."""
    import html

    path = os.path.join(HERE, "third-party-notices.txt")
    if not os.path.isfile(path):
        return ""
    lines = open(path, encoding="utf-8").read().splitlines()
    rows = []
    for i, line in enumerate(lines[:-1]):
        if line.startswith("=====") and i + 2 < len(lines) and lines[i + 2].startswith("====="):
            m = re.match(r"([A-Za-z0-9_.\-]+)\s+(\d\S*)(?:\s+\((.*)\))?\s*$", lines[i + 1].strip())
            if m:
                lic = m.group(3) or "see notices file"
                rows.append(f"<tr><td>{html.escape(m.group(1))}</td><td>{html.escape(m.group(2))}</td>"
                            f"<td>{html.escape(lic)}</td></tr>")
    return "\n".join(rows)


if __name__ == "__main__":
    main()
