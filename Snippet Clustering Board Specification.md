# Value Matrix Board: Specification

Nov 2, 2026 · @Kwame · revised Dec 4, 2026 (family cells, core and context cards, interpretations as the lowest level, sticky-note canvas, two-part delivery)

## Purpose and scope

The board is a shared, infinite canvas in the style of a sticky-note whiteboard such as Mural. It lays the Stage 3 snippets out as a grid of family areas (called cells in the data and exports), one per higher-order family of codes. The rows and columns of the grid are families. The codes a family includes are listed on its area for information only. They decide where cards are placed at import, and do nothing after that. Each card is a sticky note coloured by its side, so buyer and seller stickies can be told apart at a glance inside a family. Stickies from other sides are kept as context. Inside each family the team groups stickies into **interpretations**: labelled rectangles, each holding its stickies and a note on their co-value. Interpretations are the lowest level of the analysis and the only grouping on the board; there are no category piles. The sensitizing codebook frames the analysis, the families group it, and the interpretations refine it, which is the logic of directed content analysis (Hsieh & Shannon 2005). No LLM sorting pass is used.

The board produces the following:

- **Interpretations** inside each family. Each is a labelled rectangle holding at least one buyer and one seller sticky, with a title, a co-value summary (the interaction between buyer and seller that itself leads to value), the four service-dominant dimensions (resources, co-creation, integration, value-in-context), starred exemplars, and a count of its stickies by side. Interpretations in a family never overlap.
- **A note per family.**
- **Relations** between interpretations.
- **A complete log** of who moved, recoded or wrote what, and when.

The families and their interpretations, split by side, are Figure 5, the multilevel typology, and Table 2. The relations feed the Discussion. Interpretations also support meta-interpretation, which means reading the team's interpretations across families and sides, and over time (Section 7). Each interpretation keeps the record of which cards it was made from, how it changed, and how it was decided. The log extends the correction record into axial coding for Appendix D.

**Core and context cards.** In this document a card and a sticky are the same thing: one snippet in one family. A card's side comes from the snippet's parties. A snippet whose parties include the buyer gets a buyer card, one whose parties include the seller gets a seller card, and one with both gets two cards, a buyer card and a seller card, in each of its families. Buyer and seller cards are the core of the analysis: interpretations emerge from them. A snippet with neither party (platform, community, regulator, unattributed and so on) gets one **context** card per family, which can be placed in an interpretation to inform it, but never starts one, is never an exemplar, and is counted apart (Section 4).

Scale, from the upload workbook built from the team's own decisions (the human columns of the adjudicated workbook, Malak's party marking, and the family mapping in Ahmed's agreement workbook; Section 3):

- **Snippets:** 2,572, of which 1,867 have a buyer or seller party (178 have both) and 705 are context only. 1,559 have the buyer and 486 the seller (308 the seller alone).
- **Cards:** 4,205, counting one buyer card and one seller card per family for each snippet with both parties.
  - The largest families are Financial value (628 buyer, 174 seller, 281 context) and Rarity and provenance (500 buyer, 185 seller, 282 context).
  - The smallest is Quality and aesthetics (194 buyer, 45 seller, 77 context).
- **Repeats:** 986 snippets have cards in more than one family (715 in two, 196 in three, 75 in four or more).
- **No family:** none. The 124 snippets that reached no family (113 with only cross-cutting codes, 11 with only diversification proposals) were recoded on 4 December 2026: 77 were given value codes and 47 that name no value were dropped (Section 3).

**Delivery in two parts.** Part 1 builds the whole board as a local stack that anyone on the team can stand up with `docker compose up`: the web app and API in one container and Postgres in another, on mock data. Part 2 moves the same code to Netlify, with the API on Netlify Functions and the data in Netlify Database, once Part 1 passes its acceptance tests (Sections 13 and 14).

Out of scope for this tool:

- Coding relations inside the paper text itself.
- Statistics and charts; the co-word and matrix scripts read the board's exports.
- Editing snippet text, page, stance or codes. Codes are shown for information. A card's family and its side can be changed on the board, as logged recodes (Section 5).

## Users, roles and workflow

Three named people use the board; nobody else can open it. Every action is attributed to a logged-in person.

| Person | Role | Can do |
| --- | --- | --- |
| Kwame | Admin | Everything editors can, plus upload workbooks and import data, lock and unlock the board, export final files |
| Malak | Editor, developer, backup runner | Move and copy cards; draw, title, write, merge, split, decide and export interpretations; write notes and comments; save, name and revert to board states; run the off-site backup |
| Ahmed | Editor | Move and copy cards; draw, title, write, merge, split, decide and export interpretations; write notes and comments; save, name and revert to board states |

A board session runs in this order:

1. Prepare the upload workbook: a `Snippets` sheet with each snippet's ID, reference, quotation, open codes, families and side, and a `Families` sheet with each family's description (Section 3). Admin uploads it in the app, which checks it and shows a preview report.
2. Admin confirms. The board places a card for each snippet in every family its codes map to, coloured by side, with context cards set apart (Section 4). The import is the logged starting state and is saved as the protected **Initial state** (Section 10). Anyone can save and name further states as work goes on, and revert to any of them.
3. Work family by family, together on a call or separately. Read the stickies and draw an interpretation around stickies that read together, each with at least one buyer and one seller sticky. Add context stickies where they inform it, give it a title, fill in the co-value summary and whichever service-dominant dimensions apply (Section 7), and star exemplars. Move a sticky to another family when it belongs there, or change its side from its panel.
4. Write a note for each family.
5. Draw relations between interpretations in Relate mode, in the same family or across families, as they come up.
6. Read the interpretations across families in the Interpretations list (meta-interpretation), and mark each one agreed, contested or archived.
7. Admin locks the board (which saves a state automatically) and exports the CSV files.
8. The exports feed Figure 5, Table 2, the co-word script and the Discussion. Changes after a lock start a new board version.

## Input data: workbook upload

The data set is built inside the web app from one Excel workbook uploaded by the admin. The workbook already carries each snippet's families, so the app does no code-to-family mapping and no adjudication logic of its own. Whoever prepares the workbook makes those decisions, and the board sorts what it is given. The workbook is prepared offline by `utils/build_upload_workbook.py`, which holds no data; no data file or workbook is kept in the repository.

**Uploading.** The admin's **Import** page accepts one `.xlsx` file with these sheets:

| Sheet | Required | Holds |
| --- | --- | --- |
| `Snippets` | yes | One row per snippet: its ID, reference, quotation, open codes, families and side |
| `Families` | no, but recommended | One row per family: its description and grid position. Without it, cells are named from the `families` column and have no description |

The file is parsed by a Function on the server and never passes through the repository. The uploaded workbook is kept in Netlify Blobs with its import, with its name, size, upload time and a checksum, so every board state can be traced to the exact file it came from. A file may be up to 6 MB, the request limit for a Function; the current review workbooks are about 0.6 MB.

**`Snippets` sheet.** Column names must match. Extra columns are ignored and listed in the import report.

| Column | Required | Content | Use on the board |
| --- | --- | --- | --- |
| `snippet_id` | yes | Unique per row, and stable across uploads, e.g. `paper` + `\|` + `highlight_id` (`xie_2025_it_s_a_comparison_game\|E019`) | The key for cards, the log, interpretations and saved states |
| `reference` | yes | Author and year, or the paper title or identifier, enough to trace the snippet back to its source. Use one form per paper, since paper counts on cells and interpretations count distinct references | Shown on the card as its citation, and in full in the card's panel; filter by reference |
| `snippet` | yes | The verbatim quotation, 1 to 2,000 characters | Shown as is; nothing is summarized |
| `open_codes` | yes | Comma-separated sensitizing codes, e.g. `G1, G5, D1`: codebook IDs or `NEW:` labels | Information only: chips on the card, filters, and cell headers |
| `families` | yes (may be blank) | Family names separated by **semicolons**, since names contain commas, e.g. `Rarity and provenance; Financial value` | One card per side in each family listed. A blank sends the snippet to the **No family** cell |
| `parties` | yes (may be blank) | Comma-separated parties the snippet concerns: `buyer`, `seller`, `platform`, `community`, `unattributed`, or free text such as `regulator` | Derives the cards' sides: `buyer` gives a buyer card, `seller` a seller card, both give two cards, and neither gives one context card per family. Parsing is forgiving, so hand-marked rows import cleanly: commas or slashes separate parties (`buyer/platform` is `buyer, platform`), case is ignored, and `brand_seller` or `brand seller` counts as `seller`. A blank imports as an unmarked context card, with a warning |
| `stance` | no | `documents`, `proposes`, `critiques` or `measures` | Card detail, filter, and evidence counts on relations |
| `page` | no | Page number | Card panel |
| `coder` | no | Stage 3 reviewer | Card panel and filter |
| `memo` | no | The AI memo | Card panel |
| `pair_question` | no | `Y` when the party marking is flagged for review | A "?" on the card, and a filter |

**`Families` sheet.**

