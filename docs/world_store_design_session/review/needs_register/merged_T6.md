# Needs register, group T6 merged (room for research)

From `group_T6.md` (26 raw rows), merged 2026-12-09 into 16 rows. Origin counts: 8 rows include
`roland`, 0 include `field`, 3 are only `roland-approved`, 5 are only `agent`.

## Why the store makes room for research

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T6-01 | Bring CCOM's 25+ years of research that makes sense for marine robotics into one framework where the methods can be used together, as a showcase for the lab's work and possibly a reference implementation; look into the Navigation Surface's details for ideas missed. | roland | C025, D214 | purpose | design ("The aim") | Same need as P-04 (A004). Belongs in P? On 2026-12-09 you called this project11's purpose; for the store, the backbone "may include" it (P-03). |
| T6-02 | The store works as a lab: methods from research done at CCOM are tried on existing data before they are put into our pipelines in a more "production" setting, so the pipelines can evolve. | roland | A068, C030 | theme | design ("The aim": two stories, the lab) | "Another use is a lab where we can explore how to take other's research done here at CCOM and put it into a more "production" environemnt in our pipelines." |

## Decisions that can be revised

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T6-03 | Many details of how the data should be processed are still to be found by experiment, so decisions that come from processes that might change are revisable, and the store must balance being usable with being flexible enough to support research. The design must be flexible enough to course-correct. | roland | A010, B003, C032, D005 | purpose | design ("Governing principle", your words quoted) | 2026-09-21; D005 "a design that is flexible enough that we can course correct" (2026-10-01). "A changed process means a rebuild, never a migration" (B003) is the agent's consequence, in the design. The one-page draft cut your sentence down to that consequence and lost the balance between usable and flexible. |
| T6-04 | Sort decisions into two kinds: those that should rarely change (how sources are identified, the frame, what the store holds, corrections as records, what a reader can rely on) and those that are provisional (reader code, file formats, quality rules, statistics, how coarse levels are computed). | roland-approved | C033 | process | design ("Governing principle": structural and process-derived) | The agent's framing, added under your quote in rev 3 (2026-09-21). |
| T6-05 | Decisions stay open for update as they are implemented and tested: in the store design, the depth design and the decisions on established practice. | roland | A199, C208, D145 | process | sub-design: bathymetry ("What it inherits"); notes only (practice register, "Tested by us" column) | "open for update as we implement and tests these" (2026-12-02). Not stated as such in the store design's body; T6-03 is its nearest. |

## Trying methods beside what is in use

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T6-06 | Trying a new method means a new definition, so a new layer beside the one in use, without disturbing it. It is the same mechanism as a layer made for one project. | roland-approved | C069 | part | design ("How the parts fit") | You: "yes, that's the right reading" (2026-11-30). |
| T6-07 | Open: which steps of a build can be replaced for a trial (a new sound-speed treatment or bottom detection, for example) and which stay fixed around them. | roland-approved | C185 | part | open | |
| T6-08 | Research comes in as papers and code to read, reimplemented to fit our needs, not as outside code plugged in. So no contract for outside research code is needed, but our own builders share one reader and one way of writing a tile's record. | roland | A069, C198 | part | design, partly ("One shared reader"); the reimplementation itself notes only (STORY_WALK_lab_DRAFT.md) | "Most of the time, papers and code to look at, but reimplemented to fit my needs." (2026-12-01) |
| T6-09 | A trial layer can be compared with the layer in use and judged against something trusted (a reference survey, for example), side by side on the same grid; a difference surface would be a product made from products. | agent | C199 | part | notes only (STORY_WALK_lab_DRAFT.md steps 6, 7) | Not discussed with you. |
| T6-10 | Adopting a method on the robot (the live builder using it) is a software release outside the store, and probably nothing should link the two. | agent | C200 | detail | notes only (STORY_WALK_lab_DRAFT.md step 8) | Not discussed with you. |
| T6-11 | Alternatives to the default (blending, for example) stay open as research when there is a good reason. | roland | D206 | sub-design | sub-design: bathymetry (a definition can choose otherwise, such as blending, and says so) | "we should still consider alternatives as part of the research angle if we have a good reason" (2026-12-02). |
| T6-12 | Learn about sound speed from multibeam data (John Hughes Clarke's work) and from later work, including the ASV lab's master's thesis (Natalie Cook, forecast models to reduce casts on uncrewed vessels). Multibeam methods are candidates for trials over existing data; those that use overlap need nothing extra recorded. | roland | D228 | sub-design | sub-design: bathymetry (Cook thesis under sources to obtain); queue (sound speed modelled from our own data); trials over existing data notes only | "One aspect I'm interested in is also using MBES data which John Houghs Clark has done." The trial part and the overlap remark are the agent's. Belongs in T2? It is a sound-speed method. |

## Keeping track of practice for papers

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T6-13 | Keep track of when the design follows established practice and when it deviates from it, so research papers can be written about it later. | roland | A200, C037, D146 | process | design (Principles and "About this document" point to world_store_practice_register.md) | "It would be good to keep track of when we follow established practice and when we deviate from it so we can potentially write up research papers about it later." (2026-12-02) |
| T6-14 | A practice row is not cited in a paper until its source has been read. | agent | D147 | process | notes only (practice register) | |

## Giving back outside the project

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T6-15 | Contribute an mcap reader and the idea of corrections as records to Kluster, once our schema is stable, to help NOAA's capability. | agent | D044 | process | notes only (roadmap notes; prior art) | Kluster's schema belonged to the dropped attempt to build from existing tools (P-12). |
| T6-16 | NOAA's specification has no explicit lineage for data collected by uncrewed vessels; the store's records are a candidate answer. | agent | D194 | purpose | notes only (prior art) | Ties to P-11's "NOAA alignment means lineage and format compatibility". |

## For Roland

**Conflicts between needs**

- T6-01 and P-03: the design's "The aim" makes bringing in CCOM research the store's aim; on
  2026-12-09 you made it project11's aim and something the store may include. T6-01 and P-04 are
  the same need; it should live in one group.
- T6-03 and T6-04: your governing principle balances usable against flexible for research. The
  split into "structural" and "process-derived" decisions is the agent's, and the one-page draft
  shortened your principle to "a changed process means a rebuild, never a migration", which drops
  the balance.

**Agent-only needs (candidates to drop)**

- T6-09 (comparing a trial with the layer in use and with a trusted survey), T6-10 (adopting a
  method on the robot is a separate release), T6-14 (no citing a practice row before its source is
  read), T6-15 (contributing to Kluster), T6-16 (lineage as a gap in NOAA's specification). None
  was discussed with you.

**Field lessons the design does not cover**

- No field rows in this group.

**Dropped needs still supported**

- None marked dropped. T6-05 (decisions open for update as implemented and tested) is written in
  the depth design and the practice register but not in the store design's body.
