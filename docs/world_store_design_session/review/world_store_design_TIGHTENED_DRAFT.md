# The World Store — Design (tightened draft for comparison)

**This is NOT the design. It is a draft by the agent, written on 2026-12-02 at Roland's
request, for him to compare with `docs/world_store_design.md`.** It is meant to say the
same things with each idea stated once, in the section it belongs to. Nothing was decided
in writing it. Where it differs in content from the design, that is a mistake in this
draft, except for the choices listed at the end under "What this draft changes".

This is the design for data stores for marine robots, with a focus on mapping robots.

Seafloor mapping from the surface is the case it starts with. Other cases, such as
underwater vehicles and midwater targets from water-column data, are meant to be supported
and are not designed yet; nothing here should stand in their way. For example, nothing
should assume that navigation comes from RTK GPS. Several boats working the same area at
the same time is nearer than those: it is on the long-term roadmap and should be supported
soon, so decisions made now are checked against it, though it is not designed yet either.
The focus is marine robots; that does not mean it cannot be used in other domains.

## Goals

1. **Support live decision making on ROS 2 marine robots.** The store gives a robot
   up-to-date navigation data, including the depths that update its navigation costmaps as
   it surveys, and supports on-board quality assessment and automated coverage planning.
   This is the primary goal.
   - Favor robotics standards. The robots run ROS 2, so raw data is recorded in ROS bag
     files and conventions follow the ROS REPs: REP 103 for units and axes, REP 105 for
     coordinate frames, and the proposed REP 156 for marine coordinate frames.
   - Stores live on more than one machine, some linked by bandwidth-limited connections.
2. **Show the operator useful data, live and between deployments.** This serves an operator
   planning the coverage, and equally an operator monitoring a boat that plans its own.
   - Live: the operator can monitor coverage. Three kinds of data show distinctly: what is
     being gathered now and is not yet in the processed data; what has been gathered so far
     in the current project; and the reference data that existed before the project's
     surveying started.
   - Between deployments: the combined data can be explored within the robot's turn-around
     time, quickly enough to plan the next deployment, which may be the next day or a few
     hours later.
   - The data is processed automatically, enough to assess its quality and show gaps. This
     is what justifies processing in the store: it supports quality assessment or better
     exploration of the data.
3. **Explore and work with all the data together.**
   - Different types in context: a feature found in one product (sidescan, bathymetry,
     backscatter) can be compared with the data from the others.
   - Different places in one world: nothing is carved out by geographic area, and the data
     is explored the way a globe is. Sub-areas can be defined for processing without the
     data living apart.
   - One common store for processing techniques, existing and new, that take advantage of
     multiple passes and multiple types of data.
4. **Keep the data intact, and usable beyond the store.**
   - The raw recordings are kept, and a second copy is verified.
   - The raw files are never rewritten. Corrections are kept apart from the raw data and
     applied when products are built.
   - The data can be exported to common hydrographic formats, such as GSF and XTF, so that
     traditional hydrographic processing stays possible when the robot's own recording is
     the only one.
   - A store product can also be exported as a single file, or as a set of files where that
     is more practical, for sharing or for viewing in other software. That file is made
     from what the store holds, in the coordinate system and vertical reference the person
     asks for, with its record. It is not a hydrographic deliverable. The store has no
     "published" state: a frozen version handed to someone is such a file.

**Not goals:**

- Replacing the traditional hydrographic processing chain. Processing in the store serves
  robot decisions, quality assessment and exploration; producing hydrographic deliverables
  stays with the traditional chain, which export feeds. Publishing in hydrographic formats such
  as BAG or S-102 is interoperability, not a requirement.
- Data cleaning as a workflow. Marks made by automatic filters are part of the design, and a
  mark made by a person can be recorded.

## The aim, and who the design is for

**The aim.** Over more than 25 years much research has been done at CCOM, and some of it is
in products. The research that makes sense for marine robotics is brought into one
framework where the methods can be used together, as a showcase for the lab's work and
possibly a reference implementation.

