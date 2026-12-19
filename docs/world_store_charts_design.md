# World store: charts design

**Status: started 2026-12-02 as a place to put chart questions. Nothing here is decided
beyond what is quoted from the other documents.** A sub-design of
[`world_store_design.md`](world_store_design.md). Roland, when asked whether each chart is
its own layer: "I think this belongs into it's own design."

## What this document is for

How nautical charts (S-57 ENCs today) come into the store and are read from it: how they
are arranged into layers, what is taken from them, and how a new edition replaces an old
one. What every type shares is in the store's design.

## Decided, moved from the store's design (2026-12-02, unedited)

- **A chart is imported as a depth raster and as features**, both converted to the store's
  frame on the way in. The raster holds the depths. The features hold the rest, and the
  chart says what scale it was compiled at. The chart file is kept as received, for anyone
  who needs the original values.

## Where the chart decisions made so far live

The entries about depths from charts stay in the bathymetry design.

- The entry on how a chart is imported is above, moved from the store's design.
- In [`world_store_bathymetry_design.md`](world_store_bathymetry_design.md), "Depths from
  charts": a place can be covered by several charts at different scales, each kept whole;
  a charted depth range is stored as its middle value and half its width, declared as a
  bound.

## To deal with when this design is worked on

Nothing below is decided.

1. **How charts are arranged into layers.** A layer has at most one tile for a place and
   level, and charts of different scales overlap. Three ways were set out on 2026-12-02:

   | | One layer per chart | One layer per scale band | One layer for all charts |
   |---|---|---|---|
   | Number of layers | one per chart, dozens for a region | about six | one |
   | Overlap between scales | none, each chart is whole | none between bands | the largest scale wins, the others are clipped |
   | Overlap within a band | none | needs a rule | the same clipping |
   | A new edition | rebuild that chart's layers | rebuild part of a shared layer | rebuild part and re-clip neighbours |
   | What a planner can do | pick any chart covering a place | pick a band | take what it is given |

   The agent recommended one layer per chart. Corrected 2026-12-02: the importer
   (`s57_to_geotiff`) no longer does the third. It exports every chart whole since
   2026-08-22 (s57#49, commit a8d8137, checked in the code); only its README still
   describes "largest scale governs". So "each is kept whole" (Roland, 2026-11-30) is
   already how the importer works, and the README is what is out of date.
2. **A chart gives more than one layer**, since a layer has one type: a depth raster and
   features.
3. **The importer's own choices** (read in its README on 2026-11-30): the middle value of a
   depth area with half the range as its uncertainty; uncertainty from CATZOC; the tile
   level from the compilation scale at 0.5 mm.
4. **New editions and updates.** How a new edition replaces the old layers, and what
   `enc_updater` does today. Not read.
5. **Charts beside our own surveys.** NOAA's National Bathymetric Source rates charts
   lowest and uses chart soundings only where the survey behind them is not itself present,
   so the same data is not counted twice.
6. **Chart datum at import.** `marine_vertical_datum` converts using VDatum grids or a
   user-defined datum. Its README states heights "relative to the WGS84 ellipsoid", which
   is the ambiguous wording the store's frame section rules out.
7. **Which chart objects become features**, and how a boundary says what lies beyond it.
8. **Position uncertainty of chart features**, which a chart states only through its zone
   of confidence.
9. **The planner's side**: stepping between scales; treating "might be too shallow" apart
   from "is too shallow" (see the bathymetry design's list, item 14).
10. **Whether the chart entries listed above should move here.**
11. **Rules from past fixes when sites changed** (the store's design states the idea,
    "moving to a new site changes no settings"): "known to be land" is a statement of its
    own and not "no data" (land stored as an elevation of 1.0 became navigable at a tide
    above 1 m; a coarse chart's land painted navigable water as no-go: s57_tools#21, #34,
    unh_marine_autonomy#216, #220, unh_echoboats_project11#481); a datum conversion fails
    loudly outside its model's coverage and never falls back to none; a datum value has one
    home (the lake's existed as two values in two repositories: unh_marine_autonomy#315);
    a new chart edition replaces the old one whole, with the swap checked before the work
    (s57_tools#28, #39). Material:
    `world_store_design_session/research/closed_issues_and_the_store_2026-12-02.md`.
12. **Several charts feeding one tile** (unh_marine_autonomy#339; #316 is still open):
    staging chart cells one after another replaced whole tiles, so the last one staged won
    and coverage was 15.3 % where about 58 % was expected. The result must not depend on
    the order of import, and a superseding import removes what it no longer covers. If
    each chart becomes its own layers (item 1), the first half goes away.
13. **Material fetched from outside is checked before it is kept**: a server error returned
    as a normal response was cached as a tile and stayed (camp#177); renamed and retired
    chart cells (s57_tools#28).
