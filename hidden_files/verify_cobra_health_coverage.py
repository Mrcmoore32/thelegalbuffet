#!/usr/bin/env python3
"""Independent verification for Topic #120 (COBRA — Keeping Health Coverage
After a Job Loss).

Checks, from the files on disk (not the builder's own assertions):
- all 50 state pages: new anchor exactly once, h2 order (new section
  immediately before protecting-kids-online, directly below
  if-ice-comes-to-your-door), contents <li> present, div balance
  (net -1 open/close vs main: buried 8-div block out, 7-div section in),
  buried block gone and pointer paragraph present, legal-aid + marketplace
  + medicaid links and mini-COBRA statute (or the no-law branch) inside
  the new section, exactly one phone number (the verified EBSA
  1-866-444-3272) and no other phone-like string.
- page-text token check vs git main: tokens added are exactly the new
  section + contents <li> + pointer paragraph; tokens lost are exactly
  the buried block (h3 + resource-grid + Do-this-now paragraph).
- helper simulation: every helper <option> x every state resolves to an
  existing h2 id (replicating helperUrl in index.html).
- index.html: helper option + card present, counts read 119, hero
  42-topic badge untouched, if-ice option/card intact, helper option
  directly after if-ice.
- about.html reads 119 legal topics.
- search-index.json: 12287 entries (12286 + 51 new - 50 stale buried-block
  entries removed), every new entry schema {p,u,a,h,t}
  and containing cobra tokens; new entry URLs match state pages.
  No "COBRA & Keeping Health Coverage" entry pointing at a
  workplace-rights anchor remains.
Prints PASS/FAIL per check; exit code 0 only if all pass.
The live search simulation runs separately in verify_cobra_search.js.
"""
import html as _html
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "hidden_files" / "topic-research" / "cobra-health-coverage-after-job-loss" / "all-states.json"
STATES = ROOT / "states"
INDEX = ROOT / "index.html"
ABOUT = ROOT / "about.html"
SEARCH_INDEX = ROOT / "assets" / "search-index.json"

SLUG = "cobra-keeping-health-coverage-after-a-job-loss"
PREV_SLUG = "protecting-kids-online"
AFTER_SLUG = "if-ice-comes-to-your-door"

BURIED_H3 = "<h3>Lost the job? COBRA lets you keep the health plan — at a price</h3>"
BURIED_DOTHIS = "<p><strong>Do this now:</strong> when the COBRA election notice arrives"

PHONE_RE = re.compile(
    r"\(\d{3}\)\s*\d{3}[-.]\d{4}|\b\d{3}[-.]\d{3}[-.]\d{4}\b|"
    r"1-800-\d{3}-\d{4}|1-866-\d{3}-\d{4}|1-888-\d{3}-\d{4}|1-855-\d{3}-\d{4}|"
    r"877-\d{3}-\d{4}|800-\d{3}-\d{4}|844-\d{3}-\d{4}|866-\d{3}-\d{4}|855-\d{3}-\d{4}|"
    r"1-877-\d{3}-\d{4}|1-833-[A-Z0-9]{7}"
)

fails = []
passes = []


def check(name, ok, detail=""):
    (passes if ok else fails).append(name)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail and not ok else ""))


def page_text(html):
    txt = re.sub(r"<[^>]+>", " ", html)
    txt = re.sub(r"&rsquo;|&#39;", "'", txt)
    txt = re.sub(r"&amp;", "&", txt)
    txt = re.sub(r"&ldquo;|&rdquo;", '"', txt)
    txt = re.sub(r"&mdash;", "—", txt)
    return Counter(re.findall(r"[A-Za-z0-9'’&$.,/()-]+", txt))


