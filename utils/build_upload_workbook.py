"""Build the board's upload workbook (Snippets and Families sheets) from the project's sources.

Decisions taken from each source:
  --review     Stage_3_Adjudicated_Review.xlsx, sheet Review. Codes, side and stance come from the
               human columns only (Kwame's and Malak's decisions). The choice column, Proposed New
               Code and any adjudicator columns are ignored. Rows with blank human codes (deleted by
               the reviewer) are dropped.
  --multi      Stage 3 multi party marking - Malak.xlsx, sheet Multi_rows. Supplies the parties of
               multi snippets (pair columns marked discussed, unattributed, other_pair, question). A row
               with nothing marked counts as unattributed (a context card). A question counts as settled
               once its note holds a reply after a blank line.
  --families   NFT_Human_AI_Agreement.xlsx, sheet "Families and codes". Only the family-to-code
               mapping is taken from it (rows whose Level is "Value family").
  --recode     Optional. No family recoding.xlsx, the team's recoding of snippets that reached no family.
               Sheet Recoding, column proposed_additional_codes: the codes to add, appended to the snippet's
               open codes. A snippet listed there with no code, or with decision "Exclude", is dropped from
               the upload (agreed 4 December 2026). Sheet New codes maps a new code to a family when its
               family column is filled.
  --codebook   NFT_Valuation_Proposed_Axial_Codebook.md. Supplies each family's description, and the
               rule (agreed by the team) that a NEW: proposal naming hedging or a safe haven counts
               under Financial value. Standalone diversification proposals keep their own label.

Output: one .xlsx with sheets Snippets, Families, Notes and To check (spec Section 3). Families in the
families column are separated by semicolons, because family names contain commas. No quotation or other
data is stored in this script.

Example
  python3 -I utils/build_upload_workbook.py --review Stage_3_Adjudicated_Review.xlsx \
      --multi "Stage 3 multi party marking - Malak.xlsx" --families NFT_Human_AI_Agreement.xlsx \
      --codebook NFT_Valuation_Proposed_Axial_Codebook.md --out board_upload.xlsx
"""
import argparse, os, re, sys
from collections import Counter
import pandas as pd

SIDE_TO_PARTY = {"buyer": "buyer", "brand_seller": "seller", "platform": "platform", "community": "community"}
PAIR_COLS = {"buyer_seller": ("buyer", "seller"), "seller_platform": ("seller", "platform"),
             "buyer_platform": ("buyer", "platform"), "buyer_community": ("buyer", "community"),
             "seller_community": ("seller", "community"), "platform_community": ("platform", "community")}
CROSS_CUTTING = {"B5", "D1", "D2"}
HEDGE = re.compile(r"hedg|safe[\s_-]*haven", re.I)  # NEW: proposals that count under Financial value
HEDGE_FAMILY = "Financial value"
HEDGE_LABEL = "NEW: hedging and safe-haven proposals"


def families_of(code, code_to_fams):
    if code.startswith("NEW") and HEDGE.search(code):
        return [HEDGE_FAMILY]
    return code_to_fams.get(code, [])


def split_codes(s):
    return [t.strip() for t in str(s).split(",") if t.strip()] if pd.notna(s) else []


