# The picture and the user stories (drafts, 2026-11-30)

Drafts shown to Roland in the session of 2026-11-30, after the check of the older text
finished. **Nothing here is in the design document.** Written by an agent; Roland's words are
quoted.

## Why

Roland, asked whether to start the pipeline section: "I fear the pipeline might be hard to
define if we don't yet know what all the parts of if will be since some of this is still
research. Before we move to lower level stuff, how solid is our higher level goals and design
so far?"

The agent's assessment: the goals are solid; the rules that came from field failures are
solid; much of what was written on 2026-11-30 has never met a hard case; goal 1 (the robot's
live decisions) is the primary goal and the least exercised; turn-around time is unmeasured;
and the document is a list of rules with no picture of how the parts fit ("layer", "product",
"a tile's record" are used and not defined). Proposed: (1) write the picture; (2) agree user
stories and walk each through the design. Roland: "I think you a write that we need 1 and 2.
Is two what some might call user stories in some business environemnt? I was thinking that's
what we need as well." Then: "Start with 1 while I think about the stories."

On the pipeline, the agent's position: most of what crosses data types is already under
"Building from recordings"; the rest is per sensor and per type, which is the research. Write
only what stays fixed when a research part changes. Not ruled.

## 1. The picture (draft; "layer" and "recipe" are the agent's proposal)

```
 SOURCES                        RECORDS ABOUT SOURCES
 as received, never changed     kept apart, can be edited
 recordings (bags)              corrections
 charts, datum grids            exclusions
 casts, forecasts               tags (a project is a
 other people's surveys           selection by tag)
            \                      /
             v                    v
        BUILD, following a layer's RECIPE:
          type, which sources, which rule and settings
                      |
                      v
        LAYER: everything one recipe made
          tiles, features or profiles,
          each with its own RECORD
              |             ^
              |             | a layer can be a source
              v             | for another layer's build
        READER
          store access: one layer
          domain access: a library combines layers
                      |
                      v
 TOOLS: costmap, coverage planner, CAMP, explorer, web view, export
```

| Term | Meaning |
|---|---|
| Source | Anything as received: a recording, a chart, a datum grid, a cast, a forecast. Identified by its content. Never changed. |
| Record about a source | A correction, an exclusion or a tag. It changes how a source is read or selected, without touching it. |
| Type | The kind of data: depth, backscatter, sidescan; contacts, chart objects, boundaries; sound-speed profiles, water level. |
| Recipe | What defines a layer: its type, which sources it takes, and the rule and settings that turn them into data. |
| Layer | Everything one recipe produced. Within a layer there is at most one tile per place and level. |
| Tile, feature, profile | The pieces a layer is made of. |
| A piece's record | What each piece says about itself: which sources, corrections and code built it, its frame, when its data was observed. |
| Build | One run of a recipe. It reports an outcome for every recording it looked at. |
| Store | One machine's copy: some sources, the records, some layers. |

How things already in the design fit: a live session is a layer; each chart is a layer (which
would answer "one chart or one usage band"); the navigation surface is a layer built from
other layers, when stored; a new processing technique is a new recipe, so a new layer beside
the old one.

Three things the picture forces, put to Roland; he chose to start with the first:

1. Is a project its own layer?
2. Where the labels live (the recipe and so the whole layer, or single pieces).
3. Whether recipes are stored in the store (the agent thinks they must be).

### Question 1, as far as it got

Roland: "a new survey of an area might use existing data for planning but expect new full
coverage but sometimes we may need to just extend a previous project's covereage. What can
support that? I think in either case, distinguishing from the previous day's new data from
older existing data is part of what we want to be able to do." Later: "I meant previous
deployment, as you point out a deployment can span days."

Agent's reading: what counts as covered is a choice made per project, not a property of the
data, so a layer per project is the wrong unit.

Agent's proposal, **not ruled**:

- A layer per deployment, built from that deployment's recordings only. Roland's word is
  **deployment** ("I've been calling outings deployments"); the agent had assumed one boat
  from launch to recovery, and a deployment can span days.
- A project is a selection of deployments by tag, chosen when reading. A new survey selects
  only its own deployments, and older ones are reference. Extending an earlier project means
  tagging its deployments into the new one. The previous deployment is always its own layer.
- A rebuilt deployment layer replaces that deployment's live sessions one for one (a restart
  mid-deployment makes sessions of the same deployment).
- Costs: many layers, combined by the shared reader; no combining across deployments inside
  a tile, so a technique that needs every pass together (CUBE over all the data) is a second
  recipe, a combined layer built from a selection of deployments; a deployment needs a
  definition as a record.
- Two additions, unchecked: if a depth tile carries count, mean, spread and shoalest value,
  deployments can be combined exactly for those numbers at read time (whether that holds for
  what CUBE produces is not checked); a per-cell "last observed" time in a combined layer
  (rev 3 ruled per-cell time out).