| Column | Required | Content |
| --- | --- | --- |
| `family` | yes | The family's name, exactly as used in the `families` column |
| `description` | yes | What the family captures; shown under the cell's title and on hover |
| `codes` | no | The codes the family includes, comma-separated, shown on the cell header for information |
| `grid_row`, `grid_col` | no | Where the cell sits in the grid; otherwise cells fill the grid in sheet order, four to a row |

The app gives each family a short ID in sheet order, or in order of first appearance without the sheet (`FAM01`, `FAM02`, …), used in card IDs and exports; IDs are never reused. A `codebook` sheet is not needed. The app ships with codebook v1 for the hover text on code chips.

**Validation and preview.** Nothing is imported until the admin has seen a preview and confirmed it.

- **Errors** block the import, with the row and column named:
  - a required column is missing;
  - a `snippet_id` repeats;
  - a required cell is empty;
  - `stance` is outside its list;
  - the quotation is too long.
- **Warnings** let the import go ahead and appear in the preview:
  - a family named in `families` but missing from the `Families` sheet (its cell has no description);
  - a family in the `Families` sheet with no snippets (its cell shows empty);
  - a row with no `parties`;
  - an open code that is neither a codebook ID nor a `NEW:` label;
  - snippets sent to the No family cell;
  - ignored columns.
- **The preview** shows counts by side, core and context, cards per family, and the No family cell, with every warning and its row number. The report downloads as a CSV.
- **Confirming** builds the board and saves its **Initial state** (Section 10).

**Preparing the workbook from the current sources.** The workbook is produced from the team's own decisions, by `utils/build_upload_workbook.py` (no data is stored in the script). Workbooks are ignored by git. The script will not overwrite an existing workbook unless given `--force`.

- **Codes, side and stance** come from the human columns of the adjudicated review workbook (`Stage_3_Adjudicated_Review.xlsx`, sheet `Review`): Kwame's and Malak's decisions. `snippet_id`, `reference`, `snippet` and `coder` come from the same sheet.
  - The `choice` column, the `Proposed New Code` column and Ahmed's classification column in `review_sheet.xlsx` are not used.
  - Rows the reviewer deleted (blank `human`) are left out, which leaves 2,619 snippets. Recoding then drops 47 that name no value (below), which leaves 2,572.
