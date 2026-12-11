# Needs register, group T1 merged: during a mission (live operations)

Merged from the 114 rows of `group_T1.md` into 65 rows (2026-12-09). Topic headings use
Roland's words from `../ONE_PAGE_NOTES_2026-12-09.md` note 2 where they fit. Origins by
merged row: 24 include `roland`, 27 include `field`, 12 are `roland-approved` only, 8 are
`agent` only.

## Live data as its own theme

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-01 | Live data during data collection is its own theme with its own principles: efficient use of bandwidth; the trade-off between being exact and giving the planner a useful product in a given time; keeping the operator informed with the data relevant to the mission. | roland | A018 | theme | notes only (review notes 2026-12-09; the design spreads it over goals 1 and 2) | He groups the old goals 1 and 2 into this one theme. The headings below use his words. |
| T1-02 | The live layer is the odd one out in the store's design; the reason to include it is uniformity in data processing and similar mechanisms. How much the store plays a role on the boat during collection was left open in October (today the live CUBE node reads the live data, not the bags). | roland | A020, A026 | theme | design (Live data: "On the boat, live tiles are part of the store") | His doubt of 2026-10-02 returns on 2026-12-09. The design settled it as "part of the store" without his restating it. |

## Live decisions on the robot

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-03 | Support live decision making on the robot: the store gives the robot up-to-date navigation data. This is the primary goal and is listed first. Safe navigation (which opens the door to vector data) and automated coverage planning both need uncertainties. Navigation uses the best knowledge of an area (fresh surveys, live estimates), not only charts, and what a boat learned about the bottom persists between sessions. | roland; field | A021, A024, C004, B006 | theme | design (goal 1; "Values carry their uncertainty") | Field: ADR-0002 context (navigation saw only charts; live CUBE knowledge lost at shutdown). Roland: "support live robot decision making" makes "on the same outing" unnecessary. |
| T1-04 | The depths the robot surveys reach its navigation costmaps while it surveys, so the costmap updates in real time. | roland | A023, C005 | theme | design (goal 1) | Not true today: see T1-05. |
| T1-05 | A tool that keeps running sees the store change: when a tile is written or replaced, a reader holding it learns of it and reads the new one, without restarting or moving away and back. | field | C131 | part | design (How tools read the store); mechanism in queue | eb#482: the planner's bathymetry was frozen at startup. Needed for T1-04. |
| T1-06 | The robot judges the quality of its own data on board and plans its own coverage during the same outing, modernising and improving on manda_coverage (the planner plans the next line from the swath just seen). | roland | A022, A025, C006 | theme | design (goal 1) | "The boat builds its store as it surveys and a planner reads it while written" is the agent's consequence, not his. |
| T1-07 | The store supplies the data and metadata, uncertainties included, that the costmap and the planner need; they own how they read depths. The store's depth rules are a starting point, settled by testing with them. The costmap's own combining rule lives with the costmap. | roland; roland-approved | C212, D108 | part | design ("The consumer owns the order"; "Values carry their uncertainty"); sub-design: bathymetry (Reading depths for a decision) | C212 has no verbatim quote; marked as his in both places. |
| T1-08 | Trusted surveyed-clear depths can relax a charted caution. The costmap cannot do this by combining layers, so the value is chosen before cost is computed. | field | B039 | sub-design | design, partly ("The consumer owns the order"; domain access) | eb#276; uma#296 still open, so not met in practice. |
| T1-09 | Live inputs to a depth decision (water level, tide) have an age, and a stale one fails closed. | field | B027, C230 | sub-design | sub-design: bathymetry item 18 | uma#223: a dead publisher's last water level kept clearance high over a shoal. The store's "out of date" covers built products only. |
| T1-10 | A boat's store holds other sites' data, so queries and safety guards are scoped to the area in question, not to the whole store. | field | B043 | part | design, partly ("A place the store knows nothing about says so"; reads bounded by the box asked for) | uma#294 open: an empty-coverage guard was defeated by another site's tiles. Scoping a guard is the consumer's side. |
| T1-11 | A recording made on the boat says which store build was in force, so a log shows which map the robot used. | agent | D181 | part | notes only (prior art) | Belongs in T3? Marked "adopt as a requirement" in the survey; never put to Roland. |
| T1-12 | The costmap reads tiles carrying depth and uncertainty through a costmap layer plugin, since an occupancy grid cannot carry them. | agent | D180 | detail | notes only (prior art) | Mechanism, consumer side. |