**Open with Roland**: whether estimating depth one deployment at a time is acceptable for the
live and next-day uses, with an all-passes estimate as a separate, slower layer. Roland: "I'm
not sure how to answer the question from before without digging in more than I have time for
now." Questions 2 and 3 not started.

## 2. User stories (candidates by the agent; Roland is thinking about his own)

| Who | Wants | So that |
|---|---|---|
| The boat's coverage planner | to know what is covered and how well, from live tiles and reference data | it can plan the next lines without an operator |
| The boat's navigation | a safe surface for a long transit and for close work | it can plan at the right scale for each |
| The operator, during a survey | to see the current deployment's coverage apart from earlier data | gaps are caught while the boat is still out |
| The operator, between deployments | the last deployment's data combined and explorable within hours | the next deployment is planned from it |
| A person processing data | to apply a clock offset found a week later | the products are corrected without touching the bags |
| A person searching for a target | to follow a contact across sidescan, depth and backscatter | it can be confirmed or rejected |
| A researcher | to add a new processing technique | it is tried on real data without redesigning the store |
| A second boat | to add its data to the same store | both boats' data is explored together |
| A hydrographer | the recordings exported to GSF or XTF | traditional processing stays possible |

The agent's caution: these are drawn from what is already in the document, so stories from
Roland will test the design better.

### Roland's own stories (2026-11-30, verbatim)

"One user story is what drove a lot of this from this past season. We were out mapping using
ss and mbes to try to find a sunken object. I wanted to be able to shortly after a deployment
is to review the data in a 3D interface where corrected products such as sidescan and
backscatter could be viewed in context with the soundings as either pointclouds or surfaces.
That is where the pyramids and indexing comes from, to be able to efficiently explore the
data. Another user story is someone who is not versed in ROS who wants a product from the
data. That could be surfaces that are processed, so geotiffs that can easily be used in
traditional software for example, or exports of the raw data into formats commonly used for
that data product."

What each will test first, by the agent, not discussed with him:

- Target-search review. (a) Soundings as point clouds: the store holds no soundings; stored
  observations were set aside on 2026-10-01 and pings are read from the recordings, where a
  box load took 13 to 15 s, over 90 % of it opening bags (RESUME_HERE.md section 4). This
  story is the one that most needs what was set aside. (b) "Shortly after a deployment" fits
  a layer per deployment. (c) Sidescan passes over a target from different directions: kept
  side by side or one best sample is still open (register Q14). (d) Sidescan and backscatter
  shown on the depth surface relies on one tile grid for every type.
- A product for someone not versed in ROS. (a) A GeoTIFF for traditional software: the design
  says an exported product is "a copy of what the store holds, with its frame", which is
  ITRF2020 with ellipsoidal heights; this person will expect a projected grid and a chart or
  land datum. (b) A surface over several deployments needs the combining the layer question
  is about. (c) Raw export to GSF or XTF is goal 4; which of the three forms they get by
  default is not said.

### A third story and a clarification on layers (Roland, 2026-11-30, verbatim)

"Another use is a lab where we can explore how to take other's research done here at CCOM and
put it into a more "production" environemnt in our pipelines. That means our pipelines can
evolve and that we can use the existing data to test some of those capabilites before
implementing them. One clarification on the layers for deployments is that that is useful for
the operator in the field, but once back at the office, such layers may still be needed on an
ad-hoc basis while working on a specific project's data, but in general, leyers that represent
all the data is all that is required I think."

Agent's reading, shown to him, not yet confirmed:

- Layers are not one fixed scheme. In the field, a layer per deployment (and the live
  sessions before it). At the office, the standing layers hold all the data, one per type. A
  layer for one deployment or one project's selection is made when someone needs it and can
  be dropped afterwards, since it can be rebuilt.
- This answers most of the question left open earlier: the all-passes estimate is the normal
  office product, and one deployment at a time is the field product.
- An ad-hoc layer is a selection of recordings plus a rule. The lab story uses the same
  thing with a different rule: a new technique is a new recipe run over existing data,
  giving a layer beside the production one to compare with. So ad-hoc project layers and the
  lab are one mechanism.
- What the lab story will test: recipes stored and versioned; a layer saying which recipe
  made it and whether that recipe is in production or on trial (bears on the labels); where
  research code plugs into a build, and what stays fixed around it.
- Still to settle: how the all-data layer takes in a new deployment (add to its tiles, or
  rebuild the tiles that deployment touches from all their recordings).

### Question 1 RESULT (Roland, 2026-11-30: "yes, that's the right reading")

- In the field the standing layers are the live sessions and then a layer per deployment.
- At the office the standing layers hold all the data, one per type. A layer for one
  deployment or for one project's selection is made when needed.
- A per-deployment layer can be dropped once its data is in the all-data layer; it can be
  rebuilt.
- A project is not its own standing layer. It is a selection by tag, used to make an ad-hoc
  layer when someone works on that project's data.
