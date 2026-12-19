# World store needs register (started 2026-12-09)

Why: the world store design has grown over three months (since 2026-09-16) of discussion
between Roland (the owner) and agents, on top of earlier attempts in the field. Roland can no
longer hold it all, and found that much wording he approved was the agent's, compressed into
slogans that hide his intent. This register pulls every **need** out of the record, says who
it came from, and sorts it into themes and levels, so that the design can be rebuilt on a
structure he agrees with and checked for coverage.

A **need** is something the store (or the design work around it) must do, allow, avoid or
guarantee, or a constraint it must respect, stated in plain words. Not a mechanism, unless the
mechanism itself was asked for.

## Row format

Raw files are `raw_A.md` … `raw_D.md`, one per source group. Each row is one Markdown table
row with these columns, in this order:

| id | need | origin | quote | source | theme | level | notes |

- **id**: `A001`, `A002`, … (letter = source group).
- **need**: one or two plain sentences saying what is needed and, if the record says, why.
  No slogans, no clever phrasing. Prefer Roland's own words when he said it.
- **origin**, exactly one of:
  - `roland`: Roland's own idea or words (a quote from him, or text the record says he said
    or asked for). Approving an agent's proposal is NOT this.
  - `roland-approved`: an agent's proposal or wording that the record shows Roland accepted
    ("on his yes", "Roland: keep", a change-log entry marked (Roland) for agent text).
  - `field`: comes from something that happened: a bug, a fix, an issue, a measurement, a
    field deployment, a prototype result.
  - `agent`: an agent's idea with no sign of Roland's acceptance and no field event behind it.
  - When unsure between two, pick the weaker (agent < roland-approved < roland) and say why
    in notes.
- **quote**: for `roland`, his words verbatim (≤ 40 words, `…` for cuts). For `field`, the
  event in a few words (e.g. "cube#135: truncated tile erased earlier surveys"). Else empty.
- **source**: file path relative to `docs/` and a line number or heading, plus the date if
  known. Several sources allowed, separated by `;`.
- **theme**, exactly one of:
  - `P` purpose: what the store is for overall. Draft purpose line (Roland):
    "Provide a common data backbone supporting seafloor mapping with marine robotics."
  - `T1` during a mission (live operations): the robot and the operator get useful data in
    time over limited bandwidth; timely over exact; the store supplies static reference data
    (charts, datums) to live operations; the live layer.
  - `T2` after a mission (processing and analysis): data collected once; raw export to a
    traditional hydrographic pipeline; automatic processing for representative products soon
    after a mission so all data can be explored together and quality judged; reference data
    produced for the next deployment.
  - `T3` sources and what is built from them: ROS bags first, native formats for supporting
    data (ENCs, datum grids); format-agnostic where that costs bags nothing; records about
    sources; rebuilding; bags carry everything needed to process them.
  - `T4` making all the data work together: common frame, tiles for rasters, vector data,
    levels of detail, reading the data.
  - `none`: fits no theme. Say in notes what kind of theme it would need. These rows matter
    most; do not force a row into a theme.
- **level**, exactly one of: `purpose`, `theme` (a principle for the whole theme), `part`
  (belongs to one component, e.g. live delivery, the shared reader, building, sync, export),
  `sub-design` (one data type or topic: depth, charts, navigation data, sidescan, backscatter,
  features, field data management, sonar data), `detail` (implementation choice), or
  `process` (how the design work itself is done, e.g. one decision per message).
- **notes**: duplicates within your own rows (`same as A014`), conflicts (`conflicts with
  A031: …`), whether it was later reversed or superseded (say by what and where), and why an
  origin was chosen when unsure.

## Rules for extractors

- Read-only on everything except your own `raw_<letter>.md`. Do not commit, push, or edit any
  other file.
- Be complete: a need stated once in passing counts. Merge exact repeats within your sources
  into one row with several sources.
- Superseded or reversed needs still get a row, with the reversal in notes: the reviewer
  needs to see what was dropped.
- Start the file with a short header: source group, files read (with line counts), files
  skipped and why, row count, and a count by origin and by theme.

## The agreed structure (Roland, 2026-12-09)

After the raw extraction, 134 of 950 rows fitted no theme. Roland agreed to this structure
("this seems to carve out the whole into more approachable parts"). Rows are re-sorted into it
in a column `group`, exactly one of:

- `P` purpose: what the store is for overall ("Provide a common data backbone supporting
  seafloor mapping with marine robotics").
- `R` rules for every theme: needs that hold across all themes and are not about one of them:
  never mislead (missing, stale, unreadable or unsurveyed data never looks like safe water or
  like "nothing there", and no-information is not read as lethal either); never lose data (a
  good tile, a recording, a record); the store informs and never blocks (the person or tool
  decides); established practice by default; no added complexity for completeness; nothing
  kept that nothing reads.
- `T1` during a mission (live operations): live data for the robot and operator, bandwidth,
  timely over exact, static reference data supplied to live operations, the live layer.
- `T2` after a mission (processing and analysis): collected once, raw export to a traditional
  hydrographic pipeline, automatic processing to representative products soon after, exploring
  all data together, quality assessment, reference data prepared for the next deployment.
- `T3` sources and what is built from them: recordings and supporting formats, source identity,
  records about sources, what recordings must carry, building, rebuilding, a product's record.
- `T4` making the data work together: frame, tile grid and levels, bands, uncertainty in values,
  features and vector data, reading the store, domain access.
- `T5` several machines and the links between them: stores on several machines, links of
  different cost and bandwidth, where a product is built, store sync, records added on two
  machines, getting recordings off the boat (field data management, as it touches the store).
  Live delivery stays in T1.
- `T6` room for research: the store as a lab for CCOM methods, trials beside what is in use,
  revisable process-derived decisions, tracking practice and deviations for papers, upstream
  contribution.
- `OUT-work`: how the design work is done (one item per message, plain words, design before
  build, …). Goes to the session README, not the design.
- `OUT-roadmap`: order of work, testing and validation plans, reading lists, first build.
- `OUT-scope`: outside the store altogether (application hygiene, other projects).

The test for a row: which group would a reader look in to find it? A need about one data type
still goes to the theme it serves; its `level` says it belongs in a sub-design.

## Merging (2026-12-09)

`group_<G>.md` holds each group's raw rows (split mechanically from `raw_*` by `retag_*`).
`merged_<G>.md` is the merged form, one row per distinct need:

| id | need | origin | from | level | in the design now | notes |

- **id**: `<G>-01`, `<G>-02`, … in reading order.
- **need**: plain words; Roland's own wording when he said it.
- **origin**: every origin among the merged rows, strongest first (`roland`, `field`,
  `roland-approved`, `agent`), e.g. `roland; field`.
- **from**: the raw ids merged (A012, B044, …).
- **in the design now**: `design` (world_store_design.md body), `sub-design: <name>`,
  `queue` (side-thoughts queue), `notes only` (roadmap notes, registers, research), `dropped`
  (say where), or `open` (an open question).
- Rows are grouped under short topic headings inside the group, so the theme reads as a
  structure, not a list.
- The file ends with **For Roland**: conflicts between needs; `agent`-only needs that trace to
  nothing he said and no field event (candidates to drop); field lessons the design does not
  cover; needs marked dropped that a field lesson or his own words still support.