**Named uses**, beyond the goals' robot and operator: chart display and the costmap (the
planning depths); survey exploration; geology and bottom classification; marine archaeology
(the Massabesic turret search is already one); a public view of where a boat is and what it
has covered, for outreach, which the boat feeds one-way; and other uses of sonars and
related sensors.

**Two stories that shaped the design:** someone not versed in ROS who wants a product in a
form their own software reads; and a lab where methods from research at CCOM are tried on
existing data before they are adopted.

## Governing principle

(Roland, 2026-09-21) *a lot of the details of how the data should
be processed are still to be determined as we experiment; decisions that result from
processes that might change are revisable, and the stores must balance being usable with
being flexible enough to support research.* Every decision here is therefore one of two
kinds. **Structural** decisions change rarely and deliberately: how sources are identified,
the frame, what the store holds, corrections as records, and what a tool can
rely on when it reads. **Process-derived** decisions are provisional by default: readers,
file formats, quality rules, statistics and how coarse levels are computed. The store stays
usable through their change, because a changed process means a rebuild, never a migration.

**The invariant.** Every product in the store can be built again from the recordings and
the records kept with them.

## Principles

- **Established practice as the default.** Where a choice makes no difference to the goals,
  it follows established hydrographic practice, NOAA's in particular. Where that works
  against a goal, the goal wins. How the design compares with existing systems is in
  [Appendix C](../../world_store_prior_art.md), and where it follows or deviates is tracked
  in [`world_store_practice_register.md`](../../world_store_practice_register.md).
- **Scope.** The store includes the data needed to support collecting and processing data
  for the stores, such as charts, datum grids, sound-speed measurements and earlier surveys.
  Sound speed is a large topic of its own. That is the line between what goes in and what
  stays out.
- **The store informs and never blocks.** It does not restrict what the boat can use in the
  field. What is unusual about a product is said in its record, and the decision stays
  with the person or the tool.
- **Values carry their uncertainty.** Safe navigation and coverage planning both need to
  know how good a value is. Uncertainty grows with the age of the data: the measured
  uncertainty is kept as measured, and an allowance for change since the data was observed
  is worked out from its date by a stated rule and kept apart from the measured part. The
  reader applies it, so every tool gets the same answer, and a build that combines data of
  different ages applies it and names the rule in the tile's record.
- **Kinds of "no value".** A reader can tell apart: never surveyed; surveyed with nothing
  found; data that is out of date; and a store or tile that could not be read. None of them
  may look like safe water, and none may look like "nothing there". What to do with each
  is the consumer's choice. Data that is merely old is not "no value".
- **Out of date is decided from a product's record**, never from a file's date. Data is out
  of date when newer or changed sources exist than it was built from: a new recording, a
  changed correction, a revised definition, or a rebuilt layer it was built with.
- **Level of detail.** The data is explored the way a globe is, so every gridded type has
  coarser levels built the same way, and tools pick a level from what is on screen. Wherever
  there is data there is an answer at every coarser level, including where a layer's data
  sits at different levels in different places, so a view or a plan zoomed far out never
  goes blank.
- **Moving to a new site changes no settings.** What is known about a place, such as its
  charts, its datum, earlier surveys and where the land is, is data in the store and has one
  home. The same software runs on a lake and on an open coast. A place the store knows
  nothing about says so, and so does a store that cannot be found.
- **Holding up in the field.** The store runs on the robot. Memory and message sizes are
  bounded, a tile can be read while it is being written, and a power loss does not destroy a
  good tile. Live data collection is robust to a power cycle: when the boat's software
  restarts or loses power, it picks up where it was, with the data gathered before intact.
- **A changed process means a rebuild, never a migration.** That holds for the frame, the
  file format and every rule that computes a value.

## Terms

- **Source**: anything as received, such as a recording, a chart, a datum grid, a cast or a
  forecast.
- **Record about a source**: a correction, an exclusion or a tag.
- **Type**: the kind of data, such as depth, backscatter, sidescan, soundings, a kind of
  feature, or a water measurement.
