# Needs register, group P merged (purpose)

From `group_P.md` (18 raw rows), merged 2026-12-09 into 13 rows. Origin counts: 12 rows include
`roland`, 0 include `field`, 1 is only `roland-approved`, 0 are only `agent`. A raw row that
holds two needs is listed under both (A006 in P-06 and P-07; B001 in P-09 and P-12).

## The purpose line

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| P-01 | One line for the purpose: "Provide a common data backbone supporting seafloor mapping with marine robotics." | roland | A001 | purpose | open | Proposed 2026-12-09 on the one-page draft; the design's opening still reads "data stores for marine robots, with a focus on mapping robots". See P-02 for his own hesitation. |
| P-02 | The purpose must not exclude other data that supports safe navigation, such as camera data stored for collision avoidance. He was "a bit iffy" on the words "seafloor mapping" for this reason, but thought the line need not exclude it "if all relevant collision avoidance data supports marine robotics safe navigation". | roland | A002 | purpose | open | Not in the design: no mention of camera or collision-avoidance data. He said the nuance can be addressed later. Same concern as P-08. |
| P-03 | For the store, the purpose is to be the data backbone that helps marine robotics operations, which may include bringing in CCOM research. Bringing CCOM research into one framework is project11's purpose in general, not the store's. | roland | A003 | purpose | open | His correction of the one-page draft's "Aim" (2026-12-09). Conflicts with the design's "The aim" section, which still states P-04 as the store's aim. |
| P-04 | Bring the CCOM research (25+ years) that makes sense for marine robotics into one framework where the methods can all be used together, as a showcase for the lab's work and possibly a reference implementation. | roland | A004 | purpose | design ("The aim") | Narrowed by P-03 on 2026-12-09: project11's purpose; for the store, something the backbone may include. Same need as T6-01 (C025, D214); keep it in one group only. |

## Who it is for and how wide

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| P-05 | The store is made for marine robotics. That is the primary, top-listed goal, and it is what makes the store stand out and be justified. | roland | A005 | purpose | design (opening; goal 1 "This is the primary goal") | From it he derived stores on several machines (T5-01). |
| P-06 | Aimed at marine mapping robots, broad but not too broad. Seafloor mapping from the surface is the case to start with. | roland | A006, C001 | purpose | design (opening) | The design's sentence that it may be used in other domains has no source found (agent text, per C001). |
| P-07 | Underwater vehicles, and midwater targets picked out of water-column data, are not designed now, but nothing may rule them out. In particular nothing may assume that positions come from RTK GPS. | roland | A006, A007, C002 | purpose | design (opening; "Every source declares its frame"); sub-design: navigation data (to deal with, item 8) | On 2026-12-02 he did not remember saying the midwater part, though GOALS_2026-10-02.md records it in his words; he agreed it should be supported, "but we don't need to design it now". He added "Vector support already covers midwater targets." |
| P-08 | State the scope in a way that does not give the impression that things are excluded. | roland | A008 | purpose | design (opening reworded 2026-12-02) | Same concern as P-02, which the opening does not yet meet for camera data. |
| P-09 | Serve these uses: chart display and the costmap's planning depths; survey exploration; geology and bottom classification; marine archaeology (the Massabesic turret search is one); other uses of sonars and related sensors. | roland; roland-approved | B001, C027 | purpose | design ("Named uses") | His 2026-09-21 words: "go beyond to support alternative uses of sonars and related sensors including marine archaeology". The list's wording is the agent's. The design also names a public outreach view, which no row here traces. |
| P-10 | The world model is not a general GIS: no arbitrary coordinate systems, no styling, no external spatial database. An addition that serves no navigation, survey or operator-display use is out of scope. | roland-approved | B004 | purpose | notes only (decisions/0010 D12) | Agent's ADR text, ADR accepted 2026-08-20. Narrower than P-09's uses (geology, archaeology, outreach). Not restated in the design body. |

## What the store is not

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| P-11 | The store is an experiment in robot-centric capabilities, not a replacement for the traditional hydrographic chain (QINSy to Qimera or CARIS to deliverables), which runs in parallel. Processing in the store serves robot decisions, quality checks and exploration; hydrographic deliverables come from the traditional chain, fed by export. Publishing BAG or S-102 is interoperability, not a requirement. | roland | B002, C022 | purpose | design ("Not goals") | B002's quote is the prototype log's capitalised record of what he said. On 2026-12-09 (one-page notes, note 4) he wrote that the store is "straying in that direction", that he "would not be opposed" if the hydrographic community adopted its automatic pipeline, and was unsure whether to change or omit this line. Touches T2. |

## Dropped purpose

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| P-12 | (Dropped) The store as a marine robotics testing ground for NOAA's National Bathymetric Source efforts, built from as many existing tools as possible. | roland; roland-approved | A011, B001, C026 | purpose | dropped (design change log 2026-11-24) | His 2026-09-21 purpose. Dropped the same day it was kept as a named use: building from existing tools "turned out to get too complicated". Replaced by "established practice as the default" (R-14). B001's "go beyond" part lives on in P-09. |

