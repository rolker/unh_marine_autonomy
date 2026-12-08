# Decisions on the tightened draft, change by change (2026-12-08)

Roland closed the review window on `world_store_design_TIGHTENED_DRAFT.md` with no notes
and said: "We need to find a better way for me to digest something this big." Agreed
method: take the 14 rows of the draft's "What this draft changes" table one per message
(before and after, a few lines each; keep, reject or reword), batching the mechanical
merges, then the four items the table leaves unresolved. Nothing is applied to
`docs/world_store_design.md` until the walk is done; the decisions below are applied
together then, with any reworded text shown to him first.

| # | Change | Decision | Notes |
|---|---|---|---|
| 1 | "What follows from the goals" becomes "Principles"; REP 156 and One frame go to "The store's frame", the recording entry to "Sources and the records about them", Vector data to "Features", the two export entries to "Export" | keep | Covers the rename and the moves only; the three new or merged principles are decided as their own changes. Found while presenting it: the section has ten entries, not the nine the table says; and the age rule for uncertainty moved into "Values carry their uncertainty" from "What every gridded type has", a move the table does not list. When applied in docs/, the draft's `../../` link paths revert to the design's own. |
| 2 | New principle "The store informs and never blocks"; the tile-record entry loses its closing sentence; the export half-sentence ("The store informs; it does not stop an export") stays | keep | Approved including the agent's second sentence: "What is unusual about a product is said in its record, and the decision stays with the person or the tool." |
| 3 | New principle "A changed process means a rebuild, never a migration"; the governing principle's sentence stays; the frame and tile-format entries drop "It can change; a change is a rebuild, not a migration" | keep | Approved including the agent's second sentence: "That holds for the frame, the file format and every rule that computes a value." Accepted cost: "Working choice" no longer says on the spot that it can change. |
| 4 | "Out of date is decided from a product's record" becomes one principle; "Kinds of 'no value'" keeps the kind but not the definition; the tile-record entry loses its other-layer sentence; Building's "Whether a tile is up to date..." line goes | keep, reworded | The list's last item reads "...a revised definition, or a layer it was built with, rebuilt for the same place." (agent's wording, Roland's yes), so a partial rebuild elsewhere does not make everything out of date. |
| 5 | The record is stated once, under Building in "What every product records" (three entries: the record, what it is for, same inputs give the same product); the Terms definition stays; Moving data keeps the point in its opening paragraph | keep, with a fix | The draft's garbled clause is replaced: "...so it must be able to tell which it is reading. The operator's display uses the same statement to show live coverage distinctly." The "support item" rewording is decided under change 12. |
| 6 | "The store's frame" absorbs "One frame" and the REP 156 note, each explanation joined to the line it explains ("pipeline" becomes "today's builds" / "Each build") | keep, REP list not repeated | Goal 1 keeps the REP list; the frame section's "Conventions" entry keeps only the status note. Proposed wording, shown to Roland with change 7: "- **REP 156 is a proposal** ([ros-infrastructure/rep#398](...)), open since March 2024 and not accepted as of 2026-10-02." |
| 7 | "Live tiles and rebuilt tiles" becomes "Live data" (its opening and three live entries word for word); its building entries move to "Building"; and, not listed in the table, the separate "Writing tiles and building from recordings" section is folded into "Building", which gets four parts: What every product records, How a build runs, When it has to be done, Writing tiles | keep | Entry wording unchanged; only the sections are rearranged. REP 156 wording from change 6 was shown with this change and not objected to. |
| 8 | New "Export" section (Serves goal 4) with five entries gathered from the old principles' two export entries, the Sources terms sentence and the reader's no-ROS line; goal 4 and "Named uses" unchanged | keep, as drafted | The 12-02 sentence "An export never claims a finer resolution than the data supports" may stay folded as "one resolution, never finer than the data supports": Roland: most likely an agent's wording, no need to keep it as is. |
| 9 | "Named uses" becomes "The aim, and who the design is for": the aim first, then Named uses, then "Two stories that shaped the design" (words unchanged); the section moves up to follow the goals, ahead of "Governing principle" (a move the table does not list) | keep | |
| 10 | "Terms" moves ahead of "What the store holds" and "How the parts fit" | keep | Its words change only under change 12. |
| 13 | "Domain library" becomes "domain access" | already done | The current design already says "Store access and domain access" (likely the 12-02 wording fixes, 84451f8c); nothing to apply. |
| 14 | "How tools read the store" drops its opening "This section is about reading what the store holds. Reading the recordings is part of the pipeline." | keep | |
| 11 | Level entries merged: the reader's "Mixed levels" becomes a clause of "Resolution follows the data"; "A coarse cell says how much of it has data" becomes the last sentence of "Coarser levels are built by a rule that belongs to the type"; the two sit together; the reader's "Coarse cells" entry stays | keep | Accepted cost: the coarse-cell coverage rule loses its own bold heading. |
| 12 | "Support item" and "pipeline" leave "Terms"; their four uses reworded ("Each build converts...", "a detail of today's builds", "that build's choice", "which edition of each datum grid, sound-speed profile or other material used") | keep | "a traditional hydrographic pipeline" stays (ordinary English). Follow-on when applying: "About this document" names "Writing tiles and building from recordings", folded into "Building" by change 7; point it at "Building". |

All fourteen rows decided on 2026-12-08. Left from the draft: the four items it does not
resolve (whether the store "holds" the recordings; whether the build's index and the
reader's index are one thing; which tiles the boat's list is of; that a project can span
several deployments' layers).

## The four items the draft left open

| # | Item | Decision | Notes |
|---|---|---|---|
| O1 | Does the store hold the recordings? | No (option A) | Roland: "it's not practical to keep all the source ros bag files everywhere." "What the store holds" opens with a paragraph on what the store is built from and that it does not hold it; the correction records stay listed as held and moved with the store; "A source does not have to be where its products are" removed as repeated. Wording shown and approved before the edit. |
| O2 | Is the build's index the reader's index? | Two lookups | Agent's recommendation on Roland's "what do you think?": two lookups named by their question, both derived and rebuilt locally; because of O1, the place-to-recordings lookup is built from footprint records that move with the store. "What the store holds" lists footprints; footprint format added as item 10 of the field data management design's list. Wording shown and approved. |
| O3 | Which tiles is the boat's list of? | Its live tiles | The two entries are one "Live delivery" entry: live view tiles made from changed live tiles; the list is of all live tiles, on disk and in memory; the display cache removes only that boat's view tiles missing from the list; everything else by store sync. Follow-on: "Records about sources move with the store" adds footprints. Wording shown and approved. |
| O4 | A project spanning several deployments | Read across deployment layers by tags | One sentence added to "Recordings carry tags". Not chosen: a campaign layer in the field (revisit only if reading across layers is too slow on the boat). The mixed-project tile went to the bathymetry design's list as item 19. Wording shown and approved. |

All four open items decided and applied on 2026-12-08.