- **Product**: anything in the store that was built: a tile, a set of soundings, a feature.
- **A tile's record**: what a tile says about itself: what it was built from, with which
  code, in which frame, and when its data was observed. Soundings and features have the
  same.
- **A build's report**: what one run of a build says about every recording it looked at.
- **Level**: one step of resolution in the tile grid.
- **GGGS**: the Global Geographic Grid System, the tile grid the store uses.
- **Live session**: one run of the live builder, from start to stop.
- **Planning depths**: the depths a planner reads, combined from the layers that cover a
  place. Not the Navigation Surface of hydrographic practice, which is a survey's own grid
  with uncertainty.

## What the store holds

- **Recordings and other material as received**: bag files, charts, datum grids, sound-speed
  casts, forecasts and other people's surveys. Never changed.
- **Records that change how that material is read**: corrections, exclusions and tags.
- **Gridded types**: depths, backscatter and sidescan.
- **Soundings**: the corrected, positioned depth points that the depth surfaces are built
  from. The build writes them as a product (see the bathymetry design).
- **Water measurements and estimates**: sound-speed profiles and water level. Each says how
  it was obtained: measured, estimated from our own data, or taken from a model or forecast.
  Each carries its uncertainty. A value that was padded, extrapolated or filled across a gap
  is marked. Nothing that was not measured passes as measured. Which one a build uses is
  that build's choice, and the tile's record names it.
- **Features**: contacts, shorelines, boundaries and the objects of a chart, as vector data.
- **Products made from other products**, such as a seafloor classification.

The store's location is a setting, never fixed in code, so a test or a simulator uses its
own. The default is `~/data/world`.

## How the parts fit

```
 SOURCES                      RECORDS ABOUT SOURCES
 as received, never changed   corrections, exclusions, tags
           \                    /
            v                  v
       BUILD, following a layer's DEFINITION
                   |
                   v
       LAYER: tiles, features or profiles,
              each with its own record
                   |
                   v
       READER  ->  TOOLS
```

- **A layer is everything one definition made.** Within a layer there is at most one tile
  for a place and level.
- **A layer's definition says** its type, which sources it takes, and the rule and settings
  that turn them into data. The store keeps the definition with the layer.
- **A layer can be a source for another layer's build.**
- **A live session is a layer.** Its definition is the live builder's settings, and its
  tiles say they were built from the live stream.
- **Which layers exist depends on where the store is used.** In the field: the live
  sessions, then a layer for the deployment. At the office: a layer of all the data for each
  type. A layer for one project or one deployment is made when someone needs it.
- **A layer's definition can take part of a recording**, by time window, and not only whole
  recordings.
- **A trial of a new method is a new definition**, so a new layer beside the existing one.
  That is the same mechanism as a layer made for one project.
- **A definition can be revised in place, never silently.** The layer keeps a numbered list
  of its definition's revisions, and each tile's record names the revision that built it.
  The reader can say whether a layer is all at one revision. Keeping the old result is a
  deliberate act: copy the definition under a new name.
- **A definition's settings can be tuned on a small area before they are applied
  everywhere.** A tool selects a box, runs the real build code on the soundings in it with
  trial settings, and shows the result. Settings that are kept become a revision of the
  definition, and the ordinary build applies them with the same code. What is tuned is the
  settings, never the data.
- **A layer can be removed.** Its tiles are deleted. Its definition can be kept, so the
  layer can be built again.
- **A layer can be revised during a deployment.** While it is being rebuilt it holds tiles
  from two revisions; the reader says so, and a tool that decides from it can tell.
- **Rebuilding a tile from the recordings is always valid, and is the default.** A tile can
  also be continued with new data. Whether the result then equals a rebuild depends on the
  type's rule and on whether the builder saved its working state with the tile; the tile's
  record says it was continued, from what, and whether it equals a rebuild. A rebuild may
  always replace a continued tile. A recording already in a tile is never added to it
  again; the tile's own record is what tells.
- **How a layer takes in new data is part of its definition**, so it can differ by type.

## Sources and the records about them