def main():
    d = json.loads(DATA.read_text())
    assert isinstance(d, list) and len(d) == 50
    data = {e["state_slug"]: e for e in d}

    # --- state pages ---
    bad_anchor = []
    bad_order = []
    bad_li = []
    bad_div = []
    bad_links = []
    bad_phone = []
    bad_tokens = []
    bad_pointer = []
    for slug, e in sorted(data.items()):
        state = e["state"]
        text = (STATES / f"{slug}.html").read_text()
        a = f'id="{SLUG}-in-{slug}"'
        if text.count(a) != 1:
            bad_anchor.append(slug)
        h2s = re.findall(r'<h2 id="([^"]+)">', text)
        try:
            if h2s.index(f"{SLUG}-in-{slug}") != h2s.index(f"{PREV_SLUG}-in-{slug}") - 1:
                bad_order.append(slug)
            if h2s.index(f"{AFTER_SLUG}-in-{slug}") != h2s.index(f"{SLUG}-in-{slug}") - 1:
                bad_order.append(slug + "(not-below-if-ice)")
        except ValueError:
            bad_order.append(slug)
        if f'<a href="#{SLUG}-in-{slug}">COBRA — keeping health coverage after a job loss in {state}</a>' not in text:
            bad_li.append(slug)
        if text.count("<div") != text.count("</div>"):
            bad_div.append(slug)
        # pointer present, buried block gone
        ptr = f'<a href="#{SLUG}-in-{slug}">COBRA — keeping health coverage after a job loss in {state}</a>'
        if ptr not in text or BURIED_H3 in text or "when the COBRA election notice arrives" in text:
            bad_pointer.append(slug)
        sec_start = text.rfind("<section", 0, text.find(a))
        sec = text[sec_start:text.find("</section>", sec_start)]
        need = [_html.escape(e["legal_aid"]["url"], quote=True),
                _html.escape(e["legal_aid"]["name"], quote=True),
                _html.escape(e["marketplace"]["exchange_name"], quote=True),
                _html.escape(e["marketplace"]["exchange_url"], quote=True),
                _html.escape(e["medicaid"]["program_name"], quote=True),
                _html.escape(e["medicaid"]["url"], quote=True)]
        mc = e["mini_cobra"]
        if mc.get("exists") is True:
            need.append(_html.escape(mc["statute"], quote=True))
        else:
            need.append("has no general state continuation law")
        if not all(n in sec for n in need):
            bad_links.append(slug)
        # exactly one phone number (verified EBSA line), no others
        phones = PHONE_RE.findall(sec)
        if phones != ["1-866-444-3272"]:
            bad_phone.append(f"{slug}:{phones}")
        # token multiset vs git main: added = new section + li + pointer;
        # lost = buried block
        before = subprocess.run(
            ["git", "show", f"main:states/{slug}.html"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout
        after_tokens = page_text(text)
        before_tokens = page_text(before)
        added = after_tokens - before_tokens
        lost = before_tokens - after_tokens
        sec_tokens = page_text(sec)
        li_m = re.search(
            r'<li><a href="#' + re.escape(SLUG) + r'-in-' + re.escape(slug) + r'">.*?</a></li>',
            text)
        li_tokens = page_text(li_m.group(0)) if li_m else Counter()
        ptr_start = text.find("<p><strong>COBRA: keeping your health coverage after a job loss.</strong>")
        assert ptr_start != -1, f"{slug}: pointer paragraph not found"
        ptr_end = text.find("</p>", ptr_start) + len("</p>")
        ptr_tokens = page_text(text[ptr_start:ptr_end])
        h3 = before.find(BURIED_H3)
        assert h3 != -1, f"{slug}: buried h3 not in main"
        dothis = before.find(BURIED_DOTHIS, h3)
        dothis_end = before.find("</p>", dothis) + len("</p>")
        buried_tokens = page_text(before[h3:dothis_end])
        new_tokens = sec_tokens + li_tokens + ptr_tokens
        expected_added = new_tokens - buried_tokens
        expected_lost = buried_tokens - new_tokens
        if added != expected_added or lost != expected_lost:
            bad_tokens.append(
                f"{slug}(added-diff={sum((added - expected_added).values())},"
                f" lost-diff={sum((lost - expected_lost).values())})")
    check("50 state pages: anchor exactly once", not bad_anchor, str(bad_anchor))
    check("50 state pages: h2 order (new section right before protecting-kids-online, below if-ice)",
          not bad_order, str(bad_order))
    check("50 state pages: contents <li> present", not bad_li, str(bad_li))
    check("50 state pages: div balance", not bad_div, str(bad_div))
    check("50 state pages: buried block gone, pointer paragraph present",
          not bad_pointer, str(bad_pointer))
    check("50 state pages: legal aid + marketplace + medicaid + mini-COBRA statute/no-law branch in new section",
          not bad_links, str(bad_links))
    check("50 state pages: exactly one phone number (verified EBSA 1-866-444-3272), no others",
          not bad_phone, str(bad_phone))
    check("50 state pages: token multiset — added = section+li+pointer, lost = buried block",
          not bad_tokens, str(bad_tokens))

    # --- helper simulation (replicates helperUrl in index.html) ---
    idx = INDEX.read_text()
    sel_start = idx.find('<select id="helper-topic"')
    assert sel_start != -1, "helper select not found"
    sel_block = idx[sel_start:idx.find("</select>", sel_start)]
    opts = re.findall(r'<option value="([^"]+)" data-anchor="([^"]+)"', sel_block)
    opts_exact = re.findall(r'<option value="([^"]+)" data-anchor-exact="([^"]+)"', sel_block)
    check("index: helper has 119 topic options", len(opts) + len(opts_exact) == 119,
          f"got {len(opts)} data-anchor + {len(opts_exact)} data-anchor-exact")
    missing = []
    for value, anchor in opts:
        if anchor == "timeshare-exit":
            continue  # split topic: separate pages, checked by the pilot
        for slug in sorted(data):
            page = (STATES / f"{slug}.html").read_text()
            if f'id="{anchor}-in-{slug}"' not in page:
                missing.append(f"{value}/{slug}")
    check("helper simulation: every option x every state resolves to an h2 id",
          not missing, str(missing[:10]))

    # --- index.html ---
    check("index: helper option present",
          'value="cobra-keeping-health-coverage-after-a-job-loss" data-anchor="cobra-keeping-health-coverage-after-a-job-loss"' in idx)
    check("index: card present", 'data-topic="cobra-keeping-health-coverage-after-a-job-loss"' in idx)
    check("index: thumbnail referenced",
          "assets/img/topics/thumbs/legal-buffet-cobra-health-coverage.jpg" in idx)
    check("index: show-all reads 119", "Show all 119 topics" in idx and "Show all 118 topics" not in idx)
    check("index: main-grid badge reads 119",
          '<span class="count-badge">119 topics</span>' in idx)
    check("index: hero 42-topic badge untouched",
          idx.count('<span class="count-badge">42 topics</span>') == 1)
    check("index: if-ice option/card intact",
          'value="if-ice-comes-to-your-door"' in idx and 'data-topic="if-ice-comes-to-your-door"' in idx)
    opt_values = re.findall(r'<option value="([^"]+)"', sel_block)
    check("index: helper option directly after if-ice",
          opt_values.index("cobra-keeping-health-coverage-after-a-job-loss") == opt_values.index("if-ice-comes-to-your-door") + 1,
          str(opt_values[opt_values.index("if-ice-comes-to-your-door") - 1:opt_values.index("if-ice-comes-to-your-door") + 3]))
    card_topics = re.findall(r'data-topic="([^"]+)"', idx)
    check("index: card directly after if-ice card",
          card_topics.index("cobra-keeping-health-coverage-after-a-job-loss") == card_topics.index("if-ice-comes-to-your-door") + 1,
          str(card_topics[card_topics.index("if-ice-comes-to-your-door") - 1:card_topics.index("if-ice-comes-to-your-door") + 3]))

    # --- about.html ---
    about = ABOUT.read_text()
    check("about: reads 119 legal topics",
          "119 legal topics" in about and "118 legal topics" not in about)

    # --- search index ---
    si = json.loads(SEARCH_INDEX.read_text())
    check("search index: 12287 entries", len(si) == 12287, f"got {len(si)}")
    stale = [e for e in si
             if e.get("a", "").startswith("workplace-rights-in-")
             and e.get("h", "").startswith("COBRA & Keeping Health Coverage")]
    check("search index: 0 stale buried-block entries remain", len(stale) == 0, f"got {len(stale)}")
    new = [e for e in si if e.get("a", "").startswith(f"{SLUG}-in-")]
    check("search index: 50 new state entries", len(new) == 50, f"got {len(new)}")
    helper = [e for e in si if e.get("a") == "helper" and e.get("h") == "COBRA — Keeping Health Coverage After a Job Loss"]
    check("search index: 1 new helper entry", len(helper) == 1, f"got {len(helper)}")
    schema_ok = all(set(e.keys()) == {"p", "u", "a", "h", "t"} for e in new + helper)
    check("search index: new entries schema {p,u,a,h,t}", schema_ok)
    token_ok = all("cobra" in (e["h"] + " " + e["t"]).lower() for e in new + helper)
    check("search index: every new entry carries cobra tokens", token_ok)
    urls_ok = all(e["u"] == f"states/{e['a'][len(SLUG + '-in-'):]}.html" for e in new)
    check("search index: new entry URLs match their state pages", urls_ok)

    print(f"\n{len(passes)} PASS, {len(fails)} FAIL")
    if fails:
        print("FAILURES:", fails)
        sys.exit(1)
    print("ALL VERIFICATION CHECKS PASSED")


if __name__ == "__main__":
    main()
