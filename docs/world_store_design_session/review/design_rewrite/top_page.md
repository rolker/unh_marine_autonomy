# World store design

## Purpose

*(kept 2026-12-16)*

Provide a common data backbone for marine robotics, starting with seafloor mapping from the
surface.

Marine robotics comes first in that sentence. Seafloor mapping from the surface is the case
we start with. Other cases stay open, such as camera data for collision avoidance, targets
in the water column and underwater vehicles.

## How the parts fit

*(text kept 2026-12-16; redrawn diagram kept 2026-12-17)*

```
 Sources ───────────────┐
 Records about sources ─┼─► Build ─► Layer ─► Reader ─► Clients
 A layer's definition ──┘              │
                                       └─► a source for another layer's build
```

- **Sources** are recordings and other material as received: bag files, charts, datum
  grids, sound-speed casts, forecasts and other people's surveys. A build reads them and
  doesn't change them. The store doesn't hold them, so they can be on another disk or
  another machine.
- **Records about sources** are corrections, exclusions, tags and footprints. They are
  written in the store, and a build applies them when it reads a source.
- **A build** follows a layer's **definition**: the layer's type, which sources it takes,
  and the rule and settings that turn them into data.
- **A layer** is everything one definition made: tiles for the gridded types (depth,
  backscatter and sidescan), soundings, features, or water profiles. Each of these has a
  record of what it was built from. A layer can be a source for another layer's build.
- **Clients** read layers through one shared reader. A client that needs several layers
  combined for its own use, such as a planner's depths, does that on its side.

## What the store is used for

*(kept 2026-12-17, with the list of uses reworded)*

The store serves the robot during a mission, the operator during and between missions,
and the people who work with the data afterwards. The uses named so far are examples, and
the list is open:

- the robot's navigation and coverage planning, including the depths its costmap reads;
- the operator's view of charts, coverage and data quality;
- exploring a survey shortly after a mission, with every type of data together;
- a product exported for someone whose software doesn't read ROS data;
- marine archaeology and object search;
- other uses of sonars and related sensors;
- a public view of where a boat is and what it has covered.

**A lab.** Another use of the store is as a lab, where we explore how to take research done
here at CCOM and put it to use in our pipelines for marine robotics. A method is tried on
data we already hold before a pipeline uses it.

**The traditional hydrographic chain.** The store does not set out to replace it; it runs
alongside, and export feeds it. The store processes data automatically to judge its quality
and to show what a final product would look like. If that processing turns out good enough
for others to adopt, that is welcome.

## Rules for every theme

*(kept 2026-12-17)*

Six rules hold in every theme. Each is given in full on the rules page.

1. **Misleading data.** A client must be able to tell what the store actually knows about a
   place. The reader keeps these cases apart from real data and from each other: places
   never surveyed, places surveyed where nothing was found, products older than their
   inputs, tiles that could not be read, and a store that could not be found.
2. **Losing data.** Most of the store can be rebuilt from recordings. A few things can't:
   records written by people or tools, tiles on a machine that can't reach their
   recordings, and data a builder hasn't written to disk yet. The store's tools must not
   delete or overwrite these.
3. **Running on the boat.** On the boat, real-time navigation comes first. The store's
   programs keep fixed limits on memory and message size, and after a power loss every tile
   that was complete is still readable.
4. **Reporting instead of restricting.** The store does not stop the boat or an operator
   from using data. If something about a product is unusual, its record says so, and the
   person or program using it decides what to do.
5. **What clients need.** The store gives its clients the data they need to do their jobs.
   Each client makes its own decisions, such as safety margins, from that data. We don't
   add a layer made for a single client.
6. **Reuse and restraint.** Where a choice makes no difference to our goals, we do it the
   way established hydrographic practice does, NOAA's in particular. A feature is added
   when one of our uses needs it. The store is not a general GIS.

## The themes

*(reviewed one theme per message from 2026-12-17; each paragraph carries its own mark)*

Each theme has its own page with the detail.