- **`parties`** comes from the human side, and for multi snippets from Malak's marking (`Stage 3 multi party marking - Malak.xlsx`, sheet `Multi_rows`).
  - A buyer side gives `buyer`, and a brand seller side gives `seller`.
  - A multi snippet gets both parties of each pair marked `discussed`, plus `unattributed` and the words of `other_pair`, split on "and" and on slashes (`seller and regulator` gives `seller, regulator`; `buyer/platform` gives `buyer, platform`). Its `question` flag becomes `pair_question`.
  - The marking is final (Kwame settled Malak's questions on 3 December 2026). A multi snippet with nothing marked names no party, so it gets `unattributed` and serves as context in its cells; 101 do. A `question` counts as settled once its note holds Kwame's reply after a blank line, and only a still-unanswered question becomes `pair_question`.
  - Remaining rows are listed on the workbook's To check sheet, with their `row_no` in the marking workbook, the coder, the problem, the parties the board would use now and Malak's note. Any change is made in the marking workbook's `Multi_rows` sheet, not in the upload workbook, and the upload workbook is then rebuilt.
- **`families`** comes from the family mapping on the "Families and codes" sheet of Ahmed's agreement workbook (`NFT_Human_AI_Agreement.xlsx`), applied to the open codes. Only that mapping is taken from Ahmed's files. A snippet gets every family any of its codes belongs to.
  - The cross-cutting codes B5, D1 and D2 belong to no family.
  - A `NEW:` proposal that names hedging or a safe haven counts under Financial value, as the axial codebook directs and the team agreed on 3 December 2026. That covers 18 distinct labels on 80 snippets, including proposals that name diversification as well. A standalone diversification or portfolio-risk proposal keeps its own label and stays unmapped, as do all other proposals.
  - **Recoding snippets with no family.** The 124 snippets that reached no family were listed in a recoding workbook (`No family recoding.xlsx`, git-ignored) with value codes proposed by Claude, and Kwame settled the codes to add in its `proposed_additional_codes` column on 4 December 2026. The build (`--recode`) appends those codes to the snippet's open codes, so families still follow from codes, and lists every outcome on a Recoded sheet of the upload workbook for Appendix D.
    - **77 recoded.** The codes added were G5 (29 snippets), G2 (13), G4 (8), A1 (6), B1 and E1 (4 each), A2, A5 and B2 (3 each), C1, C2, E2 and B3 (2 each), and F1 and G1 (1 each). 30 of these snippets have a seller party and 39 a buyer party.
    - **47 dropped.** A snippet left with no code to add (46), or marked `Exclude` (1), names no value form and is left out of the upload. 11 of them had a seller party and 19 a buyer party.
    - No new codes were adopted; the proposed `NEW: creator_earnings` and `NEW: brand_marketing_value` were set aside in favour of existing codes.
- The `Families` sheet takes its codes from the same mapping and its descriptions from Ahmed's axial codebook (`NFT_Valuation_Proposed_Axial_Codebook.md`):

| Family | Codes | Snippets | Cards (buyer, seller, context) | What the family captures (abridged) |
| --- | --- | ---: | --- | --- |
| Practical use and access | A1, B1, G4 | 611 | 368, 151, 153 | What the NFT enables, how efficiently it works, and benefits a holder can use or redeem |
| Quality and aesthetics | A2, A6 | 294 | 194, 45, 77 | Admiration for technical or artistic accomplishment, and appreciation of beauty or style |
| Experience, emotion, and learning | A5, B3, B4 | 357 | 283, 51, 44 | Enjoyment, feelings tied to the asset, and curiosity or learning through participation |
| Identity and social standing | F1, A3, A4 (status, esteem and signaling), C1, C2 | 413 | 304, 72, 69 | How ownership shapes the self, communicates identity, or confers recognition and rank |
| Belonging and community | B2, E1, E2 | 324 | 190, 71, 83 | Affiliation with a group, membership in a project community, and the practices that sustain it |
| Rarity and provenance | G1, G2 | 902 | 500, 185, 282 | The token's rarity or its verifiable history of creation and ownership |
| Financial value | G3, G5, and `NEW:` proposals naming hedging or a safe haven | 1,028 | 628, 174, 281 | Resale income, expected appreciation, or hedging and safe-haven value |

Counts are from the current upload workbook (4 December 2026). A snippet counts in every family it belongs to.

In this mapping no code belongs to two families, so snippets repeat across families only because their codes span families.

**What the import builds.** One snippet record per row, holding every column above plus the uploaded file's name. These fields are read-only on every card. Cards are then made from each record's `families` (Section 4).

**Uploading again.** An upload into a board that already has work does not merge into it. It starts a new board version with its own Initial state, and the earlier version stays readable with its saved states. Merging a revised workbook into a worked board is an open decision.

## Board layout and side colours

Import lays every card out from the `families` and `parties` columns of the `Snippets` sheet. There is no pre-placement file and no LLM sorting pass. The board looks and behaves like a sticky-note whiteboard: family areas on a dotted canvas, stickies inside them, and interpretations as labelled rectangles that group stickies.

![Board mock-up: family areas on a dotted canvas, buyer and seller stickies, and interpretations as labelled rectangles with their notes](figures/figure5_board_mockup.png)

*Mock-up of the board (also the draft of Figure 5). Interpretation titles, field text and sticky counts are illustrative; sticky text is shown as placeholder lines.*

- **Family areas (cells):** one per family, laid out as a grid of rows and columns (positions from the `Families` sheet). One further area comes last: **No family**, for snippets whose `families` cell is blank (none in the current upload, which keeps it for later uploads). It works like a family area. Each area is a framed white region on the canvas, like an area in a whiteboard tool, holding its loose stickies and its interpretations. An area grows to fit; a collapsed area shows its buyer, seller and context counts and its interpretation titles. An empty family stays visible, greyed, so gaps show.
- **Area label and header:** the family's name sits on a label tab at the area's top-left edge and stays pinned while panning through the area. Inside the top of the area are the family's description and the codes it includes as small chips (ID and name, with the codebook definition on hover), taken from the `Families` sheet's `codes` column. The chips are information only. Stickies are not grouped by code inside an area, and moving a sticky does not change its codes.
- **Cards (stickies):** in each family listed for a snippet, one buyer sticky if its parties include the buyer, one seller sticky if they include the seller (so a snippet with both gets two), and one context sticky if they include neither. Each sticky is its own object. It has its own interpretation, star, position and history, so the same snippet can be read one way in one family and another way in another, or from the buyer's side and the seller's. All of a snippet's stickies are linked (Section 5), and each counts fully in its family.
- **Loose stickies:** stickies not yet in an interpretation sit at the top of the area under the heading "Not yet in an interpretation", in bands: buyer, seller, then a **Context** band. The context band is collapsed by default, showing its count; one click opens it. Interpretations take stickies from any band.
- **Interpretations:** below the loose stickies, the area's interpretations stack as labelled rectangles, each holding its stickies and its note (Section 7). They never overlap.

**Core and context.** Buyer and seller stickies are **core**. Context stickies are those of snippets with neither party.

- **Context stickies** can be added to an interpretation, where they sit after the core stickies, set apart by a thin divider.
- **Both sides required.** An interpretation must hold at least one buyer and one seller sticky, since a co-value reading needs both sides. Context stickies alone, or core stickies of one side only, cannot start one.
- **No context exemplars.** Context stickies cannot be starred as exemplars.
- **Counted apart.** Context stickies are counted separately everywhere: on interpretations, families, and in Figure 5 and Table 2.
- **Core status follows the parties.** Changing a snippet's parties (Section 5) adds or removes its buyer and seller stickies; an interpretation left without a buyer or a seller sticky is flagged for review.

**Side colours.** Colour is spent on the two core sides, so buyer and seller stickies can be told apart inside a family at a glance.

| Sticky | Colouring | Badge |
| --- | --- | --- |
| Buyer | A sticky note in a light tint of the buyer colour, with a full-strength strip along its top edge | B in the corner, plus the snippet's other parties in the panel, e.g. B · +S · +P |
| Seller | The same, in the seller colour | S, plus the other parties, e.g. S · +B |
| Context | A neutral grey sticky and strip | ctx, with the snippet's parties in the panel, e.g. P · C, or `unattributed`, or `regulator` |

Buyer and seller take two strongly distinct colours (for example blue and orange, which stay apart under common colour blindness). No other party has a colour of its own. Colour is never the only signal: every sticky also carries its badge.

**Buyer and seller twins.** When a snippet has both parties, its buyer sticky and seller sticky in a family are twins. Each shows a "+S" or "+B" badge, and clicking the badge highlights the twin. Twins can sit in different interpretations, since the same passage can say one thing about buyer value and another about seller value. They can sit in the same interpretation, which is often where a co-value reading starts.

**Side highlight and context toggle.** A toolbar control picks buyer, seller or all (the default); stickies of the other side dim. A second control shows or hides context stickies across the board. Both change the view, not the data, and are not logged. For counts by side, each sticky counts under its own side (Section 11).

## Canvas and interaction

The canvas is infinite in both directions, with a light dotted background as in a whiteboard tool, pan (drag on empty space or trackpad), zoom (wheel or pinch, 5% to 400%), a minimap, a "fit all" button, and a "go to family" box (type a family's name or ID). Four kinds of object live on it.

| Object | What it is | What people do with it |
| --- | --- | --- |
| Sticky (card) | One snippet in one family, shown as a sticky note | Drag within its family, into or out of an interpretation, move to another family, copy, open to read in full, star as exemplar (core only), comment on |
| Family area (cell) | One family, holding its loose stickies and its interpretations | Open in focus mode, write the family note, collapse |
| Interpretation | A labelled rectangle inside one family, holding its stickies and a note with its fields (Section 7) | Draw, title, write, add or remove stickies, merge, split, set status, compare, comment on, archive |
| Note | A free sticky note in pale yellow, not tied to any card (never in a side colour) | Write, move, delete (soft delete, logged) |

**Stickies.** A collapsed sticky is 240 px square and shows the following:

- the first six lines of the verbatim quotation, cut at a word, with a fade, and never summarized;
- the short citation;
- the side, shown three ways so colour is never the only signal: the sticky's tint (Section 4), the coloured strip along its top edge, and a corner badge (B buyer, S seller or ctx context). A "?" is added if the party marking is flagged;
- the snippet's codes as small grey chips, for information, with the codes the `Families` sheet lists for this family in bold and cross-cutting codes (B5, D1, D2) outlined. Cross-cutting codes can point to an interpretation's dimensions: D1 to Co-creation, B5 to Value-in-context;
- an "in 3 families" badge when the snippet also has stickies in other families.

A sticky that was moved between families also shows a small "moved from <family>" badge. Clicking a sticky opens a side panel with the full quotation, page, stance, memo, all of the snippet's codes, its families, its parties, Stage 3 reviewer, the interpretation this sticky belongs to, the comment thread, and its history (Section 9).

**Moving between families, and changing parties.** Dragging a sticky into another family's area moves that sticky to the other family; the snippet's codes do not change. **Change parties** in the sticky's panel changes the snippet's parties. Adding the buyer or seller adds that side's sticky in each of the snippet's families (loose), removing one removes those stickies (the board first lists any interpretations they are in), and a snippet left with neither gets context stickies. Either change asks for a one-line reason and is logged as a recode, not an ordinary move, and feeds the correction log for Appendix D. The sticky's side panel lists every recode with person, time and reason, and a **Revert** button undoes the latest one: the sticky returns to its previous family, and to its previous interpretation if that interpretation still exists (otherwise to the family's loose stickies). A revert is itself logged. **Copy to family** in the sticky's panel puts a further sticky of the snippet into another family without removing this one; it is logged as a copy followed by a recode of the copy.

**Copies.** Import makes one sticky per snippet per family, so a snippet already sits in each of its families. A + icon on a sticky makes a further copy in the same family, for a snippet that belongs in two interpretations there (interpretations never share a sticky). All stickies of one snippet share its ID and each has its own card ID: the snippet ID, the family, the side (`B`, `S` or `X` for context) and a copy number, e.g. `xie_2025_it_s_a_comparison_game|E019@FAM03:S#1`. Each shows a "1 of 3"-style badge, and clicking the badge highlights the snippet's other stickies in every family. A copy's × icon removes it (logged); a snippet's last sticky cannot be removed. Comments belong to the snippet and show on every sticky. Everything else belongs to the sticky: its interpretation, star and position. Every sticky counts fully in its family and interpretation.

**Interpretations inside a family.** A new family area holds all its stickies loose. People group them into interpretations (Section 7), the only grouping on the board: there are no category piles and no shared category labels. An interpretation shows its label on its top edge (ID and title, e.g. "I-07 Verified authorship"), its stickies, its count by side ("B 3 · S 2 · ctx 1"), its starred exemplars, and below the stickies a note with its five text fields. Operations:

- Draw: with the rectangle tool, or around a selection (Section 7).
- Add or remove: drag a sticky into or out of the rectangle.
- Merge: drag one interpretation's label onto another in the same family; the panel asks which title and text to keep and stores the other in the log.
- Split: select stickies inside an interpretation and press "Split out". The new interpretation is placed below as a draft with empty fields; each half must still hold a buyer and a seller sticky.
- Archive: removes a rejected interpretation from the canvas; its stickies return to the loose bands, and it stays in the Interpretations list and the log.
- Layout inside an interpretation: stickies in rows that wrap, sorted by side (buyer, seller, then context), by paper, or by date added; the note sits below them.
- Focus mode: double-clicking a family area opens it full screen, with the loose stickies on the left, in their bands, and the interpretations on the right. Large families are worked here.

**Looking inside an interpretation before adding to it.** Anyone must be able to read what an interpretation holds before deciding whether a sticky belongs there, without moving anything:

- **Open in place.** Double-clicking an interpretation expands it on the canvas into a readable grid of its stickies, at full sticky size, whatever the current zoom. Pressing Esc or clicking outside collapses it again. Expanding and collapsing are not logged.
- **Interpretation panel.** Clicking an interpretation's label opens its side panel (Section 7): its fields, starred exemplars, then a scrollable list of every sticky's opening lines, citation and side badge, core first and context after. Clicking an entry opens that sticky's full quotation.
- **Compare while holding a sticky.** With one sticky selected, opening an interpretation's panel shows the selected sticky pinned at the top of the panel, so it can be read against the co-value summary and exemplars. An "Add here" button files it.
- **Peek on hover.** Hovering over a collapsed interpretation for half a second, or holding a dragged sticky over it, shows a preview: its title, the first line of its co-value summary, three exemplars (or the first three core stickies), and the count by side. Releasing the sticky files it; moving away cancels.
- **Two side by side.** The side panel can hold two interpretations at once in columns, for deciding between them or before a merge.

**Selection and moves.** Shift-click and lasso select several stickies. Dragging a selection moves all of it. Every move, merge or split is one undoable step for the person who made it (undo and redo with Ctrl/Cmd+Z and Shift+Ctrl/Cmd+Z).

**Find and filter.** A search box matches quotation text, citation and memo, and highlights matching stickies (others dim). Filters:

- **Placement:** family, code (information: stickies whose snippet carries the code), in several families.
- **Side and parties:** side (buyer, seller, context), party (any value in `parties`), twins, unmarked, flagged party marking.
- **Source:** stance, reference, Stage 3 reviewer.
- **Sticky state:** starred, copied, recoded, loose (in no interpretation), has comments, in an interpretation (any, or a given one).
- **People:** "moved by" a person.

**Overview zoom.** Below 25% zoom, stickies disappear and each family area becomes a tile. The tile shows the family name, its sticky count, a bar of its core stickies by side, its context count, the share of stickies already in an interpretation, and its interpretation titles with their own side bars. The board then reads as a working draft of Figure 5. Between 25% and 50%, stickies render as small squares coloured by side (context grey), and interpretations as their labelled outlines. Above 50%, stickies show their text.

## Cell notes and relations

Cell notes and relations are made on the same board, so each stays tied to interpretations and snippets. The toolbar switches between two modes, **Sort** and **Relate**. Relations point at interpretation IDs, which are never reused, so no freeze step is needed before drawing them.

**Cell notes.** Each family cell has a note for the conditions under which that family of value forms is documented on the buyer and seller sides, what the context cards add, and how its interpretations differ. The note panel shows the cell's counts by side and its context count. Read together, the notes and interpretations give Figure 5, the multilevel typology: each family answered at each level and side.

- Dragging a card onto a cell note cites it as evidence (stored as its `snippet_id`).
- An LLM may draft a cell note from the cell's stickies and interpretations. The draft is labelled as such until a person edits and accepts it.

**Relate two interpretations.** Relations between interpretations feed the Discussion (manuscript Section 6), where integration across value forms is addressed; Relate mode records them as they come up. Dragging from one interpretation's label to another's, in the same family or across families, draws an arrow. Opening the arrow shows the two interpretations side by side with their fields and stickies, plus a relation form:

| Field | Values | Notes |
| --- | --- | --- |
| From, To | Two interpretations; each carries its family and its side mix | e.g. I-08 Engineered scarcity (Rarity and provenance) to I-05 Brand marks as signals (Identity and social standing) |
| Relation | leads to, enables, constrains, moderates, mediates, amplifies, dampens | A draft set, to be confirmed when Discussion work begins |
| Direction | one way, both ways | "Or vice versa" is both ways; two arrows if the conditions differ by direction |
| Condition or context | Free text | e.g. "when the collection is tied to a luxury brand" |
| Third interpretation | Optional | The moderator or mediator, for those relation types |
| Mechanism note | Free text | The reasoning, in SDL terms where they apply (actor, resource, institution) |
| Evidence | Cards dragged onto the arrow | Each card keeps its stance, so the arrow shows how many documents, measures or proposes |
| Basis | asserted in the literature, inferred by the team | A relation with no evidence cards must be "inferred by the team"; inferred relations are proposition candidates |
| Status | proposed, agreed, rejected | Set after discussion |
| Author, date | Automatic |  |

Arrow width grows with the number of evidence papers; inferred relations are dashed. Filters show only asserted or only inferred relations, or only cross-family ones.

**Proposition list.** Any agreed relation can be marked as a proposition candidate with draft wording. The list exports as `propositions.csv`, each row linked to its relation and evidence, for manuscript Sections 5.4 and 6.

**Rules in Sort mode that keep this work cheap later:**

- Interpretation IDs are never reused. A merge keeps one ID and retires the other.
- Merging, splitting or archiving an interpretation that has relations, or changing its members or text after a relation to it was agreed, flags the relation for review instead of deleting it.
- Evidence points at the snippet, not the card's position. If an evidence card is later moved, moved to another family or recoded, the note or relation shows a warning.

## Interpretations and meta-interpretation

An interpretation is the lowest level of the analysis and the only grouping on the board. It records what a group of stickies, read together, shows about co-value (the interaction between buyer and seller that itself leads to value), in the terms of service-dominant logic (Vargo and Lusch). Each interpretation also carries its own record: who drew it, which stickies it rests on, every version of its text, and how the team decided on it. Meta-interpretation is the second reading. The team reads its interpretations across families and sides, and over their history, to see where readings converge, where they differ, and how they changed. The board keeps enough of that record for meta-interpretation to be done from the board and its exports alone.

Interpretations differ from cell notes. A cell has exactly one note, which covers the whole family: the conditions under which that family is documented and how its interpretations differ. A family holds any number of interpretations, each over its own group of stickies. Interpretations in a family never overlap and never share a sticky; a snippet that belongs in two of them gets a copy (Section 5). Because a family holds both sides, every interpretation takes in buyer and seller stickies together, twins included, at least one of each, since a co-value reading needs both sides, and the side colours show at once which sides it rests on. Context stickies can be included to inform the reading, and are listed apart.

An interpretation is tied to cards, not to snippets. A snippet with cards in families 1 and 3 can belong to an interpretation in family 1 and not in family 3, or to different interpretations in each, because each family's card has its own connection to its own interpretive summaries.

Interpretations are shared, like stickies. They belong to the board, not to the person who drew them. Anyone signed in can open, edit, reshape, change the status of or archive any interpretation, and everyone sees the same interpretations in the same places. The log records who did what, for tracking, but it gives no one ownership.

**Drawing an interpretation.** An interpretation looks like a labelled rectangle on a whiteboard: a thin dark outline, a dark label on its top edge with the ID and title (e.g. "I-07 Verified authorship", or the ID alone until a title is set), the counts by side at its top right, its stickies in rows, and below them a white note showing the five text fields (see the panel table below). The fields can be typed into on the note itself or in the panel.

- Pressing **New interpretation** in the toolbar (or the `I` key) arms a rectangle tool. Dragging in a family's area then draws a rectangle in the free space below the loose stickies. It belongs to the family where the drag started, and it cannot cross the area's edge or another interpretation.
- Alternatively, select stickies in one family (shift-click or lasso) and press **New interpretation**. The selected stickies are gathered into a new rectangle below the family's existing interpretations.
- Either way the interpretation must end up holding at least one buyer and one seller sticky. A rectangle drawn around stickies of one side only stays a dashed outline marked "needs a buyer" or "needs a seller" and is not saved until a sticky of the missing side is added.
- Interpretations are drawn in Sort mode and in focus mode. In Relate mode they stay visible and can be opened, but they are read-only.
- An interpretation stays inside one family. Reading across families happens in the Interpretations list described below.

**Membership.** An interpretation is a container, as an area is in a whiteboard tool: a sticky is a member exactly when it sits inside the rectangle. Membership is stored as a list of card IDs (snippet ID, family and copy number), and the board keeps the list and the rectangle in step.

- Dropping a sticky inside a rectangle adds it, and dragging it out removes it. Each is logged.
- Moving the rectangle moves its stickies with it. Interpretations never overlap: moving or resizing one pushes the interpretations below it down instead of covering them.
- A rectangle cannot be resized smaller than its stickies; to take stickies out, drag them out.
- A member sticky that is moved to another family leaves the interpretation, and the panel records that it was moved out. If that leaves no buyer or no seller sticky, the interpretation is flagged for review.
- Stickies can also be added or removed from the panel: **Add selected** and an × beside each member.

**The interpretation panel.** Opening an interpretation shows the following fields. All of the text fields are optional, so a person can fill in only the dimensions the cards speak to. Each field shows its short description in small text under its name, and the description stays visible while the person types, so nobody needs the codebook open to fill it in.

| Field | Short description shown under the field name | Notes |
| --- | --- | --- |
| Title | A short name for this reading | Optional; the label shows the ID alone until one is set |
| Co-value summary | The interaction between buyer and seller that itself leads to value | Free text |
| Resources | Seller resources vs. buyer resources | Free text |
| Co-creation | Touch points between buyers and sellers | Free text |
| Integration | How either side integrates or uses an offering, data or interactions | Free text |
| Value-in-context | The same offering yields different value depending on environment, timing and larger contexts, such as institutions | Free text |
| Status | draft, agreed, contested, archived | Defaults to draft; see "Decisions" below |
| Status reason | One line | Asked for when the status changes to agreed, contested or archived |
| Members | Automatic | A side mix at the top (e.g. B 5 · S 4, 2 twin pairs, + 2 context), then each core member's opening lines, citation and side badge, then the context members under their own heading |
| Context at adding | Automatic | For each member: its family, side and core or context status when it was added, and who added it |
| Exemplars | Starred core stickies | Shown first in the list and on hover peeks |
| Created by, created, last saved by, last saved | Automatic | For tracking only; they give no one ownership |

The label and the list show four small letter markers, **R**, **Co**, **I** and **V**, one per dimension, each filled when its field has text. This shows at a glance which dimensions a reading covers, without relying on colour. An interpretation with no text at all keeps the plain label and is listed under the "empty" filter.

The panel also has a comment thread (Section 8), a **History** tab, and a **Compare** button. The History tab lists every saved version, with who saved it, when, and the text that changed. The Compare button places a second interpretation beside the first in two columns.

**Tracking.** Interpretations are always logged (Section 9), but at the grain of a saved version, not of typing, so the log does not swell. As a rough guide, an interpretation drawn, filled in over two sittings and agreed adds about four events.

- **Creation** is one event, holding the rectangle, the initial members and each member's context at adding.
- **Saving** is one event per save. Typing is not logged. A version is saved when the person presses **Save**, closes the panel, or lets the soft lock lapse after 30 seconds idle, and only if something changed. The event holds the old and new text of the fields that changed, and nothing for the fields that did not. Others see the new text when it is saved; while someone is typing, the soft lock (Section 8) shows who is editing.
- **Member changes** are one event per gesture. Dropping a selection of three stickies in is a single event listing all three, with each added sticky's context.
- **Moves and resizes** of the rectangle (and of the interpretations it pushes) are one event per completed drag, written on release. They are kept so the board can be rebuilt from the log, and are hidden from history views by default.
- **Status changes** are one event each, with the reason.
- **Merges and splits** are one event each, holding both interpretations' text and members before and after.

**Decisions.** The status records where the team stands on each reading.

- **draft:** the default, and any reading not yet discussed.
- **agreed:** the team accepts the reading. Records who set it and when.
- **contested:** at least one person disagrees. A reason is required, and the comment thread is where the disagreement is argued. A contested reading may be the more interesting finding, so it is kept as it is, not rewritten.
- **archived:** withdrawn. It leaves the canvas but stays in the Interpretations list (behind a filter), in the log and in the exports.

Saving a text change to an agreed interpretation returns it to draft, and the change of status is recorded in the same save event. An "agreed" status therefore always refers to the current text, and the History tab shows the version that was agreed earlier.

**The Interpretations list (meta-interpretation).** A toolbar button opens a board-wide list of interpretations in the side panel. It can be widened to the full screen.

- One row per interpretation: ID, title, family, side mix (e.g. B 5 · S 4, 2 twin pairs, + 2 context), number of cards and papers, the four dimension markers, status, and when it was last saved and by whom.
- Filters: family, code (information), side mix (includes buyer, includes seller, includes both, includes context), dimension filled (e.g. "has Co-creation"), status, "saved by" a person, date range, and a text search across every field.
- **Read by dimension.** Picking one dimension (e.g. Value-in-context) shows that field from every interpretation that has it, grouped by family, each with its side mix. This lets the same dimension be read across families and levels, in the same way as Figure 5 reads a family across levels.
- **Shared evidence.** Interpretations that rest on stickies of the same snippets, whether copies in one family or stickies in different families, are marked, so the same evidence can be read across readings and families.
- **Read over time.** Each row expands to show its version history and status changes, so the list can show how a reading developed.
- Clicking a row jumps to its rectangle on the canvas and opens its panel.

**Export CSV.** The list has an **Export CSV** button that anyone signed in can use, at any time and without the admin. It downloads one file, `<board version>_<date>_interpretations.csv` (columns in Section 11), with the interpretations the list currently shows (all of them when no filter is set). The file holds one row per saved version, and each row repeats every field as it stood at that version, so any row can be read on its own in a spreadsheet. An `is_current` column marks each interpretation's latest version, so filtering on it gives the current state. The export is logged as an `export` event. The admin's full export (Section 11) includes the same file, unfiltered.

## Multi-user collaboration

Up to five people can work on one board at the same time, live, without overwriting each other's work.

- **One shared board.** There is one board state, and everyone sees the same thing. Stickies, interpretations, cell notes and notes belong to the board, not to whoever made or last moved them. Anyone signed in can move or edit any of them. There are no personal layers or private copies. Zoom, pan, expanded interpretations and open panels are the only things that differ between browsers.
- **Presence.** An avatar row shows who is signed in to the board, refreshed on every poll. Clicking an avatar jumps to that person's current view, which helps on a call. Live cursors are not included (Section 13).
- **Live updates.** A move, rename or note made by one person appears for everyone else within about two seconds, through polling of the event log.
- **Soft locks.** While someone drags a sticky, or edits an interpretation's fields or rectangle, that object shows their colour and name, and others cannot grab it. Locks are stored in the database, so every browser sees them on its next poll. A lock releases on drop, on closing the panel, or after 30 seconds of inactivity.
- **Conflicts.** If two changes to the same object arrive together, the Function applies them in order of arrival. Both are kept in the log, the later one is flagged as a conflict, and the person whose change was overtaken sees a notice.
- **Comments.** Stickies and interpretations each carry a comment thread with author and time. A comment can be marked resolved. Comments are separate from an interpretation's fields, so discussion does not clutter the reading.
- **Follow mode.** On a call, the admin can turn on "follow me" so everyone's view tracks the admin's canvas position.
- **Lost connection.** If polling fails, the board shows a banner and blocks edits until it reconnects, so no one works on a stale copy. Offline editing is not required.

## Audit log

Every change is written to an append-only event log before it shows on screen. Events are never edited or deleted, including by the admin, and the current board state can be rebuilt by replaying the log from event zero (the import).

| Event field | Type | Example |
| --- | --- | --- |
| `event_id` | integer, increasing | `1843` |
| `board_version` | string | `v1-pilot` |
| `at` | ISO 8601, UTC | `2026-11-24T19:42:07Z` |
| `user` | string | `malak` |
| `session_id` | string | one per sign-in |
| `action` | enum (list below) | `card_move` |
| `target_type` | `card`, `interpretation`, `note`, `board` | `card` |
| `target_id` | string | `xie_2025_it_s_a_comparison_game\|E019` |
| `before` | object | `{"interpretation":null,"x":120,"y":40}` |
| `after` | object | `{"interpretation":"I-07","x":64,"y":300}` |
| `conflict` | boolean | `false` |

Logged actions: `import`, `card_move` (within a family, or into or out of an interpretation), `card_reposition` (inside an interpretation; stored but filtered out of history views by default), `card_recode` (to another family, or a change of side from the card's panel, with reason), `card_recode_revert`, `card_copy`, `card_copy_remove`, `card_star`, `cell_note_edit`, `cell_note_accept`, `note_create`, `note_edit`, `note_delete`, `comment_add`, `comment_resolve`, `relation_create`, `relation_edit`, `relation_status`, `relation_remove`, `evidence_add`, `evidence_remove`, `proposition_edit`, `interpretation_create`, `interpretation_save` (one per save, holding only the fields that changed, with old and new text), `interpretation_members` (one per gesture, listing the stickies added, with their context, and the stickies removed), `interpretation_reshape` (one per completed move or resize, including interpretations pushed aside; filtered out of history views by default), `interpretation_merge`, `interpretation_split`, `interpretation_status` (with reason), `board_lock`, `board_unlock`, `state_save`, `state_rename`, `state_revert`, `backup_download`, `export`, `sign_in`. The side highlight and context toggle are not logged, since they change no data. A card's `target_id` is its card ID: the snippet ID, family and copy number, e.g. `xie_2025_it_s_a_comparison_game|E019@FAM03#2`. The `import` event records the uploaded files (names, sizes, checksums), the import report's counts and the Initial state it saved.

The log is visible in three places:

- **Sticky history**, in the sticky's side panel: every family and interpretation the sticky has been in, who moved it, when, and any comment made at the time. This answers "where did this go and who put it there".
- **Interpretation history**, in the interpretation's panel: every saved version, member additions and removals, merges and splits, and status changes with their reasons (Section 7).
- **Board activity feed**, a filterable list of all events by person, action and date, with a "jump to" link for each.

The log exports as `events.json` and as `events.csv` (one row per event, `before` and `after` flattened to text). For Appendix D, a summary export counts events by person and action, and lists every recode and revert, every interpretation merge and split, and every interpretation status change.

## Saved states, backups and recovery

No action on the board, by anyone, can lose work that is more than 15 minutes old, and anyone can take the board back to a state they saved.

**Saved states.** A saved state is the whole board at one moment: every sticky's family, interpretation and position, the interpretations, cell notes, notes, comments and relations.

- **Saving.** Anyone signed in can press **Save state**, give it a name (e.g. "before merge session 3") and an optional note. Saving changes nothing on the board.
- **Initial state.** The import saves the board as it stood straight after the upload, named "Initial state" with the upload's file names and date. It is protected: it cannot be renamed or deleted.
- **Automatic states.** The app also saves a state on every lock ("Locked: <name>"), and before every revert (next item).
- **The States panel** lists every saved state with its name, note, who saved it, when, and its counts of interpretations and of stickies in interpretations. Any state can be opened read-only, as a preview of the board as it was, and compared with the current board by those counts.
- **Reverting.** Anyone signed in can revert the board to a saved state. A dialog names the state and shows what will change (interpretations and stickies in interpretations, now and then); the person confirms. Before reverting, the app saves the current board as "Before revert to <name>", so any revert can itself be reverted.
  - Everyone online sees a notice saying who reverted, to which state. Open panels reload and soft locks are released.
  - A revert never rewrites history. It is one `state_revert` event, the board after it is a copy of the saved state, and every event in between stays in the log.
  - Reverting is blocked while the board is locked.
- **Keeping states.** Saved states are kept for the life of the board version. They can be renamed (except the Initial state) but not deleted.

**Backups.** Backups exist in two places, so that a hosting failure does not take them with them.

| Backup | When | Kept | Where | Run by |
| --- | --- | --- | --- | --- |
| Saved states | When someone saves one; at import (Initial state); on every lock; before every revert | For the life of the board version | CSV files in Netlify Blobs | Anyone, or automatic |
| Automatic snapshot | Every 15 minutes while edits are happening, written by a scheduled Function | 30 days, listed in the States panel under "Automatic" | CSV files in Netlify Blobs | Automatic |
| Netlify backup | Once a day, plus one on each production deploy | 3 days on Free, 7 on Personal, 30 on Pro | Netlify; restored only by the Team Owner, and a restore replaces the whole database | Automatic |
| Off-site copy | Each working day, plus after every lock | Forever | The project folder on Kwame's computer, as a ZIP of the latest saved state's CSV files and the uploaded workbooks | Malak takes and checks it; the ZIP is downloaded to Kwame's computer |

Netlify's own backups have no point-in-time restore, and restoring one loses every change made after it, so they are a last resort. Day-to-day recovery uses saved states and automatic snapshots, which can be reverted to in the same way.

A saved state or snapshot is the full set of CSV files in Section 11, stored together in Netlify Blobs under one name and downloadable as one ZIP. CSV keeps every backup readable in a spreadsheet without the app.

As a last resort, the board can be rebuilt from the files on Kwame's computer alone: upload the same workbooks, then load the latest saved state's CSV files. Malak should test this rebuild once on the mock data before real data goes on the board.

## Outputs

The admin's "Export" button writes eleven CSV files, named with the board version and date, e.g. `v1-pilot_2026-11-24_assignments.csv`.

| File | One row per | Columns |
| --- | --- | --- |
| `assignments.csv` | card (one per snippet, family and side, plus extra copies) | `card_id, snippet_id, copy, reference, open_codes, original_family_id, family_id, family_name, n_families, parties, original_parties, side (buyer, seller or context), twin_card_id, pair_question, role (core or context), stance, recoded, interpretation_id, interpretation_title, exemplar, last_moved_by, last_moved_at` |
| `cell_notes.csv` | cell (family) | `family_id, family_name, codes, note, evidence_snippet_ids, n_core_cards, n_buyer, n_seller, n_context, n_papers, n_interpretations, llm_draft, accepted_by, accepted_at` |
| `recodes.csv` | recode or revert | `event_id, card_id, snippet_id, from_family, to_family, from_parties, to_parties, from_role, to_role, reason, by, at, reverted` |
| `families.csv` | family and code pair | `family_id, family_name, description, code, grid_row, grid_col, n_cards, source_file` (one row per family and listed code; a family with no codes listed has one row with `code` blank) |
| `notes.csv` | note or comment | `id, type, attached_to, author, at, text, resolved` |
| `events.csv` | event | The fields in Section 9, `before` and `after` as text |
| `positions.csv` | sticky, interpretation or note | `id, type, x, y, w, h` (`w` and `h` filled for interpretation rectangles only; an interpretation's `x` and `y` are relative to its family area, since areas grow) |
| `relations.csv` | relation | `relation_id, from_interpretation, to_interpretation, relation, direction, condition, third_interpretation, mechanism_note, basis, status, evidence_snippet_ids, n_evidence_papers, n_documents, n_measures, n_proposes, n_critiques, author, created_at` |
| `propositions.csv` | proposition candidate | `proposition_id, relation_id, wording, author, edited_at` |
| `interpretations.csv` | saved version of an interpretation (creation, save, member change or status change); also downloadable alone from the Interpretations list (Section 7) | `interpretation_id, version, is_current, event_id, action, by, at, family_id, side_mix, n_context, title, co_value_summary, resources, co_creation, integration, value_in_context, fields_changed, dimensions_filled, status, status_reason, member_ids, exemplar_ids, n_cards, n_snippets, n_papers, created_by, created_at` |
| `interpretation_members.csv` | sticky in an interpretation, current or removed | `interpretation_id, card_id, snippet_id, family_id, role_at_add, added_by, added_at, family_at_add, side_at_add, family_now, side_now, role_now, exemplar, moved_out, removed_by, removed_at, removal_reason` |

How the outputs are used downstream:

- **Figure 5 and Table 2.** A script reads `interpretations.csv` (current versions), `cell_notes.csv` and `assignments.csv` and writes, for each family, its interpretations with their buyer and seller stickies: titles, co-value summaries, card, snippet and paper counts by side, exemplar citations, and the cell note. Figure 5 is drawn in the board's own style (Section 4). Each card counts under its own side, so a snippet with both parties counts once under buyer and once under seller. Context cards are reported in a separate column per family, by side or pair, and are not counted in the buyer and seller cells. The family's codes are listed for information. Every sticky counts fully in its family and interpretation, so a snippet with stickies in two families counts in both; paper counts use distinct papers.
- **Co-word script.** `coword_crosslevel.py` needs one change: a new `--assignments` option that reads `assignments.csv` and uses side plus interpretation (or side plus family) as its items, so co-occurrence can be read at interpretation or family level. Context cards are kept or dropped with a `--context` switch.
- **Discussion.** `relations.csv` and `propositions.csv` feed manuscript Section 6, where integration across value forms is taken up.
- **Meta-interpretation.** `interpretations.csv` gives each reading by dimension, and its earlier versions show how the reading changed and was decided. `interpretation_members.csv` gives the stickies each reading rests on, both when each was added and now. Read by dimension across families, they feed manuscript Section 6 alongside the relations.
- **Appendix D.** `recodes.csv`, `events.csv`, the move summary from Section 9, and the interpretation status changes, as the record of interpretive decisions.

## Usability and readability

Someone who has never seen the board should be able to move a sticky, draw an interpretation and leave a note within five minutes, without instructions from another person.

| Requirement | Target |
| --- | --- |
| Sticky text size | 14 px quotation text, 15 px full quotation in the side panel, line height 1.45 |
| Sticky size | 240 px square collapsed; the side panel is 420 px |
| Contrast | Text at WCAG AA (4.5:1) on stickies, interpretation notes, panels and notes, in light and dark mode |
| Side colours | Buyer and seller colours distinguishable for common colour blindness, always paired with the letter badge; context cards neutral |
| Core actions | Move a sticky, drop it into an interpretation, draw an interpretation, add a note, open a sticky: one gesture or one click each |
| Side tints | Sticky text keeps AA contrast (4.5:1) on the buyer and seller tints and on the context grey, in light and dark mode. Buyer and seller are told apart in greyscale by their badges |
| Interpretation marking | An interpretation is a neutral rectangle with a dark label; it never tints its stickies, so their side colours stay readable. The label and dimension markers always accompany it |
| Labels | Plain words on every button ("New interpretation", "Split out", "Export"); icons only beside words |
| Help | A help panel listing every gesture and shortcut; a one-screen tour on first sign-in |
| Keyboard | Arrow keys move a selected sticky between interpretations in the interpretation list; Enter opens a sticky; Esc closes panels |
| Performance | 6,000 stickies pan and zoom smoothly (30 frames per second or better) on a recent laptop; the board loads in under 5 seconds |
| Browsers | Current Chrome, Safari, Edge and Firefox on desktop; a tablet can view and comment |

The interface should feel like a sticky-note whiteboard but stay quiet: a light dotted canvas, white family areas with label tabs, square stickies with a faint drop shadow, thin borders, one accent colour for selection, and no gradients. Colour is reserved for side and for a person's presence, so it always means something. Side colour is carried by the stickies themselves (tint, top strip and badge) and is spent only on buyer and seller, so they stand apart inside a family and context stickies recede. Free notes are pale yellow and never take a side colour. Interpretations use no colour of their own: a neutral rectangle and a dark label.

## Architecture and hosting

The board is delivered in two parts. **Part 1** runs the whole board locally in Docker, so it can be built and tested on mock data without a hosting account. **Part 2** moves the same code to Netlify once Part 1 passes its acceptance tests (Section 14). The two parts share the browser app, the API handlers, the SQL migrations and the data model; only the host around them changes. Browsers never connect to the database directly in either part: every read and write goes through an API handler that first checks the person's sign-in.

&#91;embedded content: board architecture · app host, shared database, imports and exports\]

Live updates work by polling in both parts. Each browser asks the API every one to two seconds for events newer than the last one it has. The append-only event log makes this one cheap query, and with three to five people boards stay in step within about two seconds. Live cursors are dropped; presence is a list of who is online and who holds each soft lock.

### Part 1: local stack (Docker)

`docker compose up` on a clean checkout starts the board at `http://localhost:8888` with an empty database; the admin then uploads the mock workbook. `docker compose down -v` deletes the database and starts over.

| Service | Image | Role |
| --- | --- | --- |
| `db` | `postgres:17-alpine` | The database. On first start it runs the SQL files in `netlify/database/migrations` in name order, the same migrations Netlify runs in Part 2. Data lives in a named Docker volume |
| `app` | Built from the repository's `Dockerfile` (`node:22-slim`) | A small Node server (`server/local.mjs`) that serves the React build and runs the handlers in `netlify/functions` by their `config.path`, runs scheduled handlers on a timer, and starts a local Netlify Blobs server on a folder for saved states and snapshots |

Rules that keep Part 2 a change of host and not a rewrite:

- **Handlers are Netlify Functions from the start.** Each endpoint is a file in `netlify/functions` that exports a default `(Request, context) => Response` and a `config` with its `path` and `method`. Handlers use only `context.ip`, `context.params` and `context.deploy`, which the local server supplies.
- **One database module.** All queries go through `netlify/lib/db.mjs`, which calls `getDatabase()` from `@netlify/database`. It reads `NETLIFY_DB_URL`, which Compose points at the `db` service, so the same code runs against local Postgres and Netlify Database.
- **Schema changes are new migration files**, never edits to applied ones. The schema must be brought into line with this specification (families, cards with a core or context role, interpretations and their members, saved states; no categories) by a new migration.
- **Storage through `@netlify/blobs`.** Saved states and snapshots use `getStore()`; locally it talks to the Blobs server the app starts, on a folder mounted from `./data/blobs`.
- **No real data in the image or the repository.** Workbooks and CSV files are kept out by `.gitignore` and `.dockerignore`. Part 1 runs on mock data only (Section 14).
- **Local secrets are local.** The database password in `docker-compose.yml` is for the local container only and is never used on Netlify.

People are added with `scripts/users.mjs` run inside the `app` container. Part 1 is done when its acceptance tests in Section 14 pass on a clean checkout with `docker compose up` alone.

### Part 2: Netlify hosting

Part 2 deploys the Part 1 code to Netlify: the web app on Netlify hosting, the handlers on Netlify Functions, and the data in Netlify Database, a managed Postgres database generally available on credit-based plans since 28 April 2026. The local server, Dockerfile and Compose file stay in the repository for development. Netlify Database documents no live subscriptions, and Functions answer one request at a time, which the polling design above already allows for.

| Layer | Choice | Notes |
| --- | --- | --- |
| Web app | React single-page app on Netlify hosting | No real data in the repository or the build |
| Canvas | React Flow (`@xyflow/react`), MIT licence | Built-in pan, zoom, minimap, dotted background, drag and multi-select, group nodes (used for family areas and for interpretations as containers), and an option to render only visible stickies. Konva (MIT) is the fallback if the 6,000-card test lags |
| API | Netlify Functions, one endpoint per action: sign-in, upload and import preview, import confirm, move, copy, interpretation, note, comment, relation, events-since, snapshot, export | Each call checks the session, then writes the change and its event in one transaction |
| Data | Netlify Database (Postgres) | Credit-based plans only. Default sleep setting: the database pauses after 5 idle minutes and the first request after that waits for it to resume, which is acceptable |
| Workbook parsing | ExcelJS (MIT), in the import Function | Reads `.xlsx` on the server; uploaded files up to 6 MB |
| Saved states and snapshots | Netlify Blobs, as CSV files, with the uploaded workbooks | Downloadable as a ZIP for the off-site copy |
| Sign-in | Each person signs in with their Wayne State access ID, checked by a Function against a hash stored in the `users` table | Access IDs are used across university systems and are not secret, so anyone who knows one could sign in as that person. A board passcode entered alongside the access ID would close this (open decisions). Sessions: random tokens in an HTTP-only, secure cookie, stored in `sessions`, 12-hour expiry; five failed attempts lock sign-in for 15 minutes. The IDs themselves are not written in this document or the repository |
| Live updates | Polling the event log every 1 to 2 seconds | If this feels slow on a call, a hosted realtime service can be added later for presence only |
| Environments | Two separate Netlify projects, mock and real | Deploy previews copy the production database, so a preview of the real project would carry real data; mock work stays in its own project |

### Data model and access (both parts)

Database tables: `snippets` (read-only after import), `imports` (uploaded files, checksums, report, board version), `families` (from the `Families` sheet and the `families` column; listed codes kept for information), `saved_states` (name, note, who, when, protected or not, Blobs key), `cards` (one row per card: snippet, family, copy number, original and current family and side, core or context, current interpretation and position), `cell_notes`, `interpretations` (current fields, status, exemplars, and rectangle relative to its family area), `interpretation_members` (current and removed members, each with its context when added), `notes`, `comments`, `locks` (with expiry times), `relations`, `relation_evidence`, `propositions`, `events`, `users` (the three people, their roles and sign-in hashes), `sessions`. The `events` table accepts inserts only: the database role the Functions use is granted INSERT and SELECT on it, with UPDATE and DELETE revoked, so no code path can rewrite history. Interpretation versions are not stored in a table of their own. They are read from the `events` table, which already holds the changed text of every save. Snapshots live in Netlify Blobs, not in the database.

Access and data handling: the snippets are verbatim quotations from copyrighted papers and the coding is unpublished, so the site is never public. Every page and every Function requires sign-in, search engines are blocked, and the admin can revoke a person's access at once. Netlify team members with the Owner or Developer role can also view the production database in the Netlify dashboard (Developers read-only), so the Netlify team should include only Kwame and Malak.

Sources, checked 2 November 2026: [Netlify Database GA](https://www.netlify.com/changelog/2026-04-28-netlify-database/), [overview](https://docs.netlify.com/build/data-and-storage/netlify-database/), [API reference](https://docs.netlify.com/build/data-and-storage/netlify-database/api/), [backup and recovery](https://docs.netlify.com/build/data-and-storage/netlify-database/backup-and-recovery/), [access control](https://docs.netlify.com/build/data-and-storage/netlify-database/access-control/), [sleep on inactivity](https://docs.netlify.com/build/data-and-storage/netlify-database/configure-sleep-on-inactivity/), [Netlify Identity deprecation](https://netlify.com/changelog/deprecation-netlify-identity).

## Mock data and staged rollout

The board goes live on mock data first. No real quotation is uploaded until the acceptance tests below pass on Netlify (Part 2) and access control is confirmed. Part 1 builds and tests the board locally on the mock data; Part 2 repeats the tests on Netlify.

**Mock dataset.** A script generates a mock upload workbook with the same `Snippets` and `Families` sheets and columns as the real one, holding 300 invented snippets: invented sentences about NFT value (no text copied from any paper), invented paper IDs such as `mock_paper_017`, real codebook IDs at the real rate of about 1.9 codes per snippet (about 570 cards), and a `parties` column in the real proportions (about 60% with the buyer, 19% with the seller, 7% with both, and 28% with neither, so context). Its `families` column puts snippets in eight invented families, about a third of them in two or more, with some blank (No family). A few multi rows have no `pairs`, one family is missing from the `Families` sheet, and one row has an unknown code, so every warning is exercised.

| Phase | Data | Goal | Who |
| --- | --- | --- | --- |
| 0a. Mock, local (Part 1) | 300 mock snippets | Build the board in Docker and pass the acceptance tests and the Part 1 tests | Malak builds; Kwame tests with `docker compose up` |
| 0b. Mock, Netlify (Part 2) | 300 mock snippets | Deploy to the mock Netlify project and pass the acceptance tests and the Part 2 tests | Malak deploys; Kwame tests |
| 1. Pilot (Netlify) | 300 real snippets, a sample stratified by side and family, prepared from the adjudicated workbook, the multi-party marking and the axial codebook | Check that grouping stickies into interpretations works and that stickies are readable | Kwame and Malak, one or two sessions |
| 2. Full (Netlify) | All adjudicated snippets (about 2,600) | Produce the interpretations for Section 4.1 | Whole team |

Part 1 tests (phase 0a, local):

- [ ] On a clean checkout, `docker compose up` builds and starts the board with no other setup, and `http://localhost:8888` shows the sign-in page
- [ ] The migrations run on first start, and `GET /api/health` reports every check passing (or pending only for people not yet added)
- [ ] A person added with `scripts/users.mjs` inside the `app` container can sign in; a wrong access ID cannot
- [ ] The board's state survives `docker compose down` and `up`; `docker compose down -v` starts from an empty database
- [ ] `npm test` passes inside the `app` container, against the `db` service
- [ ] No workbook, CSV or other data file is in the image (`.dockerignore`) or the repository (`.gitignore`)

Part 2 tests (phase 0b, Netlify):

- [ ] The same commit deploys to the mock Netlify project with no code changes beyond configuration, and the migrations apply
- [ ] `GET /api/health` passes on the deployed site, including Blobs and the scheduled snapshot
- [ ] Every Function and page requires sign-in, and search engines are blocked

Acceptance tests (phases 0a and 0b; each run first locally, then on Netlify):

- [ ] Uploading the mock workbook shows a preview report and imports on confirm; a workbook with a missing column or a repeated `snippet_id` is rejected with the row and column named
- [ ] Each `Snippets` column lands where Section 3 says: reference as the card's citation, open codes as chips, `families` split on semicolons, and `parties` giving a buyer card, a seller card, both (twins), or a context card
- [ ] A row with no `parties` imports as an unmarked context card, a family missing from the `Families` sheet gets a cell without a description, and a blank `families` cell sends the snippet to No family; each appears as a warning in the preview
- [ ] Every snippet gets one card in each family listed in its `families` cell: a snippet listed in two families appears in both cells as two linked cards. Family headers list their codes, and moving a card changes no code
- [ ] The board reads as a sticky-note canvas: family areas with label tabs on a dotted background, square stickies, and interpretations as labelled rectangles with their notes, as in the mock-up in Section 4
- [ ] Buyer and seller stickies are coloured and badged so they can be told apart in a family at a glance, and twins highlight each other; context stickies are grey, sit in a collapsed Context band, cannot start an interpretation or be starred, and are counted apart
- [ ] An upload missing the `Families` sheet still imports, with cells named from the `families` column
- [ ] One snippet's sticky in family 1 is put in an interpretation while its sticky in family 3 is not, and each sticky's panel shows only its own
- [ ] The side highlight dims cards that do not involve the chosen side and the context toggle hides and shows context cards, without changing any data
- [ ] Three people signed in at once see who is online and each other's moves within two seconds
- [ ] Two people dragging the same card: one gets the lock, the other sees whose it is
- [ ] Draw, title, merge, split and archive an interpretation; each appears in its history. An interpretation's contents can be read (in place, in the panel, side by side, and by hover peek) before a sticky is dropped into it
- [ ] Move a card to another family, and change a snippet's parties from a card's panel (removing the seller removes its seller cards), each with a reason; Revert returns it to its previous family and interpretation; all three appear in `recodes.csv`
- [ ] Sticky history shows every family and interpretation a sticky has been in, with person and time
- [ ] A note, a comment and a cell note are created, edited and resolved or accepted
- [ ] An interpretation is drawn with the rectangle tool and another from a selection. Its label shows ID and title, its stickies keep their side colours, it cannot leave its family or overlap another interpretation, and one can be saved with only the co-value summary filled. One holding only buyer stickies is marked "needs a seller" and is not saved. Each field shows its short description while being typed in, on the note and in the panel
- [ ] An interpretation drawn by one person is edited, reshaped and archived by another, and all three people see the same result
- [ ] Saving an interpretation's fields, adding and removing a member, and setting it agreed, then contested (with a reason) all appear in its History tab. Saving a change to an agreed interpretation returns it to draft
- [ ] Typing into a field for a minute and then saving writes one event, not one per keystroke or pause
- [ ] **Export CSV** in the Interpretations list, used by an editor with a filter set, downloads `interpretations.csv` with only the filtered interpretations, one row per version, and `is_current` set on each latest row
- [ ] Dropping a sticky into a rectangle adds it and dragging it out removes it; moving the rectangle moves its stickies and pushes the interpretation below it down instead of overlapping it. A member moved to another family leaves and is recorded as moved out, and removing the last seller sticky flags the interpretation
- [ ] The Interpretations list filters by dimension filled, status and "saved by". "Read by dimension" shows one field across every family
- [ ] Undo and redo work for one's own last ten actions. A sticky copied with + can sit in two interpretations, and removing one copy leaves the other
- [ ] Search and every filter in Section 5 return the right cards
- [ ] Export produces the eleven CSV files in Section 11 with the documented columns
- [ ] An editor saves and names a state, works on, and reverts to it; the board matches the saved state, a "Before revert" state was saved first, everyone online sees the notice, and the log still holds the events in between
- [ ] The Initial state exists after import, cannot be renamed or deleted, and reverting to it returns the board to the import
- [ ] The board is rebuilt from the files on Kwame's computer alone (the workbooks and the latest saved state) and matches the live state
- [ ] A signed-out browser and a wrong access ID cannot see any data
- [ ] 6,000 mock stickies (the mock set loaded ten times) pan and zoom without visible lag, and the overview zoom shows each family's tile with its side bar, context count and interpretation titles

## Open decisions

Settled on 2 November 2026:

- **Matrix design.** Cards are laid out by code (columns) and side (rows), and categories are derived inside each cell. No LLM sorting pass. (Replaced on 3 December 2026 by family cells holding interpretations; see below.)
- **Recoding allowed.** A card can be moved to another family, or have its side changed from its panel; each recode is logged with a reason and can be reverted from the card. (Codes themselves are read-only on the board since 3 December 2026.)
- **Copies.** Import makes one card per snippet per family (one per code until 3 December 2026); a + icon adds more. Every card counts fully in its family and interpretation, in the matrix and in the co-word script.
- **Ahmed** is an editor.
- **No LLM-written gists.** Cards show the quotation itself.
- **Stack.** React Flow (MIT) for the canvas, Netlify Database for data, CSV snapshots in Netlify Blobs. (ExcelJS added on 3 December 2026 for workbook upload.)
- **Database sleep.** No always-on database; a few seconds' wait after idle is fine.
- **Sign-in** with each person's Wayne State access ID, checked in a Function, with users and sessions stored in the database.
- **Figure 5** is a multilevel typology: each value form read across levels and sides. How value forms integrate with one another is addressed in the Discussion.
- **Off-site copies** go to Kwame's computer; Malak runs the backups.

Settled on 3 December 2026:

- **Interpretations** support meta-interpretation. A labelled rectangle inside one family holds its stickies and a co-value summary (the interaction between buyer and seller that itself leads to value), plus the four service-dominant dimensions: resources, co-creation, integration and value-in-context. Each field shows a short description, and every text field is optional. Each interpretation keeps its members' context, its saved versions and its decision status (Section 7).
- **Shared objects.** Stickies and interpretations belong to the board, not to a person. Anyone can move or edit any of them, and everyone sees the same board.
- **Cells are families.** The grid's rows and columns are higher-order families of codes, given per snippet in the upload's `families` column. A family's codes are listed on its cell for information only. A snippet gets one card per family listed, and each of those cards has its own interpretation, star and position. Side rows and the multi view toggle are dropped. This settles the earlier open question on the sorting view for multi cards.
- **Hedging proposals.** `NEW:` proposals naming hedging or a safe haven count under Financial value, following the axial codebook; standalone diversification proposals keep their own label.
- **Side from parties.** A card's side is derived from the snippet's parties: buyer, seller, or both (two twin cards per family); no `side` column is uploaded. Buyer and seller cards are tinted, striped and badged so they are told apart inside a cell.
- **Core and context.** Buyer and seller cards are core. Snippets with neither party (platform, community, regulator, unattributed) give context cards: they can inform an interpretation, but never start one, are never exemplars, and are counted apart.
- **Workbook upload.** The data set is built in the app from one uploaded `.xlsx` workbook: a `Snippets` sheet (`snippet_id`, `reference`, `snippet`, `open_codes`, `families`, `parties`, and optional stance, page, coder and memo) and an optional `Families` sheet with descriptions. The workbook already carries each snippet's families and parties, so those decisions are made when it is prepared, not in the app. It is prepared from Kwame's and Malak's decisions (the human columns and the party marking), with only the family mapping taken from Ahmed's workbooks. A preview report comes before import. The workbook is prepared offline by `utils/build_upload_workbook.py`, which holds no data; workbooks and data files are ignored by git.
- **Families.** The seven value families of the axial codebook (`NFT_Valuation_Proposed_Axial_Codebook.md`), applied to each snippet's open codes when the workbook is prepared. B5, D1 and D2 are cross-cutting and belong to no family. Snippets with no family go to a No family cell.
- **Saved states.** Anyone can save and name a board state and revert to any saved state; the import saves a protected Initial state, and every revert saves the current board first.
- **Logging grain.** Interpretations are logged once per save, not per keystroke. Anyone can export them to CSV from the Interpretations list.
- **Interpretations are the lowest level.** Inside a family the only grouping is the interpretation; category piles and shared category labels are dropped. Each interpretation holds at least one buyer and one seller sticky, carries a title, its fields and starred exemplars, and replaces the category in Figure 5, Table 2, relations and the exports.
- **No overlap.** A family holds several interpretations, but they never overlap or share a sticky. An interpretation is a container: dropping a sticky in adds it and dragging it out removes it. A snippet that belongs in two readings in one family gets a copy.
- **Sticky-note canvas.** The board is styled as a sticky-note whiteboard such as Mural: family areas with label tabs on a dotted canvas, cards as square stickies tinted by side, and interpretations as labelled rectangles with their note of fields (mock-up in Section 4, which is also the draft of Figure 5).
- **Sources of the upload.** Codes, side and stance are Kwame's and Malak's decisions (the human columns of the adjudicated review). From Ahmed's files only the family-to-code mapping and the family descriptions are taken; his adjudication and classification columns are not used.
- **Party marking is final.** Malak's multi-party marking, with Kwame's answers to her questions, is final. A multi snippet with nothing marked names no party and imports as `unattributed` context, which informs its families without starting interpretations.
- **Snippets with no family are recoded, not given a new family.** B5, D1 and D2 describe how value arises, not what kind, so they do not become a family of their own. Kwame reviewed proposed value codes for the 124 snippets with no family before upload: 77 were recoded with existing codes and 47 that name no value were dropped (Section 3, settled 4 December 2026).

Settled on 4 December 2026:

- **Two-part delivery.** Part 1 builds the whole board as a local Docker stack (`docker compose up`: a Node app container and a Postgres container) and passes the acceptance tests on mock data. Part 2 deploys the same handlers, migrations and browser app to Netlify Functions, Netlify Database and Netlify Blobs. Handlers are written as Netlify Functions from the start so that Part 2 is a change of host (Section 13).

Still open:

- **Board passcode:** whether to add one shared passcode, entered with the access ID, so that knowing someone's access ID is not enough to sign in as them.
- **Relation vocabulary:** the seven relation types stand as a draft until Discussion work begins.
- **Resources field:** one field comparing seller and buyer resources (as specified), or two fields, seller resources and buyer resources, so that each side can be read across cells on its own.
- **Snippet with no side:** one snippet has no stakeholder side in the adjudicated workbook and imports as an unmarked context card unless it is given one.
- **Merging a revised upload:** whether a revised workbook can be merged into a worked board, or always starts a new board version (as specified).
- **Interpretations across families:** an interpretation stays inside one family (as specified), and cross-family reading happens in the Interpretations list and through relations. The alternative is to add meta-interpretation notes that cite several interpretations.
- **Cross-family labels:** with categories dropped, whether interpretations that recur in several families should share a label, as categories did.
- **Status vocabulary:** draft, agreed, contested and archived stand as a draft.
