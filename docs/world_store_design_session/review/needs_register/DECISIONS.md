# Needs register: Roland's decisions

One line per decision, in the order made. The one-page design is rewritten from these.

## P, purpose (2026-12-09)

- **Purpose line** (P-01, P-02, P-06, P-07, P-08): "Provide a common data backbone for marine robotics, starting
  with seafloor mapping from the surface." Marine robotics first; seafloor mapping is the starting case, so camera
  data for collision avoidance, midwater targets and underwater vehicles are not shut out. Replaces his draft
  "…supporting seafloor mapping with marine robotics."
- **CCOM research** (P-03, P-04, T6-01): the store's design drops "The aim" as the store's own purpose (the purpose
  line does that job); the research part goes to T6 in his words, the backbone "may include the incorporation of
  CCOM research", so the store leaves room for trying methods; the showcase and reference-implementation idea is
  project11's own goal, carried there, not dropped.
- **How wide the uses go** (P-09, P-10): keep "not a general GIS" as a limit (no arbitrary coordinate systems, no
  styling, no external spatial database), filed with the rules on adding complexity (R); drop ADR-0010 D12's clause
  "an addition that serves no navigation, survey or operator-display use is out of scope", which the named uses
  replace; keep the named uses as examples, not a closed list (P-08). ADR-0010 needs an amendment when ADRs are
  handled.
- **The traditional hydrographic chain** (P-11, T2-01, T2-25): no longer a not-goal; stated as: "**The traditional
  hydrographic chain.** The store does not set out to replace it; it runs alongside, and export feeds it. The store
  processes data automatically to judge its quality and to show what a final product would look like. If that
  processing turns out good enough for others to adopt, that is welcome. The store uses the parts of traditional
  processing that make sense, and builds its own only where our needs require it." The last sentence is also filed
  in R beside "established practice by default" (R-14).
