#!/usr/bin/env python3
"""Build Topic #120: COBRA — Keeping Health Coverage After a Job Loss.

Inserts one new section per state page (before Protecting Kids Online,
newest-first, directly below #119 If ICE Comes to Your Door), a
contents-list entry (before the protecting-kids-online <li>), a homepage
helper option + topic card (after If ICE Comes to Your Door),
bumps About 118 -> 119, and appends 50 state entries + 1 helper entry to
assets/search-index.json while removing the 50 stale COBRA entries that
represented the buried block (12286 -> 12287: +51 new, -50 stale).

Also pointer-replaces the buried COBRA block inside each state's
Workplace Rights section (h3 + resource-grid of 7 resource-cards +
"Do this now" paragraph, uniform on all 50 pages) with a one-paragraph
pointer to the new section. That block's 7 or 8 divs go away (7 in the
states whose buried block has no "What [State] adds" card: HI, ID, IN,
MS, MT, NV, WY) and the new section adds 7, so each state page loses a
net 0 or 1 div open/close pair.

Data: hidden_files/topic-research/cobra-health-coverage-after-job-loss/all-states.json
(coordinator-merged 2026-11-29 from 5 research batches; slugs normalized
to hyphens; legal-aid name/URL normalized to the verified
applying-for-public-benefits dataset, except Oregon, which keeps Legal
Aid Services of Oregon as the site already links it 20x).

Headline figures spot-verified by the coordinator 2026-11-29 against
official sources before shipping:
- Minn. Stat. § 62A.17 — verbatim on revisor.mn.gov: every group policy,
  terminated/laid-off employee elects continuation for employee +
  dependents, premium at most 102%, 18 months, 60-day election.
- Cal-COBRA (Cal. Health & Saf. Code § 1366.20) — DMHC official page:
  2-19 employees, up to 36 months, 18 more months after federal COBRA,
  60-day sign-up, 45-day first premium.
- Federal figures are the stable statute (29 U.S.C. §§ 1161-1168):
  20+ employees, 60-day election, 45-day first payment, 18 months
  standard, 29 months disability extension (11 extra at up to 150%),
  36 months for death/divorce/Medicare events, up to 102% premium.

Claim-free fields (gap rule — line omitted, field never removed):
- mini_cobra exists=false in 10 states (AL, AK, HI, ID, IN, MI, MT,
  NV, TN, WA): the section says plainly the state has no general
  continuation law, with the verified reason where one exists (TN
  repeal 2025, NV repeal 2013, IN unfunded statute, WA option-only,
  HI Prepaid Health Care Act). The "no law" findings rest on official
  state insurance-department pages describing only federal COBRA
  (AL, AK, MI, WA) and on two independent published state-law
  compilations agreeing (HI, ID, MT, NV, TN) — see MERGE_NOTES.md.
- Duration overrides where the statute states a period other than
  whole months: OK at least 63 days, AR 120 days, ND 39 weeks
  (about 9 months), GA rest of the month plus 3 more months,
  SC rest of the policy month plus 6 more months.
- Statute texts for AR, CO, GA, MS, WY were verified on Justia
  mirrors of the official codes (official legislature viewers did
  not surface in search); the citations themselves are the official
  code sections.
- The only phone number printed anywhere is the already-verified
  federal EBSA benefits-advisor line 1-866-444-3272 (dol.gov, from
  Topic #87). No other phone numbers in the dataset; none printed.
"""
import html as htmlmod
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "hidden_files" / "topic-research" / "cobra-health-coverage-after-job-loss" / "all-states.json"
STATES = ROOT / "states"
INDEX = ROOT / "index.html"
ABOUT = ROOT / "about.html"
SEARCH_INDEX = ROOT / "assets" / "search-index.json"
THUMB = ROOT / "assets" / "img" / "topics" / "thumbs" / "legal-buffet-cobra-health-coverage.jpg"