**During a mission.** *(kept 2026-12-17)* While the boat collects data, the live process
builds a live layer from ROS topics. Only that process writes and reads the current
session's live tiles; it feeds the operator's display and may feed the costmap. The other
layers stay fixed during operations, apart from allowed exceptions such as a new chart
edition. The reference data the boat needs is on the boat before the deployment. The
operator sees coverage and can tell that data is flowing, over a link with limited
bandwidth. Live tiles are available right away but can be missing pings, because the live
builder drops data when its queues fill. Tiles rebuilt from the recordings have every ping
and come later. The planner and the operator's display work from either kind and can tell
which one they are reading.

**After a mission.** *(kept 2026-12-17, in three steps)* The data is collected once, as ROS
bags. The recordings can be exported to raw hydrographic formats such as GSF and XTF, so a
traditional pipeline can take the data in without it being recorded a second time by survey
software. Once a deployment's recordings are on a machine that can process them, the
processing can be started automatically. A server might be set up to do that, while another
machine might wait for someone to give an explicit OK before any processing starts. Either
way, the processing itself runs without manual labour and produces good representative
products, good enough to judge the quality of the data and to see where the gaps are. That
lets us explore the data shortly after a mission, with all of it seen together. The same
processing produces the reference data that goes back on the boat, or is produced on the
boat, so that for the next deployment the boat can use the processed data to plan the
remaining coverage and for safety of navigation. Before we apply a processing method to a
whole survey, we try its settings on a small area, using the same code as the full build.
Someone who doesn't work with ROS can get a product in a form their own software reads,
such as a GeoTIFF. The store keeps the flags that automatic filters or a person have put on
soundings, and a rebuild applies them again. We don't plan for cleaning data by hand to be
part of the normal workflow.

**Sources and builds.** *(kept 2026-12-18, in two parts)* The store is built from source
data. For us that is ROS bags for the data we collect, and native formats for supporting
data such as ENCs and datum grids. We try to stay agnostic to the source data format, but
not at the expense of complicating ROS bag support. The store doesn't hold the recordings
themselves, because it isn't practical to keep all the source bags everywhere; they can be
on another machine or a shared drive.

The bags should include all the data needed to process them, such as datum information,
sonar settings and other relevant metadata, so that in post processing a user doesn't need
to specify anything more to produce the store's products. Where a value is missing from a
recording, the build doesn't fill it in with a guess or a default.

We don't change a recording after it is made. When something in a recording needs fixing,
such as a sensor clock offset or a wrong mount offset, we write the fix down once as a
correction, and the build applies it each time it reads that recording. Recordings can also
carry tags that can be edited later, such as the project they belong to. We identify a
source by its content and not by its file name or date, so that two copies on different
machines count as the same source, and a bag that has been rewritten counts as a different
one.

Each layer has a definition that says what
type of data it holds, which sources it takes, and which rule and settings turn those
sources into data. Each product has a record of exactly what built it: the recordings, the
corrections and exclusions, other material such as datum grids, and the version of the
code. With the recordings and these records, any product can be built again. We also use
the record to tell when a product is out of date, which is when newer or changed sources
exist than the ones it was built from, for example a new recording or a changed correction.

Reading the recordings again can be too slow for some uses, such as exploring data
interactively, so a build can also store intermediate results. Soundings are the first of
these. A rebuild can cover a whole layer, or a part as small as a handful of tiles, which
lets a developer build and check a few tiles without building the rest of the layer. A
rebuild replaces a layer's tiles one at a time and doesn't delete the old tiles first, so
if it stops part-way, every tile in the layer is still a complete tile, old or new.

**Making the data work together.** *(kept 2026-12-18, in four steps)* The store keeps
all the data we have for an area together, so that data of different types and from
different surveys can be used together. Everything in the store is in one common reference
frame, with heights given above the ellipsoid, and data from different pipelines is brought
into that frame when it is built. The uncertainty of positions and heights is recorded so
clients know how to treat the data.

