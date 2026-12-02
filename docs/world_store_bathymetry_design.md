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

- **A safety decision never reads a value that can hide a shoal.** A planner may work at a
  coarse level, as a long transit needs, when it reads the shoalest value and knows how much
  of the cell has data. A mean never clears water. Where a coarse cell does not clear, the
  planner looks finer or stays out.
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
- **What counts as one survey**, for the rule that one survey supplies the value at a place.
  For our own data, possibly one deployment.

## Waiting to be brought in

Not written here yet. Each needs Roland's word before it becomes part of this design.

- From [`world_store_roadmap_notes.md`](world_store_roadmap_notes.md), kept there as input
  for this document: the overview bands of a depth tile (shoalest, mean, count, spread);
  the candidates and measurements for combining uncertainty; the formula that picks a depth
  tile's resolution.
- From the research on the Navigation Surface
  (`world_store_design_session/research/navigation_surface_ideas_2026-12-02.md`): that the
  shoalest value of a coarse cell should be the shoalest of the finer cells' estimates and
  not the shoalest single sounding (proposed to Roland, not yet answered); horizontal
  uncertainty in the safety rule; a floor on uncertainty for errors that soundings share.
- From the research on a coarse cell's uncertainty and on sound speed, in the same folder.
- Which bands a depth tile has at its finest level, including anything CUBE produces.
