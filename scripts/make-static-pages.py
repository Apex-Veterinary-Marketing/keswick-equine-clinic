"""Port static live pages: for each <name> in the list below, port the page content to
src/ported/<name>.html (scripts/port-home.py) and write src/pages/<name>.astro that renders it
with PortedPage (title + description come from the live page's <head>).
Usage (repo root): python -I scripts/make-static-pages.py <live-file-stem>[=<route>] ...
"""
import html as htmlmod, os, re, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
from bs4 import BeautifulSoup

for arg in sys.argv[1:]:
    stem, _, route = arg.partition("=")
    route = route or stem
    src = f"client-docs/live/pages/{stem}.html"
    subprocess.run([sys.executable, "-I", "scripts/port-home.py", src, route], check=True, stdout=subprocess.DEVNULL)
    soup = BeautifulSoup(open(src, encoding="utf-8").read(), "html.parser")
    title = soup.title.get_text() if soup.title else ""
    desc = (soup.find("meta", attrs={"name": "description"}) or {}).get("content", "")
    rel = "../" * (route.count("/") + 1)
    # the live <body> class (the services page's "body-2" sets its background)
    cls = " ".join(soup.body.get("class") or [])
    body_class = f' bodyClass="{cls}"' if cls else ""
    bare = "true" if not soup.select_one("body > .navbar") else "false"
    no_footer = bare == "false" and not soup.select_one("body > .footer")
    page = f'''---
// Exact replica of {route} on www.keswickequineclinic.com: the live page's own markup
// (src/ported/{route}.html, made by scripts/port-home.py). Styles: webflow.css + site.css.
import PortedPage from "{rel}components/PortedPage.astro";
import html from "{rel}ported/{route}.html?raw";
---

<PortedPage html={{html}} title={{{title!r}}} description={{{desc!r}}}{" bare" if bare == "true" else ""}{" noFooter" if no_footer else ""}{body_class} />
'''
    os.makedirs(os.path.dirname(f"src/pages/{route}.astro"), exist_ok=True)
    open(f"src/pages/{route}.astro", "w", encoding="utf-8").write(page)
    print("ported", route)