Gridded data, which means depths, backscatter and
sidescan, is stored in tiles on one global grid. The grid is the same for every gridded
type, so a place has the same tile address in each type, and a read, a rebuild or a copy to
another machine handles only the tiles it needs. Each gridded type also has coarser levels,
so that a large area can be read or displayed without reading every fine tile. Which grid
we use and which file format a tile has are working choices, described with the tile grid.

A tile has one or more bands, and the tile file states
what quantity each band holds. Values are stored with their uncertainty. Where we haven't
agreed on a rule for computing a band, such as the uncertainty of a coarse cell, the band
is left empty and the tile records that; the build doesn't write a guessed value. Where a
layer combines surveys of different dates, a client can find out which survey each value
came from and when it was observed.

Layers hold vector data as well as gridded data. Features, such as a shoreline, contacts or
the objects on a chart, are stored as vector data, and the features made by one definition
form a layer in the same way that tiles do, with the same kind of record of what built
them. The store keeps layers separate. A layer's definition ranks the sources inside that
layer, and a client that needs several layers combined, such as a planner's depths, decides
the order between layers itself. All clients read through one shared reader. A client can
ask for a box or for the values at a single point, and the answer lists each layer that
covers the place with its value there, or with the reason if it has no value there.

**Several machines.** *(kept 2026-12-18)* There is more than one store. A boat, the operator's machine
and a machine ashore each hold their own, and some of them are connected only by a link
with limited bandwidth. The same build code runs on any of them, and which machine does
which job is written in each platform's setup. Stores are copied between machines as
ordinary files, using an existing tool. A product's record names its sources by their
content and holds no file paths, so moving recordings to another disk or machine doesn't
break it.

A machine doesn't need to hold the recordings behind everything in its store. Tiles copied
from another machine can stand in for data that can't feasibly be present on this machine,
and a layer can be built from other layers alone. For example, a boat can hold a
reference layer that was loaded before the deployment, and build its own layer from that
and the recordings it collects. When a machine receives a copy of a tile it already holds, it
compares the two records. If one tile was built from everything the other was, that one is
used; otherwise the tile is rebuilt from both sets of inputs, on a machine that holds them.

The design covers several boats working together in one area. The boats can exchange their
layers with each other, and the operator can gather the layers from each boat. Which of
these an operation uses is its own choice, and the design supports both. The layers can be
used to report coverage and data quality and to share depths for safe navigation. A machine
that holds the boats' layers can build a combined layer of all the boats' data from them,
without needing the boats' recordings.

**Room for research.** *(shown 2026-12-18, not yet kept; the part on outside work
rewritten after Roland's note)* The store can be used to try a research method on data we
already hold, before a pipeline uses it. The store is designed so that outside research is
brought in by reimplementing the method in our own build code, usually from the papers and
code its authors provide. This reduces or eliminates the need for the store to interface
with outside code. The reimplemented method runs inside our build and writes tiles and
their records the same way as any other build, and that simplification justifies the work
of rewriting a contributor's code. A trial of a method is a new definition, so it produces
a new layer beside the one in use and leaves that layer unchanged. The two layers are on
the same grid, so they can be compared. We keep track of where the design follows
established hydrographic practice and where it deviates from it, in the practice register.

## Decisions that can be revised

*(kept 2026-12-16, as wording; first seen in place here)*

How the data should be processed is still being worked out by experiment. The store has to
be usable now and flexible enough to support that research. So a few things change only by
a deliberate decision: how sources are identified, the frame, what the store holds,
corrections kept as records, and what a client can rely on when it reads. Everything else,
such as file formats, quality rules and how coarser levels are computed, can be revised as
we implement and test it, and when it changes the affected products are rebuilt.

## Where the detail is

*(first shown in the review window, 2026-12-16)*

- The rules page, and one page per theme: during a mission, after a mission, sources and
  builds, making the data work together, several machines, room for research.
- Terms.
- Type designs: depth, charts, navigation data, backscatter, sidescan, water measurements.
- Lower-level documents: building, the tile grid and format, copying, live delivery, the
  display and shared reader, features, export.
- Field data management, which is a design of its own beside this one.
- The practice register, the roadmap, and the record of the design discussion.
