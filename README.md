# 🌳 Here-Di-Tree

A tiny, FOSS, **local-first** family-tree editor — a self-hostable alternative to familyecho.com.

**One HTML file. No dependencies, no build step, no server, no account.** Your data lives only in your browser and in the files you export. Works fully offline.

## Run it
Open `index.html` in any modern browser:

```bash
open index.html          # macOS
```

Or serve it (only if your browser restricts `file://`):

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Features
- **Click-to-build:** click any card → add parent, partner, brother/sister, or child. A blank tree starts from **+ Add person**.
- **Per-person details:** given/surname, gender, **photo** (auto-downscaled circular avatar), **profession**, birth & death **dates and places**, **cause of death**, living flag.
- **Options panel** (⚙ Options): choose which fields show on cards (profession, birth/death date & place, death cause, age — cards auto-resize), a **Date format**, **connecting-line** thickness/dash for partner vs parent links, and a **Tree view**:
  - *Full* — the whole tree.
  - *Partial* — shows only the neighbourhood (within N generations) around an **active person**, always keeping whole families intact. **Click any card to re-root** the view on that person: their relatives appear and distant branches hide, so you *navigate* a big tree by clicking (like Family Echo). Starts rooted at the home person.
  - *Multiple* — breaks a cross-linked tree into a **forest of clean sub-trees** by duplicating any person who appears in more than one family; duplicates are faded and linked by a numbered/coloured **badge**. This side-steps the hard DAG-layout problem and guarantees no overlaps.
- **Automatic tidy layout:** couples joined by a bar, children on a sibling bar below, subtrees shifted so nothing overlaps. Drag any card to nudge it; **Re-tidy** recomputes.
- **Camera follows selection (focus + context):** click a person and the view smoothly recenters and zooms to a readable level; newly-added relatives are automatically brought into view, so the screen adapts as the family grows. Any manual pan/zoom cancels the animation.
- **Names always fit:** long names auto-shrink, then ellipsize, and are hard-clipped to the card — never overflowing. Hover a card for the full name.
- **Short surnames** toggle: render long surnames as initials (e.g. *Madhugiri Lakshminarayan* → *M. L.*) without changing the stored data.
- **Themes:** Light / Parchment / Slate.
- **GEDCOM import *and* export** — round-trips with Gramps, Ancestry, MyHeritage, Family Echo, etc.
- **Also export:** JSON (native re-import), SVG (styleable in Inkscape/Illustrator), and Print / Save as PDF.
- **Autosave** to the browser (localStorage). Use *Save as JSON* for a real backup.

## How it works
- **Data model:** `people` (individuals) + `unions` (a couple and their `children[]`) — mirrors GEDCOM's `INDI`/`FAM`, so GEDCOM import/export is close to a direct mapping.
- **Layout:** generations via constraint relaxation (partners share a level; a child is one below its parents), then a Reingold–Tilford-style tidy pass that lays out each child subtree and shifts it as a unit so families never collide.
- **Rendering:** plain SVG. Manual drag positions are remembered until you hit *Re-tidy*.

## Known limitations / roadmap
- **Sibling vs. spouse ordering:** when a *middle* child is married, their spouse sits between siblings (inherent; Family Echo does the same). Drag to taste.
- **Multiple marriages:** only the first partner is placed adjacently; extra unions still connect.
- Planned: undo/redo, per-person notes/sources, richer print page (title block, legend), GEDCOM dates/places round-trip polish.

## License
MIT — see [LICENSE](LICENSE).
