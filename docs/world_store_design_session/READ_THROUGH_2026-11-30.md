# Read-through of the design document (2026-11-30)

The design document was edited block by block on 2026-11-24 and 2026-11-30 and had not been
read end to end since. This is an agent's read of the current sections (goals to open
questions), looking for statements that disagree, terms used without a definition, and things
a statement depends on that nothing provides. **Findings only; no edit was made.** Roland has
not seen or ruled on any of them. Line numbers are of the document at commit f07bc4dd.

## Statements that disagree

1. **Charts: "resolution" against "features".** "A place can be covered by several charts at
   different scales" says each chart is kept "at the resolution its scale supports" (line
   257). It was written an hour before "A chart is imported as its features" (line 380). A
   chart kept as features has a compilation scale, not a resolution; the resolution belongs
   to a raster made from it.
2. **Chart depths and the store's frame.** "Conversion happens on the way in" (line 161) and
   heights are ellipsoidal, but "a depth area keeps both its limits, a sounding its value"
   (line 380) reads as the charted values, which are relative to chart datum. Nothing says
   whether a feature's depth attributes are stored as received, converted, or both.
3. **"Being gathered now" is defined two ways.** The labels section says it "is built from
   the live stream" (line 179). The live-session entry says an earlier deployment's
   unprocessed live tiles are also built from the live stream and are told apart by session
   (line 209). By the labels alone they would count as "now".
4. **The build record's unit: open question against a settled entry.** "How big a unit a
   build record covers" is open (line 420), while "each tile's record says what it was built
   from" (line 319) and "a build reports an outcome for every recording" (line 321) already
   give two units: the tile, and the build. The open question may be answered, or needs
   rewording to what is still open.
5. **Exported products and the frame.** Goal 4 says an exported product is "a copy of what
   the store holds, with its frame" (line 46). "One frame" says conversion to chart datum
   happens "where a person reads a value" (line 98). A GeoTIFF handed to someone for
   traditional software is a person reading values. Roland's second story (2026-11-30)
   meets this.
6. **"Deployment" now has three meanings.** Roland's deployment (one boat, launch to
   recovery; line 211 and goal 2); "where a surface is built is a deployment choice" (line
   223, meaning how the system is set up); and "the platform's own deployment document"
   (line 331). The second and third should be worded differently.

## Things a statement depends on that nothing provides

7. **Coverage of a coarse cell.** "Coarse cells" needs to know which children have data (line
   263), and the safety entry needs "how much of the cell has data" (line 267). "What every
   gridded type has" does not require a coarse cell to carry that; the count is only in
   depth's own rule, in the roadmap notes.
8. **"Searched, nothing found" for features.** "Kinds of no value" (line 104) includes
   "surveyed with nothing found". For contacts that needs a record of where someone looked.
   The Features section has none, so "no contacts here" and "nobody looked here" read the
   same.
9. **"Stale".** A kind of "no value" (line 104) with no statement of what makes data stale
   or who decides. "Every product says when its data was observed" supplies the date; the
   rest is presumably the consumer's, and that is not said.
10. **How records about sources move.** "Moving data between machines" covers tiles and
    recordings. Corrections, exclusions and tags also have to reach every machine that
    builds ("the boat and the operator station each build from the recording they hold"),
    and two machines can edit them independently. Nothing says how they move or what happens
    when they differ.
11. **Features in sync.** Store sync is described for tiles only (line 402).
12. **Sounding identity.** A person's cleaning mark "can be recorded" (non-goals), which
    needs a sounding to have an identity. That identity (source, raw receive time, beam) is
    in the roadmap notes, not in the design.
13. **The survey index.** The existing index from a place to the recordings that cover it
    (`marine_survey_index`) is not mentioned in the design. "A tool reads ... the recordings
    only for what it does not, such as the individual pings" (line 248) depends on it. It
    keys bags by path, size and modification time, against "a source is identified by its
    content" (noted in the roadmap notes as work to do).

## Terms used without a definition

14. **Layer** (lines 250 to 256), **product** (lines 137, 246, 306), **type**, **a tile's
    record** against **the build record** (lines 183, 215, 319), **support item** (line
    320), **the pipeline** (lines 135, 241), **domain library**, **navigation surface**,
    **live session**, **level**, **GGGS** (line 343, not expanded and not linked). The
    picture drafted on 2026-11-30 defines the first four; it is not in the document.
15. **"The pipeline section"** is promised twice (line 241 and "About this document"). On
    2026-11-30 Roland questioned whether it can be written while parts are research.

## Smaller things

16. "What the store holds" lists features as "contacts, shorelines and boundaries" (line 136);
    the Features section adds "the objects of a chart". Its first line lists casts but not
    forecasts or other people's surveys, which the water entry two lines below relies on.
17. The labels section's "built from: the live stream, or the recordings" (line 173) has no
    value for a received product, a product made from other products, or a modelled one.
    The section is provisional.
18. The governing principle lists "the labels" among structural decisions while the labels
    are provisional.
19. "Every product says when its data was observed" sits under "Writing tiles" with a blank
    line before it (line 306); it applies to every product.
20. "Named uses" does not include the two uses from Roland's stories of 2026-11-30: a
    product for someone not versed in ROS, and the lab for bringing research into the
    pipelines.
21. "The baseline ready for the next field season" (line 280) will age; a year would not.

## Not found