- **Safety is the client's; the store serves its clients** (P-13, R-01/R-03 context): the store does not own safety
  rules. New rule for R, in Roland's direction: "The store gives its clients the data they need to do their jobs.
  We look at what the uses need (safety of navigation, 3D visualization, and others) to find extra layers, or ways
  of expressing the data, that serve more than one of them. We don't add a layer made for a single client. Each
  client makes its own decisions, such as safety margins, from that data." Example kept under it: Lake Massabesic,
  a charted 0-to-next-contour area read at its shoal limit made the area no-go; storing the middle value and half
  the range lets the planner allow it with caution (2026-11-30). Dropped: "the store does not tilt its processing
  toward caution" (covered by the last sentence; the record shows agents' proposals, not a field bug). The owed
  safety review (world_store_register.md) goes to the nav stack and costmap work on the roadmap; the blunder gate
  (eb#488) goes to the depth design's list.
- **Loose ends** (P-06, P-12): the design's opening sentence "The focus is marine robots; that does not mean it
  cannot be used in other domains" (agent wording, no source) is dropped; the purpose line does its job. The NOAA
  NBS testing ground stays dropped; its "go beyond … marine archaeology" half lives in the named uses, and
  "NOAA-style uncrewed operations" is covered by the traditional-chain wording. **Group P closed.**

## R, rules for every theme (2026-12-09)

Plain style from here on (memory plain-technical-prose; rolker/agent_workspace#742).

- **Structure of R**, with plain topic names: 1 Misleading data (R-01 to R-06); 2 Losing data; 3 Running on the boat
  (R-10 to R-12); 4 Reporting instead of restricting (R-13); 5 What clients need (the rule decided under P);
  6 Reuse and restraint (R-14, R-16, R-17, the traditional-chain sentence, not a general GIS). Moved out: R-15
  robotics standards to T3; R-18 "don't break what was already fixed" to OUT-work; R-07 end of a survey is not a
  contour to T4.
- **Losing data** (R-08, R-09, repo rule on eviction): "Most of the store is built from recordings, so a lost or
  damaged tile can usually be rebuilt. A few things can't be rebuilt and need protecting: corrections, exclusions,
  tags and footprints, which are written by people or tools and aren't kept anywhere else; tiles on a machine that
  can't reach the recordings they came from, such as live tiles on the boat before the bags have been copied off;
  and data a builder holds in memory that hasn't been written to disk yet. The store's tools must not delete or
  overwrite any of these. Keeping the recordings themselves safe is handled by field data management." R-08 (raw
  recordings and a checked second copy) moves to T5.
- **Misleading data** (R-01 to R-06): "A client must be able to tell what the store actually knows about a place.
  When the reader answers a request, it keeps these cases separate from real data and from each other: places never
  surveyed; places surveyed where nothing was found; products built from older inputs than the store now holds,
  which need a rebuild; for sources fetched from outside, such as charts, when they were last checked against the
  publisher; tiles that could not be read, and layers the reader does not recognise; a store that could not be
  found at the configured location. None of these is passed on as a depth, or as an empty result. A build or
  download that failed must not be recorded as current. Every value also carries the date it was observed, so a
  client can judge its age itself. The store does not decide when data is too old. What a client does with each
  case is its own decision; for example, whether unsurveyed water is an obstacle is up to the costmap."
  Field cases added: unrecognised layer names (eb#364); failed fetch or build shown as current (uma#356, uma#389).
  Roland's point: the store cannot know whether the world changed since a survey, only whether a product is older
  than its inputs, and when an outside source was last checked (ENCs). R-03 ("no information must not read as
  lethal") moves to the costmap work on the roadmap, with uma#398.
- **Running on the boat** (R-10 to R-12): "On the boat, real-time navigation comes first. The store's programs must
  leave it the memory and processor time it needs, so their memory use and message sizes have fixed limits that
  don't grow with the size of the store. The boat can lose power at any moment: after a power loss, every tile that
  was complete before it is still readable; after a restart, live collection carries on, and the data gathered
  before the restart is still there. When a layer is updated while programs are using it, for example a chart update
  during a mission, a program reading a tile gets either the old tile or the new one, not a partial file." Roland's
  correction: the boat's computer is like a laptop or desktop; the limit is leaving room for real-time navigation.
  The live builder's draft write (not crash-atomic, sonar_processing_chain.md stage 6) goes to the list of issues to
  file when building starts.
- **T1 opens with the live layer** (Roland): his first idea was that the live path only reads the stores and the
  stores are not updated during operations. A live layer in the store is acceptable with conditions: live tiles are
  written and read only by the live process; the other layers stay fixed during operations, with allowed exceptions
  such as chart updates. Checked in code 2026-12-09: the live CUBE node takes topics (soundings best-effort,
  keep-last queue, drops counted), publishes coverage tiles, a catalog and grid maps for the operator, and writes
  draft/ only when draft_dir is set (restart and eviction reload); bathymetry_layer reads processed/, draft/ and
  reference/ once at startup ("prior-only, static", eb#482); the CUBE node reads a prior store for its blunder gate.
  Open beside it: how the costmap gets current-session depth (live messages or files).
- **Reporting instead of restricting** (R-13; tension with format refusal): "The store does not stop the boat or an
  operator from using data. If something about a product is unusual, for example its date is unknown, it failed a
  check during the build, or its layer is part-way through a rebuild, the product's record says so, and the person
  or program using it decides what to do. There are two kinds of exception: rules that protect data (recordings are
  not rewritten, and a writer must not save over a tile it could not read); and a reader that finds a store in a
  format it doesn't understand reports that and reads nothing from it, because guessing could return wrong values."
  Origin: Roland 2026-12-01, "don't restrict what the boat can use in the field". Replaces the heading "The store
  informs and never blocks" (agent wording).
- **Reuse and restraint** (R-14, R-16, R-17, traditional-chain sentence, not a general GIS): "Where a choice makes no
  difference to our goals, we do it the way established hydrographic practice does, NOAA's in particular. We use the
  parts of traditional hydrographic processing that make sense, and build our own only where our needs require it.
  We don't add support for all of a format or standard, such as all of BAG or S-102, just to be complete; a feature
  is added when one of our uses needs it. We don't keep anything that no person or program reads; for example, the
  labels section was removed for that reason. The store is not a general GIS: one frame, no styling, and no external
  spatial database." Dropped: the agent clause "where that works against a goal, the goal wins". The fourth bullet
  is kept (Roland settled his 2026-11-24 "sleep on it"). **Group R closed.**

## Group T1: during a mission (2026-12-10)

- **The live layer** (T1-02, T1-33, T1-37; Roland's conditions of 2026-12-09): "The live layer is different from the
  rest of the store. Its tiles are built during the mission from ROS topics, not from recordings, and the live
  builder may drop data when its queues fill. They feed the operator's display and may feed the costmap. The store
  holds a live layer on these conditions: only the live process writes and reads the live tiles of the current
  session; the other layers stay fixed during operations, with allowed exceptions such as a new chart edition; and,
  when it's practical, tiles rebuilt from the recordings replace the live tiles. Once its session has ended, a live
  layer is read like any other layer until rebuilt tiles replace it." Settles the T1-02 / T1-33 conflict: the store
  plays a role on the boat under these conditions. Today's bathymetry_layer reading draft/ at startup fits the last
  sentence. Still open: how the costmap gets depth from the current session.
- **Costmap and current-session depth** (T1-04, T1-05): not a design-level question (Roland: lower-level detail).
  No wording added; the live-layer conditions are enough. Moves to the costmap work on the roadmap, with eb#482.
  Checked 2026-12-10: bathymetry_layer has no topic input and reads the store once at startup.
- **Structure of T1** ("During a mission"): 1 The live layer (T1-01, T1-02, T1-32 to T1-37, after the conditions);
  2 Live decisions on the robot (T1-03 to T1-12); 3 Reference data on the boat (T1-13 to T1-19); 4 Being exact
  against a useful product in a given time (T1-28 to T1-31); 5 Keeping the operator informed (T1-38 to T1-48);
  6 Efficient use of bandwidth (T1-49 to T1-59); 7 Holding up on the boat (T1-60 to T1-65, live-specific only; the
  general part is rule 3). Moved out: "Reading depths safely for a decision" (T1-20 to T1-27) to the depth design's
  list, since those rules are the client's to settle by testing; the T1-21/T1-22 coarse-estimate conflict goes with
  them.
- **Live data in a rebuild's holes** (T1-35; conflict with ADR-0010 D8): answered by the layering. Live and rebuilt
  data are separate layers and the client sets the order; a client that puts the rebuilt layer above the live
  layer gets rebuilt data where it exists and live data in its holes (the 2026 field rule); a client that leaves
  the live layer out gets rebuilt data only. No cell clearing in the store. Dropped from the design's open
  questions. Moved to the lower-level list: when a live layer can be deleted after a rebuild covers it, with T1-36
  (how a machine knows the full data has arrived).
- **Chart updates while navigating** (T1-19): dropped from the design. Rule 3 (a reader gets the old tile or the new
  one, never a partial file) and the live-layer conditions (a chart update during operations is an allowed
  exception) make it unnecessary once built. Until writers replace tiles in one step, "regenerate charts only while
  navigation is down, checked, not assumed" goes on the list of issues to file when building starts, with the
  draft-write defect. Whether a running costmap sees the update is the costmap work (eb#482).
- **Priors on the boat** (T1-15; eb#434, Massabesic 2026-09-02): added to "Reference data on the boat": "Before a
  deployment, the reference data the boat will need (charts, datums, earlier surveys of the area) is on the boat."
  How it gets there (the shore-to-boat flow, eb#491 on hold) goes to T5.
- **Seeing that data is flowing** (T1-45 uma#177, T1-53 uma#354, T1-64 cube#113): one need added to "Keeping the
  operator informed": "The operator can tell that data is flowing: that the sonar is producing data, the live
  builder is using it, and the results are reaching the display. A stopped sonar, a stalled builder, a quiet link
  and a wrong configuration can each be told apart from normal operation." To the lower-level list for live
  delivery and display: newest valid sample wins; an empty sample never punches a hole; a freshness signal on live
  tiles.
- **Live data overwriting rebuilt data** (T1-34, uma#308): answered by the layering. The rewrite's live-layer topic
  gets: "The live process writes only to its own layer, so continuing to survey never replaces rebuilt data."
- **Operator display cache** (T1-57 camp#163, camp#191; T1-58 camp#171): nothing added to the design; T1-56 holds the
  design-level need. Both move to the lower-level list for live delivery and display (CAMP's side).
- **Left to the client** (T1-08 uma#296, T1-10 uma#294): nothing new at the design level. Both go to the costmap and
  planner work on the roadmap with their open issues; T1-08 (surveyed depths relaxing a charted caution) also goes
  on the depth design's list as a rule for the planning depths. Field lessons for T1 done.
- **Agent-only needs in T1**: T1-11 (a recording names the store build in force) kept, moved to T3. T1-12 (costmap
  plugin layer) dropped from the design, to the costmap work. T1-50 kept under "Efficient use of bandwidth" as
  "Catching up over the link never delays what the mission needs now"; the priority order to the lower-level list.
  T1-52 and T1-55 to the lower-level list (live delivery). T1-59 to the lower-level list (backscatter and sidescan).
  T1-38's two-operator sentence kept; its DriX-style telemetry dropped (not the store's job). T1-63's moving window
  with named layers to the lower-level list; the need (memory bounded by the working window) stays. T1-23 and T1-24
  went earlier with the depth-reading rows. **Group T1 closed.**

## Group T2: after a mission (2026-12-10)

- **Structure of T2** ("After a mission"): 1 Collected once: raw data for a traditional pipeline (T2-07 to T2-10);
  2 A product for someone who doesn't know ROS (T2-11 to T2-24); 3 Processing automatically to good representative
  products (T2-25 to T2-32); 4 Explored shortly after a mission (T2-39 to T2-49); 5 Reference data back on the boat
  for the next deployment (T2-50, T2-51); 6 Cleaning and a person's review (T2-52 to T2-57); 7 Tuning processing
  settings on a small area (T2-58). Moved out: T2-01 to T2-03 already settled by P (traditional chain) and rule 6,
  which also settles the T2-01 / T2-25 conflict; T2-04 to T2-06 (BAG and S-102 export details) to the lower-level
  export list; T2-33 to T2-38 (depth-processing details) to the depth design's list.
- **Cleaning** (T2-52 against T2-54; R7 September verdict): "The store keeps marks on soundings, made by automatic
  filters or by a person, and every rebuild honours them. Cleaning by hand is not a goal. A tool for it would be a
  client of the store, for example part of the explorer, and would be built only if target search or archaeology
  needs it." The review tool ("biggest unbuilt human-facing gap") goes to the roadmap as a possible future client.
- **Outliers in products** (T2-27; eb#488, cube#110, cube#98): added to "Processing automatically": "Obvious
  outliers, such as depths far below anything real, don't reach products as ordinary values. The build rejects them
  or marks them, and the build report counts them." Gate details stay on the depth design's list (eb#488); the
  colour ramp is the display's concern.
- **The chain from survey to products** (T2-26, T2-50; eb#491): added to "Processing automatically": "When a
  deployment's recordings are available, processing starts by itself and runs to finished products, with no one
  starting scripts by hand." Where it runs goes to T5, kept open: on the boat, or ashore, and ashore may mean in the
  cloud (Roland). How products get back to the boat also goes to T5. How the chain is built stays with field data
  management (item 3).
- **Build speed** (T2-28, T2-49, T2-31; cube#111): nothing added to the design, which has the time targets. "Measure a
  full build against the targets" goes on the list for when building starts, with the 2026-10-01 figures (about
  110,000 pings a minute per process, about 3x with four, about 42 min extrapolated for 12 M pings; 13 to 15 s for
  a 50 m box, mostly opening bags) as the starting point. T2-31 (parallel builds need local copies; NAS too slow)
  goes to T5.
- **Testing exports** (T2-10, mt#58): nothing in the design. Build list: "Each export format is tested with at least
  one real program that reads that format."
- **Change between repeat surveys** (T2-48; uma#147, uma#221): nothing new at the design level; deployment layers
  and per-value observation dates already let a client tell surveys apart. The change-detection workflow moves to
  T4, still deferred; it builds on deployment layers and observation dates, not calendar days. Field lessons for
  T2 done.
- **Agent-only needs in T2**: T2-09 kept as an open question in the navigation data design. T2-18 (a licence a
  program can read), T2-19 (a description a person outside the project can read) and T2-20 (an exported surface
  keeps uncertainty and coverage, where the format allows) kept, folded into the export need (T2-17). T2-24 dropped
  (a handed-out product is a file; withdrawing a source from the store is T3). T2-32 to the lower-level list with
  the build report. T2-56 and T2-57 dropped. The NOAA part of T2-07 dropped from the design, kept as a note in field
  data management. T2-04, T2-06, T2-33, T2-34 went earlier with the BAG and depth moves. **Group T2 closed.**

## Group T3a: sources (2026-12-11)

T3 is split in two: T3a Sources (draft topics 1 to 11, T3-01 to T3-121) and T3b Builds (topics 12 to 17).

- **Structure of T3a**: 1 What the store is built from (T3-01 to T3-11); 2 Recordings stay as recorded (T3-12 to
  T3-18); 3 What a recording must carry (T3-49 to T3-57); 4 Corrections and exclusions (T3-19 to T3-28, T3-74);
  5 Tags and projects (T3-29 to T3-31); 6 Source identity and tracking (T3-32 to T3-39); 7 Support data from
  outside (T3-40 to T3-48, T3-72, T3-101). Moved out, 58 rows at sub-design level or finer: sonar recordings and
  soundings to the depth design's list (and the backscatter and sidescan list); navigation data to the navigation
  data design; charts to the charts design; water measurements to a new list for a later water-measurements design.
  T3-95, T3-97 and T3-121 go to T3b.
- **Conflicts handled by the moves**: sound speed in the stored profile (to the water-measurements list), charts as
  features or raster (to the charts design), clock jumps inside a bag (to the navigation data design). Whole-store
  swap and where corrections are applied wait for T3b.
- **Old message layouts** (B213 against "raw files are never rewritten"): fixed by decoding at build time, not by
  writing new bags. Under "Recordings stay as recorded": "Recordings are never rewritten. Where an old recording
  needs fixing, such as an outdated message layout or a wrong clock, the fix is applied when the build reads it."
- **Recording formats** (B101, D166, Roland's 2026-12-09 note): under "What the store is built from": "Recordings are
  ROS bags. Builds are written so that another recording format can be added later, and one is added when a use
  needs it. Vendor files recorded alongside, such as the M3's .all files, are not store sources; keeping them is
  part of field data management." The 2026-09-21 indexing of .all files (role: engineering) was the prototype
  catalogue's leftover, not Roland's ruling; dropped. D166 dropped.
- **Idea for T6** (Roland, 2026-12-11): a validation experiment. If a sonar's own format were supported, build the
  same survey from it and from the bags and compare the results, to check the bags are not missing data the build
  needs. Ties to "What a recording must carry". Also a use that would justify adding a second format.
- **Missing and default values** (B216, B212, B061; Roland's sound-speed cases): under "What a recording must
  carry": "A build never fills in a missing value with a guess or a default. It takes a recorded value for what it
  is: a sonar's 1500 m/s is the speed the sonar assumed, not a measurement of the water. Where the build needs a
  measured value, it takes it from the source that measures it, such as the water measurements. It uses a
  recording's own value as a measurement only when the recording or the platform's description says it was
  measured. What the build can compute without a missing value, it keeps, marked as incomplete; what it can't, it
  leaves out. The build report counts both, with the reason." Drivers record what the sensor reports, with no
  guessing either way. Whether a depth with an incomplete uncertainty is used goes to the depth design's list.
- **Measured or default** (Roland: a sonar that reports the real sound speed when it knows it and a default when it
  doesn't): added to "What a recording must carry": "A recording carries what the build needs to know to read each
  sensor's values, including whether a value was measured or is a setting or default. Where the sensor reports
  this with each reading, it is recorded with each reading." For undoing ranges the assumed value is enough; the
  flag matters when a value is used as a measurement. How it is recorded (sensor-description message, driver
  fields) goes to the recording-side list.
- **State and origin fields** (B171 against goal 4): both dropped. State (draft, reviewed, published) is gone with
  goal 4 and the removal of labels; origin (surveyed, imported) is covered by each tile's source records and the
  three kinds worked out from records and tags. The rewrite replaces "Direction as of 2026-10-01". T3a conflicts done.
- **What the recordings must hold** (B211, B212, B088, B089, B230, B213; Roland's one-page note "the bags should
  carry all the data needed"): added to "What a recording must carry": "A recording carries everything a later
  build needs: each sensor's data as close to the sensor as practical, with its description and per-reading
  details, readings the sensor marked invalid kept and flagged rather than dropped, and the transforms between
  sensors." The six lessons go to the recording-side list; the T6 format-comparison experiment checks the need.
- **Corrections applied twice** (B079, prototype 2026-09-18): added to "Corrections and exclusions": "Where practical,
  a correction is written as a rule that measures what to fix, rather than a fixed amount, so applying it where the
  problem is already fixed changes nothing." The clock-offset example goes to the navigation data design's list.
- **What a recording's identity covers** (B077, D022): added to "Source identity and tracking": "A source's identity
  covers only the data as recorded, not files that tools regenerate, such as a bag's metadata.yaml." The exact form
  stays open. Build list: settle the identity, and re-key cube's (cube ADR-0003 hashes metadata.yaml), before the
  first correction record is written.
- **Survey data that isn't sonar** (B194, magnetometer 2026-09-02): added to "What the store is built from": "Other
  kinds of survey data, such as a magnetometer anomaly map, can be added as their own types when a use needs them,
  under the same rules." Magnetometer goes on the roadmap as a candidate type with a field use. D240 (check lidar,
  ROV, camera against the categories) dropped. T3a field lessons done.
- **Agent-only needs in T3a**: T3-07 dropped earlier (D166); T3-54 kept (from T1-11). T3-14 to field data
  management. T3-26 (correction-record format from MB-System .par) kept on the lower-level list. T3-28 kept (in-store
  withdrawal is an exclusion and a rebuild; exported copies not tracked); withdrawal from a handed-out product
  dropped as T2-24 was. T3-42 kept. T3-44 kept; who fetches forecasts to T5. T3-46 (take outside data from its
  originator) kept. T3-53 and T3-55 to the recording-side list. T3-56 (whether water column is recorded) to field
  data management as an open question per deployment. **Group T3a closed.**

## Group T3b: builds (2026-12-15)

- **Structure of T3b** ("Builds"), Roland: "let's keep the 5". 1 Layers and definitions (T3-122 to T3-132); 2 How a
  build runs (T3-133 to T3-139, T3-145, T3-146, T3-95, T3-97, T3-162); 3 Writing tiles (T3-147 to T3-151, T3-153,
  T3-154); 4 A product's record (T3-155 to T3-161); 5 Out of date and rebuilding (T3-163 to T3-173, T3-121). Moved
  out: T3-140 to T3-144 and T3-152 to the depth and backscatter lists; T3-174 to T3-176 (keeping the recordings
  safe) to T5. Against the version asked on 2026-12-11: T3-121 (a rebuild of one region must not drop data outside
  it) is in topic 5, not 2; T3-162 (the same inputs give the same product on any machine) is in topic 2, not 4.
- **Whole-store swap** (T3-149; field B144 against Roland's 2026-10-05 "optional"): his decision stands; Roland:
  "keep this wording". Under "Writing tiles": "A rebuild replaces a layer's tiles one at a time. It doesn't delete
  the old tiles first, and it removes tiles that the new build no longer produces only after it has finished. If a
  rebuild stops part-way, the layer holds a mix of old and new tiles, each one complete, and the reader reports
  that the layer is part-way through a rebuild." The optional part, restated for a layer instead of the whole
  store: "Someone who wants the old result kept until the new one is checked builds the new one as a separate
  layer and removes the old layer afterwards. This needs room for both for a while, and is the user's choice."
  Added (agent's sentence, kept; the 2026-07-01 rebuild was a change of store layout): "When a change of frame or
  file format means old and new tiles can't be read together, the rebuild goes into a new layer." Writing each
  tile beside the old one and renaming it stays required.
- **Where corrections are applied, and stored intermediate results** (T3-145, T3-146 against T3-76 stored
  soundings and T3-03 the store does not hold the recordings). Roland, to a first proposal that kept the
  prototype's two-step rule out of the design: "I'm not sure. I suspect that we might need stored intermediate
  products to make data exploration snappy." Supported by the record: soundings were stored on 2026-12-01 because
  a box of pings took 13 to 15 s, mostly opening bags; trying a correction, and viewing or re-placing sidescan and
  backscatter pings, still go back to the bags. Settled ("yes, that settles it") with two passages under "How a
  build runs":
  "The build applies corrections, position, sensor mountings and sound speed when it reads a recording. Nothing
  corrected is written back to the recording. Soundings are a product like any other: their record names the
  corrections and navigation data they were built with. When one of those changes, the soundings and the surfaces
  built from them are out of date, and they are rebuilt from the recordings, or from a stored intermediate result
  where one exists. A machine that doesn't have the recordings can't do that rebuild. It reports those products as
  out of date and gets the rebuilt ones from a machine that has the recordings."
  "Where reading the recordings again would be too slow for a use, such as exploring data interactively, a build
  can store intermediate results. Soundings are the first one. An intermediate result is a product like any other:
  its record names what it was built from, it is reported as out of date when one of those changes, and it can be
  deleted and rebuilt from the recordings. An intermediate result stored before corrections are applied holds only
  what was decoded from the recording. Then a changed correction, position or mounting doesn't make it out of
  date, and the later steps can be run again from it without the recordings. Which intermediate results are stored
  is decided for each data type, from measured times for the uses that need them."
  Which intermediates (uncorrected pings with navigation data, decoded sidescan and backscatter pings) is not
  chosen; the design's open question on stored observations is reworded to point here. The rule on caching
  expensive build results (D042) is covered by "an intermediate result is a product like any other". How rebuilt
  products reach a machine without the recordings goes to T5. T3b conflicts done.
- **A rebuild of part of a layer** (T3-121, B095; uma#316 open, uma#275 closed; the 2026-08-21 comment on uma#316:
  a Shoals-scoped chart regeneration would have deleted 16 Lewes tiles in the same layer). Roland: "keep this
  wording". Under "Out of date and rebuilding": "A rebuild can cover part of a layer, such as one region or one
  deployment's recordings. It then changes and removes tiles only in that part, and leaves the layer's other tiles
  as they are. Where a tile holds data from inside and outside that part, the rule for writing tiles applies: the
  build rebuilds the tile from all its recorded inputs, or merges into what is there." This limits the sentence
  decided under "Whole-store swap" ("it removes tiles that the new build no longer produces") to the part the
  rebuild covers. uma#316's own case (two S-102 products sharing a tile) is covered by the Writing tiles rule.
- **Five field lessons placed without new design wording** (Roland: "accept all five as placed"):
  (1) A NaN in one uncertainty term voiding the depth (B061, cube PR#68 fixed): covered by the T3a decision on
  missing values; whether a depth with an incomplete uncertainty is used is on the depth design's list.
  (2) cube_bathymetry's staleness fingerprint (B104, cube ADR-0003): nothing in the design, which decides out of
  date from a product's record. Build list: start from cube's fingerprint when the check is implemented, with the
  entry to settle a source's identity and re-key cube's.
  (3) Rebuild speed and the parallel importer (T3-172, T3-173; A106, D012, D013): decided in T2. Added to that
  build-list entry: measure on the operator machine and on the boat; try parallel import first (four processes ran
  3.0 times faster than one, 2026-10-01); the measured time decides how much per-tile tracking is worth building
  (Roland: "I don't think fingerprints would matter if full rebuilds were quick").
  (4) Results that depend on the depth surface, re-derived without the recordings (T3-170, B181; uma#297 closed,
  uma#306 open): covered by out of date when a layer it was built with is rebuilt for the same place, and by the
  rule on stored intermediate results. Sidescan and backscatter list: decide from measured times whether decoded
  pings are stored.
  (5) Index granularity for box loads (B056, timing 2026-10-01): with soundings stored in tiles a box of points is
  read from the soundings tiles. How finely footprint records map a place to recordings for a build goes to the
  lower-level list for building. T3b field lessons done, except the question Roland added (next entry).
- **Building a handful of tiles for development and testing** (Roland, 2026-12-15: "for development and testing,
  being able to build just a handful of tiles would be good"). The design had tuning on a box (from stored
  soundings), trial layers and trial builds from uncommitted code, but did not say it. Added to the passage on
  rebuilding part of a layer ("keep the sentence and the build-list entry"): "The part can be as small as a few
  tiles. The build then reads only the recordings whose footprints touch those tiles, so a developer can build and
  check a handful of tiles, from the recordings through to the finished tiles, without building the rest of the
  layer." Build list (agent's suggestion, kept): keep a small fixed set of recordings and the tiles expected from
  them, so the build can be tested automatically on a handful of tiles. T3b field lessons done.
- **Three needs dropped earlier that a field event or Roland's words still support** (Roland: "accept all three
  as placed"). None changes the design wording.
  (1) "And provably so" in the sentence that every product can be rebuilt from the recordings (D091; dropped
  2026-11-24 because what proves it waited for the design of a product's record). The record now names everything
  that built a tile, so the proof is a check that can be run. The sentence stays as it is. Build list: rebuild a
  sample of tiles from their records and compare them with the stored tiles, next to the fixed test set.
  (2) The source behind each value: platform, sensor, campaign (B047; per-cell source built in uma#178, dropped in
  uma#248, closed; uma#366, open, showed the store had no record of which bags were in it). A tile's record names
  its recordings, and each stored sounding names its recording and ping, so the source of a depth cell can be
  looked up from the soundings in it. Nothing added. Whether sidescan and backscatter need a source per value goes
  to T4, with the other questions about bands.
  (3) Rebuilds by "site" (D011). "Site" was never defined and nothing in the field record asks for it. Layers and
  the rule on rebuilding part of a layer do its job. It stays dropped.
- **Three agent-only needs placed without new design wording** (Roland: "accept all three as placed"):
  (1) T3-135 (B202; ADR-0006 D3, ADR-0007 D1): builds read recordings directly instead of replaying them in real
  time. Covered by "the build applies corrections ... when it reads a recording". Nothing added.
  (2) T3-154 (D172; bathygrid's add and remove by container): the design allows removing one recording's
  soundings, because each stored sounding names its recording and a rebuild can cover one deployment's
  recordings. Whether a build removes them in place or rebuilds the tile from all its inputs goes to the
  lower-level list for building.
  (3) T3-171 (D176): the first half (a build records what it read) is the product's record. The second half (a
  rebuild stops when an output comes out identical) saves work only if builds produce identical files from
  identical inputs, which nothing requires yet. Build list, as an option to weigh against measured rebuild times
  with the other per-tile tracking.
  Agent-only rows moved out earlier are handled where they went: T3-152 on the depth list, T3-175 and T3-176 in T5.

**Group T3b closed.**

## Group T4: making the data work together (2026-12-15)

T4 is split in two after the rows that belong to one data type are moved out: T4a What is stored (topics 1 to 6)
and T4b Combining and reading (topics 7 to 9). Roland: "Yes".

- **Structure of T4** (171 rows; 56 moved out, 4 already dropped or replaced, 111 left).
  T4a: 1 Keeping all the data together (T4-01 to T4-10); 2 The store's frame and heights (T4-11 to T4-14, T4-16 to
  T4-20, T4-23); 3 The tile grid and resolution (T4-29 to T4-37, T4-39, T4-40, T4-42); 4 Coarser levels (T4-43 to
  T4-50, T4-52, T4-54, T4-68); 5 Bands, and what a value says about itself (T4-72 to T4-77, T4-80 to T4-87);
  6 Uncertainty (T4-88 to T4-95, T4-102).
  T4b: 7 Layers: who combines what (T4-103, T4-104, T4-107 to T4-111, T4-120, T4-122); 8 Features (T4-123, T4-134
  to T4-140, T4-142 to T4-148); 9 Reading the store (T4-149 to T4-158, T4-160 to T4-170).
  Moved out: to the depth design's list T4-41, T4-55, T4-57 to T4-61, T4-67, T4-69 to T4-71, T4-78, T4-79, T4-96 to
  T4-101, T4-106, T4-118, T4-119; to the charts design's list T4-25, T4-26, T4-124 to T4-133; to the sidescan and
  backscatter list T4-38, T4-53, T4-112 to T4-117; to the display and shared reader list T4-51, T4-62 to T4-66,
  T4-159; to the navigation data design T4-15, T4-22, T4-24; to the water-measurements list T4-171; to OUT-work
  T4-21; to OUT-roadmap T4-27, T4-141. Already dropped or replaced: T4-28, T4-56, T4-105, T4-121.
  The draft heading "Reading depths for safety" is gone; what the store owes a planner (the shoalest value and the
  coverage at coarse levels, T4-68) stays under Coarser levels.
- **Conflicts handled by the moves**: a deeper source hiding a shallower one (conflict 6, T4-69) goes to the depth
  design's list as a rule for the planning depths; charts built wholesale or per chart (conflict 8, T4-127 against
  T4-124 and T4-125) goes to the charts design's list. The other six conflicts are in T4a.
- **Arriving from earlier groups**: the end of a survey is not a contour (R-07) under Features with T4-144; change
  between repeat surveys (T2-48, deferred) under Layers; whether sidescan and backscatter need a source per value
  (T3b) under Bands with conflict 1.
- **Tiles at the top level** (conflict 7; T4-04, A133, his question of 2026-12-09; T4-03, A132). Roland: "Keep
  it". Tiles stay at the top, stated by what they are for; the three specific choices (the GGGS grid, a tile is
  one file, Cloud Optimized GeoTIFF) move down a level as working choices. Wording (agent's, kept): "Gridded data
  (depths, backscatter, sidescan) is stored in tiles on one global grid, with coarser levels. The grid is the same
  for every gridded type, so a place has the same tile address in each. A read, a rebuild or a copy to another
  machine handles only the tiles it needs. Features are stored as vector data beside the tiles." / "Which grid is
  used and which file format a tile has are working choices. They are described with the tile grid, below the top
  level." Field support for tiles at the top: camp#102 and camp#103 (both closed), loading a whole store froze
  CAMP.
- **RTK and the vertical** (conflict 5; T4-11, A145, his words of 2026-10-02; T4-18, B031, ADR-0010 D5). Roland:
  "This is good". His 2026-10-02 answer is the design's rule. Under "The store's frame" (first two sentences his,
  trimmed; third the agent's, kept): "RTK is a detail of the current pipeline. The store supports what is needed
  to bring data from different pipelines into the common frame. Each build states the uncertainty of the positions
  and heights it was given, so data that was placed less well says so." T4-18 (the boat's runtime stays in the
  GNSS ellipsoidal frame, no tide tables or gauge feeds in the navigation loop) leaves the store design: it is
  about where a client gets the water level at run time, which is the client's choice under the rule decided in P.
  It goes to the navigation data design's list as a question: where a boat without RTK gets its water level, and
  with what uncertainty. ADR-0010 D5 needs an amendment when ADRs are handled.
- **Two conflicts settled without new wording** (Roland: "Both as placed").
  Who holds the set of tiles (conflict 2; T4-35, D168, agent-only, from BlueTopo's registry, against T4-155): T4-35
  dropped. BlueTopo keeps a registry because its tile boundaries change; here the grid is global and fixed and
  each tile's record states its level. The design's rule stands: the tiles and their records are what the store
  holds, and the lookups are built from them on each machine.
  What a coarser level is built from (conflict 3; T4-49, D202, agent-only, from the Navigation Surface research,
  against T4-48): the top-level rule stays (a coarser level is built by a rule that belongs to the type) and does
  not say whether that rule reads the finest tiles or the level below. T4-49 goes to the depth design's list as
  input to the open rule for a coarse cell's uncertainty (bathymetry item 1); the shoalest value and a mean with
  counts come out the same either way.
- **Which source each cell came from** (conflict 1; T4-81, D045, D171, agent-only; T4-82, D046, register R8 of
  2026-09-16; the group R rule "every value also carries the date it was observed"; the depth design's "each cell
  says which survey it came from"). Roland asked "Do we need such data?". The agent first answered no, on the
  wrong ground that surveys of different dates sit in different layers; Roland: "The whole point of the stores is
  to combine all the data we have for a given area", and the design says "At the office: a layer of all the data
  for each type". The need holds in that combined layer: the reader's age allowance needs each value's date,
  tracing a value back needs its survey, and the tile's record lists every survey in the tile without saying
  which supplied a cell. Roland then: "I'm not sure we should settle how that metadata is saved at this level of
  the design". Wording under "Bands, and what a value says about itself" (agent's, "Kept"): "A tile's record names
  the recordings that built it. Where a layer combines surveys of different dates, a client can find out, for each
  value, which survey it came from and when it was observed. How that is stored is decided in each data type's
  design." Depth design's list: choose how a cell's survey and date are stored in the layer of all the data
  (candidates: an index band with a list in the tile's record, BlueTopo's way; a band of source class); the
  2026-09-16 verdict against per-cell source and time rasters is input to that choice; a definition that blends
  surveys has to say how a cell's date is given. Sidescan and backscatter list: the same question for backscatter,
  with the open choice between one best sample per cell and passes kept apart.
- **A placeholder uncertainty, or an empty band** (conflict 4; T4-94, A151, D054, his words of 2026-09-25 "do
  what's a good placeholder until that happens"; T4-95; his "ok for now" of 2026-10-02). Roland: "This is good".
  The empty band is the placeholder he asked for. A placeholder number in a tile looks like a real one to every
  client; a person who wants to try the pooled rule builds a trial layer beside the main one. Under "Uncertainty"
  (the design's sentence, reworded by the agent, kept): "A band with no agreed rule is left empty, and the tile
  says so. The build doesn't write a guessed value in it. When the rule is decided, the tiles are rebuilt." Cost:
  a planner reading coarse levels gets no uncertainty there and has to read finer tiles or treat the value as
  unknown. Depth design's list, with the open rule (T4-93) and his criterion (T4-92): the rule for a coarse cell's
  uncertainty is decided before planning from coarse levels is built. Prototype evidence (2026-09-22, 2026-09-25):
  the mean of the children understated the spread in one coarse cell in six; the pooled rule gave 0.03 m from a
  child with no uncertainty. T4a conflicts done.
- **Five field lessons in T4a placed without new design wording** (Roland: "Yes"):
  (1) Values a program made up are marked in the product (T4-85, T4-86; B214, B215; imagenex_deltat#2 open,
  cube#145 open): covered by the T3a rule on missing and default values. Depth design's list: a product says
  whether its uncertainty came from the vendor's model or ours.
  (2) Time as ROS integer nanoseconds (T4-77, B195; uma#178 closed): lower-level list for the tile format.
  (3) A value says whether it is a water depth or an ellipsoidal height (T4-19, B122; uma#388 open): in tiles,
  covered by each band declaring the quantity it holds; the fault was in a function's arguments. Display and
  shared reader list, with uma#388.
  (4) "Known to be land" differs from "no data" and from a depth (T4-87; B129, C241; s57#21, uma#216, uma#220
  closed): the design holds land as features (a coastline is a boundary that says land lies beyond it); the charts
  design's item 11 has the rule for chart rasters. Nothing added at the top level.
  (5) Coarser levels built from finer ones (T4-45, D062; T4-47, B147; uma#389 open, eb#490 open, uma#331 closed):
  staleness is covered by out of date from a product's record, since a coarse tile's record names the tiles it was
  built from; whether the operator's copy learns of it goes to T5. The rule that a derived coarse tile doesn't
  replace measured data at the same level, with the live and processed cases, goes to the lower-level list for
  building.
  Dropped needs in T4a that are still supported: T4-94 and T4-82 were handled as conflicts 4 and 1; nothing
  supports T4-28 or T4-56. T4a field lessons done.
- **Nine agent-only needs in T4a placed without new design wording** (Roland: "All good").
  Covered by wording already decided: T4-75 (a record lists only the fields its file holds; each band declares
  itself in the tile); T4-84 ("why is this cell this depth?"; the rule on which survey a value came from, and the
  stored soundings); T4-102 (unknown uncertainty left empty though BAG writes zero; the empty-band rule, with the
  difference from BAG on the export list); T4-23 (REP 156 is a proposal) leaves the design body and is kept as a
  note in the navigation data design.
  To the lower-level list for the tile grid and format, with the grid and file-format choices moved down a level:
  T4-33 (partial reads), T4-34 (a machine-readable grid definition, OGC TileMatrixSet), T4-42 (cell size
  north-south and east-west), T4-76 (band names consistent across types).
  Dropped as a top-level need: T4-83 (survey coverage as a flag separate from depth coverage); the reader answers
  what covers a place for each data type, and the related use stays on the depth design's list (item 15).
  Agent-only rows moved out earlier are handled where they went.

**Group T4a closed.**
- **The value at a point** (T4b; T4-167, B162; camp#180 closed, mpt#47 closed: CAMP's cursor readout left out the
  depth when only stores were open, and each tool wrote its own point lookup). Roland: "I think this is good".
  Under "Reading the store" (agent's wording, kept): "A client can ask the reader for the values at one point, as
  well as for a box. The answer lists each layer that covers the point with its value there. A layer that covers
  the point but has no value there is reported with the reason, as for any other read."
- **Five field lessons in T4b placed without new design wording** (Roland: "Accept all 5"):
  (1) A missing tile inside a covered area is normal (T4-163, B174; the prototype's catalogue tool failed on 138
  tiles in a large box): the design has tiles only where there is data. Build list: any tool adopted passes a test
  on sparse tiles, next to the test on polar tiles (T4-31).
  (2) Tools that read recordings use the same projection code as the build (T4-168, B165; mpt#56 open: the 3D view
  fell back to the wrong attitude and reported itself healthy): display and shared reader list, one library turns
  pings into positions for the build and for tools and reports its failures. T4-169 (agent-only: the same code for
  live data and replay) goes with it.
  (3) A program that copies a record carries every field (T4-170, B231; mpt#49 closed, fixed): display and shared
  reader list.
  (4) Vector reads limit their input and don't fetch remote data (T4-148, B166; camp#229 open, camp#236 open):
  lower-level list for features; the rule that memory is bounded covers the principle.
  (5) The store holds a real shoreline (T4-146; D082, D086): in the design under Features. The costmap has no
  shoreline to read and treats every cell without depth data as an obstacle, which also blocks open water nobody
  has surveyed; at Lake Massabesic 98.6% of the water within 20 m of the shore has no depth data. The figure is
  kept here and nothing is added to the design. Using the shoreline in the costmap is the costmap work (uma#398).
  T4b field lessons done.
- **Named views stay dropped** (T4-105; B169, D034; decided in conversation 2026-09-21, replaced by domain
  access). Roland: "Accept". The two parts that were not carried over are answered by rules in the design: which
  statistic of a coarse cell (the shoalest value and the mean are separate bands, and a client asks for a band by
  what it holds), and the output datum (stored heights are ellipsoidal, conversion to a chart datum happens where
  a person reads a value, and every interface names its vertical reference). "Versioned" is covered by a product
  recording the commit that built it. Nothing added at the top level. Depth design's list: the planning depths
  state which band of a coarse cell they read and which vertical reference they return.
- **Ten agent-only needs in T4b placed without new design wording** (Roland: "Accept").
  Covered by the design as it stands: T4-107 (a definition ranks the sources inside a layer, the client decides
  between layers); T4-108 (the name "planning depths"); T4-109 (where navigable water ends depends on the boat's
  draft and the water level, so the client works it out; the group P rule); T4-122 (asking for one platform's or
  sensor's data: recordings carry platform and tags, and the reader searches products by what they were built
  from; the central-server part goes to T5); T4-166 (layout and record format change only by a deliberate
  decision; the design's split between structural and provisional choices).
  To lower-level lists: T4-136 (features need no coarser levels) to the list for features; T4-143 (a feature's
  least depth checked against the grid) to the depth design's list; T4-151 (the shared reader serves C++ and
  Python; Roland asked to file it) to the display and shared reader list; T4-156 (a lookup from a recording to the
  products built from it; Roland asked to file it) to the list for building.
  To T6: T4-147 (a shoreline estimated from the collision-avoidance cameras).
  T4-169 went with T4-168; T4-141 went to OUT-roadmap with the structure.
- **Two items from earlier groups placed** (Roland: "Accept both").
  The end of a survey doesn't read as a depth contour (R-07, D085; at Massabesic the 2.5 m contour came out as
  2,373 pieces tracing the line ends): covered by the design's sentence under Features (a boundary says what lies
  beyond it: shallower water, land, or the end of the data; T4-144, Roland "Looks good"). It stays as it is and is
  reworded with the rest of the rewrite.
  Change between repeat surveys (T2-48, B069; uma#147 closed, uma#221 closed): a later workflow can use a layer
  per deployment and the rule that a combined layer lets a client find which survey a value came from and when. A
  map of change is a product built from two layers. The workflow goes on the roadmap list as deferred work;
  nothing is added to the design.

**Group T4b closed. Group T4 closed.**

## Group T5: several machines (2026-12-16)

- **Structure of T5** (37 rows; 10 moved out, 27 left). Roland: "Accept this structure". 1 Stores on several
  machines (T5-01 to T5-03); 2 Where a product is built, and which copy a machine uses (T5-06 to T5-11); 3 Copying
  between machines (T5-12, T5-14 to T5-19, T5-35 to T5-37); 4 Records added on two machines (T5-20 to T5-22);
  5 Sources that are not on this machine (T5-23 to T5-25); 6 Several boats in one area (T5-04, T5-05).
  Moved out: T5-26 to T5-34 (getting recordings off the boat, checked copies, disk space, archiving) to field data
  management's list, with T5-25 kept in topic 5 as the pointer; T5-13 (Zenoh as a possible tool; Roland: an
  implementation detail that does not belong in the design) to the lower-level list for live delivery and copying.
- **Arriving from earlier groups**: under topic 2, where the automatic processing chain runs (boat, ashore or
  cloud; T2), how rebuilt products and reference data get to the boat (T1 priors, eb#491; T3b), and whether the
  operator's copy learns that tiles are out of date (T4). Under topic 6, the central-server part of T4-122. To
  field data management's list: the checked second copy of recordings (R-08, T3-174), integrity audits of the
  archive (T3-175), recordings local for parallel builds (T2-31), who fetches forecasts (T3-44). T3-176 (bags read
  without ROS on the archive side) is handled with T5's agent-only needs. The two-machine part of feature versions
  (T4-139) is in T5-21.
- **Conflicts handled by the moves**: two tools or one (T5-12 against T5-13) leaves with T5-13. Left: which copy a
  machine uses when two machines built the same tile (T5-09, T5-06 and T5-08 against T5-11), and one-way copying
  from the boat against corrections written on the boat (T5-19 against T5-21).
- **Layers built from other layers, and which copy a machine uses** (the conflict of T5-09, T5-06 and T5-08
  against T5-11; the design's open question "Tiles of the same recording built on different hosts"). The agent
  first proposed that a boat adds its recordings to a received tile. Roland: the boat builds a new layer from the
  received tiles and its new data, without overwriting them, and "I guess I do want base tiles to be able to stand
  in for data that can't feasibly be present on a particular machine". He then added a use to experiment with in
  multi-robot operations: boats exchange tiles with each other and the operator to report coverage and data
  quality, and depths for safety of navigation; a boat holds the pre-loaded reference layer, its own layer (the
  reference plus what it collected), the other robots' layers, and a combined layer of all the robots' data built
  from existing layers only, with no soundings, perhaps combining values and uncertainties in a CUBE-like way.
  Wording under topic 2 (first sentence his; the rest the agent's, built on his description; "Keep this wording"):
  "Tiles copied from another machine can stand in for data that can't feasibly be present on this machine. A layer
  can be built from other layers alone, with none of the recordings behind them on the machine. The build doesn't
  overwrite the layers it reads. Each tile's record names the tiles it was built from, and through their records
  the recordings in them. When a newer version of a source layer arrives, the layer is rebuilt."
  "Two uses this supports. A boat holds a reference layer loaded before the deployment, and builds its own layer
  from it and the recordings it collects. Several boats surveying one area exchange their layers with each other
  and with the operator, to report coverage and data quality and to share depths for safe navigation. Each boat
  can then build a combined layer of all the boats' data from those layers, without reading any soundings."
  "Where two source layers were built on the same data, such as the same reference layer, the build counts that
  data once. How the values and uncertainties of several layers are combined is the data type's rule."
  "When a machine receives a copy of a tile it already holds, the two records are compared. If one tile was built
  from everything the other was, that one is used. If each was built from something the other lacks, the two are
  not added together, because a recording in both would be counted twice. The tile is rebuilt from both sets of
  inputs, on a machine that holds them."
  This settles the design's open question on tiles built on different hosts, and replaces the earlier wording of
  T5-08 (a boat adds to a tile it received). Depth design's list: a rule for combining depth layers without
  soundings, from their values and uncertainties, as an experiment for work with several boats; it has to handle
  layers that share a reference. Topic 6: how boats exchange layers during a survey (T5-05). Lower-level list for
  copying: which fields of a record take part in the comparison (code version, provisional positions; T5-10), and
  which copy stays in use until a rebuild.
- **One-way copying** (T5-19, D157, agent-only, against T5-21). Roland: "The one way rule might be for the raw
  data"; then "yes". The source (prior-art note on copying tools) was about store files, where it can't hold:
  tiles, layers and records move both ways. T5-19 is dropped for store files. Field data management's list:
  recordings are copied one way, from the machine that recorded them toward the archive, and the copying tool
  doesn't change or delete them at the recording end; freeing space on the boat is a separate step that waits for
  a checked copy (T5-27). The clock half of T5-19 is covered: copies are compared by their records. T5 conflicts
  done.
- **Finding a source that isn't on this machine** (T5-24; C189, B099, D097; the design's open question "Source
  tracking"; his idea of 2026-10-05 as the queue recorded it). Roland: "Keep this wording". Under topic 5 (agent's
  wording, kept): "A product's record names its sources by their content and holds no file paths, so moving
  recordings to another disk or machine doesn't break it. A machine can say where a source that it doesn't hold
  can be found. How it knows that is decided in field data management." The design's open question is closed at
  this level. Field data management's list (item 8), as the starting point: locations listed per machine the way
  git lists remotes, a rebuild checks for its sources first, git-annex as a candidate tool. The event behind
  B099 is a scenario (an index that stores paths breaks when the bags move to the NAS) drawn from uma#375
  (closed), which is itself a different bug in the same index.
- **Two field lessons and four agent-only needs in T5 placed without new design wording** (Roland: "Accept all
  six"). Field, both from the prototype's copying test of 2026-09-21: T5-17 (a store folder isn't renamed on one
  side; one rename became 184 deletes and 184 copies) and T5-18 (a build writes only the records that changed) to
  the lower-level list for copying; that derived lookups aren't copied is already in the design. Agent-only: T5-35
  (what a boat should hold) is covered for layers (chosen per machine; reference data on the boat before a
  deployment, T1), and choosing by area and level goes to the lower-level list for copying; T5-36 (a build taken
  to a boat on a removable disk) is covered by stores being copied as files with an existing tool; T5-37 (one
  package per field trip, reconciled afterwards) dropped, since layers built from other layers and comparing
  copies by their records do that job; T3-176 (bags read without ROS on the archive side) to the lower-level list
  for building. Handled on the way: T5-10 and T5-11 with the first conflict, T5-19 with the second, T5-30 and
  T5-32 to field data management with the structure. The dropped need T5-09 ("the more complete copy wins") is
  settled by the decision on comparing copies. The other uncovered field lessons (T5-29, T5-31, T5-33, T5-34) went
  to field data management with the structure.
- **Four items that earlier groups sent to T5, placed without new design wording** (Roland: "Accept all as
  placed"). (1) Where the automatic processing chain runs (T2: on the boat, ashore or in the cloud): the design
  says the same build runs in any of those places and that which machine plays which role is written in the
  platform's setup, so it stays open as he wanted; the choice for each platform is on field data management's
  list, with eb#491 (open), the document that maps the design's roles to the boats' machines. (2) How rebuilt
  products and reference data get to the boat (T1, T3b): covered by stores being copied as files with an existing
  tool, and by tiles copied from another machine standing in for data the boat doesn't hold; who starts the copy,
  and when, is on field data management's list. (3) Whether the operator's copy learns that tiles are out of date
  (T4): for live tiles the design's live delivery rule covers it (the operator's machine asks for what it lacks or
  holds stale); for copied store tiles, the records are compared when a newer copy arrives. (4) A central server
  that merges what boats and operators send (the T5 part of T4-122, agent-only): one of the design's roles, and
  the server in the case of 2026-12-16 (layers built from other layers); nothing added.
- **Several boats in one area** (topic 6; T5-04, T5-05). T5-04 stands as his need: not built today, and the
  design must not rule it out. Where his questions in T5-05 stand after this group: whether one boat sees
  another's data during a survey is answered by exchanging layers, and the path between boats is on the
  lower-level list for live delivery and copying; tiles of one place built on different machines are decided
  (comparing copies by their records); a `map` frame anchored differently on each boat doesn't touch stored data,
  and is in the navigation data design; credit for coverage per boat follows from each tile's record naming its
  recordings and each recording carrying its platform, and a coverage display per boat is a client's work.
  **Group T5 closed.**

## Group T6: room for research (2026-12-16)

- **Structure** (Roland: "Accept this structure"). 16 rows: 11 in four topics, 3 leave the group, 2 held for the
  agent-only step. Topics: 1 The store as a lab (T6-02); 2 Decisions that can be revised (T6-03 to T6-05);
  3 Trying a method beside the one in use (T6-06 to T6-10); 4 Keeping track of established practice (T6-13,
  T6-14). T6-01 was settled with group P (2026-12-09): the showcase and reference implementation are project11's
  goal, and the store "may include the incorporation of CCOM research"; with that the first conflict in
  merged_T6.md is closed. T6-11 (alternatives to the default, such as blending, stay open as research) to the
  depth design's list. T6-12 (sound speed learned from multibeam data: John Hughes Clarke's work, Natalie Cook's
  thesis) to the water-measurements list. T6-15 and T6-16 (giving back outside the project) wait for the
  agent-only step. No field rows and no dropped needs in this group.
- **Decisions that can be revised** (topic 2; T6-03, T6-04, T6-05; the second conflict in merged_T6.md). Roland
  asked whether the first proposal (three paragraphs) could be simplified and still say what is meant; then "Keep
  this wording". Agent's wording, using his phrases "usable", "flexible enough to support research" and "as we
  implement and test": "How the data should be processed is still being worked out by experiment. The store has to
  be usable now and flexible enough to support that research. So a few things change only by a deliberate
  decision: how sources are identified, the frame, what the store holds, corrections kept as records, and what a
  client can rely on when it reads. Everything else, such as file formats, quality rules and how coarser levels
  are computed, can be revised as we implement and test it, and when it changes the affected products are
  rebuilt." It replaces the design's "Governing principle" section with its labels "structural" and
  "process-derived", the line "The invariant. Every product in the store can be built again from the recordings"
  (group R's wording on losing data says most of the store can be rebuilt and names what can't), and the
  principle "A changed process means a rebuild, never a migration". Left out as covered: "flexible enough that we
  can course correct" (D005) by "can be revised"; no tools that convert stored products, by "the affected products
  are rebuilt". T6-05 is now stated in the store design, as it already is in the depth design and the practice
  register.
- **The store as a lab, and trying a method** (topics 1 and 3; T6-02, T6-06, T6-08; the research part that group P
  sent here). Roland asked for "for marine robotics" in place of "a more production setting"; then "Keep this
  wording". The first paragraph and the start of the second are his sentences of 2026-09-21 and 2026-12-01,
  tidied; the third is the design's text he confirmed on 2026-11-30; the rest is the agent's:
  "Another use of the store is as a lab, where we explore how to take research done here at CCOM and put it to
  use in our pipelines for marine robotics. A method is tried on data we already hold before a pipeline uses it."
  "Most of the time a method comes as papers and code to look at, and we reimplement it to fit our needs. It then
  runs inside our own build, and writes tiles and their records the same way as any other build, so the store
  needs no interface for outside research code."
  "A trial of a method is a new definition, so it produces a new layer beside the one in use and leaves that
  layer unchanged. This is the same mechanism as a layer made for one project."
  It replaces the lab half of the design's "Two stories that shaped the design". T6-07 (which steps of a build
  can be replaced for a trial) is taken with the agent-only rows.
- **Six rows in T6 placed without new design wording** (Roland asked what item 4 meant, then "Accept all six as
  placed"). T6-07 (open: which steps of a build can be replaced for a trial): answered at this level by a trial
  being our own code under a new definition, so any step can differ, and by a trial that starts later than the
  recordings starting from a stored intermediate result such as soundings (T3b); which steps a build is divided
  into goes to the lower-level list for building; a method that needs data the recordings don't hold, such as
  water-column data for a new bottom detection, goes to the recording-side list under what a recording must
  carry. The design's open question is closed at this level. Agent-only: T6-09 (comparing a trial layer with the
  layer in use and with a trusted survey) is covered by the shared grid, a trusted survey being a source, and a
  difference surface being a layer built from other layers (T5); T6-10 (adopting a method on the robot is a
  software release) dropped; T6-14 (a practice row isn't cited until its source has been read) stays as the
  practice register's own rule about its "Source read" column, and the design doesn't repeat it; T6-15
  (contributing an mcap reader to Kluster) dropped, since it came from building on Kluster's schema (dropped in
  P) and P's wording welcomes others adopting our processing; T6-16 (no lineage for uncrewed vessels' data in
  NOAA's specification) to the practice register as a possible paper topic, marked that the specification has to
  be read before it is cited. T6-13 (his need to track followed and deviating practice) stays as the design has
  it, a pointer to the practice register.
- **Two items that earlier groups sent to T6, placed without new design wording** (Roland: "Accept both as
  placed"). His format-comparison experiment of 2026-12-11 (build one survey from a sonar's own files and from
  the bags, and compare): supported by builds being written so another recording format can be added (T3a) and
  by the two builds being two layers on the same grid; it goes on the roadmap list, marked as the check on "a
  recording carries everything a later build needs" and as a use that would justify a second format. T4-147 (a
  shoreline estimated from the collision-avoidance cameras, agent-only): supported, since shorelines are features
  and a feature's record names what it was built from; on the roadmap list as a research idea with no work
  planned. **Group T6 closed.** All the T groups are closed.

## The OUT groups (2026-12-16)

- **How they are handled** (Roland: "Accept this way of handling the OUT groups"). 66 raw rows (OUT-scope 4,
  OUT-work 47, OUT-roadmap 15) plus what the T groups sent them; none becomes design wording, so the files are
  not merged row by row. The agent sorts, and Roland sees one list per group and the questions that are his.
  Order: (1) outside the store, one batch; (2) how the design work is done: his working rules checked against
  the session README and only the missing ones shown, vocabulary to the design's terms section with the rewrite,
  and three open questions one per message (how ADRs are handled, where the field data management design lives,
  whether the chart entries in the depth design move to the charts design); (3) the roadmap rows sorted into
  done, still to do and out of date, with what gets built first as the last question.
- **Outside the store: four rows placed** (Roland: "Accept all four as placed"). A149 (his, 2026-10-05: the stores
  are not part of solving the flat-earth `map` frame) stays with mru_transform#48 (open); nothing stored passes
  through that frame. B167 (viewers must not crash on shutdown and should log their own crashes; field) is
  CAMP's own work: camp#209, camp#213 and camp#217 closed, camp#207, camp#215 and camp#216 open. D109 (the
  costmap's rules: worst-case clearance is depth minus uncertainty, keep-out only on trusted data shallower than
  0.4 m, a chart alone makes no keep-out; roland-approved 2026-09-16) to the costmap work on the roadmap with
  uma#398 (open); its wished-for simulator dry run of a whole Massabesic survey to the roadmap list beside
  simulator replay (unh_marine_simulation#85, open). D134 (CUBE settings such as capture distance;
  roland-approved 2026-09-16) are decided in cube_bathymetry's own processing; one line on the depth design's
  list says so. OUT-scope done.
- **His working rules** (OUT-work, about 35 rows). The agent proposed adding thirteen rules to the session README.
  Roland asked what the session README is, then: "I want those rules to make it to the workspace's design related
  skills". Checked: the design-discussion skill (trial version, rolker/agent_workspace#370, open) already holds
  one item per turn, how a resumed session opens, when a detail is parked, sorting by level, and plain names;
  plain prose is in the workspace's writing guide (agent_workspace#742, closed); a note of 2026-12-09 on #370
  already reported structure before wording, sub-designs, recording where a statement came from and checking
  claims against the code. Decided: the rules that apply to any design go to agent_workspace#370 as a comment
  framed as lessons from a design that got very large (his framing), shown to him before it is posted; the four
  rules specific to this design go in the session README (done: sonar data's own design, a type's pipeline in
  the type's design, CCOM and NOAA as where terms are looked up, design before build). Not carried as rules: the
  picture and user-story walks (done 2026-11-30 and 2026-12-01); a fresh look at the deployment months'
  decisions (D126; this register is that look); the 2026-12-02 review's wording points (D233, resolved); what
  the design document is for and its change log (C191, C192; they stay in the design's "About this document");
  T4-21 (check each EPSG code in PROJ before it is written; agent-only) to the build list.
  Posted on Roland's "Post the comment as it stands" (2026-12-16):
  https://github.com/rolker/agent_workspace/issues/370#issuecomment-7780516886 (twelve rules; rules 4, 5 in part
  and 12 come from the sessions of 2026-12-15 and 2026-12-16; his quotes with typos corrected).
- **How decision records (ADRs) are handled** (A204, C181, D121, B210; open since his "I'm still undecided about
  how to handle ADRs", 2026-11-24). The agent recommended the design as the only record. Roland: "I'm leaning B,
  to be done after the design is implemented, so that reviews have a short list to check against"; then "Yes,
  settle it this way". Decided: (1) new records are cut after the design is implemented, for the decisions that
  change only by a deliberate decision (how sources are identified, the frame, what the store holds, corrections
  kept as records, what a client can rely on when it reads); each states the rule and the reason in a few lines
  and points to the design for the rest; decisions expected to change (file formats, quality rules and the like)
  get no record. (2) Until then the design is what reviews check against; when the rewritten design is merged,
  each of the seven records marked "Under revision" on 2026-09-16 (uma ADR-0002, 0005, 0006, 0007, 0010, 0011,
  0013) gets one status line saying the design replaces it and that new records follow after implementation. The
  amendments owed to ADR-0010 (D12's clause from group P, D5 on RTK from T4) are not written, since the whole
  record is replaced. (3) Roadmap list: cut the records after implementation; correct the status of ADR-0008 and
  ADR-0009, which say "Proposed" for things that are built. The design's open question on decision records is
  closed.
- **Where the field data management design lives** (C267, the agent's question in the document itself). Roland:
  "Yes, settle it this way". The design stays in this repository (docs/field_data_management_design.md), since
  its rules apply to every platform and the store design points to it. Each platform's repository holds its own
  setup document saying how that platform meets the rules; for the echoboats that is eb#491 (open). For the items
  on its list, the rule stays in the design and the platform's choice (which machine does the processing, which
  link carries the data, disk sizes) goes to the platform's document.
- **The chart entries in the depth design** (C246, the agent's question, charts design item 10). Roland: "Yes,
  settle it this way". Of the two entries under "Depths from charts" in the depth design: "A place can be covered
  by several charts at different scales" (each kept whole, the reader lists what covers a place, the planner
  chooses) moves to the charts design, beside its first question on how charts are arranged into layers; it holds
  for a chart's features as well as its depths. "A charted depth range is stored as its middle value and half
  its width" stays in the depth design, which proposes the same form for coarse survey cells (its item 20), and
  the charts design points to it. The two type designs are edited with the rewrite. OUT-work done: vocabulary
  (C052, C053, C054, D070) goes to the design's terms section with the rewrite.
- **The roadmap list** (OUT-roadmap's 15 rows and what the register sent it). Roland: "Accept this list, including
  the four rows to drop". Nothing in it is scheduled; it is input for the roadmap once the design is rewritten.
  Order of work: the design is finished before anything is built; the shared reader and writer are designed
  before any builder for one type is written (D016; uma#389 and uma#390, both open, wait on it); every store is
  rebuilt from the recordings once the pipeline changes are done, and not before (B229); what gets built first
  (A136, D010) is the next question. Testing: simulator replay as a test method for the live goals (A179, D015,
  B200; unh_marine_simulation#85, open); a simulator dry run of a whole Massabesic survey (D109); the
  format-comparison experiment. Work for the store's clients: the costmap and planner work with the owed safety
  review and the costmap rules (uma#398, open); the contact manager planned with its own store, to be reconciled
  with the world store (D080, T4-141; uma#157, uma#167, plan uma#169, all open). Deferred or ideas with no work
  planned: change between repeat surveys (T2-48); a tool for reviewing and cleaning soundings as a possible
  future client; magnetometer data as a candidate type; a shoreline from the cameras (T4-147); checking our CUBE
  against NOAA's bathycube (D178, agent-only; cube_bathymetry's). After implementation: cut the decision records;
  correct the status of ADR-0008 and ADR-0009. Reading before a decision, to the depth design's list: Smith's
  2003 thesis on the Navigation Surface, Natalie Cook's thesis, Calder and Mayer's CUBE paper (C233, already
  named there); Wyllie's 2017 paper on NOAA's quality score (D120, agent-only). Done: Sound Speed Manager studied
  2026-11-30 (D074). Dropped as out of date: C197 (the change of direction of 2026-10-01; the register's
  decisions replace it, and the shared reader is in the design); D057 (the owed re-run of the coarse-cell
  uncertainty measurement; the depth list holds the rule's decision, and the research found the measurement
  can't decide it alone); T4-27 (a rule for products not yet converted to the store's frame, written for the
  parked implementation uma#397, open; every store is rebuilt, so nothing is carried over); D183 (confirming the
  CHRT citation, covered by the practice register's rule on reading a source; an hour on MBARI's database).
- **What gets built first** (A136, D010; undecided since 2026-10-01, when he leaned toward the coarser levels
  first). The agent recommended the shared reader and writer with coarser levels, proven on depth and read by
  CAMP. Roland asked what would get him to exporting multibeam depth, backscatter and sidescan products from
  Massabesic sooner. Checked in the code: offline builders exist for all three (cube_bathymetry's import_bag,
  sidescan_mosaic_bag), and an exporter exists (export_geotiff in marine_tiled_raster_store, uma#370, closed;
  one level of a depth or backscatter layer in a box to one EPSG:4326 GeoTIFF; it refuses the sidescan mosaic's
  16-bit tiles). Three routes were put to him: (1) export what the existing store holds, no build; (2) rebuild
  Massabesic with the current code and export, which needs an exception to "no builds until the design is
  finished" and applies no 2026 corrections; (3) make it the first thing built under the new design. Roland:
  "Let's start with route 3". Decided: the first thing built is one site end to end, Massabesic recordings
  through the build with corrections, written by the shared writer with coarser levels, and out as an exported
  file that says what it is; depth first, then backscatter, then sidescan. The first build's client is the
  export tool; the shared reader for CAMP follows. His lean toward coarser levels first holds, since the shared
  writer produces them. Not known on this machine: where the Massabesic bags and store are. **OUT groups
  done. Every group of the needs register is decided.**
- **What "finished" means for the first build** (his rule: the design is finished before anything is built).
  Roland: "Yes, that reading of finished works". For the Massabesic build, finished means the one-page design is
  accepted and the lower-level questions are settled for the parts that build uses: sources and the records
  about them, including the review of the 2026 correction candidates for the Massabesic days; how a build runs
  (a layer's definition, a tile's record, soundings as the first stored intermediate result); the tile grid, the
  tile file with its bands, and the coarser levels; the depth design; a type design for backscatter and one for
  sidescan, which don't exist yet; the export list; the navigation data design for positions and heights. The
  parts it doesn't use stay as lists until their turn: live delivery, copying between machines, several boats,
  features, charts, the costmap, and field data management beyond having the bags at hand. Order from here:
  (1) the one-page design, headings first, written into a draft file in the session folder one section per
  message, and the design document replaced only on his yes; (2) the lists gathered from this log into their
  documents; (3) the lower-level questions for Massabesic, depth first, one per message; (4) the roadmap and the
  issues for the first build, issue text his to approve. Also to find out before any build: where the
  Massabesic bags are, and when the port session can spare the workspace.

## The rewrite (2026-12-16)

- **Levels of the rewritten design, and the top page's headings.** Roland: "Yes, and use one page as a very rough
  guide. Don't make things more complicated just so you can hit a one page target." The log holds about a hundred
  passages of kept wording (roughly 8,000 words by a rough count), so the one page is the top of the design.
  Levels: (1) the top page; (2) one page for the rules and one per theme, each holding the kept wording under the
  topic headings agreed for that group (rules for every theme; during a mission; after a mission; sources and
  builds; making the data work together; several machines; room for research), with a terms page beside them;
  (3) type designs and lower-level documents, each with its list. Top page headings: Purpose; How the parts fit;
  What the store is used for; Rules for every theme; The themes; Decisions that can be revised; Where the detail
  is. The draft is written in review/design_rewrite/, one heading per message.
- **Top page draft, first review in the window** (review/design_rewrite/top_page.md; Roland asked to comment
  with the review tool "for now"). Kept in chat before the window: Purpose; How the parts fit. Notes file
  top_page.md.notes.md, 2026-12-16 13:59, decision "none (notes only)", one note, on the diagram: "Either we
  create a cleaner diagram or drop this". The diagram was redrawn as one line of flow with three inputs to the
  build (sources, records about sources, a layer's definition) and the branch for a layer used as a source. No
  decision is recorded on the other sections, so none of them counts as kept from this round.
  Roland, right after: "I need to shutdown the remote machine i'm working from so the review is not complete."
  So the review stopped part-way: the one note is all he had written, and the sections below the diagram may be
  unread. The redrawn diagram has not been shown to him.
- **The redrawn diagram** (2026-12-17, shown in chat with the status of the rewrite). Roland: "Keep the
  diagram". How the parts fit is now kept in full, text and diagram. Still to review on the top page: What the
  store is used for; Rules for every theme; The themes; the place of Decisions that can be revised; Where the
  detail is.
- **What the store is used for: the list of uses** (2026-12-17, in chat). Roland: "I'm not sure the geology and
  classification line belongs, maybe object search instead of turret search?"; then, on the proposed lines,
  "remove the turret mention". Checked first: the geology and bottom classification line is agent wording (P-09;
  his words of 2026-09-21 were "go beyond to support alternative uses of sonars and related sensors including
  marine archaeology"). Changed in the draft: the geology and bottom classification line is removed; "marine
  archaeology and target search, such as the turret search at Lake Massabesic" becomes "marine archaeology and
  object search"; "other uses of sonars and related sensors" is added from his sentence (proposed by the agent;
  he did not object to it). The section as a whole is not yet marked kept: the public view line, which no
  register row traces to him, is the next question.
- **What the store is used for: kept** (2026-12-17). Roland: "keep the public view line". The line had no
  register row tracing it to him; it now has his yes. With it the section is kept as it reads in the draft: the
  list of seven uses, "A lab" and "The traditional hydrographic chain". Next on the top page: Rules for every
  theme.
- **Rules for every theme, the short versions: kept** (2026-12-17, shown in chat with a list of what each
  shortening left for the rules page only). Roland: "keep the six short versions". The full texts of 2026-12-09
  go on the rules page unchanged. Next on the top page: The themes.
- **The themes, one per message; "During a mission" kept** (2026-12-17). The agent flagged two points in its own
  summary: the live-layer condition was given in half, and the last line ("A product that is useful in time is
  weighed against an exact one that arrives later") was vague. Roland: "You are right about the vagueness of that
  last line, I was just about to ask wtf it meant." The paragraph was rewritten from T1-28 to T1-30 and the
  live-layer wording of 2026-12-10: the live process writes and reads the current session's live tiles, feeds the
  operator's display and may feed the costmap; the chart exception is named; live tiles can be missing pings,
  rebuilt tiles have every ping and come later, and the planner and the display work from either and can tell
  which. "The robot decides from these layers" was removed as covered. Roland, on the rewritten paragraph: "yes".
  Next: "After a mission".
- **"After a mission" kept** (2026-12-17). The agent corrected two things in its own summary before showing it:
  "finished products" became "representative products, good enough to judge the data's quality and to show its
  gaps" (T2-25), and a sentence was added for topic 7, tuning settings on a small area (T2-58). Roland, on the
  first sentence ("collected once, in a form a traditional hydrographic pipeline can also take in"): "That first
  sentence doesn't make sense. The data is collected in ROS bag files which is not a format a traditional hydro
  pipeline can handle." The shortening had dropped the export step of T2-07. Replaced by: "The data is collected
  once, as ROS bags. The recordings can be exported to raw hydrographic formats such as GSF and XTF, so a
  traditional pipeline can take the data in without it being recorded a second time by survey software." Roland:
  "yes". The agent reads that as keeping the paragraph, since the first sentence was his only objection to it, and
  told him so. Next: "Sources and builds".
- **Correction: "After a mission" is not kept** (2026-12-17). The agent's reading in the entry above was wrong.
  Roland: "The only objection being the first sentence was of the previous paragraph was because I stopped there
  after encountering that first issue. I didn't evaluate the rest yet." Kept: the two sentences that replace the
  first one. Not yet evaluated by him: everything after them. The mark in the draft is corrected. The proposed
  "Sources and builds" paragraph was shown in the same message and waits until "After a mission" is done. For
  later rounds: a yes to the fix for one objection covers that fix only.
- **"After a mission", the rest: rewritten, and "flag" replaces "mark" for soundings** (2026-12-17). Roland, on
  the sentences after the first two: "The rest does have an AI-ish style to it. The auto processing part should
  probably say that it can be started automatically, suggesting that a server might have such a capability, but
  another machine might not want automatic processing to start without an explcit ok." The agent rewrote them in
  full sentences from his note 3 of 2026-12-09 (ONE_PAGE_NOTES): processing can be started automatically, a
  server might be set up for it and another machine might wait for an explicit OK; it runs without manual labour
  to good representative products; explored shortly after a mission with all the data together; reference data
  back on the boat or produced on the boat; settings tried on a small area with the full build's code; a product
  for someone who doesn't work with ROS; flags kept and applied again by a rebuild; cleaning by hand not planned
  as part of the normal workflow. This replaces two passages kept on 2026-12-10 ("processing starts by itself and
  runs to finished products, with no one starting scripts by hand"; "Cleaning by hand is not a goal"), and the
  theme page takes the new versions once he keeps them.
  Roland then: "I'm not sure about the mark terminology for soundings. Flagged maybe?" Checked: the project's
  prior-art notes have CARIS keeping rejects as status flags on the records and Qimera storing edits as flags;
  GSF and MB-System call them beam flags; "mark" was the register's word. Roland: "yes, use flag throughout".
  Decided: "flag" is the word for what an automatic filter or a person puts on a sounding, in the rewritten
  design, the theme pages, the depth design (edited with the rewrite) and the terms page. Earlier entries in this
  log keep "mark" as written at the time. Kept: the sentence "The store keeps the flags that automatic filters or
  a person have put on soundings, and a rebuild applies them again." Not yet kept: the other rewritten sentences,
  which he has answered only on the term.
- **"After a mission" kept in full** (2026-12-17, late). Roland, on the rewritten sentences shown again without
  the flag sentence: "Looks good". Every sentence of the paragraph now has his yes: the first two, the flag
  sentence, and the rest. The theme page takes the new versions of the two passages from 2026-12-10 (automatic
  processing; cleaning by hand). Next: "Sources and builds", rewritten in the same plain style before it is shown
  again, and taken in two parts (sources, then builds).
- **"Sources and builds", sources part kept** (2026-12-18). The first version shown (2026-12-17) was a row of
  short rules and was not answered. Rewritten in full sentences, three short paragraphs: what the store is built
  from (his note 6 of 2026-12-09: ROS bags, native formats for supporting data, agnostic to the source format but
  not at the expense of ROS bag support; the store doesn't hold the recordings, T3-03); what the bags should
  include (his note 8) and no guessed or default values (2026-12-11); recordings not changed, corrections written
  once and applied at build, editable tags, a source identified by its content (T3-19, T3-20, T3-29, T3-32).
  Roland: "Looks good". Next: the builds part, in the draft marked not yet kept.
- **"Sources and builds", builds part kept** (2026-12-18). Two paragraphs: a layer's definition, a product's
  record, any product can be built again, out of date told from the record (T3-123, T3-155, T3-163, T3-166);
  stored intermediate results with soundings first, a rebuild of a whole layer or a handful of tiles, tiles
  replaced one at a time (2026-12-15). Roland: "Looks good". The theme's paragraph is kept in full. Next: "Making
  the data work together".
- **"Making the data work together", first paragraph kept** (2026-12-18). Taken in two parts as the register
  split it (what is stored; combining and reading). On the first version of the first paragraph Roland: "The first
  sentence sounds like I was frustrated at an agent perhapse suggesting separating areas or something. If RTK is a
  detail, why is it mentioned here, even if to point out that it is a detail? The last sentence of the first
  paragraph would probably read better if it was something like: The uncertainty of positions and heights is
  recorded so clents (or users?) know how to treat the data." Changed: the first sentence is a plain description
  (the store keeps all the data for an area together so data of different types and surveys can be used
  together); RTK is not mentioned on the top page, and the point behind it stays (data from different pipelines is
  brought into the common frame when it is built); the last sentence is his, with "clients" (the page's word for
  whatever reads the store). Roland: "Yes, this looks abd reads better." Open for the theme page: whether the RTK
  sentence kept on 2026-12-15 ("RTK is a detail of the current pipeline") stays there, given his question. Next:
  the paragraphs on tiles and on bands, then combining and reading.
- **"Making the data work together", tiles and bands kept** (2026-12-18). Two paragraphs: gridded data in tiles
  on one global grid with coarser levels, grid and file format as working choices (the wording kept 2026-12-15;
  the reason given for coarser levels is the agent's); a tile's bands, values stored with their uncertainty, an
  empty band where no rule is agreed, and which survey each value came from. Roland: "keep both paragraphs".
  Next: the paragraph on combining and reading.
- **"Making the data work together", combining and reading kept** (2026-12-18). Roland asked: "Are layers for
  rasters only or can they group vector data as well?" Answer from the record: layers hold vector data too (How
  the parts fit, kept 2026-12-16: "A layer is everything one definition made: tiles ..., soundings, features, or
  water profiles"; T4-134). A layer has one type, since its definition states the type, so a layer is a set of
  tiles or a set of features; how charts are arranged into layers is open in the charts design. The paragraph had
  put features "beside the tiles" and then spoken of layers as something else; its first two sentences were
  rewritten to say that layers hold vector data and that the features made by one definition form a layer with
  the same kind of record. Shown again in full; Roland: "yes". The theme's four paragraphs are kept. Next:
  "Several machines".
- **"Several machines" shown; several boats may be next season's work** (2026-12-18). The theme was rewritten in
  three short paragraphs (stores on several machines and copying; tiles standing in and layers built from layers,
  comparing two copies; several boats). The third said "We don't operate several boats in one area today, but the
  design must not rule it out" (T5-04). Roland: "As we are discussing plans for next season, one proposal is to
  run multiple boats together." New information: several boats in one area is a proposal for the 2027 season, no
  longer only something the design leaves room for. The third paragraph was rewritten to say so and to describe
  the exchange of layers and the combined layer as what the boats do. For the roadmap step, not decided: the
  parts that the first build's "finished" left as lists (2026-12-16: "live delivery, copying between machines,
  several boats") may need to move up if the proposal goes ahead; the depth design's list already has the rule
  for combining depth layers without soundings as an experiment for several boats. He has not yet given a verdict
  on any of the three paragraphs.
- **"Several machines", third paragraph kept, without the timing** (2026-12-18). Roland, on the rewritten third
  paragraph: "yes, but don't add timing details that will become stale in a design doc". The clause "one of the
  proposals for next season" is removed; the paragraph opens "The design covers several boats working together in
  one area." The season's plans stay in this log and go to the roadmap. For the rest of the rewrite: the design
  pages carry no dates, seasons or plans that will go out of date. Next: his verdict on the theme's first two
  paragraphs.
- **Abilities are written as "can"; no assumption that boats exchange with each other** (2026-12-18). Roland, on
  the third paragraph of "Several machines": "You often say that boats do things while I prefer to say they can
  do things. With boats working together, I haven't decided if they will exchange data with each other, or just
  have the operator gather data from each boat, so an assumption that the boats will exchange with each other
  doesn't belong in the design, what belongs is that they have the ability to do so." The agent had turned his
  2026-12-16 description of a use to experiment with into a statement of what the boats do. The paragraph is
  reworded: the boats can exchange layers with each other, and the operator can gather the layers from each boat;
  which one an operation uses is its own choice; a machine that holds the boats' layers can build the combined
  layer. The example in the second paragraph is changed the same way ("a boat can hold a reference layer ... and
  build its own layer"). Not decided by him: whether boats will exchange directly or the operator gathers. The
  third paragraph is back to not yet kept. For the rest of the rewrite: what a boat, a machine or an operator is
  able to do is written with "can"; "does" is used for what the store's programs always do.
- **"Several machines", third paragraph kept as reworded** (2026-12-18). Roland: "yes". Next: his verdict on the
  theme's first two paragraphs.
- **"Several machines" kept in full** (2026-12-18). Roland, on the first two paragraphs: "keep both paragraphs".
  Next: "Room for research".
- **"Room for research" shown; how outside work is brought in, rewritten** (2026-12-18). The first version used
  the 2026-12-16 wording ("Most of the time a method comes as papers and code to look at, and we reimplement it
  to fit our needs. It then runs inside our own build ... so the store needs no interface for outside research
  code"). Roland: "yes, how we incorporate outside work needs to be rewritten. It reads as a list of things we do
  rather than how the store is designed to accomodate external research. I think that reducing or eliminating the
  need to interface with outside code brings simplifications that justify rewriting contributor code." Rewritten
  as a statement about the design, with his reason: outside research is brought in by reimplementing the method
  in our own build code; this reduces or eliminates the need for the store to interface with outside code; that
  simplification justifies the work of rewriting a contributor's code. This replaces the second passage kept on
  2026-12-16 for the theme page as well, once he keeps it. Not yet kept.
- **"Room for research" shortened for the top page** (2026-12-18). Roland, on the rewritten part about outside
  work: "yes, but it doesn't say it the way I want it said. Actually, just saying that there is a path for
  reasearch to be evaluated and potentially incorporated might be enough at this level of the design." The top
  page's paragraph now opens with his sentence and leaves out how outside work is brought in. Open for the theme
  page: the passage on reimplementing outside work has the right content (his "yes") and the wrong wording; his
  points are that it should describe how the store is designed to accommodate external research, and that
  reducing or eliminating the need to interface with outside code brings simplifications that justify rewriting
  contributor code. It is worded with him when the theme page is written, and the 2026-12-16 passage is not
  carried over as it stands.
- **"Room for research" kept; what he wants said about outside code** (2026-12-18). Roland, on the short
  paragraph: "yes, and to clarify what I'm looking for, I don't want what we say to suggest that any external code
  is not good enough for us so we will just rewrite it. It's that I don't want to have to use many adaptors,
  abstraction layers, etc to support new capabilities. I want to to look and behave as seemless components." For
  the theme page's passage on outside work: the reason given for reimplementing is the store's own shape (new
  capabilities fit in as seamless components, without many adaptors or abstraction layers), and the text must not
  read as a judgement on the quality of anyone's code. All six theme paragraphs on the top page are now kept.
  Next: the place of "Decisions that can be revised", then "Where the detail is".
- **"Decisions that can be revised": its place kept** (2026-12-19). Roland: "keep it as its own section after the
  themes". The wording is the one kept on 2026-12-16. Next: "Where the detail is", the last section of the top
  page.
- **"Where the detail is" kept; the top page is kept in full** (2026-12-19). Roland: "keep the list, link entries
  as documents exist". In the finished document each entry is a link, added once its document exists. Existing
  now: the depth, charts and navigation data designs, field data management, the practice register, the roadmap
  notes and the session record. Still to write: the rules page, six theme pages and the terms page. Not existing:
  type designs for backscatter, sidescan and water measurements, and the seven lower-level documents. Every
  section of review/design_rewrite/top_page.md now has his yes. docs/world_store_design.md is still untouched.
  Next: the rules page, drafted in review/design_rewrite/rules_page.md from the wording of 2026-12-09, one rule
  per message.
- **Rules page, rule 1 (Misleading data) kept** (2026-12-19). Two changes to the 2026-12-09 wording, proposed by
  the agent: "what the store actually knows about a place" became "what data the store holds for a place and what
  it doesn't"; the cases are set as a list, and the item that is not a case (when an outside source was last
  checked against its publisher) is its own sentence. Roland: "keep rule 1 as shown". Next: rule 2.
- **Rules page, rule 2 (Losing data) kept** (2026-12-19). Two changes to the 2026-12-09 wording, proposed by the
  agent: the flags a person has put on soundings are added to the records that can't be rebuilt (an automatic
  filter's flags can be, since the filter runs again); data held in memory gets its own sentence ("A builder
  writes its data to disk before it drops that data from memory", the repository's rule for the store packages),
  and "must not delete or overwrite" is limited to the records and tiles. The cases are set as a list. Roland:
  "keep rule 2 as shown". Next: rule 3.
