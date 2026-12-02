#!/usr/bin/env python3
"""Swap the Webflow-native forms in src/ported/*.html for Gravity Forms iframe embeds.

Webflow-native forms (`<div class="w-form">`) can only post to Webflow, so off Webflow they fail.
Each is replaced with the same iframe the other form pages use
(onboarding.apexveterinarymarketing.com/gfembed/?f=<id>; the gfembed resizer script is loaded
site-wide by WebflowInteractions when a .gfiframe is on the page).

Run AFTER scripts/port-home.py / make-static-pages.py (they regenerate src/ported from the live
site, which brings the Webflow forms back). Idempotent: files already embedded are left alone.

    python -I scripts/embed-gravity-forms.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORTED = ROOT / "src" / "ported"

# Gravity Forms created from the [PRACTICE] templates on onboarding.apexveterinarymarketing.com
# (notifications go to KeswickEquineClinic@gmail.com, the practice's forms inbox; each has a Gravity PDF
#  with the same name)
GENERAL = 1164      # Keswick Equine Clinic - General Request Form (from [PRACTICE] - General Request Form)
HOWD_WE_DO = 1165   # Keswick Equine Clinic - How'd We Do? Form (from [PRACTICE] - How'd We Do?)
FROZEN_SEMEN = 1166 # Keswick Equine Clinic - Frozen Semen Order Form (General Request + the live order fields)

TARGETS = {
    "contact-us.html": GENERAL,
    "services/equine-frozen-semen-in-gordonsville.html": FROZEN_SEMEN,
    "howd-we-do.html": HOWD_WE_DO,
    "footer.html": HOWD_WE_DO,  # the "How Did We Do?" review widget's feedback form
}


def embed(form_id: int) -> str:
    return (
        '<div class="w-embed w-iframe w-script">'
        f'<iframe class="gfiframe" frameborder="0" height="500" loading="lazy" '
        f'src="//onboarding.apexveterinarymarketing.com/gfembed/?f={form_id}" width="100%"></iframe>\n'
        "</div>"
    )


def wform_span(html: str):
    """(start, end) of the first <div class="w-form"> ... </div>, matching nested divs."""
    start = html.find('<div class="w-form"')
    if start < 0:
        return None
    depth = 0
    for m in re.finditer(r"<div\b|</div>", html[start:]):
        depth += 1 if m.group(0) == "<div" else -1
        if depth == 0:
            return start, start + m.end()
    raise SystemExit("unbalanced <div> after w-form")


def main() -> int:
    for name, form_id in TARGETS.items():
        path = PORTED / name
        html = path.read_text(encoding="utf-8")
        span = wform_span(html)
        if span is None:
            print(f"{name}: no Webflow form (already embedded?)")
            continue
        s, e = span
        block = html[s:e]
        if "<form" not in block:
            raise SystemExit(f"{name}: w-form block has no <form>; refusing to replace")
        # The review widget's form carries its own heading ("What Can We Improve?" + tagline) inside the
        # <form>: keep it above the iframe so only the fields are replaced.
        header = re.search(r'<div class="rm-modal-header">.*?</div></div>', block, re.S)
        keep = header.group(0) if header else ""
        path.write_text(html[:s] + keep + embed(form_id) + html[e:], encoding="utf-8")
        print(f"{name}: Webflow form -> gfembed ?f={form_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