SLUG = "cobra-keeping-health-coverage-after-a-job-loss"
TITLE = "COBRA — Keeping Health Coverage After a Job Loss"
PREV_SLUG = "protecting-kids-online"
AFTER_SLUG = "if-ice-comes-to-your-door"

BURIED_H3 = "<h3>Lost the job? COBRA lets you keep the health plan — at a price</h3>"
BURIED_DOTHIS = "<p><strong>Do this now:</strong> when the COBRA election notice arrives"

# Durations the statute states as something other than whole months.
DURATION_OVERRIDES = {
    "oklahoma": "at least 63 days",
    "arkansas": "120 days",
    "north-dakota": "39 weeks (about 9 months)",
    "georgia": "the rest of the month your coverage ends, plus 3 more months",
    "south-carolina": "through the rest of the policy month, plus 6 more months",
}


def esc(s):
    return htmlmod.escape(s or "", quote=True)


def cap(s):
    """Capitalize the first letter of a data sentence for mid-text use."""
    s = (s or "").strip()
    return s[:1].upper() + s[1:] if s else s


def duration_text(slug, months):
    if slug in DURATION_OVERRIDES:
        return DURATION_OVERRIDES[slug]
    return f"up to {months} months"


def mini_cobra_card(state, e):
    mc = e["mini_cobra"]
    parts = []
    parts.append('<div class="card">')
    parts.append(f"<h3>What {esc(state)} adds: the state mini-COBRA law</h3>")
    if mc.get("exists") is True:
        threshold = (mc.get("employer_threshold") or "").strip()
        if threshold.lower().startswith("no "):
            parts.append(f"<p>The law has {esc(threshold)}.</p>")
        else:
            parts.append(f"<p>It applies to {esc(threshold)}.</p>")
        parts.append(
            f"<p><strong>{esc(state)}'s mini-COBRA law is "
            f"{esc(mc['statute'])}.</strong> It covers "
            f"{esc(mc['who_covered'])}. It lasts "
            f"{esc(duration_text(e['state_slug'], mc['duration_months']))}. "
            f"{esc(cap(mc.get('key_differences') or ''))}</p>"
        )
    else:
        kd = (mc.get("key_differences") or "").strip()
        # AL/AK repeat the bold sentence verbatim; drop the duplicate.
        kd_text = ""
        if kd and not kd.startswith("Only federal COBRA applies"):
            kd_text = f" {esc(cap(kd))}"
        parts.append(
            f"<p><strong>{esc(state)} has no general state continuation "
            f"law for small employers.</strong>{kd_text} That means if "
            f"your employer had fewer than 20 employees, federal COBRA "
            f"does not apply to you, and there is no state version to "
            f"fall back on — the Marketplace is your main route to "
            f"coverage.</p>"
        )
    parts.append("</div>")
    return "\n".join(parts)