- **A source is identified by its content**, never by its name, its location or a label. Two
  copies on different machines are the same source. A rewritten bag is a different source.
- **What helps find a recording is not its identity**: the platform, the recorder and the
  start time are for looking it up.
- **Reprocessing never changes a source's identity.** It changes the record of what was
  built from it.
- **A recording carries what reprocessing and export need.** The recordings alone hold
  everything needed to export files in the formats a traditional hydrographic pipeline
  ingests. What a recording lacks is supplied as a record kept with the corrections. What is
  recorded, and how recordings move and are archived, is in the field data management
  design, [`field_data_management_design.md`](../../field_data_management_design.md).
- **A source does not have to be where its products are.** Recordings move: to a shared
  drive at the office, or off the boat. A machine can hold and use a product whose sources
  are elsewhere.
- **A missing source is reported, never a failure.** A product whose sources are not present
  says it cannot be rebuilt here, and stays usable.
- **Public sources can be fetched and kept locally**, such as charts and datum grids.
  Fetching them automatically is partly implemented today.
- **A source received from outside says the terms it came under**, or that they are unknown.
- **Corrections are records, applied at build.** A correction names what it corrects, over
  which recordings or time window, and why. A window can be left open at its end, so the
  correction applies to recordings made later, until a record of the fix closes it. When a
  correction is added or changed, the store can say which products it affects, and only
  those are rebuilt. Examples: a sensor's clock offset over a stated window; the frame a
  position source was really in; a value the recorder did not capture.
- **Excluding a recording is also a record**: the recording, the reason, and who decided. It
  can apply to one data type only.
- **Recordings carry tags.** Tags are free-form and optional and can be edited later. A
  project is a selection of recordings by tag, not a label fixed at recording time and not
  a standing layer.

## The store's frame

- **One frame.** Stored positions and heights are in one common frame, and heights are
  ellipsoidal. Working choice: ITRF2020 at coordinate epoch 2020.0, with ellipsoidal heights
  in the same frame (EPSG:9989).
- **Every source declares its frame and epoch.** ROS labels positions as WGS84 without
  saying which realization, and an RTK position is really in its correction network's
  frame, so every source declares the frame it is actually in. RTK GPS is a detail of
  today's builds, not an assumption of the store.
- **Conversion happens on the way in.** Each build converts into the store's frame, states
  the uncertainty of doing so, and names the transformation in the tile's record.
  Conversion from chart datum happens at import, and conversion to it only where a person
  reads a value; every interface names its vertical reference.
- **A tile states its frame with a specific code**, never an ambiguous label such as
  "WGS84".
