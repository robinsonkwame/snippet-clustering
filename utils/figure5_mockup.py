"""Illustrative Figure 5, drawn as a sticky-note canvas (Mural-like): the board as a grid of family areas. Each family holds interpretations, the
lowest level: separate, non-overlapping boxes of side-coloured cards with a co-value summary and the four
service-dominant fields. Titles, field text and card counts are invented placeholders; no snippet data is used.

  python3 -I utils/figure5_mockup.py --out figures/figure5_board_mockup
"""
import argparse
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

BUYER, SELLER, CTX = "#257de0", "#f47230", "#9a9a9a"        # validated categorical slots 1 and 2
TINT = {"B": "#e3eefb", "S": "#fde9df", "X": "#eeeeee"}
STRIPE = {"B": BUYER, "S": SELLER, "X": CTX}
INK, INK2, LINE, SURF = "#191919", "#666666", "#c9c9c9", "#ffffff"

FIELDS = ("Co-value summary", "Resources", "Co-creation", "Integration", "Value-in-context")
# (family, codes, [(title, buyer, seller, context, [field texts in FIELDS order]), ...])
# An interpretation is shown only with >= 1 buyer and >= 1 seller card. Every field is optional on the board.
CELLS = [
    ("Practical use and access", "A1 · B1 · G4", [
        ("Access as an ongoing service", 3, 2, 1, [
            "Holder access gives the brand a continuing channel", "Seller: events, perks. Buyer: time, wallet",
            "Redemption at events and stores", "Holders build access into routines", "Lasts only while the perks keep running"]),
        ("Utility bundled with goods", 2, 2, 0, [
            "Bundles pair a digital token with a physical good", "Seller: product line. Buyer: purchase",
            "Unboxing and redemption", "Buyers carry the token across stores, apps", "Depends on retail reach and timing"])]),
    ("Quality and aesthetics", "A2 · A6", [
        ("Craft recognized in trade", 2, 1, 0, [
            "Collectors' admiration lifts the creator's standing", "Seller: artistic skill. Buyer: taste",
            "Showcases and collector commentary", "Buyers display works in galleries, avatars", "Judged against art-world conventions"])]),
    ("Experience, emotion, and learning", "A5 · B3 · B4", [
        ("Fandom moments", 3, 2, 1, [
            "Fans' attachment sustains the league's storylines", "Seller: licensed moments. Buyer: fandom",
            "Live games prompt collecting", "Fans tie moments to their own memories", "Rises and falls with the season"])]),
    ("Identity and social standing", "A3 · A4 · C1 · C2 · F1", [
        ("Brand marks as signals", 3, 1, 0, [
            "Holders' display extends the brand's reach", "Seller: brand equity. Buyer: social reach",
            "Profile pictures shown in social feeds", "Holders build the token into online identity", "Signal holds within crypto subcultures"])]),
    ("Belonging and community", "B2 · E1 · E2", [
        ("Holder communities", 2, 2, 2, [
            "Members' activity keeps the project alive", "Seller: roadmap, Discord. Buyer: time",
            "Community events and votes", "Members fold the project into social life", "Fades if the roadmap stalls"])]),
    ("Rarity and provenance", "G1 · G2", [
        ("Verified authorship", 3, 2, 0, [
            "On-chain records protect creator and holder", "Seller: signed mint. Buyer: due diligence",
            "Each transfer extends the record", "Marketplaces display the provenance trail", "Matters most where forgeries circulate"]),
        ("Engineered scarcity", 3, 2, 1, [
            "Capped supply lets creators price, collectors rank", "Seller: mint design. Buyer: trait knowledge",
            "Mint events and trait reveals", "Collectors compare with rarity tools", "Counts only while demand lasts"])]),
    ("Financial value", "G3 · G5 · hedging", [
        ("Royalties as shared upside", 2, 2, 1, [
            "Royalties tie creator income to holders' resales", "Seller: contract, brand. Buyer: capital",
            "Each secondary-market trade", "Marketplaces enforce the royalty at sale", "Holds only where marketplaces honour royalties"]),
        ("Price appreciation", 3, 1, 0, [
            "Early buyers' gains draw new demand to the issuer", "Seller: launch timing. Buyer: capital, risk",
            "Primary sale and early resales", "Buyers fold NFTs into wider portfolios", "Rides on crypto market cycles"])]),
    ("No family", "cross-cutting only (B5 · D1 · D2)", []),
]