def load_families(xlsx, codebook_md):
    raw = pd.read_excel(xlsx, "Families and codes", header=None)
    hdr = raw.index[raw.iloc[:, 0].astype(str).str.strip() == "Level"][0]
    t = pd.read_excel(xlsx, "Families and codes", header=hdr)
    t = t[t["Level"].astype(str).str.strip() == "Value family"]
    code_to_fams, fam_codes = {}, {}
    for _, r in t.iterrows():
        fam = str(r["Family or code"]).strip()
        codes = str(r["Constituent codes"]).split()
        fam_codes[fam] = codes
        for c in codes:
            code_to_fams.setdefault(c, []).append(fam)
    # descriptions and order from the axial codebook's family table
    desc, order = {}, []
    for line in open(codebook_md, encoding="utf-8"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 3 and cells[0] in fam_codes:
            desc[cells[0]] = cells[2]
            order.append(cells[0])
    order += [f for f in fam_codes if f not in order]
    return code_to_fams, fam_codes, desc, order


def parties_for(side, marking):
    if side in SIDE_TO_PARTY:
        return [SIDE_TO_PARTY[side]], False, ""
    if side != "multi":
        return [], False, "no side"
    if marking is None:
        return [], False, "multi snippet not in the marking"
    p = []
    for col, pair in PAIR_COLS.items():
        if str(marking.get(col, "")).strip().lower() == "discussed":
            p += pair
    if str(marking.get("unattributed", "")).strip().upper() == "Y":
        p.append("unattributed")
    other = marking.get("other_pair")
    if pd.notna(other) and str(other).strip():
        # "seller and regulator" -> seller, regulator; "buyer/platform" -> buyer, platform
        p += [x.strip() for x in re.split(r"\band\b|/", str(other)) if x.strip()]
    # a question is settled once the note carries a reply after a blank line ("for kwame: ...\n\n> answer")
    note = str(marking.get("note", "")) if pd.notna(marking.get("note")) else ""
    q = str(marking.get("question", "")).strip().upper() == "Y" and not note.partition("\n\n")[2].strip()
    seen = []
    for x in p:
        if x not in seen:
            seen.append(x)
    if not seen:
        # the final marking leaves these blank on purpose: no party is named, so they serve as context
        seen = ["unattributed"]
    return seen, q, "flagged as a question with no reply yet" if q else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--review", required=True)
    ap.add_argument("--multi", required=True)
    ap.add_argument("--families", required=True)
    ap.add_argument("--codebook", required=True)
    ap.add_argument("--recode")
    ap.add_argument("--out", required=True)
    ap.add_argument("--force", action="store_true",
                    help="overwrite --out if it exists (it may hold parties marked by hand)")
    a = ap.parse_args()
    if os.path.exists(a.out) and not a.force:
        sys.exit(f"{a.out} exists and may hold hand-marked parties; choose another --out, or pass --force")

    code_to_fams, fam_codes, desc, order = load_families(a.families, a.codebook)
    rv = pd.read_excel(a.review, "Review")
    mk = pd.read_excel(a.multi, "Multi_rows")
    marks = {(r["paper"], r["highlight_id"]): r for _, r in mk.iterrows()}

    added, recode_log, dropped = {}, [], {}
    if a.recode:
        nc = pd.read_excel(a.recode, "New codes").fillna("")
        for _, r in nc.iterrows():
            code, fam = str(r["code"]).strip(), str(r["family"]).strip()
            if fam and fam not in fam_codes:
                sys.exit(f"New codes sheet: family '{fam}' for {code} is not one of the families")
            if fam:
                code_to_fams.setdefault(code, []).append(fam)
                fam_codes[fam] = fam_codes[fam] + [code]
        rc = pd.read_excel(a.recode, "Recoding", dtype=str).fillna("")
        col = "proposed_additional_codes" if "proposed_additional_codes" in rc else "proposed_codes"
        for _, r in rc.iterrows():
            add = split_codes(r[col])
            excluded = str(r.get("decision", "")).strip().lower() == "exclude"
            added[r["snippet_id"]] = [] if excluded else add
            if excluded or not add:
                dropped[r["snippet_id"]] = "excluded" if excluded else "no code added"

    rows, issues = [], []
    kept = rv[rv["human"].notna() & (rv["human"].astype(str).str.strip() != "")]
    for _, r in kept.iterrows():
        key = (r["paper"], r["highlight_id"])
        codes = split_codes(r["human"])
        sid = f"{r['paper']}|{r['highlight_id']}"
        if sid in added:
            before = list(codes)
            codes += [c for c in added.pop(sid) if c not in codes]
            recode_log.append({"snippet_id": sid, "codes_before": ", ".join(before),
                               "codes_added": ", ".join(c for c in codes if c not in before),
                               "outcome": f"dropped ({dropped[sid]})" if sid in dropped else "recoded"})
            if sid in dropped:
                continue
        fams = []
        for c in codes:
            for f in families_of(c, code_to_fams):
                if f not in fams:
                    fams.append(f)
        side = r["human_stakeholder_side"] if pd.notna(r["human_stakeholder_side"]) else ""
        parties, q, problem = parties_for(side, marks.get(key))
        if problem:
            mrow = marks.get(key)
            note = mrow.get("note") if mrow is not None else None
            issues.append({
                "snippet_id": sid,
                "marking_row_no": int(mrow["row_no"]) if mrow is not None and pd.notna(mrow.get("row_no")) else "",
                "coder": r["coder"],
                "problem": problem,
                "parties_now": ", ".join(parties),
                "malak_note": note if pd.notna(note) else "",
            })
        rows.append({
            "snippet_id": sid,
            "reference": r["paper"],
            "snippet": r["Snippet"],
            "open_codes": ", ".join(codes),
            "families": "; ".join(sorted(fams, key=order.index)),  # names contain commas
            "parties": ", ".join(parties),
            "stance": r["human_stance"] if pd.notna(r["human_stance"]) else "",
            "coder": r["coder"],
            "pair_question": "Y" if q else "",
        })
    snip = pd.DataFrame(rows)
    for sid in added:
        issues.append({"snippet_id": sid, "marking_row_no": "", "coder": "", "parties_now": "", "malak_note": "",
                       "problem": "in the recoding workbook but not among the snippets"})
    recoded = pd.DataFrame(recode_log, columns=["snippet_id", "codes_before", "codes_added", "outcome"])
    recoded["families_now"] = recoded.snippet_id.map(dict(zip(snip.snippet_id, snip.families)))
    if snip.snippet_id.duplicated().any():
        sys.exit("duplicate snippet_id: " + ", ".join(snip.snippet_id[snip.snippet_id.duplicated()]))

    if HEDGE_FAMILY in fam_codes:
        fam_codes[HEDGE_FAMILY] = fam_codes[HEDGE_FAMILY] + [HEDGE_LABEL]
    fam_df = pd.DataFrame([{"family": f, "description": desc.get(f, ""), "codes": ", ".join(fam_codes[f]),
                            "grid_row": i // 4 + 1, "grid_col": i % 4 + 1} for i, f in enumerate(order)])

    # counts for the Notes sheet: one card per family per buyer/seller party, one context card otherwise
    cards = Counter()
    core_snips = 0
    for _, s in snip.iterrows():
        ps = [p.strip() for p in s.parties.split(",") if p.strip()]
        sides = [p for p in ("buyer", "seller") if p in ps] or ["context"]
        core_snips += sides != ["context"]
        for f in ([x.strip() for x in s.families.split(";") if x.strip()] or ["No family"]):
            for sd in sides:
                cards[(f, sd)] += 1
    unmapped = Counter(c for cs in snip.open_codes for c in split_codes(cs)
                       if not families_of(c, code_to_fams) and c not in CROSS_CUTTING)
    no_fam = snip[snip.families == ""]
    cross_only = no_fam[no_fam.open_codes.map(lambda cs: all(c in CROSS_CUTTING for c in split_codes(cs)))]

    notes = [
        ("Built", pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M UTC")),
        ("Review source", f"{a.review} (Review sheet): human columns only; choice, Proposed New Code and adjudicator columns ignored"),
        ("Party source", f"{a.multi} (Multi_rows sheet)"),
        ("Family mapping", f"{a.families} (Families and codes sheet, Value family rows)"),
        ("Family descriptions", a.codebook),
        ("Recoding", f"{a.recode}: {len(recoded)} snippets reviewed, {int((recoded.outcome == 'recoded').sum())} given codes, "
                     f"{int(recoded.outcome.str.startswith('dropped').sum())} dropped (Recoded sheet)" if a.recode else "none"),
        ("Snippets", len(snip)),
        ("Snippets with a buyer or seller party (core)", core_snips),
        ("Snippets with both buyer and seller (two cards per family)", int(snip.parties.map(lambda p: "buyer" in p.split(", ") and "seller" in p.split(", ")).sum())),
        ("Snippets in more than one family", int((snip.families.str.count(";") >= 1).sum())),
        ("Snippets with no family", len(no_fam)),
        ("  of which only cross-cutting codes (B5, D1, D2)", len(cross_only)),
        ("Cards in total", sum(cards.values())),
    ]
    for f in order + ["No family"]:
        notes.append((f"Cards in {f}", f"buyer {cards[(f, 'buyer')]}, seller {cards[(f, 'seller')]}, context {cards[(f, 'context')]}"))
    notes.append(("Codes in no family (not cross-cutting)", "; ".join(f"{c} ({n})" for c, n in unmapped.most_common())))
    notes.append(("Rows to check", f"{len(issues)}: see the To check sheet. Record any decision in the marking workbook's "
                  "Multi_rows sheet (row_no given), then rebuild"))
    notes_df = pd.DataFrame(notes, columns=["item", "value"])
    check_df = pd.DataFrame(issues, columns=["snippet_id", "marking_row_no", "coder", "problem", "parties_now", "malak_note"])
    check_df = check_df.sort_values(["marking_row_no", "snippet_id"], key=lambda c: c.astype(str).str.zfill(6))

    with pd.ExcelWriter(a.out, engine="openpyxl") as w:
        snip.to_excel(w, sheet_name="Snippets", index=False)
        fam_df.to_excel(w, sheet_name="Families", index=False)
        notes_df.to_excel(w, sheet_name="Notes", index=False)
        check_df.to_excel(w, sheet_name="To check", index=False)
        if a.recode:
            recoded.to_excel(w, sheet_name="Recoded", index=False)
        for name, widths in {"Snippets": [42, 36, 80, 22, 40, 24, 11, 8, 8],
                             "Families": [34, 90, 22, 9, 9], "Notes": [52, 110], "To check": [70, 14, 9, 48, 28, 90],
                             **({"Recoded": [70, 24, 30, 26, 50]} if a.recode else {})}.items():
            ws = w.sheets[name]
            ws.freeze_panes = "A2"
            for i, wd in enumerate(widths):
                ws.column_dimensions[chr(65 + i)].width = wd
    print(notes_df.to_string(index=False, max_colwidth=120))


if __name__ == "__main__":
    main()