def section_html(state, slug, e):
    parts = []
    parts.append('<section class="block" style="padding-block:0 2.5rem">')
    parts.append(
        f'<h2 id="{SLUG}-in-{slug}">COBRA — keeping health coverage '
        f"after a job loss in {esc(state)}</h2>"
    )
    parts.append(
        "<p>You lose your job — or your hours get cut — and the health "
        "plan goes with it. COBRA is the federal law that lets you keep "
        "that same plan for a while, if you pay the full premium "
        "yourself. The catch is the clock: you have 60 days to say yes, "
        "and the bill can be several times what came out of your "
        "paycheck. This section explains federal COBRA, what "
        f"{esc(state)} adds for smaller employers, and the Marketplace "
        "comparison that matters before you pay. This is general "
        "information, not legal advice.</p>"
    )
    # --- Card 1: what COBRA is ---
    parts.append('<div class="card">')
    parts.append("<h3>What COBRA is</h3>")
    parts.append(
        "<p><strong>COBRA is a federal law that lets you keep your "
        "employer's group health plan after the job ends or your hours "
        "are cut</strong> (termination for gross misconduct is the "
        "exception). It generally covers employers with 20 or more "
        "employees. You keep the same plan and the same doctors — what "
        "changes is who pays the premium. It also covers your spouse and "
        "dependent children, and it applies after other qualifying "
        "events too: divorce, the death of the covered employee, "
        "becoming entitled to Medicare, or a child losing dependent "
        "status.</p>"
    )
    parts.append("</div>")
    # --- Card 2: the clock ---
    parts.append('<div class="card">')
    parts.append("<h3>The clock: 60 days to decide, 45 days to pay, and how long it lasts</h3>")
    parts.append(
        "<p><strong>You get at least 60 days from the date your election "
        "notice is provided to say yes</strong> (29 U.S.C. § 1162). If "
        "you elect and pay, coverage is retroactive — it backdates to "
        "the day your group coverage ended, so there is no gap — and you "
        "get at least 45 days after electing to make the first payment. "
        "Let the election window close and the right is gone for good.</p>"
        "<p><strong>For job loss or reduced hours, federal COBRA lasts up "
        "to 18 months.</strong> For some family events — the employee's "
        "death, divorce, or becoming entitled to Medicare — a spouse or "
        "child can continue for up to 36 months. A disability "
        "determination can extend the 18 months by 11 more months, to 29 "
        "months, at up to 150% of the premium.</p>"
    )
    parts.append("</div>")
    # --- Card 3: the cost ---
    parts.append('<div class="card">')
    parts.append("<h3>The real cost: up to 102% of the premium</h3>")
    parts.append(
        "<p>While you worked there, your employer probably paid most of "
        "the premium. On COBRA, the plan can charge you the entire "
        "premium — both shares — plus up to 2% for administration: "
        "<strong>up to 102% of the plan's cost</strong>. The sticker "
        "shock is normal, and it is why the Marketplace comparison below "
        "matters.</p>"
    )
    parts.append("</div>")
    # --- Card 4: state mini-COBRA ---
    parts.append(mini_cobra_card(state, e))
    # --- Card 5: Marketplace + Medicaid ---
    parts.append('<div class="card">')
    parts.append("<h3>Compare before you pay: the Marketplace and Medicaid</h3>")
    parts.append(
        "<p><strong>Losing job-based coverage also opens a 60-day Special "
        "Enrollment Period</strong> on the Marketplace — "
        f'<a href="{esc(e["marketplace"]["exchange_url"])}" target="_blank" '
        f'rel="noopener">{esc(e["marketplace"]["exchange_name"])}</a>. '
        "With income down, premium tax credits often make a Marketplace "
        "plan far cheaper than COBRA, so price both before your COBRA "
        "window closes. One caution: dropping COBRA early, before it runs "
        "out, usually does not open a new Marketplace window. If your "
        "income dropped a lot, also check "
        f'<a href="{esc(e["medicaid"]["url"])}" target="_blank" '
        f'rel="noopener">{esc(e["medicaid"]["program_name"])}</a> — you '
        "may qualify for Medicaid now even if you did not before.</p>"
    )
    parts.append("</div>")
    # --- Card 6: what to do right now ---
    parts.append('<div class="card">')
    parts.append("<h3>What to do right now</h3>")
    parts.append(
        "<p><strong>1. Read the election notice the day it arrives.</strong> "
        "It has your deadline and the premium — do not set it aside.</p>"
        "<p><strong>2. Calendar day 60 (the election deadline) and the "
        "first-payment deadline — 45 days after you elect.</strong> "
        "Miss either one and the right is gone for good.</p>"
        "<p><strong>3. Price a Marketplace plan before the window "
        "closes.</strong> With income down, tax credits often beat the "
        "COBRA premium — but you have to compare while both doors are "
        "still open.</p>"
        "<p><strong>4. If your employer had fewer than 20 employees, "
        "check the state deadline in the card above.</strong> In some "
        "states it is as short as 10 days — much shorter than the "
        "federal 60.</p>"
        "<p><strong>5. Elect in writing and pay the first premium on "
        "time.</strong> Keep a copy of the election and proof of "
        "payment.</p>"
        "<p><strong>6. Questions about COBRA itself?</strong> The U.S. "
        "Department of Labor's benefits advisors answer free at "
        "1-866-444-3272.</p>"
    )
    parts.append("</div>")
    # --- Card 7: free help ---
    parts.append('<div class="card">')
    parts.append("<h3>Where to get free help</h3>")
    parts.append(
        "<p><strong>Where to get free help:</strong> "
        f'<a href="{esc(e["legal_aid"]["url"])}" target="_blank" rel="noopener">'
        f"{esc(e['legal_aid']['name'])}</a> — the same free legal-aid "
        "resource linked elsewhere on this page. A legal-aid lawyer can "
        "help if your employer or plan says you do not qualify, if the "
        "election notice never arrived, or if the premium they are "
        "charging looks wrong.</p>"
    )
    parts.append("</div>")
    # --- State-specific note ---
    if (e.get("state_wrinkle") or "").strip():
        parts.append(
            f"<p><strong>A note for {esc(state)}:</strong> "
            f"{esc(cap(e['state_wrinkle']))}</p>"
        )
    # --- Do this now + sources ---
    parts.append(
        "<p><strong>Okay, so what do I do?</strong> (1) Read the election "
        "notice and calendar day 60. (2) Price a Marketplace plan before "
        "the window closes. (3) If your employer had fewer than 20 "
        "employees, check "
        f"{esc(state)}'s mini-COBRA deadline above — some are as short as "
        "10 days. (4) Elect in writing and pay the first premium on time. "
        "(5) Get free legal help if the plan says you do not qualify.</p>"
    )
    parts.append(
        "<p><em>Sources: the federal COBRA statute (29 U.S.C. "
        "§§ 1161–1168), the U.S. Department of Labor's COBRA guidance, "
        "and each state's continuation statute or insurance-department "
        "guidance, checked November 29, 2026. Deadlines and durations "
        "change — confirm the current law on the state's own statute "
        "page before you act. This is general information, not legal "
        "advice.</em></p>"
    )
    parts.append("</section>")
    return "\n".join(parts) + "\n"