import math
from matplotlib.transforms import Affine2D

CW, GX, GY, X0, Y0 = 37.5, 2.6, 4.2, 3.0, 13.0
HEAD, IH, IGAP = 15.0, 19.6, 1.8                          # area header + loose band, interpretation, gap
CH = HEAD + 2 * (IH + IGAP) + 0.4
SW = 4.4                                                  # sticky note size
STICKY = {"B": "#cfe2fb", "S": "#fdd9c4", "X": "#e4e4e4"}
CANVAS, AREA = "#f1f0ec", "#ffffff"


def sticky(ax, x, y, side, angle=0.0):
    """A sticky note with faux text lines and a side tag in its corner."""
    tr = Affine2D().rotate_deg_around(x + SW / 2, y + SW / 2, angle) + ax.transData
    ax.add_patch(Rectangle((x + 0.25, y - 0.3), SW, SW, fc="#000000", alpha=0.10, ec="none", zorder=3, transform=tr))
    ax.add_patch(Rectangle((x, y), SW, SW, fc=STICKY[side], ec="none", zorder=4, transform=tr))
    ax.add_patch(Rectangle((x, y + SW - 0.5), SW, 0.5, fc=STRIPE[side], ec="none", zorder=4, transform=tr))
    for k, frac in enumerate((0.78, 0.62, 0.42)):
        ax.add_patch(Rectangle((x + 0.55, y + SW - 1.5 - k * 0.85), (SW - 1.1) * frac, 0.32, fc="#000000", alpha=0.18,
                               ec="none", zorder=5, transform=tr))
    tag = {"B": "B", "S": "S", "X": "ctx"}[side]
    ax.text(x + SW - 0.4, y + 0.5, tag, fontsize=5.2, fontweight="bold", color=INK, ha="right", va="bottom",
            zorder=6, transform=tr)


def sticky_row(ax, x, y, b, s, c, angles=None):
    sides = ["B"] * b + ["S"] * s + ["X"] * c
    for i, sd in enumerate(sides):
        sticky(ax, x + i * (SW + 0.75), y, sd, angles[i % len(angles)] if angles else 0.0)
    return x + len(sides) * (SW + 0.75)