- Ad-hoc project layers and the lab's trial layers are one mechanism: a selection of
  recordings plus a rule.

Not written into the design document. Still to settle: how the all-data layer takes in a new
deployment. Questions 2 (where labels live) and 3 (recipes stored in the store) are next.

### Question 3 DEFERRED (Roland, 2026-11-30: "I'd have to think about this, can we defer for now?")

Put to him: are recipes stored in the store. The agent recommended yes (the lab story, the
invariant and comparing layers between machines all need it) and drafted two statements:

- A layer is defined by its recipe: its type, which recordings it takes, and the rule and
  settings that build it. The store keeps the recipe with the layer.
- A change to a recipe makes a new layer, never a silent change to an existing one. The old
  layer stays until someone drops it.

The choice he wants to think about: whether a changed recipe is always a new layer (right
for the lab, possibly heavy for routine work such as changing a filter threshold), or a
recipe can be revised in place with the tiles rebuilt and each tile's record showing which
revision built it. Nothing written into the design document.

### Question 3 RESULT (2026-12-01)

Roland first: "I don't know, we need to discuss the pros/cons". The agent set out always a
new layer against revise in place (disk, repointing tools, comparing before and after, the
mixed state during a rebuild, the same layer at different revisions on two machines,
clutter) and recommended a middle option. Roland: "The middle option works, and no
revisions during a deployment is fine".

Agreed, in the agent's wording (not yet in the design document):

- A layer is defined by its recipe, and the store keeps the recipe with the layer.
- A recipe can be revised in place. The layer keeps a numbered list of its recipe's
  revisions, and every tile's record names the revision that built it. Never a silent
  change.
- The reader can say whether a layer is all at one revision or mixed.
- Keeping the old result is a deliberate act: copy the recipe under a new name, which makes
  a new layer. Same mechanism as the ad-hoc project layers and the lab's trial layers.
- A layer the robot makes live decisions from is not revised during a deployment, only
  between deployments.
- Taking in a new deployment is not a recipe change: an all-data recipe is the same recipe
  with more recordings.

### Question: how an all-data layer takes in a new deployment (2026-12-01, open)

The agent set out three ways: (A) rebuild the touched tiles from all recordings, (B) fold
the new data into the existing tiles, (C) keep per-deployment pieces and combine them; it
recommended C. Roland: "I think rebuild from all data is the robust option, unless we keep
all the necessary metadata to continue building a tile. THis is in the context of cube.
Maybe different data can have different rules."

The agent's reading, put back to him: rebuilding from the recordings is the default and is
always valid; continuing a tile is allowed only where the builder saves its whole working
state with the tile (for CUBE, the depth hypotheses at each node); how a layer takes in new
data is part of its recipe, so it can differ by type. C is withdrawn as the general answer:
it only works for rules that combine exactly, which CUBE's does not.

RESULT (Roland, 2026-12-01: "yes, that matches what I meant"). Agreed wording, not yet in
the design document:

- Rebuilding a tile from the recordings is always valid, and is the default.
- A tile may be continued with new data only if the builder saved its whole working state
  with the tile. The tile's record says it was continued, and from what.
- How a layer takes in new data is part of its recipe, so it can differ by type.
- A rebuild is always allowed to replace a continued tile.

Noted by the agent, not ruled: for CUBE the working state is every hypothesis at each node
(estimate, variance, count), the outlier filter's queue, the list of recordings already in,
and the recipe revision (from memory of Calder and Mayer, not checked). Limits of
continuing: nothing can be taken out, order may matter (to be measured), soundings near a
tile edge affect the neighbouring tile. The live builder on the boat is already a continued
tile. A rebuild-by-default makes the cost of reading and correcting recordings matter,
which is a second reason to keep corrected positioned soundings as a product (story walk,
step 9, still open).

### Question 2 (where the labels live) CLOSED by removing the labels (2026-12-01)

The agent proposed storing each label once, on the thing it is a fact about, and added a
fourth label (production or trial). Roland: "why do we need labels?" Tested against who
reads each one, none needed to exist apart from a tile's record, and "reviewed" had no
reader at all. Roland said yes to removing the section from the design document (see its
change log, 2026-12-01). The picture's three questions are now all answered.

### The picture WRITTEN into the design document (2026-12-01)

Roland asked for another word for "recipe"; from a table of candidates he took "definition"
("yes, use definition"). The section "How the parts fit" was added after "What the store
holds" with the diagram and ten entries. Wherever this file says "recipe", the design
document says "definition". Left out on purpose and not ruled: the term table (the
read-through's undefined terms are a separate finding), "a live session is a layer", and
"each chart is a layer".

Correction to "Question 3 RESULT", the same afternoon: the point "a layer the robot makes
live decisions from is not revised during a deployment" is WITHDRAWN. Roland, on another
entry: "don't restrict what the boat can use in the field". The design document now says a
layer can be revised during a deployment and the reader says when it is mixed.