def pointer_html(state, slug):
    return (
        f"<p><strong>COBRA: keeping your health coverage after a job "
        f"loss.</strong> COBRA has its own section on this page now — "
        f'<a href="#{SLUG}-in-{slug}">COBRA — keeping health coverage '
        f"after a job loss in {esc(state)}</a> — with what federal COBRA "
        f"covers, the 60-day deadline, what it costs, {esc(state)}'s "
        f"mini-COBRA law, and the Marketplace comparison.</p>"
    )


def build_state_pages(data):
    for e in data:
        state = e["state"]
        slug = e["state_slug"]
        path = STATES / f"{slug}.html"
        text = path.read_text()
        before = text
        anchor = f'id="{SLUG}-in-{slug}"'
        assert anchor not in text, f"{slug}: anchor already present"
        # --- pointer-replace the buried block in Workplace Rights ---
        h3 = text.find(BURIED_H3)
        assert h3 != -1, f"{slug}: buried h3 not found"
        dothis = text.find(BURIED_DOTHIS, h3)
        assert dothis != -1, f"{slug}: buried Do-this-now paragraph not found"
        dothis_end = text.find("</p>", dothis)
        assert dothis_end != -1, f"{slug}: buried Do-this-now close not found"
        dothis_end += len("</p>")
        buried = text[h3:dothis_end]
        buried_divs = buried.count("<div")
        assert buried_divs in (7, 8), f"{slug}: buried block div count {buried_divs}"
        assert buried.count("</div>") == buried_divs, f"{slug}: buried block div close count"
        assert "resource-grid" in buried, f"{slug}: buried block has no resource-grid"
        text = text[:h3] + pointer_html(state, slug) + text[dothis_end:]
        assert text.count(pointer_html(state, slug)) == 1, f"{slug}: pointer count"
        assert BURIED_H3 not in text, f"{slug}: buried h3 still present"
        assert "when the COBRA election notice arrives" not in text, f"{slug}: buried dothis still present"
        # --- insert new section before Protecting Kids Online ---
        h2 = text.find(f'<h2 id="{PREV_SLUG}-in-{slug}">')
        assert h2 != -1, f"{slug}: {PREV_SLUG} h2 not found"
        sec_start = text.rfind("<section", 0, h2)
        assert sec_start != -1, f"{slug}: section start not found"
        new_section = section_html(state, slug, e)
        text = text[:sec_start] + new_section + "\n" + text[sec_start:]
        # --- contents <li> before protecting-kids-online <li> ---
        li_pat = re.compile(
            r'(^[ \t]*<li><a href="#' + re.escape(PREV_SLUG) + r'-in-'
            + re.escape(slug)
            + r'">.*$)',
            re.M,
        )
        m = li_pat.search(text)
        assert m, f"{slug}: {PREV_SLUG} contents <li> not found"
        indent = m.group(1)[: len(m.group(1)) - len(m.group(1).lstrip())]
        new_li = (
            f'{indent}<li><a href="#{SLUG}-in-{slug}">'
            f"COBRA — keeping health coverage after a job loss in {state}</a></li>\n"
        )
        text = text[: m.start()] + new_li + text[m.start():]
        # --- assertions ---
        assert text.count(f'id="{SLUG}-in-{slug}"') == 1, f"{slug}: anchor count"
        # buried block removed buried_divs divs, new section adds 7
        # -> net delta is 7 - buried_divs (-1 for 8-div blocks, 0 for 7-div)
        net = 7 - buried_divs
        assert text.count("<div") - before.count("<div") == net, f"{slug}: div open delta {text.count('<div') - before.count('<div')}"
        assert text.count("</div>") - before.count("</div>") == net, f"{slug}: div close delta"
        assert text.count("<div") == text.count("</div>"), f"{slug}: div imbalance"
        h2s = re.findall(r'<h2 id="([^"]+)">', text)
        assert h2s.index(f"{SLUG}-in-{slug}") == h2s.index(f"{PREV_SLUG}-in-{slug}") - 1, f"{slug}: h2 order vs prev"
        assert h2s.index(f"{AFTER_SLUG}-in-{slug}") == h2s.index(f"{SLUG}-in-{slug}") - 1, f"{slug}: h2 order vs after"
        assert not re.search(r"\bNone\b", new_section), f"{slug}: leaked None in new section"
        assert "TODO" not in new_section and "FIXME" not in new_section, f"{slug}: leaked marker"
        assert "unverified" not in new_section.lower(), f"{slug}: bare unverified leak"
        assert esc(e["legal_aid"]["url"]) in new_section and esc(e["legal_aid"]["name"]) in new_section, f"{slug}: legal aid link missing"
        assert esc(e["marketplace"]["exchange_name"]) in new_section, f"{slug}: marketplace name missing"
        assert esc(e["medicaid"]["program_name"]) in new_section, f"{slug}: medicaid name missing"
        assert new_section.count("1-866-444-3272") == 1, f"{slug}: EBSA number count"
        mc = e["mini_cobra"]
        if mc.get("exists") is True:
            assert esc(mc["statute"]) in new_section, f"{slug}: mini-COBRA statute missing"
        else:
            assert "has no general state continuation law" in new_section, f"{slug}: no-law branch missing"
        assert f'href="#{SLUG}-in-{slug}"' in text, f"{slug}: contents anchor missing"
        path.write_text(text)
        print(f"  {slug}: buried block pointer-replaced; section + contents entry inserted")


