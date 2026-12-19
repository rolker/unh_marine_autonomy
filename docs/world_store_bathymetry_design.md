# World store: bathymetry design

**Status: started 2026-12-02. A sub-design of [`world_store_design.md`](world_store_design.md).**
Roland asked for it when depth-specific answers were accumulating in the store's high-level
design ("start it and move the relevant stuff"). The entries below marked as moved were
taken from that document unedited on 2026-12-02; their history is in its change log. The
discussion behind them is in [`world_store_design_session/`](world_store_design_session/).

## What this document is for

The store's design says what every type shares and how the parts fit. This document holds
what is true for depths only. The test for where a sentence belongs: would it still be true
for sidescan and backscatter? If not, it belongs here.

It covers the depth surfaces, the soundings they are built from, depths taken from charts,
and the planning depths a robot's planner reads.

## What it inherits

Everything in the store's design applies: one tile grid and one frame, tiles at the
resolution the data support, bands that describe themselves, an uncertainty that says what
it means, a record on every tile, layers and their definitions, rebuilding from the
recordings as the default, and uncertainty that grows with the age of the data. Nothing
here overrides it.

Decisions here are open to change as they are implemented and tested (Roland, 2026-12-02).
Where a decision follows established practice and where it deviates is tracked in
[`world_store_practice_register.md`](world_store_practice_register.md).

## Soundings

*Moved from "Writing tiles and building from recordings".*

- **The build writes its corrected, positioned soundings as a product**, in tiles on the
  same grid as everything else. Depth surfaces are built from these soundings, and a tool
  shows them as a point cloud, so the points and the surface agree by construction.
- **A sounding names the recording and the ping it came from, and carries its uncertainty.**
  A mark made by a person refers to it by that name.
- **The recordings stay the authority.** The soundings can always be rebuilt from them. When
  a correction changes, the soundings of the affected recordings are rewritten, and then the
  surfaces built from them.
- **A sounding's record says which corrections, position and sound speed it was made with**,
  the same as a tile's.

## How it works today

*Moved from "Live tiles and rebuilt tiles" on 2026-12-02.*

**Today**: the live CUBE node reads live data, not bag files; it saves its tiles to a draft
directory at an interval and reloads them when it starts. The costmap's bathymetry layer
reads the depth store's layers from disk, the draft layer included, but does not yet re-read
them as the boat surveys. Live view tiles reach the operator as `SonarVisualizationTile`
messages.

## Building depth surfaces

*Moved from "What every gridded type has". The first entry was the depth part of "How
passes combine is stated per type".*

- **Depth combines the passes of one survey statistically.** Where surveys of different
  dates cover a place, by default one supplies the value, chosen by an order the layer's
  definition states, and each cell says which survey it came from. A definition can choose
  otherwise, such as blending, and says so.
- **Earlier data can guide a build without supplying its values.** An example is priming
  CUBE with an earlier surface, so that soundings from a fish school or a wrong sonar range
  setting are rejected. The tile's record names the layer used as the guide. A sounding
  rejected against the guide is kept and marked, and the build reports how many there were,
  because a real change in the seabed looks the same as bad data. How earlier data is best
  used this way is to be settled by implementing and testing it.

## Depths from charts

*Moved from "How tools read the store" and from "Features".*

- **A place can be covered by several charts at different scales.** Each is kept whole, at
  the resolution its scale supports, and says what scale it was compiled at. The reader can
  list what covers a place. Which chart a plan uses, and when it steps to a finer one, is
  the planner's choice.
- **A charted depth range is stored as its middle value and half its width**, and the raster
  says that this uncertainty is the half-width of a range, not a standard deviation. A
  planner can then tell "might be too shallow" from "is too shallow", and treat the first
  with caution instead of as no-go. How it does so is the planner's choice.

## Reading depths for a decision

*Moved from "How tools read the store" and from "Features".*

These rules are the starting point for the planner and the costmap, which are consumers
and own how they read depths. They are settled by testing with those consumers, not fixed
by the store's design (Roland, 2026-12-09).

