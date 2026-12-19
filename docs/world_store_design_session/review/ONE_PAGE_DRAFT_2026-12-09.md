# The world store on one page (draft, 2026-12-09)

**Status: a draft for Roland's review, not the design.** Nothing in
[`../../world_store_design.md`](../../world_store_design.md) changes until he agrees. Each
line here is one sentence; the rules behind it stay in the full design or move to a part.

**Aim.** Bring the CCOM research that suits marine robots into one framework where the
methods work together, on the robots and for the people who run them.

## Goals

1. **Live decisions on the robot** (primary): up-to-date navigation data, including the
   costmaps' depths, for quality assessment and coverage planning on board.
2. **Useful data for the operator**, live and between deployments, fast enough to plan the
   next one.
3. **All the data together**: every type, every place, one store for methods that use
   several passes and types.
4. **Data kept intact and usable beyond the store**: raw recordings kept and never
   rewritten, products exportable.

**Not goals:** replacing the traditional hydrographic chain; data cleaning as a workflow.

**Governing principle.** How data is processed will keep changing as we experiment, so the
store stays usable through change: a changed process means a rebuild, never a migration.

## What every part can rely on

1. **Sources are never changed, are known by their content, and are not held by the
   store.**
2. **Everything done to a source is a record about it** (a correction, an exclusion, a tag
   or a footprint), applied at build and moved with the store.
3. **Every product can be built again from its sources and their records.**
4. **Every product records what it was built from**, and out of date is decided from that
   record.
5. **One frame for the whole store**; every source is converted on the way in.
6. **One global tile grid, with coarser levels for every gridded type**, so a view zoomed
   out never goes blank.
7. **Every value carries its uncertainty, and says what kind it is.**
8. **"No data", "never surveyed", "out of date" and "unreadable" are always told apart**,
   and none looks like safe water.
9. **A good tile is never lost**: not to a half-written file, a partial write or a power
   loss.
10. **Live data on the boat is part of the store** and survives a restart.
11. **The store informs and never blocks; the tool decides**, including which layer wins.
12. **Tools read through one shared reader, independent of ROS**, and find products by
    asking it.
13. **Stores move between machines as files, and records are only ever added**, so copies
    from two machines combine.
14. **A new site changes no settings**: what is known about a place is data in the store.

## The parts

| Part | Where it is written now | State |
|---|---|---|
| Building (the general build, lookups, writing tiles) | full design, "Building" | in the design, unread by Roland |
| Live data and live delivery | full design, "Live data", "Moving data" | in the design, unread |
| Store sync between machines | full design, "Moving data" | in the design, unread |
| The shared reader and domain access (the shared library) | full design, "How tools read the store"; side-thoughts queue | reviewed 2026-12-09; library not discussed |
| Gridded types in common (grid, tiles, bands, levels) | full design, "What every gridded type has" | in the design, unread |
| Depth (bathymetry) | `world_store_bathymetry_design.md` | started |
| Charts | `world_store_charts_design.md` | started |
| Navigation data | `world_store_navigation_data_design.md` | started |
| Backscatter; sidescan | — | wanted, not started |
| Features (contacts, shorelines, boundaries) | full design, "Features" | in the design, unread |
| Export | full design, "Export" | in the design, unread |

**Beside the store, not part of it:** field data management (how recordings are kept and
moved; `field_data_management_design.md`, started) and a sonar data design (how soundings,
backscatter and sidescan are made and judged; wanted, `sonar_processing_chain.md` is most of
one).