def build_index():
    text = INDEX.read_text()
    helper_part = text.split("helper-topic")[1].split("</select>")[0]
    assert SLUG not in helper_part, "index already has helper option"
    assert f'data-topic="{SLUG}"' not in text, "index already has card"
    m = re.search(
        r'<option value="if-ice-comes-to-your-door" data-anchor="if-ice-comes-to-your-door">.*?</option>',
        text,
        re.S,
    )
    assert m, "if-ice-comes-to-your-door helper option not found"
    opt_old = m.group(0)
    opt_new = (
        opt_old
        + '\n<option value="cobra-keeping-health-coverage-after-a-job-loss" data-anchor="cobra-keeping-health-coverage-after-a-job-loss">'
        "COBRA — keeping health coverage after a job loss: federal COBRA and your state's mini-COBRA, the 60-day election deadline, what it costs, and the Marketplace comparison, state by state"
        "</option>"
    )
    text = text.replace(opt_old, opt_new, 1)
    card_anchor = 'data-topic="if-ice-comes-to-your-door"'
    idx = text.find(card_anchor)
    assert idx != -1, "if-ice-comes-to-your-door card not found"
    card_end = text.find("</a>", idx)
    assert card_end != -1
    card_end += len("</a>")
    card = """
        <a class="topic-card" href="#helper" data-topic="cobra-keeping-health-coverage-after-a-job-loss">
          <span class="topic-img"><img src="assets/img/topics/thumbs/legal-buffet-cobra-health-coverage.jpg" alt="COBRA — Keeping Health Coverage After a Job Loss" loading="lazy"></span>
          <h3>COBRA — Keeping Health Coverage After a Job Loss</h3>
          <p>Lost your job and your health plan with it? Federal COBRA lets you keep the same plan if you pay the full premium — and your state may have its own version for smaller employers. The 60-day deadline, what it costs, and the Marketplace comparison, state by state.</p>
          <span class="go">Learn more about COBRA &rarr;</span>
        </a>"""
    text = text[:card_end] + card + text[card_end:]
    assert "Show all 118 topics" in text, "show-all label not found"
    text = text.replace("Show all 118 topics", "Show all 119 topics", 1)
    show_pos = text.find("Show all 119 topics")
    assert show_pos != -1
    badge = '<span class="count-badge">118 topics</span>'
    badge_pos = text.find(badge, show_pos)
    assert badge_pos != -1, "main-grid badge not found after show-label"
    text = text[:badge_pos] + badge.replace("118 topics", "119 topics") + text[badge_pos + len(badge):]
    assert text.count('<span class="count-badge">42 topics</span>') == 1, "hero badge disturbed"
    INDEX.write_text(text)
    print("  index.html: helper option + card + counts 118->119")