- **A safety decision never reads a value that can hide a shoal.** A planner may work at a
  coarse level, as a long transit needs, when it reads the shoalest value and knows how much
  of the cell has data. A mean never clears water. Where a coarse cell does not clear, the
  planner looks finer or stays out.
- **The shoalest value of a coarse cell is the shoalest of the finer cells' estimates
  beneath it**, not the shoalest single sounding, which grows shoaler with the number of
  soundings whether or not the seabed does. (Added 2026-12-02, Roland; from the 2002
  Navigation Surface paper's example of 0.55 m of shoal bias for 8000 soundings with 0.15 m
  of noise.)
- **A feature can carry a depth**: the least depth over a wreck, a rock or an obstruction,
  with its uncertainty, how it was obtained and by whom.
- **The planning depths honour a feature's depth** where it is shoaler than the surface,
  even where sonar covers the place. The depth layer keeps its computed value, so what a
  person set and what was computed stay apart. An export that needs them merged, such as a
  BAG with designated soundings, merges them then.

## Open questions

*Moved from the store design's open questions.*

- **The uncertainty of a coarse cell.** How it is computed is not decided. Whatever is
  decided has to be statistically sound, and has to agree with common practice where that is
  practical and the practice is correct. Display can do without it; planning from coarse
  levels needs the uncertainty of the shoalest value. Candidates and measurements are in the
  roadmap notes.
- **What stored soundings cost** in disk and build time. Not measured.
- **How much weight manual cleaning gets.** Nobody wants to clean by hand, but target
  searching and marine archaeology may need it to make the data usable.
- **The rule for which water measurement or estimate a build uses.**
- **What counts as one survey**, for the rule that one survey supplies the value at a place.
  For our own data, possibly one deployment.

## To deal with when this design is worked on

Roland, 2026-12-02: "the point of the spliting out the sub design is to not need to worry
about it now, so write what we need to remeber to deal with it when we focus on the bathy
design." Nothing below is decided. Each item says where its material is.

**Questions put aside**