## Static data for the navigation and datum stuff

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-13 | The store supports live operations by supplying static reference data for navigation and datums. Imported reference data (charts, priors, other surveys) is an input to live building and live decisions, not only to display. | roland; field | A019, B030 | theme | design (Scope; "Moving to a new site changes no settings") | Field: eb#434, uma#314, uma#316, cube#137, cube#138. |
| T1-14 | Moving to a new site needs no change of settings. What is known about a place (charts, datum, earlier surveys, where land is) is data in the store with one home, and the same software runs on a lake and on an open coast. A datum value has one home. | roland; field | C047, C243 | theme | design (Principles); sub-design: charts item 11 | uma#315: the lake's datum existed as two values in two repositories. |
| T1-15 | The live blunder gate needs a prior (chart or earlier survey) on the boat; with no prior there is no gate and no depth authority, so priors must reach the boat and be found there. | field | B029 | sub-design | design, partly ("Earlier data can guide a build"); getting priors to the boat is not covered | eb#434; 2026-09-02 "no depth authority at Massabesic"; shore-to-boat flow eb#491 on hold. Ties to T2's reference data for the next deployment. |
| T1-16 | Plan on charts of different scales: a long transit on a suitable small-scale chart and larger-scale charts only at the ends, with any number of scales between. Assumes S-57 imported into the store. | roland | A034 | sub-design | sub-design: bathymetry (Depths from charts); charts item 9 | This case replaced the rule in T1-21. |
| T1-17 | A charted depth range (such as 0 to the next contour) lets a planner allow the area with caution instead of treating it as no-go. It is stored as middle value and half-width, and the costmap tells "might be too shallow" apart from "is too shallow". First check what the bathymetry layer does today with the chart raster's uncertainty. | roland; roland-approved | A035, C211 | sub-design | sub-design: bathymetry (Depths from charts; item 14); charts item 9; queue | The costmap check is still owed. |
| T1-18 | Overhead clearances become an ellipsoidal ceiling field converted at import; deferred, with a raw high-water comparison meanwhile. | roland-approved | B191 | sub-design | notes only (ADR-0010 D10) | Not in the charts design. |
| T1-19 | Chart regeneration under a running navigation consumer waits until atomic tile writes and change notice exist; until then it runs only while navigation is down, checked, not assumed. | roland-approved | B128 | sub-design | dropped (likely superseded by "A half-written tile is never in use" and "A tool that keeps running sees the store change") | The change notice is still a queued mechanism, so the interim rule may still hold today. |

