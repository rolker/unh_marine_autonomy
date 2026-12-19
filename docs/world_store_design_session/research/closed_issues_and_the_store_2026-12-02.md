# Closed issues a world-store design must be aware of (research, 2026-12-02)

**Status: a research agent's report, saved by the session agent. Section 3 and the lists
after it are the agent's text; its themed table (one row per issue with URLs) is condensed
here into the list in section 2. Not read by Roland yet. Nothing in the design document was
changed because of it.** Asked by Roland: "have a bg agent look for all the closed issues
that might have fixed something that the stores should be aware of? We might uncover more
scenarios or stories from that and I want to make sure we don't break something I already
had to fix."

Abbreviations: uma = unh_marine_autonomy, cube = cube_bathymetry, eb =
unh_echoboats_project11, mpt = marine_perception_tools, mru = mru_transform, s57 =
s57_tools. All under github.com/rolker/.

## 1. How far to trust this

All repositories were queried with `gh`, read-only.

| Repository | Closed issues scanned by title | Bodies read (the opening 600 to 1300 characters) |
|---|---|---|
| unh_marine_autonomy | 144 | 31 |
| cube_bathymetry | 71 | 35 |
| camp | 102 | 17 |
| s57_tools | 27 | 10 |
| marine_perception_tools | 25 | 5 |
| unh_echoboats_project11 | 186 | 21, plus store-related lines from six deployment reports |
| mru_transform | 16 | 3 |
| unh_marine_simulation | 44 | 2 |
| unh_marine_navigation, ben_project11, marine_colormap | 42, 12, 10 | titles only |

- **No issue body was read in full.** "The fix" comes from the issue's own proposal and the
  closing pull request's title, not from the merged change, with two exceptions checked in
  code (the sidescan accumulate mode, the chart exporter).
- Not covered: the driver and transport repositories outside the Rolling tree
  (marine_tools, udp_bridge, ros2sonic, the rqt sonar widgets). Pull requests merged
  without an issue. Field logs. Open issues, except those seen in passing.

## 2. Rules the design already states (what the fixes confirm)