- **Conventions.** REP 103 for units and axes, REP 105 for coordinate frames, and REP 156
  for marine coordinate frames. REP 156 is a proposal
  ([ros-infrastructure/rep#398](https://github.com/ros-infrastructure/rep/pull/398)), open
  since March 2024 and not accepted as of 2026-10-02.
- What the choice costs, and how positions get into this frame, is in the navigation data
  design, [`world_store_navigation_data_design.md`](../../world_store_navigation_data_design.md).

## Building

*Serves goals 1, 2 and 4.*

**What every product records**

- **Every product has a record of what it was built from**: which recordings, which
  corrections and exclusions, which edition of each datum grid, sound-speed profile or
  other material used, which other layers at which revision, and which code. The code is
  named by its exact commit, and the record says so if it was built with changes that were
  not committed. It also says whether the product came from the live stream, where pings
  may be missing, from the full recording, or from a tile continued with new data.
- **What the record is for.** A robot planning its own coverage has to work from live or
  rebuilt data, because data rates and available processing vary, so it must be able to
  tell which it is reading; the operator's display shows live coverage distinctly from the
  same statement. A copy can stand in for a rebuild, and two machines can tell whether they
  hold the same surface or which one is more complete.
- **Every product says when its data was observed.** The interval comes from its sources,
  never from a file's date. A product whose data cannot be dated is still written, and
  says its date is unknown; it is never given a date from somewhere else.
- **The same inputs give the same product on any machine**, because the build takes its
  sources in a fixed order and not in the order they arrived.

**How a build runs**

- **The build is one general process, configured per platform.** No platform keeps its own
  build script. The design names roles, such as the machine that builds live and the one
  that holds the archive. Which machine plays which role is written in the platform's own
  setup document.
- **Where a surface is built depends on the link between machines.** When the link is
  expensive, the boat and the operator station each build from the recording they hold.
  When it is not, one machine builds and the others copy the result. The same build runs in
  either place.
- **A build reports an outcome for every recording it looked at**, per data type: used,
  excluded, nothing to process, or incomplete. Counts of pings used and dropped, and why, go
  with it. A recording that had pings and produced nothing is a failure, and is reported as
  one. The live builder reports what it dropped in the same way.
- **A build can be stopped and resumed.** It skips a tile whose record already matches what
  the build would use.
- **The build keeps an index from a place to the recordings and passes that cover it.** It
  tells a build which tiles a new recording touches, it is what a pass layer is cut from,
  and it lets an interactive explorer go from a place to the passes over it and the
  recorded data behind each. It names recordings by their content, as everything else does.
- **An index is derived, never the authority.** The tiles and their records are the store.
  Anything built from them to make lookups fast can be thrown away and built again. It is
  rebuilt on each machine, not copied between them.

**When it has to be done**

- **A deployment's data is ready for review between an hour after it ends and the same
  evening.** That means the soundings and all three gridded types, rebuilt from the
  recordings. An unattended build that starts when the deployment ends meets this; building
  on the boat during the deployment is not required. A first look from live tiles is
  possible sooner. Whether today's build meets it has not been measured.
- **In a campaign of several days, each night's rebuild is finished before the next day's
  survey starts**, so the boat and the operator plan from rebuilt data and not from
  yesterday's live tiles.

**Writing tiles**

- **A writer that adds to a tile never saves over one it could not read.** It reports the
  tile and leaves it. A rebuild from all the tile's inputs may replace it.
- **A write never replaces a tile with a partial one.** A write either rebuilds the tile
  from all its recorded inputs, or merges into what is there.
- **A half-written tile is never in use.** A tile is written beside the old one and then
  renamed into place. Building a whole store beside the old one and swapping it in is
  optional; the user decides, knowing it needs room for two copies for a while.
- **Adding to a tile without all its earlier inputs is possible**, and the tile is marked as
  not the same as a rebuild from scratch. A boat can add its own data to a tile it received,
  and when a newer version of that tile arrives, build again from the newer one plus its own
  data that is not yet in it.

## Live data

*Serves goals 1 and 2.*

A place surveyed today can be held as three kinds of tile:

| Tile | Held on | Values | Pings | Built from |
|---|---|---|---|---|
| **Live tile** | the boat | full range | some may be missing | the live data stream, as the boat surveys |
| **Live view tile** | the operator machine | reduced for display | some may be missing | live tiles, sent over the link for monitoring |
| **Rebuilt tile** | any machine that holds the full recording | full range | every ping that could be positioned | the bag files |

The live builder can drop pings, so a live tile can show a gap that is not in the data.
That is acceptable for watching. Where a rebuilt tile has data, it takes the place of the
live data.

- **On the boat, live tiles are part of the store.** They hold full values and more than one
  tool uses them, so they are kept in the store's format, read through the same reader as
  any other tile, and say that they are live. They persist, so the live builder can reload
  them after a restart. The store can replace or remove them once rebuilt tiles exist.
- **A new live session is a normal operation, not a delete.** Live tiles from different
  sessions can be told apart, on disk and in the display, which is what separates what is
  being gathered now from an earlier deployment's data that has not been processed yet.
  Earlier sessions' live tiles stay readable, by the costmap among others, until rebuilt
  tiles replace them.
- **On the operator machine, live view tiles are not part of the store.** Their values are
  reduced for display and nothing is built from them. They are a display cache: it persists
  across a restart of the viewer, it can be shared by the tools on that machine that show
  live coverage, and its tiles are thrown away once real tiles replace them. Live view tiles
  can have more than one consumer, such as the operator's map and a web view.

## How tools read the store

*Serves goals 1, 2 and 3.*

- **One shared reader.** Every tool reads the store through the same reader, so that each
  tool does not chase its own version of the same bugs. It does not depend on ROS, so a
  tool outside the robot's software can use it.
- **Products are found by asking the reader**, never by listing directories. A tool can
  search by type, place, time, level and what a product was built from.
- **A tool reads the store for what the store holds**, and the recordings only for what it
  does not, such as raw sensor samples.
- **The operator sees three kinds of data apart** (goal 2), and each follows from a tile's
  record and a project's tags: being gathered now is built from the live stream, in the
  current session; gathered so far in the project is rebuilt, ours and within the project's
  recordings; reference is everything else.
- **Store access and domain access.** Store access gives the individual layers, in no
  order. Domain access, used when a tool chooses to, combines layers for a purpose, such as
  the planning depths. Domain access is one common library, so every tool that uses it
  shares one understanding of it. A tool can show both: the layers, and the combined
  surface.
- **The consumer owns the order.** The store does not rank its layers; a tool, or the domain
  access it uses, decides which layer wins.
- **A safety decision never reads a value that can hide a shoal.** What that means for
  depths, charts and the planning depths is in the bathymetry design.
- **A tool that keeps running sees the store change.** When a tile is written or replaced, a
  reader that holds it learns of it and can read the new one, without restarting and
  without having to move away and come back.
- **Bands by meaning.** A tool asks for a band by what it holds, such as the uncertainty of
  depth, and not by its position in the file.
- **Coarse cells.** A cell at a coarse level stands for one pixel of a view at that scale.
  When only a coarse tile is loaded, a tool shows its value and its coverage until finer
  data loads: children that have data take the parent's value, and children without stay
  empty.
- **Reads are bounded and can be cancelled.** A read is bounded by the box and level asked
  for, never by the size of the store. It reports progress, can be cancelled, can run off
  the display thread, and gives usable partial results.
- **Format version.** A store declares its format version, starting with the baseline ready
  for the 2027 field season; nothing before that baseline is supported. The reader checks
  the version and refuses loudly what it cannot read.
- **Unreadable is reported, never hidden, and is always kept apart from "no data".** A tile
  that cannot be read is reported as unreadable and the rest of the store stays usable. The
  reader also reports how many tiles it could not read out of those it tried, so that one
  damaged tile and a damaged store can be told apart. Neither ever looks like an empty
  store.

## What every gridded type has

*Serves goals 1 and 3.*

Depths, backscatter and sidescan are different data, but they are stored the same way. What
follows holds for every gridded type; what is specific to one type belongs in that type's
own design. The first of those is the bathymetry design,
[`world_store_bathymetry_design.md`](../../world_store_bathymetry_design.md).

- **One tile grid for every type, covering the whole globe.** All gridded types use the same
  grid (GGGS), poles included, so a place has the same tile address in every type.
- **A tile is one file. Working choice: Cloud Optimized GeoTIFF.**
- **Resolution follows the data.** A tile is written at the resolution its data supports, so
  a store holds tiles at mixed levels and the reader handles them side by side. Each tile
  states the resolution it was built at and why it could not be finer.
- **Coarser levels are built by a rule that belongs to the type.** The same rule also says
  how passes combine, so one description of a type covers both. A coarse cell keeps more
  than one number where a single one would hide what a decision needs: for depth, the
  shoalest value as well as the mean. A coarse cell also says how much of it has data; the
  reader's display of coarse cells and the safety rule both depend on that.
- **Each tile says how much is lost by drawing it without the finer tiles beneath it**, as
  one number. A parent's is never smaller than its children's. A tool picks a level with
  one rule for every type: refine until that loss is smaller than a pixel on screen. A tile
  without the number says so, and never states zero. This is a number for display, not the
  uncertainty of the data.
- **Bands describe themselves.** Every band declares, in the tile, its name, the quantity it
  holds, its units and its no-data value.
- **An uncertainty band says what it means**: the uncertainty of which quantity, and at what
  confidence. One standard deviation and 95% are never left to be guessed.
- **A band with no agreed rule is left empty and says so.** A tile never carries a guessed
  value. When the rule is decided, the tiles are rebuilt.
- **A cell that was filled in says so.** A value that was interpolated rather than measured
  is marked, and never passes as surveyed.
- **How passes combine is stated per type.** Depth's rule, within one survey and across
  surveys of different dates, is in the bathymetry design. Backscatter and sidescan are not
  averaged across passes by default, because averaging removes the contacts and shadows
  that detection needs.
- **A build combines only what has been made comparable.** For backscatter, that means the
  angular response is removed first.
- **Earlier data can guide a build without supplying its values.** The tile's record names
  the layer used as the guide. The case of depths is in the bathymetry design.
- **Sidescan is kept pass by pass.** Each pass over a place is its own layer, and the mosaic
  is a layer built from the passes. A tool can show any one pass without reading the
  recordings, and the way the mosaic is put together can change without reading them
  either.

**Left to each type's own design:** the formula that picks a tile's resolution; which bands
the type has and how each is computed; for backscatter, whether a tile keeps one best sample
or passes are kept apart as they are for sidescan; and what a coarse sidescan tile shows.

## Features

*Serves goals 1 and 3.*

Robot decisions use objects as well as grids: contacts, shorelines, boundaries. Midwater
targets fit here too.

- **Features are stored as vector data**: contacts, shorelines, boundaries and the objects
  of a chart. They carry the same kind of record as the gridded types.
- **The vector is the record.** A raster made from features is a product made from them,
  with a record of which features and which rule. It can be stored, and it can be built
  again.
- **A chart supplies both depths and features.** How it is imported is in the charts design,
  [`world_store_charts_design.md`](../../world_store_charts_design.md).
- **A feature has an identity that does not change**, and names the data it was found in.
  When that data is corrected, the feature moves with it.
- **A change to a feature is a new version.** Earlier versions are kept, and so is a
  rejection: a feature a person rejected stays on record as rejected.
- **A feature can carry a depth**, such as the least depth over a wreck. How depths read
  from the store honour it is in the bathymetry design.
- **A feature's position carries its uncertainty.** Unknown is stated as unknown, never as
  zero.
- **A boundary says what lies beyond it**: shallower water, land, or the end of the data.
  "The survey stopped here" never reads as "it is shallow here", and never as open water.

## Moving data between machines

*Serves goals 1 and 2.*

Stores live on more than one machine, and some links are slow or expensive. Two kinds of
movement are handled in two ways. In both, a product's record is what tells which copy is
newer or more complete, and a receiver never deletes a tile it did not get from that
sender: a machine's own data is safe from another machine's list.

- **Live delivery.** While the boat surveys, it pushes changed live view tiles to the
  operator, and periodically sends the complete list of what it holds. The receiver asks for
  what it lacks or holds stale.
- **The list a boat sends is of everything its store holds**, on disk as well as in memory.
  A receiver that removes tiles missing from a list relies on that.
- **A link that has gone quiet is visible.** The operator can tell that no coverage is
  arriving, apart from the sonar having stopped, and a boat sending to no receiver reports
  it.
- **Store sync.** Between machines that hold stores, tiles, soundings and features are
  copied as files with an existing tool, such as rsync or rclone. The store does not provide
  its own transport. A feature changed on two machines keeps both versions, as any change
  to a feature does.
- **Which layers are copied is chosen per machine.** A layer made for a trial or for one
  project goes to another machine only when someone sends it.
- **Records about sources move with the store**: corrections, exclusions and tags are copied
  between machines the same way tiles are.
- **Two machines can each add records.** Records are added, not edited in place, so copies
  from two machines combine without one overwriting the other. Where two records disagree
  about the same thing, both are kept and the build reports it; a person decides.

How the recordings themselves move is in the field data management design.

## Export

*Serves goal 4.*

- **Export of recordings has three forms**: the data as recorded; as recorded with filters
  applied but no further corrections; and with corrections applied. None of the three needs
  a built store: the first two need only the recordings, and the third needs the recordings
  and the correction records.
- **Export of a product converts to what the person asks for**: a coordinate system, a
  vertical reference and one resolution, never finer than the data supports. The store's
  own frame is one of the choices. This holds for every kind of product, each in a format
  commonly used for it: surfaces as rasters, soundings as point data, features as vector
  data.
- **An exported file says what it is**: its coordinate system and vertical reference with
  specific codes, the transformation and datum model used, the uncertainty the conversion
  adds, and the terms of every source it was built from. The store informs; it does not
  stop an export.
- **A datum model is a source like any other**, identified by its content and edition.
  Today: `marine_vertical_datum` already resolves chart datum from NOAA's VDatum grids, and
  from a user-defined datum where VDatum has no coverage, as was done for Lake Massabesic.
- **The export does not depend on ROS.** For now a person who wants a product asks for a
  file; nothing in the store prevents a tool they run themselves.

## Open questions

Open questions about depths are in the bathymetry design, and about positions in the
navigation data design.

- **How a machine knows the full data for a live tile has arrived**, so that the live tile
  can be replaced.
- **Whether live data survives in a rebuilt tile's holes**, or the rebuild replaces the live
  tile outright.
- **Whether decision records (ADRs) are cut from this document**, or the document and its
  change log are the record.
- **The rule for how uncertainty grows with age**, and how its rate varies by place. To be
  researched against common practice.
- **Which record a build uses when two disagree**, until a person has decided.
- **How the store reports recordings that no build has looked at yet.**
- **Which steps of a build can be replaced for a trial**, and which stay fixed around them.
- **What counts as a pass**, and what decides where one ends and the next begins.
- **The exact form of a source's identity.** A hash of its content; which files and which
  hash are not fixed. Rev 3's formula is in the roadmap notes.
- **The form of a tile's record.** Whether it lives in the tile file, beside it or in a
  catalog, and in which format. STAC is the candidate from rev 3; see the roadmap notes.
- **Source tracking.** How a machine knows where a source that is not present can be found.
- **Tiles of the same recording built on different hosts.** Proposed: their accumulations
  are never added together, and the answer is a rebuild. The same goes for two copies of a
  tile where neither was built from everything the other was. Not decided.

## What this draft changes (for Roland to accept or reject)

Everything else is the design's own text, moved or merged.

| Change | Why |
|---|---|
| "What follows from the goals" becomes "Principles", with nine entries | it had become a grab bag; frame, recordings and export entries went to their own sections |
| A new principle, "The store informs and never blocks" | Roland's standing instruction of 2026-12-01, which was only inside one entry about a tile's record |
| A new principle, "A changed process means a rebuild, never a migration" | it was said four times, in four entries |
| "Out of date is decided from a product's record" is one principle | it was in three entries |
| One entry, "Every product has a record of what it was built from" | it was said in five places |
| "The store's frame" absorbs "One frame" and the REP 156 note | the frame was described in two sections |
| "Live tiles and rebuilt tiles" becomes "Live data"; its entries about building moved to "Building" | they were not about live against rebuilt |
| A new section, "Export" | export was described in six places; goal 4's two bullets are unchanged |
| "Named uses" is split into the aim, the uses and the two stories | three things were in one paragraph |
| "Terms" comes before "How the parts fit" | that section uses the terms |
| "Mixed levels" is merged into "Resolution follows the data"; "A coarse cell says how much of it has data" into "Coarser levels" | levels were spread over six entries |
| The terms "support item" and "pipeline" are dropped and their four uses reworded | each was used once or in a leftover sentence |
| "Domain library" becomes "domain access" | two names for one thing |
| The sentence "Reading the recordings is part of the pipeline" is dropped | a leftover from the withdrawn pipeline section |

Not resolved here, from the review: whether the store "holds" the recordings; whether the
build's index and the reader's index are one thing; which tiles the boat's list is of; that
a project can span several deployments' layers. "About this document", the direction stub
and the change log are not part of this draft and would stay as they are.