## Reading depths safely for a decision

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-20 | Starting rule: a safety decision never reads a value that can hide a shoal. A planner may work at a coarse level (as a long transit needs) when it reads the shoalest value and knows how much of the cell has data; a mean never clears water; where a coarse cell does not clear, look finer or stay out. The uncertainty of the shoalest value is also a safety input. | roland-approved; agent | C213, D059 | sub-design | sub-design: bathymetry (Reading depths for a decision); coarse-cell uncertainty open (item 1) | A starting point since 2026-12-09 (T1-07). |
| T1-21 | (Replaced) Safety never decides from a coarse (folded) level; a folded shoalest value may serve only as a conservative screen. | roland-approved | C214, D060 | sub-design | dropped (replaced 2026-11-30 by T1-20) | Roland's long-transit case (T1-16) showed it was too strict. |
| T1-22 | A parent tile that CUBE produced alongside its children is a real estimate and may be consulted by a safety query; generic folded levels may not. | roland-approved | D061 | sub-design | dropped (with D060; only in world_store_register.md R19) | May still matter under T1-20: which coarse values are estimates and which are folds. |
| T1-23 | Per coarse cell, a planner needs the shoalest of (depth minus k times uncertainty) over the cells beneath, k fixed and documented (1.96), because a slightly deeper cell with a much larger uncertainty can be the real risk. | agent | D218 | sub-design | notes only (research note 2026-11-30) | Would be a fifth depth band. |
| T1-24 | Horizontal uncertainty in safety reads: where position is poor (old surveys, charts) a shoal may be beside where the data puts it, so a safety read takes the shoalest value within the horizontal uncertainty (the 2002 paper's "defocusing"). Position uncertainty becomes a sounding's and a tile's horizontal uncertainty. | agent | C222, D201 | sub-design | sub-design: bathymetry item 3; navigation data item 7 | "Not put to Roland." Established practice behind it. |
| T1-25 | The planning depths honour a feature's depth where it is shoaler than the surface, even where sonar covers the place; the depth layer keeps its computed value, and an export that needs them merged (BAG with designated soundings) merges then. | roland-approved | C216 | sub-design | sub-design: bathymetry (Reading depths for a decision) | Listed as a deviation in the practice register. |
| T1-26 | Backscatter is a perception and chart-making product, not a navigation or costmap input; any hazard signal derived from it needs its own safety review. | roland-approved | B037 | sub-design | notes only (ADR-0007, accepted) | |
| T1-27 | Live-versus-rebuilt striping is accepted for backscatter for now (a display and quality-check product); revisit if backscatter becomes a decision input. | roland-approved | B184 | sub-design | notes only (ADR-0010 D8) | |

## Being exact against a useful product in a given time

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-28 | A place surveyed today can be held as three kinds of tile: a live tile on the boat (full values, some pings missing); a live view tile on the operator machine (values reduced for display, some pings missing); a rebuilt tile on any machine with the full recording (full values, every ping that could be positioned). | roland | C119 | theme | design (Live data, table) | |
| T1-29 | The live builder may drop pings, so a live tile can show gaps that are not in the data. That is fine for watching, but such drafts are replaced by tiles from the full data when practical. | roland | A027, C120 | part | design (Live data) | What happens in a rebuild's holes: T1-35. |
| T1-30 | The planner works both from live tiles with dropped pings and from full data, because data rates and available processing vary, and it can tell which it is reading. | roland | A028, C101 | part | design (Building, "What the record is for") | The operator's display uses the same statement (his fix 2026-12-08). |
| T1-31 | A layer can be revised during a deployment; while being rebuilt it holds tiles from two revisions, the reader says so, and a tool deciding from it can tell. (Withdrawn the same day: a layer used for live decisions is revised only between deployments.) | roland-approved | C073, C074 | part | design (How the parts fit); the withdrawn form dropped (change log 2026-12-01) | Replaced after Roland's "don't restrict what the boat can use in the field". Belongs in T4? |

## The live layer

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-32 | A live session is a layer: its definition is the live builder's settings and its tiles say they came from the live stream. It is kept apart from processed data and from priors (a chart prior only primes the predicted surface); backscatter follows the same pattern. | roland-approved | A039, C066, D110, D111 | part | design (How the parts fit; Live data); sub-design: bathymetry ("Earlier data can guide a build") | Roland: "I think that makes sense" (2026-12-02). |
| T1-33 | On the boat, live tiles are part of the store: full values, the store's format, read through the same reader, marked live, and persisted so the live builder reloads them after a restart. They are never lost because persistence was not configured. | roland; field | C121, B018 | part | design (Live data) | His words are A029's boat half: "tiles can persist so cube can reload them". eb#350: draft_dir unset, nothing persisted. |
| T1-34 | Live, gappy data never overwrites the data rebuilt from full recordings; continuing to survey must not make the store worse. | field | B022 | part | design (a live session is its own layer; "Where a rebuilt tile has data, it takes the place of the live data") | uma#308: the next day's live pass overwrote the night's re-run. The one-way rule (a later live write never overwrites a rebuilt tile) is not stated in those words. |
| T1-35 | When rebuilt data lands, what happens to live data in the rebuild's holes. The rule built in 2026 clears live data only where the rebuild has data, so live cells in its gaps survive; Roland called it a detail to decide later and the wording must not pre-decide it. | roland; field; roland-approved | A030, B023, C180 | part | open (design Open questions) | Conflict: ADR-0010 D8 (accepted, uma#308) decided cell-wise clearing; the design leaves it open. |
| T1-36 | How a machine knows the full data for a live tile has arrived, so the live tile can be replaced. | roland-approved | C179 | part | open (design Open questions) | |
| T1-37 | Starting a new live session is a normal operation, not a deletion. Live tiles of different sessions are told apart on disk and in the display, earlier sessions' tiles stay readable (by the costmap among others) until rebuilt tiles replace them, and the operator can reset or archive live coverage between runs. | field; roland-approved | A038, C122, B201 | part | design (Live data) | gabby 2026-08-27 moved draft/ aside by hand; cube#167. Agent proposed 2026-10-12, Roland agreed 2026-11-24. |

## Keeping the operator informed with relevant data for the mission

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-38 | Show the operator useful data while the boat is out: coverage (depth, uncertainty, backscatter) builds up live on the map, and CAMP shows live data together with the store's data. Navigation and data quality are sent ashore for near-real-time monitoring, as on NOAA's DriX. It serves an operator who plans the lines and one who only watches a boat that plans its own. | roland; roland-approved; agent | A014, C010, B025, D195 | theme | design (goal 2) | The two-operator sentence has no source found. C010's "between deployments" half belongs in T2. |
| T1-39 | While surveying, three kinds of data are told apart: what is being gathered live and is not processed yet; what has been gathered so far in this project; and reference data that existed before the project started. Live data is shown as live and is not merged into the lasting catalog. | roland; field | A013, A015, C011, B178 | theme | design (goal 2; How tools read the store) | "Project" chosen over "campaign" by him. He found it debatable whether this belongs in the big picture. camp#121 live marked "live/preview". |
| T1-40 | A new survey may use existing data for planning but expect new full coverage; sometimes it only extends a previous project's coverage. Either way, the previous deployment's new data is told apart from older data. | roland | A016 | part | design (tags; a project's "gathered so far" is read across layers) | Led to per-deployment layers and project as a selection by tags. |
| T1-41 | The three kinds follow from each tile's record and the project's tags: "now" is built from the live stream in the current session; "gathered so far" is built, live or rebuilt, only from the project's recordings; "reference" is everything else. | roland-approved | C128 | part | design (How tools read the store) | Implements T1-39. |
| T1-42 | A deployment layer can hold recordings from two projects when a boat did two jobs; how a display of "gathered so far in this project" treats such a tile (whole, flagged, or rebuilt for the project) is not decided. | roland-approved | C231 | sub-design | open (bathymetry item 19) | |
| T1-43 | A calendar day is never a survey, pass or session boundary; "today against earlier" needs a real unit. | field | B070 | part | design (the three kinds replace days); queue | uma#221: midnight UTC split one evening session in two. |
| T1-44 | Use "deployment" for one robot's time out; a deployment can span days. | roland | A017 | detail | design (used throughout; not in Terms) | A term, not a need of the store. |
| T1-45 | The live view shows activity: the newest valid sample wins, so a pass over covered ground visibly changes, and an empty sample never punches a hole in data; the live sidescan picture shows the sonar is working. | field | B024 | part | notes only (history review) | uma#177. |
| T1-46 | Marking targets from live data during a survey is a real use (targets were marked as they were surveyed in 2026). | roland | A037, C162 | sub-design | notes only (target-search story walk) | Belongs in T4 (features)? |
| T1-47 | A public view of where a boat is and what it has covered, for outreach, fed one-way by the boat. | roland; roland-approved | A043, B044, C028 | part | design (Named uses) | uma#351, uma#357, eb#467. |
| T1-48 | A web-based operator station that is not read-only: store tiles and live view tiles reach a browser, and commands and marks made in the browser reach the boat. | roland | D125 | part | notes only (roadmap notes) | His: the outreach view was "a toe in the water" for it. The command half is outside the store (OUT-scope?). |

## Efficient use of bandwidth

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-49 | Messages over the link stay bounded, independent of how large the survey has grown, and fit what the link carries. | field | B007 | part | design ("Holding up in the field") | #250 GridMap outgrew udp_bridge; cube#112 (still open) 3.7 MB tiles on a 1.2 MB/s VPN; eb#389. |
| T1-50 | Bulk catch-up never starves operations: navigation situational awareness first, then live tile push, then bulk catch-up; the operator may order requests by relevance (on screen, nearest the boat). | agent | B008 | part | notes only (ADR-0008 D9, Proposed) | Not in the design. Fits his "efficient use of bandwidth". |
| T1-51 | The operator's display cache catches up by itself to what the boat really holds after a link outage, a late join, a restart of either side, lost packets or eviction, deletions included, without flooding the link. The boat pushes view tiles made from its changed live tiles and periodically sends the complete list of its live tiles (on disk and in memory); the operator asks for what it lacks or holds stale, and removes a view tile only if it came from that boat and is missing from the list. Everything else moves by store sync. | field | A041, B009, B010, C165 | part | design (Moving data: Live delivery) | cube#106: the boat listed only in-memory tiles and the operator deleted the rest; eb#484; camp#169; eb#486 open. |
| T1-52 | A late or reordered list must not delete a tile pushed after it was made: prune only what is older than the list. | agent | B011 | detail | notes only (ADR-0008 D4(b)) | |
| T1-53 | A link that has gone quiet is visible: the operator can tell no coverage is arriving apart from the sonar having stopped, a boat sending to no receiver reports it, and a wrong configuration does not look like an idle sonar. | field | B012, C166 | part | design (Moving data) | eb#484, camp#169; uma#354 (wrong namespace) is not named in the design. |
| T1-54 | A receiver checks a tile message's size before allocating memory for it, and a tile's version number has one meaning. | field | B013 | detail | queue (live delivery rules from past fixes) | camp#170 crash 2026-07-23; eb#459. |
| T1-55 | Live tile change detection keys on a per-tile version from the boat (ordered, safe against clock skew), not on a content hash. | agent | B014 | detail | notes only (ADR-0008 D3, Proposed) | |
| T1-56 | On the operator machine, live view tiles are not part of the store: a display cache with values reduced for display that can always be made again from the boat. It persists across a viewer restart (so the day is not pulled again over a slow link), can be shared by tools on that machine (CAMP, a web view), and is thrown away once real tiles replace it. | roland; roland-approved; agent | C123, A029, A040, B015, B021 | part | design (Live data) | A029's boat half is in T1-33. |
| T1-57 | When a rebuild replaces live data or a tile is withdrawn, the operator's display cache and its coarse levels follow: no stale coverage, no orphaned overviews. | field | B148 | part | queue (rules about coarser levels from past fixes); partly open (T1-36) | camp#163, camp#191 open. |
| T1-58 | Evicting or folding cached tiles must not wipe out the operator's resolution for a session, and evicted tiles reload on return. | field | B159 | detail | notes only (history review) | camp#171: display blurry for the whole 2026-07-23 session. |
| T1-59 | Live sidescan coverage needs a publisher (the mosaic writes tiles to disk only), and a later on-board coverage planner reads the same catalog. | agent | B225 | sub-design | notes only (sonar_processing_chain.md) | #379 open. |

## Holding up in the field on the boat

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T1-60 | Live data collection is robust to a power cycle: when the boat's software restarts or loses power, it picks up where it was, with the data gathered before intact. | roland; field | A031, B019, C051 | theme | design ("Holding up in the field") | His wording; field behind it: cube#21, cube#135, cube#118, cube#92, eb#386. |
| T1-61 | Rules for that: a tile is saved before it leaves memory; a reloaded tile behaves exactly as one that never left, guide surface included; a power cut costs at most the live data since the last save; a build says per tile whether its guide was applied. | field | B020, C229 | sub-design | sub-design: bathymetry item 17 | cube#118: a reloaded tile silently lost outlier rejection. Roland moved these out as implementation details. |
| T1-62 | A tile can be read while it is being written, and a power loss does not destroy a good tile. | field | C050 | part | design ("Holding up in the field"; Writing tiles) | cube#135: a truncated tile made the load fail and earlier surveys were erased. |
| T1-63 | Memory on the robot is bounded by the working window, not by the survey; reads on the costmap thread are bounded in memory and time. | field; agent | C049, B028, D179 | theme | design ("Holding up in the field"; "Reads are bounded and can be cancelled") | cube#92, #93; uma#226, uma#371 and uma#376 (open). D179 adds a moving window with named layers (agent). |
| T1-64 | A live builder that stops working is visible: it does not drop every ping while reporting itself active; live tiles or the display carry a freshness signal, so a consumer knows how old a live product may be. | field; agent | B016, D107 | part | design, partly (the live builder reports its drops); freshness signal open | cube#113 (open): every ping dropped all session while the node reported active. |
| T1-65 | A live session reports what it dropped, with counts and reasons, as a build does. | field | B017 | part | design (Building) | cube#188, eb#300. |

## For Roland

**Conflicts between needs**

- T1-35: the rule built and accepted in 2026 (ADR-0010 D8, from uma#308) clears live data
  cell by cell, so live data survives in a rebuild's holes. The design lists the same choice
  as open, on your 2026-10-02 "a detail to decide later". The field rule exists; the design
  does not use it.
- T1-02 against T1-33: you call the live layer the odd one out and in October left open how
  much the store plays a role on the boat. The design has since decided that live tiles on
  the boat are part of the store. That was not restated by you.
- T1-19: the interim rule (no chart regeneration under a running navigation consumer) may be
  dropped too early. It waits on a change notice that is still only in the queue (T1-05).
- T1-21 / T1-22: the native-parent clause (a CUBE parent tile is a real estimate, unlike a
  fold) was dropped with the old rule but may still matter to T1-20.

**Agent-only needs (candidates to drop)**

- T1-11 a recording names the store build in force (prior-art survey only; perhaps T3).
- T1-12 a costmap layer plugin for depth and uncertainty (mechanism).
- T1-23 shoalest of depth minus 1.96 times uncertainty per coarse cell (a fifth band).
- T1-24 horizontal uncertainty and defocusing in safety reads (established practice; listed
  as "not put to Roland").
- T1-50 bulk catch-up never starves operations, with a priority order. Has no field event
  but fits your "efficient use of bandwidth"; worth deciding rather than dropping.
- T1-52 prune only what is older than the list; T1-55 version, not hash, for change
  detection (both ADR-0008, Proposed).
- T1-59 a publisher for live sidescan coverage.
- Parts of merged rows: the two-operator sentence in T1-38 (no source found) and DriX-style
  telemetry; the moving window with named layers in T1-63.

**Field lessons the design does not cover**

- T1-15: priors (charts, earlier surveys) must reach the boat for the live gate to work
  (eb#434, Massabesic 2026-09-02). Nothing designs that flow; eb#491 is on hold.
- T1-45: the live view must show activity (newest valid sample wins; an empty sample never
  punches a hole; uma#177).
- T1-58: cache eviction must not blur the operator's display for a whole session
  (camp#171).
- T1-64: a freshness signal on live tiles (cube#113, still open); only the drop report is in
  the design.
- T1-53: a wrong configuration that looks like an idle sonar (uma#354) is not named.
- T1-34: the one-way rule "a later live write never overwrites a rebuilt tile" (uma#308) is
  implied by the layer split but not stated.
- T1-08 and T1-10: met only by handing the problem to the consumer; uma#296 and uma#294 are
  still open.
- T1-57: the display cache following a rebuild or withdrawal is only in the queue
  (camp#163, camp#191 open).

**Dropped needs that a field lesson or your words still support**

- T1-19 (see Conflicts): dropped as superseded, but what supersedes it is not built.
- T1-22: dropped with the old safety rule; nothing field-based behind it, but it bears on
  which coarse values T1-20 may trust.
- The withdrawn half of T1-31 (no revision during a deployment) is correctly dropped on
  your "don't restrict what the boat can use in the field".