- Atomic writes; a writer never saves over a tile it could not read; an unreadable tile
  never makes the store look empty (cube#135, cube#21, cube#74; uma#256 is still open).
- Incremental ingest composes with what is there, and a failed reload aborts before any
  write (uma#253).
- Identity and staleness from content, never from size, date or path (uma#375; mpt#53 is
  still open).
- A new live session is an operation; sessions are told apart on disk (cube#167).
- A reader's memory is bounded by the view; reads can be cancelled (camp#171, camp#172,
  mpt#44).
- Tools ask the reader and never list directories (camp#112). No-data is declared per band,
  never inferred from a value (camp#122).
- Sidescan tiles depend on a depth layer and are out of date when it changes (uma#297).
- Each chart is kept whole (s57#49, uma#337).
- A recording carries what reprocessing needs; seven separate times it did not (eb#375,
  eb#248, eb#270, eb#280, eb#348, eb#396, eb#419).
- Dropped pings are counted with the reason (eb#300). Unknown is recorded as unknown
  (eb#482). Ellipsoidal heights: the lake dropped 17 cm over the summer with no effect
  (eb#482). The grid covers the poles (uma#78).

## 3. Rules not stated, or only partly stated, most serious first

1. **A recording with pings that yields no product is a failure, and counts are taken after
   the last step that can drop.** cube#63 produced zero tiles from 351,545 pings with a
   healthy report: pings stamped ahead of the transform data were dropped silently (22 % in
   one bag), a NaN speed made every depth NaN, and the counts were taken before the drop.
   The design's outcome list has "nothing to process" but does not separate "had nothing"
   from "had pings and lost them all". Also: a NaN in one uncertainty term must not
   silently void the depth.
2. **A build says per tile whether its guide was actually applied, and a guide works
   whatever level it is at.** The gate was off three separate times with no message
   (cube#115, cube#119, cube#118): 14.5 % of one tile's cells were deeper than 60 m in
   water charted at 2 to 46 m. A guide never counts as data (cube#96).
3. **A list that drives deletion must be complete, and it is a list of the store, not of
   memory.** cube#106: the boat's catalog came from tiles in memory, evicted tiles left it,
   and the operator's prune-on-absence deleted them.
4. **A long-running reader learns that a tile changed.** The costmap re-reads a tile only
   after evicting it; on a 2 km lake nothing is evicted, so "the planner's bathymetry is
   frozen at startup" (eb#482; also uma#205, uma#189). An open file handle keeps the old
   file after a rename.
5. **Live inputs to a depth decision have an age, and stale ones fail closed.** uma#223: a
   dead publisher's last water level kept clearance high.
6. **Nothing stored passes through the `map` frame or its flat plane.** mru#49, the open
   mru#48, eb#459, eb#471: the map frame is anchored at the first fix and is a flat tangent
   plane; the boat read 6.7 m, later 34 m, below the datum plane.
7. **Eviction persists first, and a reloaded tile is identical to one that never left
   memory, guide included.** cube#92, cube#93, cube#118. The first half is in the
   repository's AGENTS.md only.
8. **Units and meaning are declared for what comes out of recordings, not only for tile
   bands.** cube#147, cube#144, cube#149: roll and pitch in radians used as degrees; a
   beamwidth in degrees used as radians (57 times the angular sigma); a transmit fan in the
   receive-beamwidth field.
9. **A calibration fitted from our own recordings is a product with its sources, never
   fitted across a state change. Unrecorded sensor state is a dated record. Pings outside
   every declared state follow a stated policy and are counted.** cube#172, cube#176,
   cube#170: range gain counted twice; five pulse modes offset by 10 to 17 dB; a 23 dB
   receiver gain drop mid-survey recorded nowhere; fresh-water absorption on salt-water
   data. After re-import the map's spread fell from 10.6 dB to 2.4 dB.
10. **A clock correction can be a per-message rule.** eb#342: the sonar computer's clock
    jumped in whole seconds (+6.03 s) inside one bag while the sub-second part stayed
    locked. The design's example assumes a constant offset over a window.
11. **Already-rewritten bags.** eb#342 and eb#307 fixed bags by rewriting them, in place by
    default with a backup. The design does not say which copy is "as received" in today's
    archive, or how a correction record avoids being applied to a bag that already carries
    the fix.
12. **A continued tile refuses a recording it already contains, and knows this from its own
    record.** eb#352: double counting was avoided only by a hand-seeded ledger per host.
13. **Results do not depend on import order, and a superseding import removes what it no
    longer covers.** uma#339 (coverage 15.3 % where about 58 % was expected); uma#316 is
    still open.
14. **A coarser tile is out of date when anything beneath it changes or is removed.**
    eb#469, and uma#308's propagation to the operator's cache.
15. **Every place with data has an answer at every coarser level, and derived overviews
    never replace native data at the same level.** uma#331, camp#194: reference and chart
    depths went blank when zoomed out.
16. **"Known to be land" is a different statement from "no data".** uma#216, uma#220,
    s57#21, s57#34, eb#481, eb#482. Land stored as a constant elevation of 1.0 became
    navigable at a tide above 1 m.
17. **A datum conversion fails loudly outside its model's coverage, and a datum value has
    one home.** uma#315, simulation#78, eb#459: the lake's datum existed as 52.3 m in one
    repository and 48.88 m in another.
18. **A calendar day is never a survey, pass or session boundary.** uma#221: midnight UTC
    (8 pm local) split one evening session in two.
19. **A live session reports its drops.** cube#188.
20. **Receivers validate a tile message before allocating, and a tile's version has one
    meaning.** camp#170, eb#459, eb#389 (one tile message was 3.7 MB and did not fit
    through the bridge).
21. **A chart edition replaces the previous one whole, and the swap's preconditions are
    checked first.** s57#28, s57#39.
22. **A missing or wrong store location is reported, not shown as empty.** uma#310, mpt#40,
    mpt#57, eb#481.
23. **Export refuses to upsample and is bounded in size.** uma#370.
24. **Material downloaded from outside is validated before it is kept.** camp#177, s57#28.

Also from the fixes, partly stated: live and rebuilt data never share a write target, and
replacement is cell by cell where the rebuilt tile has data (uma#308, "the store gets worse
by surveying"; the design has this as an open question). The live sidescan picture should
show that the sonar is working, and an empty sample never overwrites data (uma#177).

**A correction to the documents.** The charts design (item 1) and the bathymetry design
(item 14) said today's importer still clips coarse charts by "largest scale governs". The
code stopped doing that on 2026-08-22 (s57#49; commit a8d8137, "export every chart entire",
checked by the session agent). Only the README still says it clips. Both items were
corrected on 2026-12-02.

## 4. Scenarios the three stories do not cover

- **The multi-day campaign loop.** Survey by day, rebuild overnight, survey again next to
  and over yesterday's ground (uma#308, uma#253, cube#92, eb#352).
- **The operator station restarts, or loses the link, mid-survey.** It must catch up to
  everything the boat holds, including what the boat has evicted, without flooding the link
  (cube#106, camp#169, eb#484, eb#389). Related: knowing that coverage has stopped
  arriving, as opposed to the sonar having stopped.
- **The boat's software restarts or loses power mid-survey** (cube#21, cube#135, eb#386).
- **A sensor fault found weeks later**: a 6 s clock error, a wrong mount offset, a 23 dB
  gain step. Someone works out which recordings are affected, declares it, and rebuilds
  only those (eb#342, cube#176).
- **Moving to a new site with different priors**: a lake with a contour map and a
  user-defined datum, then an open coast with charts at several scales, then back (eb#459,
  eb#481, eb#482, uma#216).
- **The archive moves**: bags go to the NAS and every index path dangles (uma#375).
- **A borrowed sonar with a return date**: survey time outranked fixes, and the products
  had to be right afterwards without the instrument (eb#482).
- **Updating charts in a region**: new editions, renamed cells, a first run on an empty
  store (s57#28, s57#39, s57#47).
- **A transit planner zoomed far out**: depths must not go blank (uma#331, uma#337).
- **Several boats in one store** (simulation#88, cube#167, mru#49). Titles and openings
  only.
- **A public outreach view of coverage** (uma#351, uma#357, eb#467). Titles only.

## 5. What could not be determined

- Whether each fix is complete as merged.
- What the staleness fingerprint's own history holds; its decision record was not read.
- How the already-retrofitted bags and their backups are arranged in the archive today.
- uma#178 and uma#248 changed how time and per-cell source are stored; what today's tiles
  carry was not checked.
- Open issues seen in passing and relevant: uma#256, uma#316, mpt#53, mru#48, cube#104,
  cube#110, cube#112, cube#164.

## Where each of the 24 rules went (sorted 2026-12-02, at Roland's request)

"Idea" means it was judged a high-level idea and put to Roland in one sentence; the outcome
of each is in `SCENARIOS_FROM_FIXES_2026-12-02.md` under "High-level ideas from the rules".

| Rule | Where |
|---|---|
| 1 Pings in and no product out is a failure | idea A |
| 2 A build says whether its guide was applied | bathymetry design, list item 17 |
| 3 A list that drives deletion is complete | in the store design (scenario 2) |
| 4 A long-running reader learns a tile changed | idea B |
| 5 Live inputs to a depth decision have an age | bathymetry design, list item 18 |
| 6 Nothing stored passes through the map frame | navigation data design, list item 5 |
| 7 Eviction persists first; a reloaded tile is identical | bathymetry design, list item 17; the idea is in the store design (scenario 3) |
| 8 Units and meaning declared for what comes out of recordings | side-thoughts queue, for a sonar data design |
| 9 Calibration from our own recordings; unrecorded sensor state | side-thoughts queue, for a backscatter design |
| 10 A clock correction can be per message | navigation data design, list item 6 |
| 11 Bags already rewritten | field data management design, list item 7 |
| 12 A continued tile refuses a recording it already contains | idea C |
| 13 Results do not depend on import order | idea D; the chart case is charts design, list item 12 |
| 14 A coarser tile is out of date when anything beneath it changes | side-thoughts queue, for the shared-library discussion |
| 15 An answer at every coarser level | in the store design (scenario 9) |
| 16 "Known to be land" is not "no data" | charts design, list item 11 |
| 17 A datum conversion fails loudly; a datum value has one home | charts design, list item 11 |
| 18 A calendar day is never a boundary | side-thoughts queue |
| 19 A live session reports its drops | idea A |
| 20 Validate a tile message; a version means one thing | side-thoughts queue |
| 21 A chart edition replaces the previous one whole | charts design, list item 11 |
| 22 A missing or wrong store location is reported | in the store design (scenario 5) |
| 23 Export refuses to upsample and is bounded | idea E |
| 24 Downloaded material is validated before it is kept | charts design, list item 13 |