1. **The uncertainty of a coarse cell** (open question above). Material:
   `world_store_design_session/research/coarse_cell_uncertainty_2026-11-30.md` (no standard
   prescribes it; GDAL's rules; a recommendation of two variances for the mean, and for the
   shoalest value the supplying cell's uncertainty); the candidates and measurements in
   `world_store_roadmap_notes.md`; and from the Navigation Surface research, that errors
   soundings share (tide, sound speed, draft) do not shrink with count, for which the 2002
   study set a floor of 0.2 m.
2. **The rule for how uncertainty grows with age.** The principle is in the store design.
   Starting candidate from the 2002 paper: a coefficient per place times the age, added to
   the measured uncertainty and capped, with events (a storm, dredging) as separate
   records. NOAA's hydrographic health model and Bongiovanni et al. 2021 were seen in
   summary only.
3. **Horizontal uncertainty in the safety rule.** The rule is vertical only. Where position
   is poor (old surveys, charts) a shoal may be beside where the data puts it. The 2002
   paper's "defocusing" is the established answer. Not put to Roland.
4. **The order by which one survey supplies the value** across surveys of different dates.
   NOAA's National Bathymetric Source uses: best quality after allowing for age, finest
   resolution, least depth. Needs a quality measure per survey. Also what counts as one
   survey (open question above).
5. **Priming CUBE with earlier data**: how, with what settings, and how much real change it
   would reject. To be settled by implementing and testing (Roland). Nothing was looked up
   about CUBE's own support for a prior surface.
6. **Whether a continued CUBE tile equals a rebuilt one.** Order may matter; to be measured.
   The working state to save was listed from memory of Calder and Mayer's paper, not
   checked: every hypothesis at each node, the outlier filter's queue, the recordings
   already in, the definition's revision.
7. **Rejected soundings.** Kept and marked when rejected against a guide surface (decided).
   Whether every rejected sounding is kept with a mark is not decided.
8. **Whether a sounding carries its backscatter value.** Not asked for; noted when
   soundings became a product.
9. **The file format for stored soundings**, and their cost in disk and build time (open
   question above).
10. **Which bands a depth tile has at its finest level**, including what CUBE produces
    (number of hypotheses, hypothesis strength). The roadmap notes hold the overview bands
    (shoalest, mean, count, spread) and the formula that picks a depth tile's resolution
    (register R13, uma#386, uma#395).
11. **A stated target for soundings per cell** when choosing a tile's level. NOAA uses at
    least 5 soundings per node and 15 points per cell for variable resolution.
12. **Whether a value is a point or stands for its cell's area.** BAG says node; this design
    does not say. It matters most for the shoalest value.
13. **Sound speed.** Which measurement or estimate a build uses, and the loop where sound
    speed is estimated from depths that are then rebuilt with it. Material: the two
    sound-speed research reports of 2026-11-30 in the research folder, and the
    side-thoughts queue.
14. **The costmap's side of charted depth ranges**: treating "might be too shallow" apart
    from "is too shallow". Owed, read-only: what the bathymetry layer does today with the
    chart raster's uncertainty. (The chart importer's "largest scale governs" clipping,
    noted here earlier, was withdrawn from the code on 2026-08-22; only its README still
    describes it.)
15. **Interpolated cells and their uncertainty.** The store design says a filled cell says
    so. The 2002 paper grows the uncertainty with distance from data and with roughness,
    and caps it where sidescan shows no significant contact.

16. **A position bias shared by a whole pass, and adjusting passes where they cross.** From
    rolker/ice_cube's CUBE-derived estimator: the bias does not average down within a pass,
    a node's uncertainty keeps a noise part and a bias part, one bias per pass is estimated
    from crossings with a prior, and the result does not depend on the order of the
    soundings. Summary in `world_store_navigation_data_design.md`; its own description is
    `docs/howto/ice-cube.md` in that repository. Bears on items 1 and 6.

17. **What makes the live builder robust to a power cycle** (the store's design states the
    idea; these are the rules past fixes point to): a tile is saved before it leaves
    memory; a tile loaded again behaves exactly as if it had never left, including its
    guide surface (cube#118, where a reloaded tile silently lost outlier rejection); a
    power cut costs at most the live data since the last save; memory is bounded by the
    working window and not by the survey (cube#92, cube#93). Also from the same research:
    a build says per tile whether its guide was actually applied, and a guide works at
    whatever level it exists (cube#115, cube#119).

18. **Live inputs to a depth decision have an age, and a stale one fails closed.** A dead
    publisher's last water level kept clearance high (unh_marine_autonomy#223). The store's
    "out of date" covers built products only.

19. **A tile that mixes two projects' recordings** (from the store's design, 2026-12-08). A
    deployment layer can hold recordings of two projects when a boat did two jobs in one
    deployment. Showing only "gathered so far in this project" then needs the tile's record
    of its recordings; how a display treats such a tile (shown whole, flagged, or rebuilt for
    the project) is not decided.
20. **A coarse depth cell as the middle value and half-width of its range** (from the store's
    design, 2026-12-09). The four bands of a coarse cell (shoalest, mean, count, σ) could be
    replaced or joined by the middle of its shoalest and deepest with half the spread, the
    form a charted depth range already has, so a planner reads charts and coarse survey
    cells one way. Open: how it combines with the survey's own σ, and what the Massabesic
    measurement (a mean hid the shoalest by more than σ in 56 % of cells) says for it.

**Parked by Roland, listed so they are not lost**

- Recording where a person searched and found nothing, and per-area feature detection
  (2026-12-01).
- BAG contents the design does not hold; BAG stays interoperability only (2026-12-02).
- How much weight manual cleaning gets (now among the open questions above).

**Sources to obtain**

- Smith's 2003 UNH thesis, "The Navigation Surface: A Multipurpose Bathymetric Database".
  No copy was found online; probably available at CCOM.
- Natalie Cook's UNH thesis (defended 2026-09-14), on forecast-model sound speed.
- Calder and Mayer's CUBE paper, to check item 6.