def build_about():
    text = ABOUT.read_text()
    assert text.count("118 legal topics") == 1, "about count not found"
    ABOUT.write_text(text.replace("118 legal topics", "119 legal topics", 1))
    print("  about.html: 118 -> 119")


def state_index_t(state, slug, e):
    mc = e["mini_cobra"]
    bits = [
        "cobra mini-cobra continuation coverage health insurance job loss laid off fired elect 60 days premium marketplace special enrollment medicaid",
        f"COBRA — keeping health coverage after a job loss in {state}",
        "federal COBRA 20 or more employees 60-day election 45-day first payment 18 months 29 months disability 36 months 102 percent premium",
        f"mini-cobra {mc.get('statute', '')} {mc.get('employer_threshold', '')} {mc.get('who_covered', '')} {mc.get('key_differences', '')}",
        f"{e['marketplace']['exchange_name']} {e['medicaid']['program_name']}",
        f"{e.get('state_wrinkle', '')}",
        f"{e['legal_aid']['name']}",
        "read election notice calendar day 60 price marketplace elect in writing pay first premium on time",
    ]
    return " — ".join(b.strip() for b in bits if b and b.strip())


def build_search_index(data):
    idx = json.loads(SEARCH_INDEX.read_text())
    assert len(idx) == 12286, f"unexpected index size {len(idx)}"
    assert not any(e.get("a", "").startswith(f"{SLUG}-in-") for e in idx)
    # Remove the 50 stale COBRA entries that represented the buried
    # block ("COBRA & Keeping Health Coverage in <State>" pointing at the
    # workplace-rights anchor). The block no longer exists as content —
    # only the pointer paragraph remains — and the stale entries would
    # outrank the new dedicated section for "cobra" (their h contains
    # the query words). The new section entries below replace them.
    stale = [e for e in idx
             if e.get("a", "").startswith("workplace-rights-in-")
             and (e.get("h", "").startswith("COBRA & Keeping Health Coverage"))]
    assert len(stale) == 50, f"unexpected stale entry count {len(stale)}"
    idx = [e for e in idx if e not in stale]
    assert len(idx) == 12236, f"unexpected index size after stale removal {len(idx)}"
    for e in data:
        state = e["state"]
        slug = e["state_slug"]
        idx.append(
            {
                "p": f"{state} Legal Resources \u2014 The Legal Buffet",
                "u": f"states/{slug}.html",
                "a": f"{SLUG}-in-{slug}",
                "h": f"COBRA — keeping health coverage after a job loss in {state}",
                "t": state_index_t(state, slug, e),
            }
        )
    idx.append(
        {
            "p": "The Legal Buffet \u2014 Free Legal Resources for Every State",
            "u": "index.html",
            "a": "helper",
            "h": "COBRA — Keeping Health Coverage After a Job Loss",
            "t": (
                "cobra mini-cobra COBRA — Keeping Health Coverage After a Job Loss? "
                "Lost your job and your health plan with it? Federal COBRA lets you keep the same plan "
                "if you pay the full premium — and your state may have its own version for smaller "
                "employers. The 60-day election deadline, what it costs, and the Marketplace comparison, "
                "state by state. "
                "cobra continuation coverage health insurance job loss laid off fired elect 60 days "
                "premium marketplace special enrollment medicaid mini-cobra 18 months 102 percent."
            ),
        }
    )
    assert len(idx) == 12287, f"unexpected new index size {len(idx)}"
    for e in idx[-51:]:
        assert set(e.keys()) == {"p", "u", "a", "h", "t"}, e
        assert "cobra" in (e["h"] + " " + e["t"]).lower(), "new entry lacks cobra token"
    SEARCH_INDEX.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    print(f"  search-index.json: 12286 -> {len(idx)} (+51 new, -50 stale)")