def interpretation(ax, x, top, w, iid, title, b, s, c, texts):
    """The lowest level: a labelled rectangle grouping its stickies, with a text note holding the fields."""
    ax.add_patch(FancyBboxPatch((x, top - IH), w, IH, boxstyle="round,pad=0,rounding_size=0.6",
                                fc="#f7f7f5", ec="#4a4a4a", lw=1.1, zorder=2))
    lab = f"{iid}  {title}"
    ax.text(x + 1.0, top, lab, fontsize=7.8, fontweight="bold", color=SURF, va="center", zorder=7,
            bbox=dict(boxstyle="round,pad=0.32,rounding_size=0.25", fc="#4a4a4a", ec="none"))
    ax.text(x + w - 1.0, top - 1.9, f"B {b} · S {s}" + (f" · ctx {c}" if c else ""), fontsize=6.5, color=INK2,
            ha="right", va="center", zorder=7)
    sticky_row(ax, x + 1.0, top - 7.3, b, s, c)
    # the text note with the fields
    ny, nh = top - 8.3, 10.6
    ax.add_patch(Rectangle((x + 1.25, ny - nh - 0.3), w - 2.0, nh, fc="#000000", alpha=0.08, ec="none", zorder=3))
    ax.add_patch(Rectangle((x + 1.0, ny - nh), w - 2.0, nh, fc=SURF, ec="#d6d6d6", lw=0.6, zorder=4))
    yy = ny - 1.3
    for field, text in zip(FIELDS, texts):
        ax.text(x + 1.8, yy, field, fontsize=6.2, fontweight="bold", color=INK, va="center", zorder=5)
        ax.text(x + 11.0, yy, text, fontsize=6.2, color=INK, va="center", zorder=5)
        yy -= 1.95


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="figures/figure5_board_mockup")
    a = ap.parse_args()
    ymax = Y0 + 2 * CH + GY + 4.5
    fig = plt.figure(figsize=(16.3, (ymax + 1) / 10), facecolor=CANVAS)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 163); ax.set_ylim(-1, ymax); ax.axis("off"); ax.set_aspect("equal")
    gx = [i * 2.5 for i in range(66)]; gy = [j * 2.5 for j in range(int(ymax / 2.5) + 1)]
    ax.scatter([u for u in gx for _ in gy], [v for _ in gx for v in gy], s=0.6, color="#cfcdc6", zorder=0, linewidths=0)
    n = 0
    loose = (-3, 2, -1.5, 3, -2, 1.5)
    for i, (fam, codes, interps) in enumerate(CELLS):
        r, c = divmod(i, 4)
        x, y = X0 + c * (CW + GX), Y0 + (1 - r) * (CH + GY)
        nofam = fam == "No family"
        ax.add_patch(FancyBboxPatch((x, y), CW, CH, boxstyle="round,pad=0,rounding_size=0.8",
                                    fc="#fafafa" if nofam else AREA, ec="#bdbab2", lw=1, zorder=1))
        top = y + CH
        # area label as a tab above the area, codes inside
        ax.text(x + 0.2, top + 1.6, fam, fontsize=10, fontweight="bold", color=INK, va="center", zorder=7,
                bbox=dict(boxstyle="round,pad=0.35,rounding_size=0.3", fc="#e9e6dd", ec="#bdbab2", lw=0.8))
        ax.text(x + 1.4, top - 2.0, codes, fontsize=7.2, color=INK2, va="center", zorder=5)
        # loose stickies not yet in an interpretation
        ax.text(x + 1.4, top - 4.6, "Not yet in an interpretation", fontsize=6.3, color=INK2, va="center", style="italic", zorder=5)
        xe = sticky_row(ax, x + 1.6, top - 11.6, 3, 2, 0, angles=loose)
        ax.text(xe + 0.6, top - 9.4, "+ more", fontsize=6.2, color=INK2, va="center", zorder=5)
        ax.text(xe + 0.6, top - 11.4, "Context ▸", fontsize=6.2, color=INK2, va="center", zorder=5,
                bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.4", fc="#eeeeee", ec=LINE, lw=0.5))
        cy = top - HEAD
        if not interps:
            ax.text(x + CW / 2, cy - 9, "No interpretation yet holds both\na buyer and a seller sticky",
                    ha="center", va="center", fontsize=8, color=INK2, style="italic", zorder=5)
        for title, b, s, cx, texts in interps:
            n += 1
            interpretation(ax, x + 1.2, cy, CW - 2.4, f"I-{n:02d}", title, b, s, cx, texts)
            cy -= IH + IGAP
    # legend
    lx, ly = 4, 8.2
    for side, label in (("B", "Buyer sticky"), ("S", "Seller sticky"), ("X", "Context sticky (neither party)")):
        sticky(ax, lx, ly - 2.2, side); ax.text(lx + SW + 1.0, ly, label, fontsize=8.5, color=INK, va="center"); lx += SW + 3 + len(label) * 1.0
    ax.add_patch(FancyBboxPatch((lx, ly - 2.2), 6, 4.4, boxstyle="round,pad=0,rounding_size=0.5", fc="#f7f7f5", ec="#4a4a4a", lw=1.1))
    ax.text(lx + 0.4, ly + 2.2, "I-01", fontsize=6, fontweight="bold", color=SURF, va="center",
            bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.2", fc="#4a4a4a", ec="none"))
    ax.text(lx + 7.2, ly + 1.1, "Interpretation, the lowest level: a labelled rectangle holding at least one buyer and one seller sticky,",
            fontsize=8.5, color=INK, va="center")
    ax.text(lx + 7.2, ly - 2.0, "and a note with the co-value summary and the four service-dominant fields (each optional). They do not overlap.",
            fontsize=8.5, color=INK, va="center")
    ax.text(81.5, 1.0, "Note. Interpretation titles, field text and sticky counts are illustrative; sticky text is shown as placeholder lines. "
            "A snippet naming both parties gives a buyer and a seller sticky.", fontsize=8, color=INK2, ha="center", style="italic")
    for ext in ("png", "pdf"):
        fig.savefig(f"{a.out}.{ext}", dpi=200, facecolor=CANVAS)
    print("wrote", a.out + ".png/.pdf")


if __name__ == "__main__":
    main()
