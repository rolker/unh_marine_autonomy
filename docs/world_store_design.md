# The World Store — Design Draft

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
  [Appendix C](world_store_prior_art.md), and where it follows or deviates is tracked
  in [`world_store_practice_register.md`](world_store_practice_register.md).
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
  changed correction, a revised definition, or a layer it was built with, rebuilt for the
  same place.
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
- **Record about a source**: a correction, an exclusion, a tag or a footprint.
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
- **Domain access**: a library, built on the shared reader, that combines layers for one use
  with that use's rules, such as the planning depths.
- **Planning depths**: the depths a planner reads, combined from the layers that cover a
  place. Not the Navigation Surface of hydrographic practice, which is a survey's own grid
  with uncertainty.

## What the store holds

The store is built from recordings and other material as received: bag files, charts,
datum grids, sound-speed casts, forecasts and other people's surveys. They are never
changed, and the store does not hold them: they can be on another machine or a shared
drive, and a machine can hold and use a product whose sources are elsewhere. How
recordings are kept and moved is in the field data management design.

- **Records that change how that material is read**: corrections, exclusions, tags and
  footprints. They are written here, and they move between machines with the store.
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
  design, [`field_data_management_design.md`](field_data_management_design.md).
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
  a standing layer. A project can span several deployments, so what it has gathered so far
  is read across their layers by its tags; it needs no layer of its own.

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
- **REP 156 is a proposal**
  ([ros-infrastructure/rep#398](https://github.com/ros-infrastructure/rep/pull/398)), open
  since March 2024 and not accepted as of 2026-10-02.
- What the choice costs, and how positions get into this frame, is in the navigation data
  design, [`world_store_navigation_data_design.md`](world_store_navigation_data_design.md).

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
  tell which it is reading. The operator's display uses the same statement to show live
  coverage distinctly. A copy can stand in for a rebuild, and two machines can tell whether they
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
- **A recording's footprint is a record about the source.** When a recording is first read,
  wherever it is, its footprint and its passes are written as a record about it, and that
  record moves between machines with the store like corrections and tags. A machine without
  the recording can still say what covered a place and where that recording is.
- **Two lookups, each derived and rebuilt on each machine.** One goes from a place to the
  recordings and passes that cover it: it tells a build which tiles a new recording
  touches, it is what a pass layer is cut from, and it lets an explorer go from a place to
  the passes over it and the recorded data behind each. It is built from the footprint
  records, so it works where the recordings are not. The other goes from a place, type,
  time and level to the products: it is how the reader answers a search. Both name
  recordings by their content, as everything else does. Neither is the authority, and
  neither is copied: the tiles, the footprint records and the other records are what the
  store holds, and a lookup can be thrown away and built again from them.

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
  does not, such as raw sensor samples; when a recording is not on this machine, the tool
  says so.
- **The operator sees three kinds of data apart** (goal 2), and each follows from a tile's
  record and a project's tags: being gathered now is built from the live stream in the
  current session; gathered so far is built, live or rebuilt, only from the project's
  recordings; reference is everything else.
- **Store access and domain access.** Store access gives the individual layers, in no
  order. Domain access, used when a tool chooses to, combines layers for a purpose, such as
  the planning depths. Domain access is one common library built on the shared reader, so
  every tool that uses it shares one understanding of it. A tool can show both: the layers,
  and the combined surface.
- **The consumer owns the order.** The store does not rank its layers; a tool, or the domain
  access it uses, decides which layer wins.
- **A tool that keeps running sees the store change.** When a tile is written or replaced, a
  reader that holds it learns of it and can read the new one, without restarting and
  without having to move away and come back.
- **Bands by meaning.** A tool asks for a band by what it holds, such as the uncertainty of
  depth, and not by its position in the file.
- **Reads are bounded and can be cancelled.** A read is bounded by the box and level asked
  for, never by the size of the store, and can be stopped at any time.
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
[`world_store_bathymetry_design.md`](world_store_bathymetry_design.md).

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
  reader's display of coarse cells and a planner's choice of level both depend on that.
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
  [`world_store_charts_design.md`](world_store_charts_design.md).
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

- **Live delivery.** While the boat surveys, it pushes live view tiles made from its changed
  live tiles to the operator, and periodically sends the complete list of its live tiles, on
  disk as well as in memory. The operator's machine asks for what its display cache lacks or
  holds stale, and removes a view tile only when it came from that boat and is missing from
  the boat's list. Everything else the boat holds moves by store sync.
- **A link that has gone quiet is visible.** The operator can tell that no coverage is
  arriving, apart from the sonar having stopped, and a boat sending to no receiver reports
  it.
- **Store sync.** Between machines that hold stores, tiles, soundings and features are
  copied as files with an existing tool, such as rsync or rclone. The store does not provide
  its own transport. A feature changed on two machines keeps both versions, as any change
  to a feature does.
- **Which layers are copied is chosen per machine.** A layer made for a trial or for one
  project goes to another machine only when someone sends it.
- **Records about sources move with the store**: corrections, exclusions, tags and footprints
  are copied between machines the same way tiles are.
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

## About this document

This document is the live plan while the world store is built, and is meant to become the
documentation others read to understand it. It is a design draft: it captures the model as
currently understood, and it is the document agents read *first* on anything world-store.
Tracked by
[rolker/unh_marine_autonomy#391](https://github.com/rolker/unh_marine_autonomy/issues/391).

**What is current.** The whole document. The older text, the direction note of 2026-10-01
and rev 3 of 2026-09-21, was checked against the goals block by block and the check
finished on 2026-11-30. What was kept is in the sections above; the rest is in
[`world_store_roadmap_notes.md`](world_store_roadmap_notes.md), unedited, as input for the
roadmap and for each data type's own design. This document says what every build must do,
in "Building". The steps of each type's pipeline belong
to that type's own design, and parts of them are still research.

**The record.** Changes are recorded in the change log at the end, and the discussion
behind them in [`world_store_design_session/`](world_store_design_session/). The existing
decision records (ADRs) remain the record of what was decided when, and each carries a
pointer here. Whether new decision records are cut from this document is undecided. Where
a decision follows established practice, and where it deviates, is tracked in
[`world_store_practice_register.md`](world_store_practice_register.md).

**Evidence and history** are in three appendices:
[A — decision register, safety review, open questions](world_store_register.md),
[B — prototype log](world_store_prototype_log.md),
[C — prior art](world_store_prior_art.md) (Part 1: tools; Part 2: convergence with the
industry and NOAA).

## Direction as of 2026-10-01

On 2026-10-01 the whole effort was reviewed (Roland, with an agent), and what changed is the
order of work and how much bookkeeping surrounds it. The goals above were written the next
day and the sections above replace most of that note. What it said about the order of work,
what waits and what is on hold is in
[`world_store_roadmap_notes.md`](world_store_roadmap_notes.md), as input for the roadmap.

**What stays.** The six spine decisions (source identity, the reference frame, the state
and origin axes, what an observation may bake, the overview bands, features) were each
checked against the goals on 2026-11-24 and 2026-11-30. What each became is in the change
log; rev 3's own text for each is in the roadmap notes.

## Change log

- 2026-12-09 — **bounded reads, one sentence** (Roland), section review of "How tools read
  the store". The entry keeps the promise about the store (a read costs what was asked, not
  the store's size, and can be stopped); the reader's behaviour (progress, off the display
  thread, usable partial results) went to the side-thoughts queue for the shared library.

- 2026-12-09 — **"Coarse cells" leaves the design** (Roland), section review of "How tools
  read the store". How a tool shows a coarse tile until finer data loads is display
  behaviour, the consumer's business; it went to the side-thoughts queue for the shared
  library discussion. Showing which children have data needs more than the coverage
  fraction "Coarser levels" promises, which ties it to the queued coverage-mask item.

- 2026-12-09 — **the shoal rule leaves the top level** (Roland), section review of "How
  tools read the store". "A safety decision never reads a value that can hide a shoal" is
  dropped here: how the planner and costmap read depths is the consumer's business, settled
  by testing with them, as "the consumer owns the order" says. What the store owes them
  stays in "Coarser levels" (a coarse cell keeps the shoalest value as well as the mean,
  and its coverage), which now names a planner's choice of level instead of the safety
  rule. The rules stay in the bathymetry design as a starting point. A coarse depth cell as
  the middle value and half-width of its range, like a charted depth range, went to that
  design's list as an alternative to the four bands.

- 2026-12-09 — **Terms lists footprints among records about a source** (Roland), a gap
  left by the 2026-12-08 change that made a recording's footprint a record about it.

- 2026-12-09 — **"Domain access" defined in Terms** (Roland), section review of "How tools
  read the store". The term was used in two entries there without a definition. Not chosen:
  renaming it, since "domain" is the usual software word. "The consumer owns the order"
  kept as written.

- 2026-12-09 — **domain access is built on the shared reader** (Roland), section review of
  "How tools read the store". "Store access and domain access" now says the domain-access
  library is built on the shared reader, so the two are not read as one library.

- 2026-12-09 — **the three kinds of data, earlier live sessions included** (Roland),
  section review of "How tools read the store". "Gathered so far" is any tile built, live
  or rebuilt, only from the project's recordings, so a live tile from an earlier session not
  yet rebuilt no longer falls into reference. "Ours", never defined, is dropped; "only from
  the project's recordings" does its work. A tile that mixes the project's recordings with
  others is reference, which agrees with the item filed 2026-12-08 in the bathymetry design.

- 2026-12-09 — **a tool says when a recording is not here** (Roland), section review of
  "How tools read the store". The entry on reading the recordings only for what the store
  does not hold adds that a tool says so when the recording is not on this machine, since
  the store does not hold the recordings. Not chosen: also saying where the recording is,
  from its footprint record, which would get ahead of the open question on source tracking.

- 2026-12-08 — **a project spans several deployments' layers** (Roland), open item 4 of the
  four the tightened draft left. "Recordings carry tags" adds that what a project has
  gathered so far is read across its deployments' layers by its tags, with no layer of its
  own. Not chosen: a campaign layer in the field that each night's rebuild adds to, only
  worth revisiting if reading across layers proves too slow on the boat. How a display
  shows a tile that mixes two projects' recordings went to the bathymetry design's list.

- 2026-12-08 — **the boat's live list is of its live tiles** (Roland), open item 3 of the
  four the tightened draft left. "Live delivery" and "The list a boat sends" are one entry:
  the boat pushes live view tiles made from its changed live tiles and lists all its live
  tiles, on disk as well as in memory; the operator's display cache removes a view tile only
  when it came from that boat and is missing from the list; everything else moves by store
  sync. "Records about sources move with the store" adds footprints (item 2).

- 2026-12-08 — **two lookups, and a recording's footprint as a record** (Roland), open item
  2 of the four the tightened draft left. The build's index and the reader's search are
  two lookups, each named by the question it answers, both derived and rebuilt on each
  machine. Because the store does not hold the recordings (item 1), the place-to-recordings
  lookup is built from footprint records, written when a recording is first read and moved
  with the store like corrections and tags, so a machine without the bags can still say
  what covered a place. "What the store holds" lists footprints among the records. The
  footprint's format went to the field data management design's list.

- 2026-12-08 — **the store does not hold the recordings** (Roland: "it's not practical to
  keep all the source ros bag files everywhere"), open item 1 of the four the tightened
  draft left. "What the store holds" opens with what the store is built from, and says the
  store does not hold it; its list starts with the records that change how that material
  is read, which the store does hold and moves between machines. The entry "A source does
  not have to be where its products are" is removed from "Sources and the records about
  them", since the opening now says it.

- 2026-12-08 — **the tightened draft adopted, with Roland's fixes** (Roland, change by
  change: `world_store_design_session/review/TIGHTENED_DRAFT_DECISIONS_2026-12-08.md`).
  Each idea is now stated once, in the section it belongs to. "What follows from the goals"
  becomes "Principles", with two new principles ("The store informs and never blocks"; "A
  changed process means a rebuild, never a migration") and "Out of date is decided from a
  product's record" stated once; its frame, recording, vector and export entries moved to
  their sections. "Named uses" becomes "The aim, and who the design is for", placed after
  the goals. "Terms" comes before "What the store holds". "Identifying recordings and other
  sources" becomes "Sources and the records about them". "Live tiles and rebuilt tiles"
  becomes "Live data"; its building entries and "Writing tiles and building from
  recordings" are one section, "Building", in four parts. A new section, "Export". The
  record of what a product was built from is one entry; the level entries are merged; the
  terms "support item" and "pipeline" are dropped. Roland's fixes on the draft: a layer
  makes data out of date only when rebuilt for the same place; the operator's display
  "uses the same statement"; the REP list stays in goal 1 only. The tightened draft
  (`world_store_design_session/review/world_store_design_TIGHTENED_DRAFT.md`) stays as the
  record of what was compared.

- 2026-12-02 — **four wording fixes from the agent's review** (Roland). In the opening, the
  example about RTK GPS is back beside underwater vehicles, where it belongs; an edit
  earlier that day had left it after the sentence on several boats. "One frame" now says
  conversion from chart datum at import and to it where a person reads a value. "Every
  tile says what it was built from" names the third value, continued. The entry under
  "What follows from the goals" that was only a pointer to "Moving data between machines"
  is removed. The review is in `world_store_design_session/REVIEW_2026-12-02_agent.md`.

- 2026-12-02 — **details moved out to the sub-designs** (Roland: "run a review on the
  design, and if you find details that can move to sub-designs, do so"). Moved unedited. To
  `field_data_management_design.md`: a correction for a recorder defect covers the
  recordings made before the fix; a recorder fix is not finished until a correction exists;
  a recording says which software wrote it; "Why export matters"; how recordings moved in
  2026. To `world_store_navigation_data_design.md`: the costs accepted with the frame; an
  RTK position's frame read from the correction stream; "A rebuild is as complete as the
  recording allows" (positions across bag boundaries); "A build checks what it can" (sensor
  clocks); the open question on stored intermediate results. To
  `world_store_bathymetry_design.md`: the "Today" note on the live CUBE node and the
  costmap; the open questions on manual cleaning and on which water measurement a build
  uses; and the entry on the build writing soundings, whose statement is now one clause in
  "What the store holds". To `world_store_charts_design.md`: how a chart is imported. A
  pointer is left where each idea was. Lines left ragged by earlier edits were re-wrapped,
  with no change of wording.

- 2026-12-02 — **an export never claims a finer resolution than the data supports**
  (Roland), one sentence added to "Export of a product converts to what the person asks
  for". The rule is already in today's export of a box (uma#370). Last of five high-level
  ideas drawn from the rules that past fixes encode; the other rules are filed in the
  sub-designs' lists and the side-thoughts queue, as listed at the end of
  `world_store_design_session/research/closed_issues_and_the_store_2026-12-02.md`.

- 2026-12-02 — **the same inputs give the same product** (Roland), one sentence added to "A
  build records what went into it", which already relied on it. From a past fix: chart
  cells staged one after another, where the last one won and the result changed with the
  order (uma#339). Not promised: identical to the last bit; how two products are compared
  is left to the shared-library discussion.

- 2026-12-02 — **the same recording is never counted twice** (Roland), one sentence added
  to "Rebuilding a tile from the recordings is always valid, and is the default". From a
  past fix: double counting was avoided only by a list of imported bags kept by hand on
  each machine (eb#352).

- 2026-12-02 — **a tool that keeps running sees the store change** (Roland), one entry in
  "How tools read the store". From a past finding: the costmap re-read a tile only after
  dropping it from memory, so on a small lake "the planner's bathymetry is frozen at
  startup" (eb#482). It is what goal 1's "depths that update its navigation costmaps as it
  surveys" requires. How a reader learns of a change is left to the shared-library
  discussion.

- 2026-12-02 — **whatever loses data says how much** (Roland), two sentences added to "A
  build reports an outcome for every recording it looked at". From past fixes: an import
  that took in 351,545 pings, produced no tiles and reported nothing wrong (cube#63), and a
  live builder that dropped soundings under load without a count (cube#188). First of five
  high-level ideas drawn from the rules those fixes encode.

- 2026-12-02 — **"Named uses" gains the public view for outreach** (Roland), from the last
  of eleven scenarios found in closed issues (`marine_web_view`; uma#351, uma#357, eb#467).
  He added that the work "was also a toe in the water for a web-based operator station
  where that would not be read-only"; that is noted for the roadmap and not written here.
  This ends the pass over those scenarios: 1, 2, 3, 4, 5, 9, 10 and 11 led to a sentence or
  an entry each; 6, 7 and 8 were filed in the field data management and charts designs.

- 2026-12-02 — **several boats in one area named in the opening** (Roland: "It should
  probably support it soon. It is on our long-term roadmap so not something that needs to
  be implemented today"), one sentence. From the tenth scenario found in closed issues
  (simulation#88, mru#49, read by title and opening only). The design says nothing else
  about more than one boat; whether one boat sees another's coverage during a survey is
  not designed.

- 2026-12-02 — **an answer at every coarser level** (Roland), one sentence added to "Level
  of detail". From the ninth scenario found in closed issues: reference and chart depths
  went blank when zoomed out past a region's coarsest data (uma#331, camp#194, uma#337).

- 2026-12-02 — **moving to a new site changes no settings** (Roland: "A lot of the work in
  the field was done to get things working and I didn't have time to make sure things
  worked seamlesly when changing sites despite my desire to do so"), one entry in "What
  follows from the goals". From the fifth scenario found in closed issues: lake to open
  coast and back (eb#459, eb#481, eb#482, uma#216, uma#310, uma#315).

- 2026-12-02 — **a changed correction says what it affects** (Roland), one sentence added
  to "Corrections are records, applied at build". From the fourth scenario found in closed
  issues: faults found weeks after recording (a 6 s clock error, eb#342; a wrong transducer
  offset, eb#307; a 23 dB gain step, cube#176), which last season were fixed by rewriting
  bags.

- 2026-12-02 — **live data collection is robust to a power cycle** (Roland), one sentence
  added to "Holding up in the field". From the third scenario found in closed issues
  (cube#135, cube#21, cube#118, cube#92). The agent had proposed three implementation rules
  (save a tile before it leaves memory; a reloaded tile behaves as if it never left; what a
  power cut costs); Roland: "we are going into implementation details of a higer level idea
  which is the rlive data collection part is robust to a power cycle." The idea is stated
  here and the rules are kept in the bathymetry design's list.

- 2026-12-02 — **live delivery: the list is of the whole store, and silence is visible**
  (Roland), two entries in "Moving data between machines". From the second scenario found
  in closed issues: a boat that listed only the tiles in memory, so the operator's display
  deleted the rest (cube#106); a display that never asked again after a restart (camp#169);
  a list relayed so that receivers got nothing, with no warning (eb#484).

- 2026-12-02 — **a second time target: the overnight rebuild in a multi-day campaign**
  (Roland: "I think so"), one entry under "Live tiles and rebuilt tiles". From the first of
  eleven scenarios found in closed issues (uma#308, "the store gets worse by surveying").
  The design already keeps a live session in its own layer, which is what prevents that
  bug.

- 2026-12-02 — **Roland's review notes, round 1** (nine notes on lines 1 to 239, made in
  the review window; copied to `world_store_design_session/review/`). The opening no longer
  reads as excluding underwater vehicles and water-column data. Goal 1 names the costmaps
  updated as the robot surveys. A product export can be a set of files. "Named uses" gains
  his wider aim for CCOM's research. Scope names sound speed. "A recording carries what
  reprocessing and export need" now says the recordings alone are enough to export to the
  formats a traditional hydrographic pipeline ingests (his point: "the ROS bags should
  carry all the data necessary"), and the export entry says no form needs a built store.
  The default store location is `~/data/world`. Three entries on sources that are not
  present: a source need not be where its products are; a missing source is reported and
  the product stays usable; public sources can be fetched. The open question on source
  tracking is narrowed.

- 2026-12-02 — **no change to the entries; a charts design is started** as
  `world_store_charts_design.md`. Asked whether each chart is its own layer, Roland said
  the question belongs in a design of its own. The question, its three options and the
  other chart matters are listed there, undecided. The chart entries in "Features" and in
  the bathymetry design have not been moved.

- 2026-12-02 — **a live session is a layer** (Roland: "I think that makes sense"), one entry
  in "How the parts fit". It had been in the picture's draft of 2026-11-30 without a
  ruling.

- 2026-12-02 — **depth-specific entries moved to a bathymetry design** (Roland: "I'm
  wondering if this belongs in the store's high level design, or a sub-design focusing on
  bathymetry?"; then "start it and move the relevant stuff"). The test: a sentence that
  would not be true for sidescan and backscatter belongs to the type. Moved unedited to
  `world_store_bathymetry_design.md`: charts at different scales; the detail of the safety
  rule; the planning depths honouring a feature's depth; three entries on stored soundings;
  how depth combines within a survey and across surveys; priming CUBE with earlier data;
  the charted depth range; what a feature's depth holds; and three open questions (the
  uncertainty of a coarse cell, what stored soundings cost, what counts as one survey). A
  one-line statement and a pointer stay where each principle was. Left here on purpose:
  "uncertainty grows with the age of the data", written for every gridded type; "sidescan
  is kept pass by pass", until sidescan has a design of its own; and "for depth, the
  shoalest value as well as the mean" as the example in the entry on coarser levels.

- 2026-12-02 — **a person's override of a depth is held as a feature** (Roland), from the
  Navigation Surface research. One entry in "Features": a feature can carry a depth, with
  its uncertainty, how it was obtained and by whom. One entry in "How tools read the
  store": the planning depths honour a feature's depth where it is shoaler than the
  surface. Established practice (the Navigation Surface, BAG's tracking list, NOAA's
  designated soundings) changes the grid node and keeps the computed value in an audit
  list; the design keeps the computed surface untouched and merges at read and at export.
  Same effect for a planner, different mechanism; recorded in the practice register.

- 2026-12-02 — **pointer to the practice register** (Roland), one sentence in "About this
  document". The register, `world_store_practice_register.md`, was created the same day at
  his request, to track where the design follows established practice and where it
  deviates, with a view to writing it up later.

- 2026-12-02 — **surveys of different dates, and earlier data as a guide** (Roland), two
  changes in "What every gridded type has", from the Navigation Surface research. "Depth
  combines passes statistically" now says the passes of one survey; across surveys of
  different dates one supplies the value by default, by a stated order, and each cell says
  which (NOAA's National Bathymetric Source does not blend across surveys). Roland: "that
  makes sense for a default, but we should still consider alternatives as part of the
  research angle if we have a good reason." New entry from his example: earlier data can
  guide a build without supplying values, as when CUBE is primed to reject soundings from
  fish schools or wrong range settings; soundings rejected against the guide are kept and
  marked. He asked that such decisions stay open to change as they are implemented and
  tested, and that the project track where it follows established practice and where it
  deviates. New open question: what counts as one survey.

- 2026-12-02 — **the promise of a pipeline section is withdrawn** (Roland, who doubted on
  2026-11-30 that it can be written while parts are research), read-through finding 15.
  "About this document" now says that this document states what every build must do and
  that each type's pipeline belongs to that type's own design. Four things that had been
  left "to the pipeline section" become open questions. With this, all 21 findings of the
  read-through of 2026-11-30 are fixed, withdrawn or parked.

- 2026-12-02 — **a source received from outside says the terms it came under** (Roland),
  one entry in "Identifying recordings and other sources". Rev 3 had a licence field on
  every product, marked undecided on 2026-11-30 and moved to the roadmap notes. Here the
  terms are stated once, on the source, and an export lists them. Third and last item from
  the check that nothing with a good use was removed; the notes' other sections were not
  read for that check.

- 2026-12-02 — **each tile says how much is lost by drawing it without its finer tiles**
  (Roland), one entry in "What every gridded type has". This is the per-tile geometric
  error of ADR-0013 and uma#395, which rev 3 carried in its consumer contract and which had
  been moved to the roadmap notes. Second item from the check that nothing with a good use
  was removed.

- 2026-12-02 — **tuning a definition's settings on a small area** (Roland), one entry in
  "How the parts fit". This is the explorer loop from his direction of 2026-10-01 ("What
  gets tuned is the algorithm's parameters, never the data"), which had been moved to the
  roadmap notes; restated in today's terms. Found by the check he asked for, that nothing
  with a good use was removed.

- 2026-12-02 — **the index from a place to recordings and passes is in the design**
  (Roland: "the index is important for the interactive data explorer, so let's make sure we
  don't remove items from the design that has a good use. We can change it if we have a
  better alternative."), read-through finding 13. One entry under "Building from
  recordings". Today's `marine_survey_index` does this and identifies a bag by path, size
  and file time, which the entry replaces with identity by content.

- 2026-12-02 — **"the navigation surface" renamed "the planning depths"** (Roland), in
  "Named uses" and "Store access and domain access", with a definition in "Terms". At CCOM
  and NOAA, Navigation Surface means a survey's grid with an uncertainty at every node, the
  archive that products are made from (Smith, Alexander and Armstrong 2002; Smith's UNH
  thesis, 2003; the BAG format). The design had used the name for a combination of layers
  made for a planner. Lookup in
  `world_store_design_session/research/navigation_surface_term_2026-12-02.md`. Asked for by
  Roland and started: research into the Navigation Surface's details, to find ideas the
  design may have missed.

- 2026-12-02 — **new section "Terms"; two smaller fixes** (Roland), read-through findings
  14, 19 and 21. Eleven terms defined after "How the parts fit". "Build record" in goal 4
  becomes "its record", and under live and rebuilt tiles "the build's report". "Every
  product says when its data was observed" moves, unchanged, from "Writing tiles" to "What
  the store holds". The format baseline is "ready for the 2027 field season". Held back at
  Roland's request: a definition of "navigation surface", until the term is checked against
  its established meaning at CCOM and NOAA.

- 2026-12-02 — **uncertainty grows with the age of the data** (Roland: "Instead of leaving
  it up to the consumer, we may want to adjust the uncertainty of old data"; and, on when:
  "computing from the date works"). One entry in "What every gridded type has": the
  measured uncertainty is kept as measured, and an allowance for change since the data was
  observed is worked out from its date by a stated rule, applied by the reader and by a
  build that combines data of different ages. The sentence written earlier the same day,
  that being too old to trust is the consumer's judgement, is replaced. New open question:
  the rule and how its rate varies by place.

- 2026-12-02 — **three read-through findings** (Roland), 7, 9 and 4. "What every gridded
  type has" gains: a coarse cell says how much of it has data, for every type. In the kinds
  of "no value", "stale" becomes "out of date" and is defined as newer or changed sources
  existing than the data was built from (Roland: "that might depend of the availability of
  new source data?"); being too old to trust is named as a different question. The open
  question "How big a unit a build record covers" is removed as answered: each tile has a
  record, and a build reports on every recording it looked at. Raised by Roland the same
  day and not yet written: adjusting the uncertainty of old data instead of leaving its age
  to the consumer.

- 2026-12-02 — **two lists brought up to date** (Roland), read-through findings 11 and 16.
  Store sync now names soundings and features as well as tiles, and says a feature changed
  on two machines keeps both versions. "What the store holds" lists forecasts and other
  people's surveys among the material as received, and the objects of a chart among the
  features.

- 2026-12-02 — **records about sources move between machines** (Roland), read-through
  finding 10. Two entries in "Moving data between machines": corrections, exclusions and
  tags are copied the same way tiles are; records are added and not edited in place, and
  where two disagree both are kept, the build reports it and a person decides. Left to the
  pipeline section: which record a build uses until a person has decided.

- 2026-12-02 — **"A chart is imported as its features" replaced** (Roland), read-through
  findings 1 and 2. A chart is imported as a depth raster and as features, both converted
  to the store's frame; the chart file, kept as received, holds the original values. A
  charted depth range is stored as its middle value and half its width, declared as the
  half-width of a range and not a standard deviation. Roland's reason for the middle value:
  on Lake Massabesic the area from 0 to the next contour was no-go when read
  conservatively, and the middle value with its uncertainty lets a planner allow the area
  with caution. The entry of 2026-11-30 had the depths as features and kept both limits;
  the agent's proposals to keep depths as charted, and to add a shoal-limit band, were both
  dropped. Not checked: whether today's importer and costmap agree on what the uncertainty
  means.

- 2026-12-01 — **wording** (Roland), read-through findings 6 and 3. "Deployment" is kept
  for one boat from launch to recovery: "Where a surface is built is a deployment choice"
  becomes "depends on the link between machines", and "the platform's own deployment
  document" becomes "setup document". "Being gathered now" is built from the live stream
  "in the current session", so an earlier deployment's unprocessed live tiles do not count
  as now.

- 2026-12-01 — **"Named uses" gains two uses** (Roland), from his stories of 2026-11-30:
  someone not versed in ROS who wants a product, and the lab. Read-through finding 20.

- 2026-12-01 — **removing a layer, and choosing which layers are copied** (Roland), from
  the lab story's last gap. One entry in "How the parts fit": a layer can be removed and its
  definition kept. One entry in "Moving data between machines": which layers are copied is
  chosen per machine, and a trial or project layer goes elsewhere only when someone sends
  it.

- 2026-12-01 — **a product that cannot be dated is still written** (Roland), in "Every
  product says when its data was observed". The sentence "A product that cannot be dated is
  not written", from 2026-11-30, could stop the boat from using its own data when a clock
  or time source fails. The product now says its date is unknown and is never given a date
  from somewhere else. Found by checking the document's blocking rules against his
  instruction to inform and never block; the rules that protect data (a recording is never
  rewritten, a writer never saves over a tile it could not read) were left as they are.

- 2026-12-01 — **"continued only if the builder saved its whole working state" reworded**
  (Roland) in "How the parts fit". It read as a prohibition and overlapped with the older
  entry "Adding to a tile without all its earlier inputs is possible" under "Writing
  tiles", which permits and marks. Continuing is allowed; the tile's record says it was
  continued, from what, and whether the result equals a rebuild. The older entry is
  unchanged.

- 2026-12-01 — **"A layer the robot decides from is not revised during a deployment"
  replaced** (Roland) in "How the parts fit". Written that morning, it conflicted with his
  instruction of the same afternoon not to restrict what the boat can use in the field. A
  layer can be revised during a deployment; the reader says when it holds tiles from two
  revisions.

- 2026-12-01 — **a tile's record names the exact commit, and says if the code had
  uncommitted changes** (Roland: "Yes, and don't restrict what the boat can use in the
  field"), added to "Each tile's record says what it was built from", from walking his lab
  story: trial builds are run from code still being written. The sentence that the store
  does not restrict what the boat can use in the field is his instruction. The rest of the
  lab story needed nothing new: research reaches him as papers and code to read, and is
  reimplemented in our own build.

- 2026-12-01 — **export covers every kind of product** (Roland), one sentence added to
  "Export of a product converts to what the person asks for": surfaces as rasters,
  soundings as point data, features as vector data. No formats are named. Decided the same
  day, with no edit: the store keeps no list of the exports made, since the exported file
  carries its own record and nothing would read such a list.

- 2026-12-01 — **the reader and the export do not depend on ROS** (Roland: "the middle
  position works, they'd mostly ask for a file for now"), one entry under "How tools read
  the store", from the same story. Not checked: which of today's store packages mix the
  reader with ROS code; separating them is roadmap work.

- 2026-12-01 — **export of a product converts** (Roland: "yes, export should convert"),
  from walking his story of someone not versed in ROS who wants a product. One entry added
  to "What follows from the goals", and goal 4's sentence on product export reworded: it
  said the export was a copy of what the store holds with its frame, which would hand an
  outside user ITRF2020 and ellipsoidal heights. The entry names the existing tool at
  Roland's request ("we already have tools to use vdatum as well as user defined datums
  which we used for massabesic"); the agent read `marine_vertical_datum`'s README to
  confirm. Not decided: which datum models are held, and for which waters.

- 2026-12-01 — **a tile's record names the other layers it was built with** (Roland), added
  to "Each tile's record says what it was built from", from step 4 of the target-search
  walk: the sidescan build places its samples using the depth surface, so a rebuilt depth
  layer makes those sidescan tiles out of date. Consequences noted, not ruled: builds have
  an order, and whether a small depth change forces a sidescan rebuild is left to the
  sidescan type's own design.

- 2026-12-01 — **a correction's window can be left open at its end** (Roland), one sentence
  added to "Corrections are records, applied at build", from step 2 of the target-search
  walk: a known defect is corrected for each new deployment without anyone extending the
  correction by hand.

- 2026-12-01 — **sidescan is kept pass by pass** (Roland: "We did have to look at
  individual passes"), from walking his target-search story. One entry under "What every
  gridded type has": each pass is its own layer and the mosaic is built from the passes.
  One entry under "How the parts fit": a layer's definition can take part of a recording,
  by time window. "Left to each type's own design" now leaves that choice open for
  backscatter only. New open question: what counts as a pass. Not decided: the same for
  multibeam backscatter, and whether old passes are ever dropped.

- 2026-12-01 — **a time target for review after a deployment** (Roland: "between an hour
  and same evening"), one entry under "Live tiles and rebuilt tiles", from walking his
  target-search story. It is the design's first stated time target; the measurement against
  it is owed.

- 2026-12-01 — **the build writes corrected, positioned soundings as a product** (Roland:
  "let's go with b"), from walking his target-search story: the store held no soundings, so
  a point cloud meant re-reading recordings with no guarantee the points matched the
  surfaces. One line added to "What the store holds" and four entries to "Writing tiles and
  building from recordings": the product and what is built from it; a sounding names its
  recording and ping and carries its uncertainty; the recordings stay the authority; a
  sounding's record. "A tool reads the store for what the store holds" now gives raw sensor
  samples as its example. The open question on intermediate results is narrowed to the
  stages before a finished sounding, and the cost of stored soundings is a new open
  question. Not decided: the file format, whether a sounding carries its backscatter value,
  and whether rejected soundings are kept with a mark.

- 2026-12-01 — **new section "How the parts fit"** (Roland), after "What the store holds":
  a picture of sources, records about sources, the build, layers, the reader and tools, and
  ten entries. A layer is everything one definition made; which layers exist in the field
  and at the office; a project is a selection by tag; a trial is a new definition; a
  definition is revised in place with numbered revisions, never silently; no revision
  during a deployment for a layer the robot decides from; rebuilding from the recordings is
  the default and a tile is continued only with the builder's whole working state saved
  (raised by Roland in the context of CUBE); how a layer takes in new data is part of its
  definition. "Definition" is Roland's choice over the draft's "recipe". Discussion in
  `world_store_design_session/PICTURE_AND_STORIES_2026-11-30.md`.

- 2026-12-01 — **the section "Labels every product carries" removed** (Roland: "why do we
  need labels?"). Each label was tested against who reads it. "Built from" is already an
  entry under "Live tiles and rebuilt tiles". "Origin" follows from the sources a tile's
  record names. "Reviewed" had no tool or decision that reads it and is dropped; it comes
  back if a story needs it. The paragraph on the three kinds of data the operator sees
  apart moved to "How tools read the store"; the sentence that there is no "published"
  state moved to goal 4's export entry. Mentions of labels elsewhere reworded, and the
  open question on labels removed.

- 2026-11-30 — **wording**: "an earlier outing's data" becomes "an earlier deployment's
  data" in "Live tiles and rebuilt tiles" (Roland: "I've been calling outings deployments").

- 2026-11-30 — **Part 4, "What is provisional, and what is owed", checked and removed; the
  check of the older text is finished** (Roland), block 15 of 15. Both lists moved to
  `world_store_roadmap_notes.md`: the owed list is a work list for the roadmap discussion.
  The governing principle's two sentences after Roland's quote are reworded, since they
  named rev 3 things that are gone (axes, categories, views, the consumer contract, spine
  decisions, fingerprints). "About this document" now says the whole document is current.
  Left in place: the direction note's stub, which seven on-hold issue comments point at, and
  this change log. Not done yet: the labels (provisional), the pipeline section, the split
  into parts, the shared-library discussion, the roadmap.

- 2026-11-30 — **Part 3, "Processes", checked and removed** (Roland), block 14 of the
  check. One entry added under "Building from recordings": the build is one general
  process, configured per platform, and the design names roles, never hosts. Rev 3's table
  of eight processes moved to `world_store_roadmap_notes.md` as input for the pipeline
  section; three of its rows rest on stored trajectories, stored observations and Snakemake,
  which are set aside or waiting, and "publish" is now a non-goal.

- 2026-11-30 — **Part 2, "The consumer contract", checked and removed** (Roland), block 13
  of the check. "How tools read the store" is its replacement. Three promises were not yet
  current and are added: products are found by asking the reader, never by listing
  directories; a tool reads the store for what the store holds and the recordings only for
  what it does not; and, under "Writing tiles", every product says when its data was
  observed, from its sources, and a product that cannot be dated is not written. The rest
  was already current or moved to `world_store_roadmap_notes.md`: the STAC wording, the
  licence field, the transition rule for unconverted products, the per-tile geometric error
  (input for the shared-library discussion; uma ADR-0013 stays its record).

- 2026-11-30 — **rev 3 section 9, "Fingerprints, regenerate, replicas", checked; Part 1
  removed** (Roland), block 12 of the check. Two entries added under "Building from
  recordings": whether a tile is up to date is decided from its record, never from a file's
  date; and a build can be stopped and resumed, skipping a tile whose record already
  matches (Roland: "with the resume entry in"). The open question on tiles of the same
  recording built on different hosts now also covers two copies where neither was built from
  more. The fingerprint as a hash, Snakemake, `rclone bisync` and its rules, git-annex and
  the salmon check moved to `world_store_roadmap_notes.md`. "Possible and provable", "more
  complete inputs win" and withdrawal of a source are dropped as covered. With sections 7,
  8 and 9 gone, the Part 1 heading is removed, and the direction note's "what stays"
  paragraph is shortened, all six spine decisions having been checked.

- 2026-11-30 — **rev 3 section 8, the shoreline, checked; section 8 removed** (Roland),
  block 11 of the check, piece 3 of 3. One entry added to "Features": a boundary says what
  lies beyond it (shallower water, land, or the end of the data). The three shoreline
  records moved to `world_store_roadmap_notes.md`: the coastline is covered by "a chart is
  imported as its features", water level by "water measurements and estimates", and the
  navigable-water boundary is input for the navigation library's design. Sections 7 and 8
  are gone; section 9 keeps its number.

- 2026-11-30 — **rev 3 section 8, contacts, checked** (Roland), block 11 of the check,
  piece 2 of 3. Three entries added to "Features", for every feature and not only contacts:
  an identity that does not change, with the data it was found in named; a change is a new
  version, rejections kept; position uncertainty, with unknown never written as zero. The
  contact message, the file format, the GeoPackage and the mapping to rev 3's states moved
  to `world_store_roadmap_notes.md` as input for the contacts type's own design.

- 2026-11-30 — **rev 3 section 8, the category entry, replaced by "Features"** (Roland),
  block 11 of the check, piece 1 of 3, and the sixth structural decision. Kept: features are
  vector data with the same labels and records as the gridded types, and the vector is the
  record. Softened: rev 3's "rasterisation is on demand only" becomes "a raster made from
  features is a product made from them", which can be stored. Added: a chart is imported as
  its features, with attributes and compilation scale, which is what the chart-scale case of
  the same day needs. Rev 3's entry is in `world_store_roadmap_notes.md`.

- 2026-11-30 — **rev 3 section 7, `water/`, checked; section 7 removed** (Roland), block 10
  of the check, piece 5 of 5. "What the store holds" now says "water measurements and
  estimates": each says how it was obtained (measured, estimated from our own data, or taken
  from a model or forecast) and carries its uncertainty, after Roland asked whether sound
  speed modelled from the multibeam data or taken from forecast models was supported.
  Rev 3's text (cast flags, the `.asvp` padding, water level from RTK height, the Sound
  Speed Manager study) moved to `world_store_roadmap_notes.md`. Section 7 is now empty and
  its heading is removed; sections 8 and 9 keep their numbers.

- 2026-11-30 — **rev 3 section 7, record and views and the line on levels, checked**
  (Roland), block 10 of the check, piece 4 of 5. STAC as the format of a tile's record
  waits: it moved to `world_store_roadmap_notes.md` as the candidate, with the GDAL tile
  index and the two dropped tiling extensions, and "the form of a tile's record" is a new
  open question. New in "How tools read the store": an index is derived, never the
  authority. The line on levels is dropped; "Resolution follows the data" replaced it on
  2026-11-24.

- 2026-11-30 — **rev 3 section 7, the σ fold rule, checked** (Roland), block 10 of the
  check, piece 3 of 5. The rule stays open and is now listed under the open questions with
  Roland's criterion: statistically sound, and in agreement with common practice where that
  is practical and the practice is correct. The candidates, the placeholder and the
  measurement table moved to `world_store_roadmap_notes.md`. New in "What every gridded type
  has": a band with no agreed rule is left empty and says so.

- 2026-11-30 — **rev 3 section 7, the overview bands, checked** (Roland), block 10 of the
  check, piece 2 of 5, and the fifth structural decision. The four bands (shoalest, mean,
  count, σ) stand as the depth type's own rule; their text moved to
  `world_store_roadmap_notes.md` as input for depth's design. Rev 3's "safety never decides
  from a folded level" is **replaced**: Roland's case of planning a long transit on a
  small-scale chart and using larger-scale charts only at the ends showed it was too strict.
  New in "How tools read the store": a safety decision never reads a value that can hide a
  shoal, so a planner may work at a coarse level from the shoalest value and the coverage;
  and a place can be covered by several charts at different scales, each kept whole with its
  scale declared, the choice being the planner's. "Two levels" renamed "Store access and
  domain access", since "level" means a grid level everywhere else. One sentence added to
  "Coarser levels" in "What every gridded type has". The remark on NBS's rule against
  averaging is dropped.

- 2026-11-30 — **rev 3 section 7, the tiles entry, checked** (Roland), block 10 of the
  check, piece 1 of 5. Three entries added to "What every gridded type has": one tile grid
  for every type with poles included; a tile is one file, Cloud Optimized GeoTIFF as a
  working choice; a cell that was filled in says so. Value and σ at the finest level are
  covered by "Uncertainty" and "Bands describe themselves". The per-cell contributor id with
  its lookup table is undecided and, with the rest of the entry, is in
  `world_store_roadmap_notes.md`.

- 2026-11-24 — **rev 3 section 6, "Observations and what they may bake", moved out**
  (Roland), block 9 of the check and the fourth structural decision. Stored observations
  are set aside, so the rule has no subject for now. Its two lists (what is decoded from a
  recording alone; what is applied afterwards from corrections, position and other stores)
  are the main input for the pipeline section and are in `world_store_roadmap_notes.md`.

- 2026-11-24 — **rev 3 section 5, "Axes, states and views", replaced by "Labels every
  product carries"** (Roland), block 8 of the check and the third structural decision.
  Rev 3's states `draft | reviewed | published` become "built from" (already in "Live tiles
  and rebuilt tiles") and an optional "reviewed"; "published" is dropped as a state, since
  cleaning as a workflow and hydrographic deliverables are non-goals. Origin is kept. "The
  store owns no preference order" and views are already current ("the consumer owns the
  order", the domain level). The directory layout moved to `world_store_roadmap_notes.md`.
  Roland agreed and asked to think about it more; it is listed under the open questions.

- 2026-11-24 — **rev 3 section 4, "Reference frame", replaced by "The store's frame"**
  (Roland), block 7 of the check and the second structural decision. The frame stands as a
  working choice, open to revision if not using NAD83(2011) proves too costly. Kept: every
  source declares its frame and epoch, conversion on the way in with the transformation
  named, a specific code and never an ambiguous label, and the costs accepted. Moved to
  `world_store_roadmap_notes.md`: the places the declaration is written, and the two
  offsets found in the 2026 data.

- 2026-11-24 — **rev 3 section 3, "Source identity", replaced by "Identifying recordings
  and other sources"** (Roland), block 6 of the check and the first of the six structural
  decisions. The principle stays: identity from content, lookup details apart from
  identity, reprocessing never changes identity, a recorder fix ships with a correction, a
  recording names the software that wrote it. The formula moved to
  `world_store_roadmap_notes.md` and its exact form is an open question (Roland,
  2026-10-05: "not set in stone", leaning to a plain sha256).

- 2026-11-24 — **rev 3 section 2, "Categories", replaced by "What the store holds"**
  (Roland), block 5 of the check. The new section lists kinds of thing, without directory
  names or file formats; the rev 3 table moved unedited to `world_store_roadmap_notes.md`.
  Stored trajectories and observations stay set aside, now listed as an open question to
  revisit if rebuilds prove too slow. Rev 3's "revisions" are the corrections, exclusions
  and tags of the current sections.

- 2026-11-24 — **rev 3 section 1, "Where the design stands against what exists", removed**
  (Roland), block 4 of the check. It summarised Appendix C Part 2, which holds the longer
  comparison; three of its statements are in current sections (raw never edited, one store,
  the consumer owns the order), two are not settled (stored observations; the qualified
  split and per-cell contributors), and its "replica rule" is replaced by "Moving data
  between machines". The later sections keep their rev 3 numbers.

- 2026-11-24 — **"Purpose" replaced** (Roland), block 3 of the check. The 2026-09-21
  purpose of a testing ground for NOAA's National Bathymetric Source efforts is dropped: it
  came with the attempt to build from as many existing tools as possible, which proved too
  complicated. In its place, "established practice as the default" under "What follows from
  the goals". The scope paragraph is covered by the non-goals, which gain the clause on
  publishing formats. The 2026-09-16 vision list is covered by goals 1 to 3; its named uses
  are kept as a short section. The invariant moves beside the governing principle, without
  "and provably so": what proves it waits for the build record's design.

- 2026-11-24 — **"Direction as of 2026-10-01" reduced** (Roland), block 2 of the check. Its
  four "what the store is for" statements are covered by the goals; its order of work, what
  waits, the on-hold issues and the unknowns moved unedited to
  `world_store_roadmap_notes.md`. The list of the six structural decisions that stay is
  kept until each has been checked. Per-tile records replace the note's "one build record
  per site" (Roland: "I think so").

- 2026-11-24 — **"About this document" rewritten** (Roland), block 1 of the check of the
  older text against the goals. It now says which sections are current. The governing
  principle moved up beside the goals, unchanged. "*Decided* sections are stable enough to
  build against" is dropped while nothing is built until the design is finished. Whether
  decision records are cut from this document is now an open question (Roland: "I'm still
  undecided about how to handle ADRs").

- 2026-11-24 — **"What every gridded type has" added, from the history review** (Roland):
  resolution follows the data (detail 11), self-describing bands and the meaning of an
  uncertainty band (detail 16), how passes combine (detail 10), and the type's own rule for
  coarser levels (the 2026-10-01 direction note's "a band description and a fold rule").
  Per-type specifics are named and left to each type's own design.

- 2026-11-24 — **"Moving data between machines" added** (Roland, detail 8): two ways, live
  delivery and store sync with an existing tool, and two rules that hold for both. It
  replaces the entry under "What follows from the goals". No tool is proposed for both jobs:
  that is an implementation choice below the design (Roland). Also: the open question on a
  writer and an unreadable tile is settled as a narrower rule, written under "Writing
  tiles": a writer that adds never saves over a tile it could not read, and a rebuild may
  replace it.

- 2026-11-24 — **"Writing tiles and building from recordings" added, from the history
  review** (Roland). Write rules (details 5 and 7); corrections, exclusions and tags as
  records (details 4, 9 and 14, finding 5); the tile's record and the build's per-recording
  outcome (details 4, 12 and 14, contradiction 1); the build-time clock check (detail 9).
  Three open questions added: a writer and an unreadable tile (Roland: "not sure"), source
  tracking, and tiles of the same recording built on different hosts.

- 2026-11-24 — **"How tools read the store" added, from the history review** (Roland). One
  shared reader (finding 2), two levels and consumer-owned order (detail 2), mixed levels
  (detail 11), coarse cells (detail 3), bands by meaning (detail 16), bounded and
  cancellable reads (detail 15), format version (detail 6), unreadable tiles reported with
  their count (proposed 2026-10-12 after cube#135; reworded on 2026-11-24 after Roland
  asked "What if it's a dozen bad tiles?"). The section covers tiles and features only:
  pings come from sensor-specific messages, so reading recordings is left to the pipeline
  section ("tiles a generic, but pings can be system specific", Roland).

- 2026-11-24 — **"Live tiles and rebuilt tiles" revised, from the history review** (Roland).
  A rebuilt tile holds "every ping that could be positioned", not "all", with the counts in
  the build record and the reader looking across bag boundaries (contradiction 1). "Replaced
  by rebuilt tiles" no longer pre-decides what happens in a rebuild's holes, which is now an
  open question (contradiction 2). Live view tiles can have more than one consumer (left-out
  purpose 3). New: a live session is a normal operation and sessions can be told apart
  (proposed by the agent on 2026-10-12 after the gabby 2026-08-27 workaround; agreed
  2026-11-24).

- 2026-11-24 — **"What follows from the goals" extended, from the history review** (Roland).
  New entries: scope (finding 4), one frame (the RTK tension, detail 1, and the frame
  discussion of 2026-11-24), kinds of "no value" (finding 1; the list of four is the agent's
  wording, accepted), level of detail (finding 2), holding up in the field (finding 3), and
  what a recording carries (finding 5). "Export has three forms" now says "export of
  recordings", apart from the product export in goal 4. The store frame (section 4) stands
  as a working choice, open to revision if not using NAD83(2011) proves too costly.

- 2026-11-24 — **goals wording, from the history review** (Roland; results logged in
  `world_store_design_session/history_review/DISCUSSION_2026-10-02.md`). Goal 2's live item
  names three kinds of data in place of "current day" and "earlier days": a calendar day was
  tried as the unit and removed (contradiction 3), and "project" is used loosely, a selection
  of recordings and not a label or a directory (detail 4). Goal 4 gains "the raw recordings
  are kept, and a second copy is verified" (left-out purpose 4) and the export of a store
  product as a single file, which is not a hydrographic deliverable (detail 13).

- 2026-10-02 — **"Live tiles and rebuilt tiles" added** (Roland), the first detail section
  written against the goals. It replaces two open questions (the store's role on the boat;
  live tiles versus tiles rebuilt ashore) and adds two (the unit a build record covers; how
  a machine knows the full data for a live tile has arrived).

- 2026-10-02 — **goals added at the top** (Roland): an opening line saying what this is, the
  goals and non-goals, what follows from them, and the open questions. The document is to be
  the live plan and to become the documentation, so the goals are written as statements;
  the discussion they came from is not reproduced. The status text moved under "About this
  document". Nothing below it is revised yet.

- 2026-10-02 — **corrections from the parked rev 3 implementation brought onto this
  branch.** The entries dated 2026-09-22 and 2026-09-25 below, and the text they describe in
  §4, §7, Part 2 and Part 4, were written on the implementation branch (`feature/issue-397`,
  parked as a draft pull request) and existed only there. They are copied here unchanged.
  The programs and files they name (`mws_measure_sigma_fold`, `mws_import_source`,
  `mws_link_depth_subset`, the writer's `kPooled`, `overviews/overview_schema.json`) live on
  that branch, not on this one. Some of them describe per-tile Items, which the direction
  section above lists as waiting; they are kept as written until the body is revised.

- 2026-10-01 — **direction section added** above Purpose, after a review of the whole effort
  (Roland, with an agent). Rev 3 stays the model; the section records the changed order of
  work (one store library, one reader, the explorer loop first, rebuild by site), what waits
  (per-tile Items and fingerprints, the Snakemake regenerate, stored observations and
  trajectories, replicas), and which issues are on hold. The body below is not yet revised.

- 2026-09-25 — **decided by the operator** (Roland, 2026-09-25, uma#397 external review):
  (j) §7's `pooled` candidate pools **only over the children that carry a σ**, weighted by
  their own counts; a child with no σ is left out of the σ fold (its count and its mean
  alike), and a parent none of whose children carries a σ stays nodata. The earlier
  arithmetic counted a σ-less child as zero within-variance while adding its count, which
  pulls the pooled σ toward zero — a 1000-count σ-less child beside a 1-count σ = 1 m child
  gave ≈ 0.03 m, a confidence nothing measured. The writer's `kPooled` and the measurement's
  `pooled` both follow it; the §7 evidence table predates it. The rule itself **stays open**.
  (k) Placeholder for the multi-level case (Roland, 2026-09-25: "I want to think more deeply
  about uncertainty at some point, so do what's a good placeholder until that happens"): the
  measurement carries the σ-carriers' count and mean through every fold step; the writer's
  `kPooled` does not (no new bands, no schema change) and is documented as exact at the
  first fold only — see §7.

- 2026-09-22 (fix pass) — **decided by the operator** (Roland, 2026-09-22), from the
  `datetime` defect implementing rev 3 exposed: (h) Part 2 line 2 — the promised *time
  range* is the **observation interval, derived from the sources**, and an Item with no
  derivable interval is a provenance defect the writer refuses rather than a null the
  record absorbs. Rev 3 promised a time range without saying where it comes from or what
  a producer does without one; the implementation wrote `"datetime": null` with nothing
  beside it, which is not a STAC Item at all. Consequences: `mws_import_source` reads the
  interval out of the bag, product Items take the union of their sources', and
  `mws_link_depth_subset` requires its bag directories — for their time as well as their
  identity — and refuses a tile it cannot date. (i) §7 — the σ-fold candidate measurement
  is recorded as evidence with a reading per rule, and the rule **stays open**: the
  writers emit σ as nodata with `sigma_fold: undecided`, so the decision when it comes is
  a new fingerprint rather than a migration.

- 2026-09-22 (Group B) — **proposed, from implementing §7's overview fold**
  (uma#397 Group B; two things §7 leaves a reader to infer, and an
  implementation that inferred either one differently would be wrong in a way
  nothing downstream could detect): (f) §7's band names **MIN** and **MEAN** are
  in the DEPTH sense, while the tiles hold **ellipsoidal height** (positive up),
  so the MIN band stores the *maximum* number — the shoalest cell. A view that
  read "MIN" as the minimum stored value would invert the navigation band, which
  is the one band §7 says safety may use as a conservative screen. (g) The
  4-band schema applies to **folded levels only**: the native level stays the
  2-band `{value, σ}` pair §7's first bullet describes, so a pyramid is
  heterogeneous by design and a reader switches band schema at the
  native/derived boundary. The implementation states it on disk
  (`overviews/overview_schema.json`) rather than leaving it to be inferred, and
  promotes a native cell to `{depth, depth, 1, σ}` on read so one fold serves
  every level. Neither is a change of decision; both are what spine 2 already
  implies, written down.

- 2026-09-22 — **proposed, from implementing rev 3** (uma#397 Group A; process-derived
  corrections, recorded here rather than worked around in code): (a) Part 2 line 3 gains the per-tile
  geometric error — every tile Item carries a nested per-tile `geometric_error_m`, a producer obligation under
  uma-ADR-0013 D1/D2 read from the `marine_tiled_raster_store` coverage manifest (D3), which
  rev 3 did not mention at all; (b) §7's σ fold rule is marked **open** with its candidates
  listed and no σ band written until it is decided from the Group B measurement — rev 2's
  "mean and max of the children" named two numbers without saying how they combine, so it was
  never a decision; (c) Part 2 line 2 — Item fields are spelled with an `mws:` prefix, because
  STAC namespaces fields outside common metadata; (d) §4 — the store EPSG code is
  9989 (ITRF2020 geographic 3D), verified in PROJ, and the 2020.0 in §4 is the *coordinate*
  epoch, distinct from ITRF2020's own 2015.0 frame epoch; (e) Part 2 line 2 — a product that is a
  byte-identical re-expression of an existing tile declares the frame it actually holds
  and names the owed transformation, rather than claiming the store frame.

- 2026-09-21 — **rev 3**: written after spine decisions 0–5 and the prototype (components
  1–11, sound-speed, sidescan, contacts, shoreline). Purpose opens with Roland's 2026-09-21
  statement and the robot-centric scope; the governing principle (structural vs
  process-derived) added; Part 1 rewritten around the six decisions; Part 2 is a consumer
  contract; Part 3 maps processes to prototype scripts; Part 4 lists the provisional and the
  owed. The register, safety review and open questions moved to Appendix A; the prototype
  log is Appendix B; prior art (Parts 1–2) is Appendix C. Vocabulary: sound speed.

- 2026-09-17 — **rev 2** from Roland's review of PR#392 (16 comments): document split into
  the store model (Part 1), the processes (Part 2) and deployment specifics (Part 3, moved
  out to the platform repo, roles not hosts); build-pipeline analogy demoted to an aside;
  rules audited with a Why column — "consumers never read sources" replaced by "consumers do
  not depend on sources for a product a store provides" (the explorer reads bags for point
  clouds); ladder order is a default preference, rungs addressable directly; migration and
  ADR-amendment sections marked transient; MaCORS datum cited from the MassDOT FAQ; RTK
  datum correction added as a correction-record case; "never tile-synced" defined;
  cleaning-mark sentence rewritten as a tile-format requirement; level thread = one general
  strategy + per-quantity consideration; pass-stacked tiles recorded as requirements with a
  zero-cost-when-unused constraint; `backscatter` reserved for the MBES quantity, merged
  product named only if built (Q12); lidar/ROV sources and the shoreline admitted (Q10, Q13);
  fingerprint records, replica rule judges — superset rule proposed (Q6). Deployment document
  filed as rolker/unh_echoboats_project11#491.

- 2026-09-16 (later) — regenerate is a general store process; platform scripts retire (echoboats#490 reframed).
- 2026-09-16 (later) — `config/` renamed `curation/` (corrections + cleaning); datum polygons stay in sources.
- 2026-09-16 (later) — register batch 5 (R20–R24): all re-examined; roles not hosts; libraries beside the
  stores; explorer direction; S-100 adoption strategy owed (Q11). REGISTER COMPLETE for the first pass.
- 2026-09-16 (later) — register batch 4 (R17–R19): R17 stands + shoreline representation owed (Q10);
  R18 is a costmap usage question (uma#296), store just supplies data + uncertainties; R19 stands,
  refined to 'no generic LOD layers' — a native CUBE parent tile may be consulted.
- 2026-09-16 (later) — register batch 3 (R11–R14, R16): representative depth overviews; R12 stands
  (two scenarios to list); R13 deferred to a level look; R14 out of scope (cube); R16 withdrawn.
  Level thread + the pass-stacked sidescan tile idea added.
- 2026-09-16 (later) — register batch 2 (R5, R6, R9, R15): all stand; trajectories not split by the
  store; derived products added as a kind of quantity store; tier 1 dissolves into observations + trajectories.
- 2026-09-16 (later) — decided: rung names; backscatter = product; `water/` in the model now;
  cleaning marks are reviewed data with corrections (category name open).
- 2026-09-16 (later) — reference frame thread: MaCORS/GEOID18/VDatum are NAD83(2011); +1.19 m
  height offset vs WGS84 measured with PROJ; direction = convert at ingest in mru_transform.
- 2026-09-16 (later) — Purpose rewritten as Roland's vision; register batch 1 verdicts (R1, R2,
  R7 stand with amendments; R8 partly); new threads: tile contents, time; data-cleaning layer.
- 2026-09-16 (later) — added the decision re-examination register (25 rows, all but one
  'not yet').
- 2026-09-16 (later) — added Prior work: trackers, thread-only decisions, reversed
  directions, open placeholders, from a sweep of GitHub + repo docs.
- 2026-09-16 (later) — Distribution: recorded the field observation that daily shoreside
  processing did not happen; on-boat automatic `processed` and fingerprint-based replica
  preference added as open design points.
- 2026-09-16 — first version from the taxonomy discussion: five categories, uniform
  ladder, corrections as data, trajectories with deferred pose, observations as a stage,
  fingerprints/regenerate, migration table, ADR amendment list, safety-review list.