def main():
    d = json.loads(DATA.read_text())
    assert isinstance(d, list) and len(d) == 50, len(d)
    slugs = [e["state_slug"] for e in d]
    assert len(set(slugs)) == 50, "duplicate slugs"
    assert THUMB.exists(), "thumbnail missing"
    phone_re = re.compile(
        r"\(\d{3}\)\s*\d{3}[-.]\d{4}|\b\d{3}[-.]\d{3}[-.]\d{4}\b|"
        r"1-800-\d{3}-\d{4}|1-866-\d{3}-\d{4}|1-888-\d{3}-\d{4}|1-855-\d{3}-\d{4}|"
        r"877-\d{3}-\d{4}|800-\d{3}-\d{4}|844-\d{3}-\d{4}|866-\d{3}-\d{4}|855-\d{3}-\d{4}|"
        r"1-877-\d{3}-\d{4}|1-833-[A-Z0-9]{7}"
    )
    for e in d:
        for f in ["state", "state_slug", "mini_cobra", "marketplace", "medicaid", "legal_aid"]:
            assert f in e, f"{e.get('state')}: missing {f}"
        mc = e["mini_cobra"]
        assert "exists" in mc and "statute" in mc and "verified" in mc, f"{e['state']}: mini_cobra incomplete"
        assert mc["verified"] is True, f"{e['state']}: mini_cobra not verified"
        if mc["exists"] is True:
            assert mc["statute"] and mc["duration_months"], f"{e['state']}: mini-cobra law missing statute/duration"
        blob = json.dumps(e, default=str)
        assert not phone_re.search(blob), f"{e['state']}: phone-like string in data"
    print("building state pages (pointer-replace buried block; insert before protecting-kids-online)...")
    build_state_pages(d)
    print("building index/about/search...")
    build_index()
    build_about()
    build_search_index(d)
    print("DONE")


if __name__ == "__main__":
    main()