## Weighing safety

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| P-13 | Weigh each safety-motivated decision against what it costs in product quality, because the platforms are mapping vessels; agents had made safety a top requirement without much question. | roland | D141 | purpose | notes only (world_store_register.md, "Owed review of safety-motivated decisions", open since 2026-09-16) | Belongs in R? It holds across all themes. Quote is the register's report of his point. Candidates listed there: ADR-0013 D8, ADR-0010 D9, ADR-0002 D7, ADR-0005 D5, #248, echoboats#488. |

## Candidate purpose statements found

Beside his draft line, P-01: **"Provide a common data backbone supporting seafloor mapping with
marine robotics."** (Roland, 2026-12-09)

His note on it, same day (ONE_PAGE_NOTES_2026-12-09.md, note on the whole draft): "I'm a bit iffy
on the seafloor mapping part since I don't want to exclude using camera data for storing other
collision avoidance data as an example. I guess that's a nuance that can be addressed later and
the one liner I'm proposing doesn't necessarily exclude this if all relevant collision avoidance
data supports marine robotics safe navigation."

Other statements, oldest last:

1. Roland, 2026-12-09 (one-page notes, note 1): "For the stores, it is more of the data backbone
   to facilitate marine robotics operations that may include the incorporation of CCOM research."
2. Roland, 2026-12-02 (review notes round 1, note 6): "My vision is to incorporate those that make
   sense for use with marine robotics in a framework where they can all be used together and serve
   as a showcase for the lab's work and a reference implementation maybe." On 2026-12-09 he called
   this project11's purpose rather than the store's.
3. Roland, 2026-10-02 (GOALS, second pass): "to make this stand out and be justified, the primary
   goal is to make this for marine robotics, so that should be the top listed goal."
4. Roland, 2026-10-02 (GOALS, fourth pass): "To set a broad scope, but not too broad, this is aimed
   at marine mapping robots. Seafloor mapping from the surface is the case we start with".
5. Roland, 2026-09-21 (governing principle, now in T6-03): "a lot of the details of how the data
   should be processed are still to be determined as we experiment; decisions that result from
   processes that might change are revisable, and the stores must balance being usable with being
   flexible enough to support research."
6. Roland, 2026-09-21 (prototype log, PURPOSE): "we are designing a store that can serve as a
   marine robotics testing ground for some of NOAA's NBS efforts but also go beyond to support
   alternative uses of sonars and related sensors including marine archaeology". The NBS part was
   dropped 2026-11-24.
7. Roland, 2026-09-21, as the prototype log records it (capitals the log's): "the stores are an
   EXPERIMENT in robot-centric capabilities, NOT a replacement for the traditional hydrographic
   pipeline".
8. Design opening now (agent wording): "This is the design for data stores for marine robots,
   with a focus on mapping robots."
9. One-page draft "Aim" (agent, 2026-12-09, which he corrected): "Bring the CCOM research that
   suits marine robots into one framework where the methods work together, on the robots and for
   the people who run them."
10. ADR-0010 D12 (agent, accepted 2026-08-20), a bound rather than a purpose: not a general GIS;
    additions serving no navigation, survey or operator-display use are out of scope.

## For Roland

**Conflicts between needs**

- P-03 and P-04: the design's "The aim" still makes bringing in CCOM research the store's aim.
  Your 2026-12-09 note moves that to project11 and makes it something the store's backbone may
  include. The design has not been changed to match.
- P-01 and P-02, P-07: the words "seafloor mapping" in the draft line may read as excluding camera
  data for collision avoidance, underwater vehicles, and midwater targets, all of which you want
  kept open (P-08 asks that the scope not read as excluding things).
- P-10 and P-09: the accepted ADR limits the store to navigation, survey and operator-display uses;
  the named uses (geology, archaeology, an outreach view) are wider.
- P-11 and your note 4 of 2026-12-09: the not-goal says the store does not replace the
  traditional chain; your note says you would not oppose the hydrographic community adopting the
  automatic pipeline, and you were unsure whether to keep or omit the line.
- P-13 and the "never mislead" rules in R (R-01, R-03): the owed safety review would weigh rules
  such as "no-data is an obstacle" (ADR-0002 D7) against product quality. It has been open since
  2026-09-16.

**Agent-only needs (candidates to drop)**

- None in this group. P-10 is the only row with no words of yours behind it (an agent's ADR text
  that you accepted); it is also the one that conflicts with the named uses.
- Agent wording inside rows: the design's sentence that the store may be used outside the marine
  domain (P-06) has no source; the wording of the named-uses list (P-09) is the agent's.

**Field lessons the design does not cover**

- No field rows in this group. The safety review (P-13) has field support in R: treating
  unsurveyed water as lethal made the costmap unusable (eb#364, uma#398, Lewes 2026-08-05; R-03).

**Dropped needs still supported**

- P-12, the NBS testing ground, was dropped 2026-11-24 because building from existing tools got
  too complicated. Its other half, "go beyond to support alternative uses of sonars and related
  sensors including marine archaeology", survives in P-09. Your 2026-09-21 direction to ask
  whether the framework can serve NOAA-style uncrewed operations (R-14, from D184) was not carried
  into the design.