No statement was found that contradicts a goal. Nothing in the current sections still uses
rev 3's states, section numbers, STAC or fingerprints, apart from the open questions that
name them as candidates and the direction note's stub.

## Status of the 21 findings after 2026-12-01 (the agent's pass, not checked by Roland)

Line numbers above are from 2026-11-30 and no longer match the document.

| # | Finding | Status |
|---|---|---|
| 1 | Charts: "resolution" against "features" | withdrawn 2026-12-02: the depths are a raster |
| 2 | Chart depths and the store's frame | fixed 2026-12-02: converted on the way in, the chart file holds the original |
| 3 | "Being gathered now" defined two ways | fixed 2026-12-01 |
| 4 | The build record's unit | fixed 2026-12-02: open question removed |
| 5 | Exported products and the frame | fixed: export converts, goal 4 reworded |
| 6 | "Deployment" has three meanings | fixed 2026-12-01 |
| 7 | Coverage of a coarse cell | fixed 2026-12-02 |
| 8 | "Searched, nothing found" for features | parked by Roland (side-thoughts queue) |
| 9 | "Stale" undefined | fixed 2026-12-02: reworded to "out of date" |
| 10 | How records about sources move | fixed 2026-12-02 |
| 11 | Features in sync | fixed 2026-12-02 |
| 12 | Sounding identity | fixed: a sounding names its recording and ping |
| 13 | The survey index absent from the design | fixed 2026-12-02 |
| 14 | Undefined terms | fixed 2026-12-02: section "Terms"; "navigation surface" held for a rename |
| 15 | The pipeline section promised | fixed 2026-12-02: the promise is withdrawn, four deferred items became open questions |
| 16 | Features list wording | fixed 2026-12-02 |
| 17 | The labels section's "built from" | closed with the section's removal |
| 18 | The governing principle lists "the labels" | fixed |
| 19 | Layout of "Every product says when its data was observed" | fixed 2026-12-02: moved to "What the store holds" |
| 20 | "Named uses" lacks Roland's two uses | fixed 2026-12-01 |
| 21 | "The next field season" will age | fixed 2026-12-02 |

## Findings 1 and 2 discussed, 2026-12-02

The agent proposed (1) rewording "at the resolution its scale supports" to "as its
features", and (2) keeping a chart's depths as charted, relative to chart datum, as an
exception to conversion on the way in. Roland did not accept either: "The chart is imported
as both a raster for the depths, converted to ellipsoidal, and vector for the rest, also
converted to ellipsoidal I think. The original charts should still be around if anyone
needs to look at the original data".

So: no exception to conversion on the way in; the chart file, kept as received, is where
the original values are; depths are a raster, the rest is features. Finding 1 is withdrawn
(a depth raster does have a resolution). This differs from the entry agreed on 2026-11-30,
"A chart is imported as its features ... a depth area keeps both its limits", which had the
depths as features and the raster as a product made from them. A reworded entry was put to
him.

The agent then asked whether the raster should also carry the shoal limit as its own band.
Roland: "So, the situation that brought me to decide to try midpoint plus uncertainty is
from the massabesic depth contours where the 0 to the next contour area was treated as
no-go if being conservative. The mid plus uncertaintiy that suggests that depths could be
zero was meant to have the planner allow the area, but be cautious about it. I think to do
that the conversion to a costmap had to take that into account. What do you think?"

The agent agreed and withdrew the band: the shoal limit of that area is 0, so a band of it
brings the no-go back; middle value and half-width hold the same information; the decision
is the costmap's (no-go, free, or allowed with caution). The one thing the store must get
right is the kind of uncertainty: a half-width is a bound, and read as one standard
deviation widened to 95 % it gives about -2.4 to 7.4 m for a 0 to 5 m area. Written into
the design document on his yes. Findings 1 and 2 are closed. Owed, read-only: check what
the costmap's bathymetry layer does with the chart raster's uncertainty today.

## Check asked by Roland, 2026-12-02: was anything with a good use removed?

Roland, on the index: "let's make sure we don't remove items from the design that has a
good use. We can change it if we have a better alternative." The agent read the parts of
`world_store_roadmap_notes.md` that bear on exploring data (the direction note of
2026-10-01, rev 3 section 6, the record and views entry, the consumer contract). Not read
for this check: the sections on categories, source identity, the frame, the overview bands,
the fold rule, water, features, fingerprints, processes and the owed list.

Found in the notes, with a use, and not in the design document:

1. **The explorer loop** (Roland's direction, 2026-10-01): select a small box, get its
   pings, run the real estimator with its parameters, view the result, save the parameters
   as a record, and let a batch run apply them over the site with the same code. "What gets
   tuned is the algorithm's parameters, never the data." Maps onto today's terms: the
   parameters are a definition's settings, the pings are the stored soundings.
2. **Per-tile geometric error** (uma ADR-0013, uma#395): each tile says the error
   introduced if it is drawn and its children are not, and a parent's is never smaller than
   its children's; absent means absent, never zero. It is what lets a tool "pick a level
   from what is on screen" with one selection rule.
3. **A licence on received data**, marked undecided on 2026-11-30; matters when sharing a
   product built from someone else's survey or chart.

Also there and partly covered: "one index across tiles, features and raw pings" (the design
now has the index from a place to recordings and passes, and products found by asking the
reader); NBS's hierarchy as the documented default order for what are now the planning
depths (input for that library's design).
