# World-store redesign: where the discussion stands (written 2026-10-01 15:36 -04:00)

Roland had to shut down before reading the last four replies of this session. Everything
below is what those replies said, so nothing depends on the terminal scrollback.

## Done in this session (nothing else was changed)

- On-hold comments posted on the six issues written against rev 3 (CAMP as a consumer, costmap as a
  consumer, survey explorer as a consumer, simulator replay, deployment document, retire the platform
  rebuild script). Nothing closed.
- Comment on the design-discussion skill issue (rolker/agent_workspace#370) with the four
  shortcomings that generalize: https://github.com/rolker/agent_workspace/issues/370#issuecomment-5938801192
- No commits, no edits to the design document, no change to either pull request.

## 1. Review of the direction note: useful redirect, half carried out

Useful because it is the first revision that removes things, it is tied to Roland's four "what the
store is for" statements, it names a first consumer, and it says what would reverse it.
Weak because "rev 3 is still the model" overstates, the "one index" is undefined, the rebuild-time
gate is unmeasured on the operator machine and the boat, and the parked implementation is treated
as one lump.

## 2. Audit against the earlier settled decisions

Carried and named: the six spine decisions.

Still valid, not named in the note (belong under "What stays"):
- the five correction mechanisms (Roland's first stated purpose)
- cleaning marks keyed to individual soundings (source, receive time, beam); duplicates dropped at build
- trajectory rules: declared attitude convention + geometry revision; gaps never interpolated
- COG tiles; the full polar-capable tile grid document
- store root as a parameter; no backward compatibility (wipe and rebuild)

Changed without the note saying so:
- the GDAL tile index was derived from per-tile catalog entries, which now wait: dropped or waiting?
- revision records were catalog entries too: their format is now undefined
- rev 3 says the entry schema changes only by a spine decision; the note suspends it without one
- "rebuild by site": rev 3 has no site; the register says one collection, never per campaign.
  Site must be defined as a rebuild scope, not a directory (the morning session meant it that way)
- source identity leans on the git-annex key while git-annex waits (plain sha256 would do)
- "what an observation may bake" has no stored subject once observations wait
- the live role (boat builds a draft overnight) is not mentioned

Stranded outside the design branch:
- 172 lines of design-document corrections exist only on the parked implementation branch
  (feature/issue-397): store frame code EPSG:9989 and coordinate vs frame epoch; the uncertainty
  fold rule marked OPEN (the design branch still says "mean and max of the children"); MIN/MEAN in
  the depth sense; native 2-band vs folded 4-band; every entry carries its observation interval or
  the writer refuses; per-tile geometric error. These include Roland's rulings of 09-22 and 09-25.
- code on that branch for things that stay: the four-band overview writer (C++), and by module
  name source identity, store root, layout. The package is Python; the shared tools are C++.
- the 35 prototype scripts (~1,000 lines) in ~/data/world_proto/scripts are in no git repository.
  They are the only running form of the corrections path and the prototype log cites them by number.

## 3. What the morning session's transcript shows

- The deferrals hang on Roland's sentence "I don't think fingerprints would matter if full rebuilds
  were quick", and on an 84-minute figure later shown to be one site, depth + backscatter only.
- Roland explicitly agreed: the explorer loop as first slice, every deferral, the three next steps.
- Not directly confirmed then: the shape (one store library, one reader, pipeline separate, one
  index, rebuild by site). The agent proposed it from line counts.
- Lost between session and note: the loop step "apply corrections and parameters"; "one index WITH
  THE SAME FIELDS" as the catalog entries; the field-reliability item (live coverage and costmap
  reload bugs) which fell out without a decision; the marker "runs end to end on this year's data
  before next season"; the adoption rule (apt on all three hosts, usable from C++, replaces code we
  would maintain).
- "One index" meant the existing survey index (survey_index.db: passes per ~54 m tile, conservative
  footprints from recorded navigation, independent of corrections). It keys bags by path + size +
  mtime, not by content id.

## 4. Roland's two answers (this session)

- The one-reader idea is his: "different readers would all have to chase their own versions of the
  same bugs." How it would work, and whether generalizing has problems, was never fleshed out.
- Order: not sure; leans pyramids first, since the explorer, CAMP and maybe GeoZui need good pyramids.

My position given back: it is two readers (tiles and pyramids; pings from bags). Pyramids first:
his stated priority, the most settled part, a depth writer exists on the parked branch, and it does
not depend on the unmeasured rebuild speed. But pyramids are not what made the lab slow; the box
load is 13 to 15 s, over 90% fixed cost opening bags, which is the ping reader.

## 5. Inventory of the existing readers (read by a Sonnet agent; three claims spot-checked)

Paths relative to layers/main. UMA = core_ws/src/unh_marine_autonomy,
CUBE = sensors_ws/src/cube_bathymetry/cube_bathymetry, MPT = ui_ws/src/marine_perception_tools/src.

Bag readers (C++): CUBE/src/import_bag_main.cpp, batch_regen_main.cpp, bag_to_geotiff.cpp;
UMA/marine_sidescan_mosaic/src/sidescan_mosaic_bag.cpp; UMA/marine_survey_index/src/survey_index_bag_main.cpp;
MPT/sidescan_bag_session.cpp; MPT/mbes_window_reader.cpp. (MPT/bag_loader.cpp reads cameras, not sonar.)
Python: sensors_ws/src/marine_tools/bag_analysis (reader.py, bag_to_xtf.py), garmin_sidescan/tools,
CUBE/scripts/derive_angular_response.py.

Written more than once:
- rolling transform buffer (60 s) + 3 s guard + pending queue: import_bag_main.cpp:2117,
  batch_regen_main.cpp:881, sidescan_mosaic_bag.cpp:155-165, survey_index_bag_main.cpp:738-741
- multi-bag merge in time order: bag_to_geotiff.cpp:144, import_bag_main.cpp:341, batch_regen_main.cpp:200
- transform lookup "at or latest": MPT/tf_lift.hpp:36, CUBE/src/detections_projector.cpp:58, bag_to_xtf.py:193
- sidescan decode: MPT/sidescan_bag_session.cpp:155-214 vs marine_sidescan_mosaic/src/decode.cpp
- multibeam projection: MPT/mbes_geometry.hpp (no uncertainty) vs the cube projector
- tile name parse: marine_bathymetry_store/src/tile_io.cpp:76, marine_sidescan_mosaic/src/bathy_dem.cpp:77,
  MPT/basemap_lod.cpp:154-189, camp raster/gggs_tile_util.h:46, marine_tiled_raster_store coverage_manifest.cpp:102
- level picker: camp raster/lod_level_selector.h:39 and MPT/basemap_lod.cpp:36
- listing tile directories: six places; CAMP also has its own GDAL tile load (gggs_tile.cpp:149)

Readers that disagree on the same data:
- minimum range gate: 0.0 in the cube tools, 0.05 m in the explorer (MPT/mbes_projection.hpp:68)
- detection-quality flag honoured only by the survey index (survey_index_bag_main.cpp:933-950)
- sound-speed fallbacks differ (1500 in the sidescan tools; the explorer drops a ping with speed <= 0)
- frame names: unprefixed in the cube tools, hard-coded bizzy/* in the explorer

No C++ reader applies a time offset or drops duplicate pings. Corrections live only in the
bag-rewriting retrofit scripts (unh_echoboats_project11/bizzyboat_project11/scripts/retrofit_*_bag.py).

Pose is mostly one pattern (sensor in the earth frame per ping, from the bag's transforms); the
outlier is the explorer's sidescan view (5 Hz base_link table, interpolated, 2 s gap rule).
The real split is access: batch tools read straight through; the explorer seeks to a window,
re-opens the bag three or more times per read, and needs cancel flags and worker threads.

Tile side: pixel loading is mostly shared already (costmap and cube priming go through the library,
the explorer uses loadTile). Not shared: directory listing, name parsing, level picking. CAMP reads
with its own GDAL code and QDir scan. The depth library ignores overviews by design, so only CAMP
and the explorer read pyramids. Layer ordering differs per tool on purpose (spine decision 3).

Not verified by the inventory: the Python scripts for offsets/duplicates; the backscatter store's
tile_io body; marine_backscatter, s57_tools, marine_web_view.

What it does to the position: the ping reader generalizes better than feared (decode and pose are
nearly one pattern; access needs two modes); the rules (range gate, flags, sound speed) belong in
one place, which is also where corrections go; the tile side is the smaller job (one listing, one
level picker, CAMP onto the shared loader).

## Open with Roland

Questions:
1. When zoomed out on sidescan, what should a coarse tile show?
2. May the uncertainty band stay empty in the first pyramids, as on the parked branch?

Steps proposed, each needing its own yes, none done:
a. Bring the design-document corrections from the parked branch onto the design branch.
b. Commit the prototype scripts beside the prototype log on the design branch.
c. Add a decision-status table to the direction section (kept / waits / changed / dropped, and
   "Roland agreed" vs "agent proposed"), with one-line rulings on the changed items. No rev 4 yet.
d. Change the note's "first thing to build" to the tile side (pyramids for all gridded types, one
   listing, one level picker) if Roland settles on pyramids first.
e. Shared-library discussion with the parked branch as input; then the explorer loop; then rev 4;
   then close the parked pull request.

## Update 2026-10-02

- Roland: the uncertainty band may stay empty in the first pyramids ("ok for now"). Question 2 answered.
- Step a DONE: the parked branch's design-document and prototype-log corrections are on the design
  branch as commit b28a20d (local, NOT pushed), with a 2026-10-02 change-log entry saying where they came from.
- First build proposed by the agent (Roland has not said yes or no): depth pyramids for one site, read by
  the explorer and CAMP through one shared tile-access piece (listing, name parse, level pick). Bag reader second.
- Still open: question 1 (coarse sidescan tile; can wait while depth goes first), steps b to e.
- Later 2026-10-02: step a commit PUSHED (b28a20d). Step b DONE and pushed (eeb5a69): the 34 prototype scripts
  (not 35) are in docs/world_store_prototype_scripts/ with a README; the log's introduction links them.
  Not copied: ~/data/world_proto/snake (the Snakemake prototype) and the other prototype outputs.
  Next proposed: step c (decision-status table in the direction section). Needs Roland's yes.
- 2026-10-02 afternoon: Roland listed high-level GOALS (verbatim in GOALS_2026-10-02.md, same folder). Goals section
  written into the design document above the direction section, committed on the design branch (LOCAL, not pushed
  yet — ask). Open with him: what makes "live tiles vs shore-rebuilt tiles" more complex than replace-or-beside;
  weight of manual cleaning; the store's role on the boat; whether the agent's grouping under turn-around time is
  right. Next proposed: the capabilities level (each naming its goal), then the pipeline sketch, then step c.
- 2026-10-02 end of goals work: the design document now opens with one line, FOUR goals (Roland's grouping), non-goals,
  "what follows", open questions, "about this document". Roland: "this looks good!". Pushed (head 81e6b1e).
  REPs: don't pursue unless something in the design disagrees with them (REP 156 marine frames is still an open proposal).
  Next proposed: the level under the goals (capabilities, each naming its goal); the pipeline sketch and the
  live-vs-shore tiles question belong there. Then steps c, d, e from above.
- 2026-10-02: "Live tiles and rebuilt tiles" section written into the design document (first detail section against
  the goals), local commit on the design branch, NOT pushed. Next proposed: the pipeline section (bags to tiles,
  where corrections and filters apply, the three export forms), then check the older sections against the goals.

STOP POINT 2026-12-16 (afternoon; Roland shut down the machine he was working from, mid-review). The rewrite
has started: review/design_rewrite/ (README.md, top_page.md). Levels agreed: a top page; one page for the rules
and one per theme; type designs and lower-level documents with their lists. "One page" is a very rough guide
(Roland: "Don't make things more complicated just so you can hit a one page target"). Top page draft is
complete, about 1,500 words. Kept in chat: Purpose; How the parts fit (text). Roland then asked to comment with
the review tool (the workspace's .agent/scripts/review_viewer.py, run in the background on the draft; notes land
in top_page.md.notes.md beside it). His first round was cut short: one note, on the diagram ("Either we create a
cleaner diagram or drop this"), decision "none". The diagram was redrawn; he has not seen the new one. Not yet
reviewed by him: What the store is used for; Rules for every theme; The themes; Decisions that can be revised
(the wording is kept, its place is new); Where the detail is. Next: reopen the review window on
review/design_rewrite/top_page.md when he is back (if no window can open, show the draft with line numbers in
chat and take his comments by line range), work through his notes one per message, then write the rules page
and the theme pages from DECISIONS.md the same way. After that: gather the lower-level lists from the log into
their documents; settle the lower-level questions the Massabesic build needs, depth first; the roadmap and the
first build's issues. First build decided: Massabesic end to end to an exported file ("route 3"). The design
document docs/world_store_design.md is still untouched and is replaced only on his yes.

UPDATE 2026-12-19. The top page (review/design_rewrite/top_page.md) is kept in full, section by section in
chat on 2026-12-17 to 2026-12-19; every decision is in DECISIONS.md under "The rewrite". What worked: one
section or one theme per message, each shown with where its wording came from and the agent's own doubts.
His corrections on the way, which hold for every page still to write: a yes to a fix covers that fix only (he
stops reading at the first problem); full sentences that say what is meant, in his own words where his notes
have them, no rows of short rules; "flag" for soundings, never "mark"; abilities written with "can", and no
operational choice assumed that he hasn't made; no dates, seasons or plans on a design page. Open for the
theme pages: the RTK sentence of 2026-12-15 ("Making the data work together"); the passage on bringing in
outside work ("Room for research"), to be worded with him (seamless components, no judgement on outside code).
New information: several boats working together is a proposal for the 2027 season, a roadmap question.
Next: the rules page (review/design_rewrite/rules_page.md, assembled from the 2026-12-09 wording, one rule per
message), then the six theme pages and the terms page; then the lower-level lists, the Massabesic questions,
the roadmap and the first build's issues, as in the stop point above.

STOP POINT 2026-12-16 (register done). Every group of the needs register is decided: P, R, T1 to T6 and the
three OUT groups (review/needs_register/DECISIONS.md). OUT groups: four rows outside the store placed; his
working rules sent to the workspace's design-discussion skill (rolker/agent_workspace#370, comment of 2026-12-16)
and the four design-specific ones added to the session README; decision records are cut after the design is
implemented, for the decisions that change only by a deliberate decision, and until then the design is what
reviews check against; the field data management design stays in this repository, with each platform's setup in
its own repository; one chart entry moves from the depth design to the charts design; the roadmap list accepted
with four rows dropped. First thing built (Roland: "Let's start with route 3"): Massabesic end to end under the
new design, recordings through the build with corrections to an exported file, depth first, then backscatter,
then sidescan; the export tool is the first client. Next: rewrite the one-page design from DECISIONS.md,
structure (its headings) first, in a draft file in this folder; edits to docs/world_store_design.md need
Roland's own yes. Then gather the lower-level lists from the log into their documents, and settle the
lower-level questions the Massabesic build needs. No build yet: check with the port session before any build
under ~/project11/rolling, and find where the Massabesic bags are.

STOP POINT 2026-12-16 (T groups done). Groups P, R and T1 to T6 closed (review/needs_register/DECISIONS.md).
T6: four topics; T6-11 to the depth design's list, T6-12 to the water-measurements list. Decided with wording:
"Decisions that can be revised" in four sentences (usable now and flexible enough for research; a few things
change only by a deliberate decision; everything else can be revised as we implement and test it, and the
affected products are rebuilt), which replaces the "Governing principle" section, its "invariant" line and the
principle on migration; the store as a lab, in his words with "for marine robotics", with methods reimplemented
inside our own build and a trial being a new definition. Placed without wording: T6-07 (steps of a build that a
trial can replace) to the lower-level list for building and the recording-side list; T6-10 and T6-15 dropped;
T6-14 stays the practice register's own rule; T6-16 to the practice register as a possible paper topic; the
format-comparison experiment and the shoreline from cameras to the roadmap list. Next: the OUT groups
(review/needs_register/group_OUT-work.md, group_OUT-roadmap.md, group_OUT-scope.md; they also hold what the T
groups sent them), structure first; then the one-page design is rewritten from DECISIONS.md (edits to
docs/world_store_design.md need Roland's own yes).

STOP POINT 2026-12-16 (later). Groups P, R, T1, T2, T3a, T3b, T4 and T5 closed
(review/needs_register/DECISIONS.md). T5: six topics, with T5-26 to T5-34 moved to field data management's list
and T5-13 to the lower-level list for live delivery and copying. Decided with wording: tiles copied from another
machine can stand in for data that can't feasibly be present on this machine, and a layer can be built from other
layers alone (a boat's own layer on a reference layer; several boats exchanging layers and each building a
combined layer); data shared by two source layers is counted once; two copies of a tile are compared by their
records, and where each has something the other lacks the tile is rebuilt on a machine that holds both sets of
inputs; a product's record names its sources by content and holds no paths, and how a machine knows where a source
is belongs to field data management. One-way copying is a rule for recordings (field data management), dropped for
store files. Everything else was placed without new wording. Next: T6 (room for research,
review/needs_register/merged_T6.md, 16 rows): topic headings first, then the two conflicts, the agent-only list,
and what earlier groups sent it (the format-comparison experiment of 2026-12-11, T4-147 a shoreline from the
cameras). After T6: the OUT groups (group_OUT-work.md, group_OUT-roadmap.md, group_OUT-scope.md), then the
one-page design is rewritten from DECISIONS.md.

STOP POINT 2026-12-16. Groups P, R, T1, T2, T3a, T3b and T4 (T4a, T4b) closed
(review/needs_register/DECISIONS.md). T4: nine topics in two halves, with 56 rows moved to the depth, charts,
sidescan and backscatter, display and shared reader, navigation data and water-measurements lists. Decided with
wording: tiles stay at the top, stated by what they are for, with the grid and file format moved down a level; RTK
is a detail of the current pipeline, and T4-18 (no tide data in the boat's navigation loop) left the store design;
where a layer combines surveys of different dates a client can find which survey a value came from and when, and
how that is stored is the data type's design; the empty band is the placeholder for a rule not yet agreed; a
client can ask the reader for the values at one point. Everything else was placed without new wording. Sent to T5:
whether the operator's copy learns that coarse tiles are out of date, the central-server part of T4-122, the
two-machine part of feature versions (T4-139). Sent to T6: a shoreline from the cameras (T4-147). Next: T5
(several machines, review/needs_register/merged_T5.md): topic headings first, then conflicts, uncovered field
lessons, dropped-but-supported needs, agent-only list. T5 also holds what earlier groups sent it (T3-174 to
T3-176, how rebuilt products reach a machine without the recordings, R-08, T2-31, where the automatic chain runs).

STOP POINT 2026-12-15. Groups P, R, T1, T2, T3a and T3b closed (review/needs_register/DECISIONS.md). T3b: five
topics (Layers and definitions, How a build runs, Writing tiles, A product's record, Out of date and rebuilding);
a rebuild replaces tiles one at a time, and keeping the old result means building a separate layer; corrections
are applied at build, and a build can store intermediate results where reading the recordings again is too slow
(which ones is decided per data type from measured times); a rebuild can cover part of a layer, down to a handful
of tiles for development and testing; five field lessons, three dropped needs and three agent-only needs placed on
the build, lower-level, depth and sidescan/backscatter lists without new design wording. Moved to T4: whether
sidescan and backscatter need a source per value. Moved to T5: T3-174 to T3-176, and how rebuilt products reach a
machine without the recordings. Next: T4 (making the data work together, review/needs_register/merged_T4.md):
topic headings first, then conflicts, uncovered field lessons, dropped-but-supported needs, agent-only list.

STOP POINT 2026-12-11. Groups P, R, T1, T2 and T3a closed (review/needs_register/DECISIONS.md). T3 split into
T3a Sources (done) and T3b Builds (draft topics 12 to 17 of merged_T3.md: Layers and definitions, How a build runs,
Writing tiles, A product's record, Out of date and rebuilding, Keeping the recordings safe; plus T3-95, T3-97,
T3-121). T3b's open conflicts from merged_T3.md "For Roland": whole-store swap (4), where corrections are applied
(6). Field lessons for T3b: NaN voiding depth (now partly answered by the missing-values decision), region-scoped
rebuild, cube staleness fingerprint, rebuild speed (decided in T2), depth-dependent results without re-reading,
index granularity; dropped-but-supported: "and provably so", per-value source, rebuilds by site. Next: T3b headings.

STOP POINT 2026-12-10 (later). Groups P, R, T1 and T2 closed (review/needs_register/DECISIONS.md). T2: seven
topics; T2-01 to T2-03 settled by P and rule 6; BAG details to the export list; depth processing to the depth list;
cleaning wording (marks kept, hand-cleaning tool a possible client); outlier and automatic-chain needs added (where
it runs, boat or ashore or cloud, to T5); build speed and export testing to the build list; change detection to
T4. Next: T3 (sources and builds, 176 needs): topic headings first.

STOP POINT 2026-12-10. Groups P, R and T1 closed (review/needs_register/DECISIONS.md). T1: live-layer
conditions; costmap current-session depth to the costmap work; seven topics; depth-reading rows (T1-20 to T1-27) to
the depth design's list; T1-35 and T1-34 answered by layering; T1-19 dropped, interim chart rule to the build list;
priors-on-boat need added (flow to T5); data-flowing need added; agent-only list applied. Next: T2 (after a
mission, 58 needs): topic headings first, then conflicts, uncovered field lessons, agent-only list.

STOP POINT 2026-10-02 (Roland shut down mid-walk-through)
Everything is committed and pushed on the design branch (head 045ce13, draft PR 392). The design document opens with
goals (four), what follows, "Live tiles and rebuilt tiles", open questions.
History review done; walking its findings ONE AT A TIME with Roland (he refused a batch edit). Log with his words and
each result: history_review/DISCUSSION_2026-10-02.md. Done: the 5 goal-level findings (none is a goal), 3
contradictions, the RTK tension. Detail 1 of 16 (vertical datum) presented, unanswered. The discussion log ends with a
list of agreed changes NOT yet written into the document — ask before editing.
Always say fixed / started / open for each cited issue. Offered, not accepted yet: a loose-ends list from the review.
Still parked: the pipeline sketch; steps c, d, e; the first-build proposal (depth pyramids + shared tile reader).

## Update 2026-10-05 08:37 -04:00
- Question 1 ANSWERED (Roland): coarse sidescan tiles use a default image zoom-out technique as a placeholder;
  test that and alternatives when sidescan pyramids are implemented. Not yet written into the design document.
- Detail 1 (vertical datum): Roland asked for more context before answering (Monday). Context given in chat:
  what the stores hold today, the seven issues and their states, the RTK frame finding (mru_transform#47 open).
  Noticed: uma#170 is still open but 48.88 m is in use via massabesic_datum_polygons.yaml (echoboats#285) — likely stale-open.
- Detail 1 DONE (placement agreed). Flat map frame: FILED mru_transform#48 (design session first), comment on echoboats#473.
- Detail 2 in progress: consumers own order (agreed); open = is the navigation default a store or consumer concern.
  Agent's answer: the consumer's; the rule set lives in the shared reader, not the store. Awaiting Roland.

## STOP POINT 2026-10-05 14:59 -04:00 (Roland shut down)
OPEN WITH A SIT-REP (Roland's rule 10-05): one-liner -> roadmap progress -> detail context. Then resume.

**Task:** redesign the world store (shared map data the boats and tools build and read), from goals down rather than from rev 3's machinery.

**Roadmap:**
- Goals (4 themes) + "Live tiles and rebuilt tiles": DONE 10-02, in the doc (pushed, head 045ce13, draft PR 392).
- History review: goal-level findings, 3 contradictions, RTK tension DONE 10-02; detail findings 1-7 of 16 DONE 10-05;
  detail 8 PRESENTED, unanswered; details 9-16 then "purposes the goals leave out" still to go.
- Agreed changes NOT yet written into the doc: listed in history_review/DISCUSSION_2026-10-02.md + SIDE_THOUGHTS_QUEUE.md
  ("in agreed list" rows). Roland chose to keep reviewing before writing (10-05).
- Parked: pipeline section; step c decision-status table; first-build choice (depth pyramids + shared tile reader, no answer);
  shared-library discussion -> rev 4 -> close parked implementation PR.

**Resume at detail 8 (live coverage after link drop / restart):** question put to Roland: ONE sync model (a host says what it
has, the other takes what it lacks) with two byte movers (live ROS topics over the bridge; store copies between hosts), or two
models? Agent recommends one; the "what I have" list = per-tile records (detail 4); receiver prunes only what it got from that
sender; tiles shippable in link-sized pieces — those parked. Remaining details 9-16: time-sync faults (eb#338), backscatter
never averaged across passes, resolution follows the data, support data one home per host, whole-area GeoTIFF export,
known-bad bags recorded as excluded, cancellable non-blocking reads, per-band metadata. Pacing: park quickly when non-blocking.

**Done 10-05 outside the doc:** filed mru_transform#48 (flat map frame; design session first) + comment on echoboats#473;
posted design-session trial notes on agent_workspace#370 (follow-up on how it worked: posted at this stop).

## Update 2026-11-24 (resumed on a new machine, in a worktree of this branch)
- This folder is now tracked on the design branch; these files are the record. Paths above that name the old scratch folder
  are historical.
- Roland (2026-11-24): finish the design before building anything. No store builds or imports until then.
- Detail 8 DONE: two sync models, two shared rules (history_review/DISCUSSION_2026-10-02.md, entry of 2026-11-24). Zenoh as a
  standalone transport queued for research.
- Detail 9 DONE (2026-11-24): correction record + build-time clock check inside the store design, live detection outside.
- Detail 10 DONE (2026-11-24): combining passes is stated per data type; Roland raised splitting per-type detail into parts.
- Detail 11 DONE (2026-11-24): three cross-type statements on resolution; formulas left to each type's design.
- Standing yes to push session-record commits (Roland 2026-11-24); design-document edits still need their own yes.
- Detail 12 PARKED (2026-11-24) with two statements (one place under the store root; a build records support-data editions).
- Detail 13 DONE (2026-11-24): two kinds of export named apart; product export is general and not a deliverable.
- Detail 14 DONE (2026-11-24): exclusions as records; a per-recording outcome in every build.
- Detail 15 DONE (2026-11-24): three requirements on the shared reader (cancellable, bounded by the request, off the
  display thread); display of jobs left to each tool.
- Detail 16 DONE (2026-11-24): self-describing bands. ALL 16 DETAIL FINDINGS DONE.
- Left-out purposes DONE (2026-11-24). THE HISTORY REVIEW IS COMPLETE.
- Writing started 2026-11-24: sections 1 (goals wording), 2 (what follows from the goals), 3 (live tiles and
  rebuilt tiles) 4 (new: how tools read the store), 5 (new: writing tiles and building from recordings), 6 (new: moving data
  between machines) and 7 (new: what every gridded type has) WRITTEN. The agreed list is in the document, except marking
  the reference frame (rev 3 section 4) as a working choice. Next (Roland 2026-11-24, "start it"): check the older text
  ("About this document" and below) against the goals, block by block; the list of 15 blocks and progress are at the end of
  history_review/DISCUSSION_2026-10-02.md. Then: pipeline section, parts, shared-library discussion, roadmap, rev 4 and PR 399.
- Check progress 2026-11-24: blocks 1 (About this document), 2 (Direction note), 3 (Purpose), 4 (rev 3 section 1,
  removed) 5 (categories, replaced by "What the store holds") 6 (source identity, now
  "Identifying recordings and other sources") 7 (reference frame, now "The store's frame") and 8 (states, now "Labels
  every product carries", PROVISIONAL: Roland wants to think about the labels more) and 9 (observations, moved to the
  roadmap notes as input for the pipeline section) DONE. The NOAA
  testing-ground purpose is dropped; "established practice as the default" replaces it. Roadmap input now lives in
  docs/world_store_roadmap_notes.md. Next: block 10 (rev 3 section 7, field quantity stores), the longest. Store frame: ITRF2020 at 2020.0 stands as a revisable working choice. The order of
  the seven sections is at the end of history_review/DISCUSSION_2026-10-02.md.
- Background for that step: writing the agreed changes into the design document (one section at a time, each with Roland's yes). The list is
  the "in agreed list" rows of SIDE_THOUGHTS_QUEUE.md plus "Agreed but NOT YET WRITTEN" and the later RESULT lines in
  history_review/DISCUSSION_2026-10-02.md. Still parked after that: the pipeline section; checking rev 3's older sections
  against the goals; the decision-status table; the first-build choice; the shared-library discussion; a roadmap; whether
  to split per-type detail into parts; rev 4; closing the parked implementation PR 399.
- Tooling: workspace issue rolker/agent_workspace#596 (design-discussion stops for a multi-repository project) and a comment on
  rolker/agent_workspace#370 (keep design progress in tracked files, not on GitHub).

## Update 2026-11-30 (session on pickerel)
- Block 10 is taken in five pieces (list in history_review/DISCUSSION_2026-10-02.md). Piece 1 (tiles) DONE and written.
  NEXT: piece 2 (overview bands MIN, MEAN, COUNT, σ and the safety rule on coarse levels), then 3 (σ fold rule), 4 (record
  and views, levels), 5 (water/). Then blocks 11 to 15.
- Piece 2 (overview bands, safety on coarse levels) DONE and written 2026-11-30; rev 3's "safety never decides from a folded
  level" was replaced after Roland's chart-scale case. NEXT: piece 3 (σ fold rule), now tied to planning from coarse levels.
- Piece 3 (σ fold rule) DONE and written 2026-11-30: stays open, with Roland's criterion; research on common practice queued.
  NEXT: piece 4 (record and views, levels), then 5 (water/).
- Piece 4 (record and views, levels) DONE and written 2026-11-30. NEXT: piece 5 (water/), then blocks 11 to 15.
- Piece 5 (water/) DONE and written 2026-11-30. BLOCK 10 DONE; section 7 removed from the design document.
  NEXT: block 11 (rev 3 section 8, features and the shoreline), then 12 (section 9), 13 (Part 2), 14 (Part 3), 15 (Part 4).
  Still provisional: block 8's labels.
- Block 11 in three pieces; piece 1 (feature store, rasterisation) DONE and written 2026-11-30 as the section "Features".
  NEXT: piece 2 (contacts), then 3 (shoreline).
- Block 11 piece 2 (contacts) DONE and written 2026-11-30. NEXT: piece 3 (shoreline), then blocks 12 to 15.
- BLOCK 11 DONE 2026-11-30 (three pieces); section 8 removed from the design document, "Features" is the current section.
  NEXT: block 12 (rev 3 section 9, fingerprints, regenerate, replicas), then 13 (Part 2), 14 (Part 3), 15 (Part 4).
- BLOCK 12 DONE 2026-11-30; Part 1 is gone from the design document. NEXT: block 13 (Part 2, the consumer contract), then
  14 (Part 3, processes), 15 (Part 4, provisional and owed). Then: block 8's labels (provisional), the pipeline section,
  the parts split, the shared-library discussion, the roadmap, rev 4 and PR 399.
- BLOCK 13 DONE 2026-11-30; Part 2 is gone from the design document. NEXT: block 14 (Part 3, processes), then 15 (Part 4).
- BLOCK 14 DONE 2026-11-30; Part 3 is gone from the design document. NEXT: block 15 (Part 4), the last of the check.
- BLOCK 15 DONE 2026-11-30. THE CHECK OF THE OLDER TEXT IS COMPLETE. The design document is current from top to bottom
  (goals to open questions, then "About this document", the direction note's stub and the change log).
  NEXT, not yet chosen by Roland: the labels (provisional); the pipeline section; the parts split; the shared-library
  discussion; the roadmap; rev 4 and PR 399. Research queued in SIDE_THOUGHTS_QUEUE.md.


## STOP POINT 2026-11-30 (Roland out of time)
OPEN WITH A SIT-REP. Roland came back from a break with no recall of the goals; give the four goals in short first.
- The check of the older text is COMPLETE (15 of 15). The design document is current top to bottom (head of that work:
  0b42d15f).
- The pipeline section is NOT next. Roland fears it cannot be defined while parts are research. Agreed instead: (1) a
  picture of how the parts fit; (2) user stories, each walked through the design. Both drafts and the discussion so far
  are in PICTURE_AND_STORIES_2026-11-30.md. Nothing from them is in the design document.
- The picture's question 1 (is a project its own layer) is IN PROGRESS: the agent proposed a layer per DEPLOYMENT (Roland's
  word; not "outing") with a project as a selection of deployments. Not ruled. Open with him: is depth estimated one
  deployment at a time acceptable for live and next-day use, with an all-passes estimate as a separate layer. He needs
  time to dig in. Questions 2 (where labels live) and 3 (recipes stored in the store) not started.
- Roland is thinking about his own user stories.
- When next editing the design document: "an earlier outing's data" becomes "an earlier deployment's data" (not yet done;
  needs his yes with the rest).
- Later 2026-11-30: "outing" to "deployment" edit DONE in the design document (Roland "yes"). Roland gave two user stories
  of his own (verbatim in PICTURE_AND_STORIES_2026-11-30.md): reviewing a target search in 3D shortly after a deployment,
  and a product for someone not versed in ROS. Neither is walked through yet; the agent's first reading of what each
  tests is beside them. Recommended first walk-through: the target-search review.
- Later 2026-11-30: third story from Roland (a lab for moving CCOM research into production pipelines, tested on existing
  data) and a clarification: per-deployment layers are for the operator in the field; at the office, layers of all the
  data are what is generally needed, with per-deployment or per-project layers ad hoc. Verbatim, with the agent's reading
  (not yet confirmed by him), in PICTURE_AND_STORIES_2026-11-30.md.
- Picture question 1 RESULT 2026-11-30 (Roland: "yes, that's the right reading"): field = live sessions then a layer per
  deployment; office = all-data layers, with per-deployment or per-project layers ad hoc; a project is a selection, not a
  standing layer; ad-hoc layers and lab trial layers are one mechanism. NOT in the design document yet. Open: how the
  all-data layer takes in a new deployment. NEXT: question 3 (recipes stored), then 2 (labels), then write the picture in.
- Picture question 3 (recipes stored; a changed recipe a new layer or revised in place) DEFERRED by Roland 2026-11-30, he
  wants to think. Drafts in PICTURE_AND_STORIES_2026-11-30.md. Not blocked by it: question 2 (where the labels live),
  walking the user stories (target-search review first), how the all-data layer takes in a new deployment.

- Unattended work 2026-11-30 (Roland asked what could be done without his attention): READ_THROUGH_2026-11-30.md (21 findings
  from an end-to-end read of the design document, no edits) and STORY_WALK_target_search_DRAFT.md (the target-search story
  walked step by step, four questions for him). Neither discussed with him. Two research passes were started the same day
  (coarse-cell uncertainty practice; Sound Speed Manager and modelled sound speed); see research/ once written.
- Research reports written 2026-11-30, neither read by Roland: research/coarse_cell_uncertainty_2026-11-30.md (no standard
  rule exists for a coarser level's uncertainty; GDAL's documented rules; a recommendation for the mean and for the
  shoalest value) and research/sound_speed_sources_2026-11-30.md (Sound Speed Manager, model accuracy, estimates from
  multibeam data). The second suggests revisiting two phrases written the same day in "What the store holds": "each
  carries its uncertainty", and sound-speed "profiles ... estimated from our own data" (such an estimate is a speed
  against time for a line, not a profile). Zenoh research is still queued and was not started.
- Third research report 2026-11-30, not read by Roland: research/sound_speed_from_sonar_and_models_2026-11-30.md (work since
  2020; a candidate for the ASV-lab thesis he mentioned, Natalie Cook's 2026 defense, TO BE CONFIRMED BY HIM; John Hughes
  Clarke's and students' work on using sonar data; what must be recorded today for each method to be applied later).
  Design consequences listed at its end, none ruled: check the 2026 recordings against the list of what re-ray-tracing
  needs; whether water-column data is recorded is a decision that cannot be made after the fact; forecast fields have to
  be fetched and kept at the time.
- 2026-12-01, Roland's answers: the thesis is confirmed ("2 yes": Natalie Cook's is the one he meant). On picture
  question 3 (a changed recipe is always a new layer, or can be revised in place): "I don't know, we need to discuss the
  pros/cons". The agent laid out the two options and a middle one in the conversation; no ruling yet.
- 2026-12-01: picture question 3 SETTLED in the session record (PICTURE_AND_STORIES_2026-11-30.md, "Question 3 RESULT"):
  recipes revised in place with numbered revisions named in each tile's record; a new layer is a deliberate copy; no
  revisions during a deployment for layers the robot decides from. Not in the design document. Next put to him: how an
  all-data layer takes in a new deployment, then question 2 (where the labels live).
- 2026-12-01: "how an all-data layer takes in a new deployment" SETTLED in the session record (same file): rebuild from
  the recordings is the default; continuing a tile only with the builder's whole working state saved (CUBE context); the
  way a layer takes in new data is part of its recipe. Next: picture question 2 (where the labels live).
- 2026-12-01: the labels section REMOVED from the design document on Roland's yes ("why do we need labels?"); picture
  question 2 closed with it. All three picture questions are answered. Next: propose writing the picture (source,
  records, recipe, layer, reader) into the design document, then walk the target-search story with him.
- 2026-12-01: the picture is IN the design document as the section "How the parts fit"; the word is "definition", not
  "recipe" (Roland's choice). Not ruled: "a live session is a layer", "each chart is a layer", the undefined terms from
  the read-through. Next: walk the target-search story with him (STORY_WALK_target_search_DRAFT.md, four questions).
- 2026-12-01: story walk question 1 DECIDED by Roland: (b), the build writes corrected, positioned soundings as a
  product ("let's go with b"). Wording for the design document proposed, waiting for his yes. Walk questions 2 to 4 open.
- 2026-12-01: soundings as a product is IN the design document. Next in the story walk: question 2 (how short is
  "shortly after a deployment"), then 3 (one pass at a time) and 4 (recording where was searched and nothing found).
- 2026-12-01: review turn-around ("between an hour and same evening") is IN the design document; measuring today's build
  against it is owed once builds are allowed. Next in the story walk: question 3 (one pass at a time), then 4.
- 2026-12-01: "sidescan is kept pass by pass" is IN the design document, with selection by time window. Next in the
  story walk: question 4 (recording where was searched and nothing was found); then the walk's smaller gaps (open-ended
  corrections, step 2; the sidescan layer naming the depth layer it used, step 4).
- 2026-12-01: story walk question 4 (recording where was searched) PARKED on Roland's word, row added to the side-thoughts
  queue. The four questions of the target-search walk are done. Left from that walk: two small gaps (a correction whose
  window is open-ended, step 2; the sidescan layer naming the depth layer it used, step 4), then his other two stories
  (a product for someone not versed in ROS; the lab).
- 2026-12-01: open-ended correction windows are IN the design document. Next: step 4's gap (the sidescan layer names the
  depth layer it used), then his other two stories.
- 2026-12-01: "a tile's record names the other layers it was built with" is IN the design document. The target-search
  walk is finished (its step 13, the identity of a sounding for a mark, was covered by the soundings entries). Next: walk
  his second story (a product for someone not versed in ROS), then the lab story.
- 2026-12-01: second story walked by the agent, draft in STORY_WALK_product_for_non_ROS_DRAFT.md (9 steps, 4 questions);
  question 1 (does an export convert to the frame and vertical reference the person asks for) put to Roland.
- 2026-12-01: "export of a product converts" is IN the design document (entry plus goal 4's sentence reworded). Next in
  the second story's walk: question 2 (who runs the export), then 3 (soundings and features exportable) and 4 (does the
  store remember its exports).
- 2026-12-01: "the reader and the export do not depend on ROS" is IN the design document. Next in the second story's
  walk: question 3 (soundings and features exportable in common formats), then 4 (does the store remember its exports).
- 2026-12-01: the second story's walk is FINISHED (export covers every kind of product, in the design; no list of
  exports, parked). Next: his third story, the lab for moving CCOM research into production.
- 2026-12-01: third story (the lab) walked by the agent, draft in STORY_WALK_lab_DRAFT.md (10 steps, 4 questions, and one
  finding seen on the way: "Adding to a tile without all its earlier inputs" in "Writing tiles" against today's
  "continued only with the whole working state saved"). Question 1 put to Roland.
- 2026-12-01: exact commit and uncommitted changes in a tile's record are IN the design document, with Roland's
  instruction that the store does not restrict what the boat can use in the field. Put to him next: whether the
  morning's "not revised during a deployment" entry conflicts with that instruction. After that: the "Adding to a tile
  without all its earlier inputs" finding, and the lab walk's small gaps (removing a layer; trial layers and sync).
- 2026-12-01: the "not revised during a deployment" entry is REPLACED in the design document (revision allowed, the
  reader says when a layer is mixed). Standing instruction from Roland for this design: do not restrict what the boat
  can use in the field; inform, never block. Next: the "Adding to a tile without all its earlier inputs" finding.
- 2026-12-01: the "continued" entry is REWORDED in the design document (allowed and reported, not forbidden). Left from
  the lab walk: removing a layer; trial layers and store sync. Other entries that block and were not reviewed against
  "inform, never block": "A product that cannot be dated is not written".
- 2026-12-01: "a product that cannot be dated is still written" is IN the design document. The check of blocking rules
  against "inform, never block" is done; data-protecting rules left alone. Left from the lab walk: removing a layer;
  trial layers and store sync. All three of Roland's stories have now been walked.

**STOP POINT 2026-12-01 (afternoon).** All three of Roland's stories are walked and their results are in the design
document: "How the parts fit" (new section; the word is "definition"), soundings stored as a product, sidescan kept pass
by pass, a time target for review (an hour to the same evening), export converts and covers every product, the reader
and export free of ROS, records naming other layers and the exact commit, open-ended corrections, removing and copying
layers. The labels section is gone. Standing instruction: inform, never block; do not restrict what the boat can use in
the field. Not done: the read-through's 21 findings (READ_THROUGH_2026-11-30.md, none ruled; some are now answered by
today's edits and the list needs a pass to say which); the three research reports, unread by him; whether "a live
session is a layer" and "each chart is a layer"; the pipeline section; then the parts split, the shared-library
discussion, the roadmap.
- 2026-12-02: read-through findings 20, 6, 3 (on 2026-12-01), 1 and 2 closed. The chart entry in "Features" is replaced: a
  chart is a depth raster plus features, both converted; a charted range is middle value and half-width, declared as a
  bound (Roland's Massabesic reason is in the change log). This supersedes the 2026-11-30 row "charts as features" in
  the side-thoughts queue as far as depths go. Open read-through findings: 4, 7, 9, 10, 11, 13, 14 (started), 15, 16,
  19, 21. Next: finding 16 (the features list wording) or 10 and 11 (how records and features move between machines).
- 2026-12-02: read-through finding 10 fixed (records about sources move between machines; added, not edited in place).
  Open: 4, 7, 9, 11, 13, 14 (started), 15, 16, 19, 21. Next put to him: 11 (features in sync) with 16 (wording).
- 2026-12-02: read-through findings 11 and 16 fixed. Open: 4, 7, 9, 13, 14 (started), 15, 19, 21.
- 2026-12-02: read-through findings 7, 9 and 4 fixed. Open: 13, 14 (started), 15, 19, 21. NEW TOPIC from Roland:
  "let's also consider how we treat uncertainy as we import older data. Instead of leaving it up to the consumer, we may
  want to adjust the uncertainty of old data." Under discussion; the "too old to trust is the consumer's judgement"
  sentence written the same day will need changing once this is decided.
- 2026-12-02: "uncertainty grows with the age of the data" is IN the design document (computed from the date by the
  reader and by builds that combine ages; measured value kept apart). The rule itself is an open question and a research
  item, not started. Open read-through findings: 13, 14 (started), 15, 19, 21.
- 2026-12-02: read-through findings 14, 19, 21 fixed (new "Terms" section). "Navigation surface" renamed "planning
  depths" on Roland's word after a lookup of the CCOM/NOAA meaning. Open read-through findings: 13 (the survey index) and
  15 (the pipeline section). Roland asked for research into the Navigation Surface's details and what the design may
  have missed ("This aligns with my wish to incorporate CCOM research into project11"); a research agent was started,
  its report goes to research/navigation_surface_ideas_2026-12-02.md.
- 2026-12-02: read-through finding 13 fixed (the index is in the design; Roland: keep items that have a good use). A
  check of the roadmap notes for removed items with a use found three (READ_THROUGH file, last section): the explorer
  loop, per-tile geometric error, a licence on received data. The first put to Roland. Only finding 15 (the pipeline
  section) is left from the read-through. The Navigation Surface research agent is still running.
- 2026-12-02: the Navigation Surface research is back and saved, not read by Roland:
  research/navigation_surface_ideas_2026-12-02.md (the 2002 paper and two follow-ups read in full, HSSD and BAG 1.0 in
  part, the 2003 thesis NOT obtained). Five ideas proposed for adoption, none ruled. Still waiting for his yes or no on
  the explorer-loop entry; then per-tile geometric error and the licence; then finding 15 (the pipeline section).
- 2026-12-02: the explorer loop is back IN the design document ("A definition's settings can be tuned on a small
  area"). Next put to him: per-tile geometric error; then the licence; then finding 15; then the five Navigation Surface
  ideas, largest first (supersede or blend across surveys).
- 2026-12-02: per-tile geometric error is back IN the design document. Next put to him: the licence on received data.
- 2026-12-02: terms of received sources are IN the design document. The three items from the removed-with-a-use check
  are done; the roadmap notes' other sections (categories, source identity, frame, overview bands, fold rule, water,
  features, fingerprints, processes, owed list) were NOT read for that check. Next: read-through finding 15 (the
  pipeline section), then the five Navigation Surface ideas.

**STOP POINT 2026-12-02.** The read-through's 21 findings are all closed (fixed, withdrawn or parked). The promise of a
pipeline section is withdrawn; each type's pipeline belongs to that type's own design. In the design since the last stop
point: "Terms"; "planning depths" for what was "the navigation surface"; charts as a depth raster plus features with a
charted range declared as a bound; uncertainty grows with age, computed from the date; out of date defined; records
about sources move between machines; the index from a place to recordings and passes; the explorer loop; per-tile
geometric error; terms of received sources. Next, in order: the five Navigation Surface ideas from
research/navigation_surface_ideas_2026-12-02.md, largest first (supersede or blend across surveys of different dates);
"a live session is a layer" and "each chart is a layer"; the three sound-speed and coarse-cell research reports, unread
by him; the costmap's reading of the chart raster's uncertainty (read-only check owed); then the parts split, the
shared-library discussion, the roadmap.
- 2026-12-02: Navigation Surface idea 1 is IN the design document (one survey supplies the value by default; earlier data
  can guide a build, Roland's CUBE-priming example). NEW STANDING REQUESTS from Roland: decisions like these stay "open
  for update as we implement and tests these"; and "keep track of when we follow established practice and when we
  deviate from it so we can potentially write up research papers about it later". For the second, the agent created
  docs/world_store_practice_register.md (19 rows, each with how far its source was read). ADD A ROW whenever a decision
  has an established practice to compare with. A pointer to it from the design document is proposed, waiting for his
  yes. Next Navigation Surface ideas: the override with an audit trail; what was searched; horizontal uncertainty in the
  safety rule; "shoalest" as the shoalest estimate.
- 2026-12-02: the design document points to the practice register. A cross-session message from "project11 on deadpool"
  asking for deadpool tasks was answered with "none" by this session; Roland then said it was meant for the port
  session and to disregard it. Next: Navigation Surface idea 2 (a person's override with an audit trail).
- 2026-12-02: Navigation Surface idea 2 is IN the design document (a person's override is a feature with a depth; the
  planning depths honour it). Roland then asked: "speaking of BAGs (bathy, not ros), do we support all the features it
  contains related to the Navigation Surface and following products?" Answered from the research with a table of BAG's
  contents against the design; gaps named. Remaining Navigation Surface ideas: what was searched; horizontal
  uncertainty in the safety rule; "shoalest" as the shoalest estimate.
- 2026-12-02: Roland keeps BAG and S-102 as interoperability only and warned against added complexity ("I don't want to
  support everything at the cost of making the design more complex than it already is"). APPLY THIS: propose an addition
  only where one of the design's own goals needs it. Put to him next, one at a time: "shoalest" at coarse levels is the
  shoalest estimate, not the shoalest raw sounding; then whether horizontal uncertainty belongs in the safety rule or is
  parked.

**STOP POINT 2026-12-02 (later).** Roland asked whether depth-specific answers belong in the high-level design or a
sub-design, then: "start it and move the relevant stuff". Created docs/world_store_bathymetry_design.md and moved the
depth-specific entries there UNEDITED (list in the design document's change log, 2026-12-02), leaving a one-line
statement and pointer for each. THE RULE FROM NOW ON: a sentence that would not be true for sidescan and backscatter
goes to the type's own design, not the high-level document. Edits to the bathymetry design also wait for his yes. Left
in the high-level document on purpose: uncertainty grows with age; sidescan kept pass by pass (no sidescan design yet).
Pending with him: the "shoalest is the shoalest estimate" sentence, now proposed for the bathymetry design; then
whether horizontal uncertainty belongs in the safety rule or is parked. The bathymetry design ends with a list,
"Waiting to be brought in" (roadmap-notes depth material, research findings).
- 2026-12-02: Roland: "the point of the spliting out the sub design is to not need to worry about it now, so write what
  we need to remeber to deal with it when we focus on the bathy design." DO NOT bring bathymetry questions to him until
  he turns to that design. The bathymetry design now ends with "To deal with when this design is worked on" (15 items,
  parked items, sources to obtain); add to that list instead of asking. The "shoalest estimate" sentence was added to
  it on his "Sure". Back to the high-level design: what is left there is whether "a live session is a layer" and "each
  chart is a layer"; then the parts split, the shared-library discussion, the roadmap.
- 2026-12-02: "a live session is a layer" is IN the design document. Next put to him: "each chart is a layer".
- 2026-12-02: "each chart is a layer" NOT ruled: Roland, "I think this belongs into it's own design." Created
  docs/world_store_charts_design.md with the question, its options and nine other chart matters, all undecided; existing
  chart entries not moved. SAME RULE AS BATHYMETRY: do not bring chart questions to him until he turns to that design;
  add to its list. The practice register's header should name this sub-design too. Left at the high level: whether
  sidescan and backscatter get sub-designs now; the parts split; the shared-library discussion; the roadmap.
- 2026-12-02, Roland on how the designs relate: "sidescan and backscatter should have their own design but it doesn't
  need to be done at this instant. I think we already have some of the ideas documented and implemented in various
  places. About sonar data in general, that itself is it's own important topic that should be parallel to the stores
  design. The sub-designs for the various components such as bathy, backscatter, sidescan, etc should be for the how the
  store handles the ideas from the higher level sonar data design I think." So: a SONAR DATA design, parallel to the
  store's design, holds the ideas (how soundings, backscatter and sidescan are made and judged); each store sub-design
  says how the store handles them. Neither the sonar data design nor the sidescan and backscatter sub-designs exist
  yet; not started. Consequence not yet discussed with him: much of the bathymetry design's "to deal with" list
  (uncertainty rules, CUBE priming, sound speed) may belong to the sonar data design rather than to the store.
- 2026-12-02: he asked how big the design document is and to see it in the workspace's review tool. Sizes: current
  sections 579 lines, about 6,400 words, 142 entries; change log and appendices 640 lines. Launched
  agent_workspace/.agent/scripts/review_viewer.py on docs/world_store_design.md, notes in
  ~/agent_workspace/.agent/scratchpad/world_store_review/world_store_design.notes.md (outside the repository).
- 2026-12-02: inventory of existing design documents written while Roland reads the design in the review window:
  EXISTING_DOCS_2026-12-02.md (outlines read, not full texts). Main finds: docs/sonar_processing_chain.md (969 lines) is
  most of a sonar data design already; priming CUBE from an earlier tile is implemented (cube ADR-0008), so the practice
  register's row was corrected; Calder's notes and code are vendored locally; divergences_from_calder.md already tracks
  practice for CUBE; the staleness fingerprint (cube ADR-0003) implements "out of date from the record". The review
  window is still open; read its notes file when it closes.
- 2026-12-02: closed-issues research is back and saved, not read by Roland:
  research/closed_issues_and_the_store_2026-12-02.md. 24 rules that fixes encode and the design does not state or only
  partly states (most serious: pings in and no product out is a failure; a build says whether its guide was applied; a
  list that drives deletion must be complete; a long-running reader learns a tile changed; nothing stored passes
  through the map frame), and 11 scenarios beyond his three stories. Correction made to the charts and bathymetry
  designs: the chart importer stopped clipping by largest scale on 2026-08-22 (s57#49); only its README is stale. None
  of the 24 rules is in the design document; they wait for his review notes first.
- 2026-12-02 12:17: Roland closed the review window. 9 notes, decision "none (notes only)", the last note at line 239,
  so he had read about 240 of the design's 579 lines. His notes are copied verbatim to
  review/REVIEW_NOTES_2026-12-02_round1.md. Line numbers refer to the document at commit 2ab0d56b (the snapshot is
  ~/agent_workspace/.agent/scratchpad/world_store_review/world_store_design.reviewed). Being worked through with him one
  at a time. The 24 rules from the closed-issues research wait until after.
- 2026-12-02: all nine review notes are IN the design document on Roland's "Yes" (change log, "review notes, round 1").
  He clarified note 5: "the ROS bags should carry all the data necessary to export files in formats that a traditional
  hydrographic pipeline can ingest", which he calls slightly upstream of the stores. And: "we need a sub-design for the
  handling of navigation data. My experience with rolker/ice_cube has me want to record raw GPS data from the SBG next
  season so we can post-process it." Created docs/world_store_navigation_data_design.md (a stub like the charts one;
  one dated item: record raw GPS from the SBG before the 2027 season; nine items to deal with). rolker/ice_cube was NOT
  looked at. He has read about 240 of the design's 579 lines; the rest is unreviewed. Sub-designs now: bathymetry,
  charts, navigation data (started); sidescan, backscatter (wanted, not started); a sonar data design parallel to the
  store (wanted; docs/sonar_processing_chain.md in the main tree is most of one).
- 2026-12-02: Roland has no bandwidth to keep reading the design now (about 240 of 579 lines reviewed). He asked for the
  relevant parts of rolker/ice_cube: read from a clone (two how-to pages in full, parts of a third, journal lines; code
  not read) and written into docs/world_store_navigation_data_design.md, "What rolker/ice_cube learned", with a pointer
  as item 16 of the bathymetry design's list. Waiting on him for nothing. Unreviewed by him: lines 240 to 579 of the
  design; the 24 rules and 11 scenarios from the closed-issues research; the Navigation Surface report; the inventory of
  existing documents.
- 2026-12-02: on Roland's request, two issues opened: rolker/unh_echoboats_project11#495 (record raw GPS data from the
  SBG on BizzyBoat; includes the CUAV C-RTK 2HP investigation: UM982 over DroneCAN, no raw data through the flight
  controller, a spare port untested) and rolker/unh_marine_autonomy#444 (how raw GNSS data is carried in bag
  recordings). No earlier issue covered either. Both are pointed to from the navigation data design.

**STOP POINT 2026-12-02 (end of day; Roland: "I'm running out of brain power for today").** Nothing is running. A reply
on improving the workspace's design process was sent to his agent_workspace session on deadpool at his relayed request.

FOR ROLAND WHEN HE RETURNS (say this first, in plain words):
- The four goals: live decisions on the robot (primary); show the operator useful data live and between deployments;
  explore all the data together; keep the data intact and usable beyond the store.
- The high-level design is docs/world_store_design.md, 579 lines of current design. He has reviewed lines 1 to 239 in
  the review window; his nine notes are in. Lines 240 onward are unreviewed.
- Type-specific questions now have homes he does not need to think about yet: bathymetry (started), charts and
  navigation data (lists only). Sidescan, backscatter and a sonar data design parallel to the store are wanted, not
  started.

NEXT, in the order the agent would suggest, none started:
1. Reopen the review window for lines 240 to 579 (it will highlight what changed since his first round).
2. Sort the 24 rules from the closed-issues research by where each belongs, and bring him only the high-level ones.
3. The 11 scenarios from that research, as candidates for more user stories (the multi-day campaign loop first).
4. Then the parts split, the shared-library discussion, the roadmap.
Dated outside this design: record raw GPS from the SBG before the 2027 season (unh_echoboats_project11#495,
unh_marine_autonomy#444).
- 2026-12-02 (after the stop point): Roland asked to go over the scenarios from the fixes. Log of that in
  SCENARIOS_FROM_FIXES_2026-12-02.md. Scenario 1 done: overnight rebuild target IN the design.
- 2026-12-02: created docs/field_data_management_design.md (a stub beside the store's design, not under it) at Roland's
  hint that archived-recording rules may belong to "field data management". Nine items, none decided. Same rule as the
  other stubs: add to its list, do not bring its questions to him until he turns to it. Scenarios 6 (the archive
  moves) and 7 (a borrowed sonar) are filed there as items 8 and 9.
- 2026-12-02: scenarios 2 and 3 done (live delivery entries; "robust to a power cycle" in the design). Roland's
  correction on scenario 3: state the higher-level idea, not implementation rules, in the high-level design. APPLY TO
  EVERY PROPOSAL: one sentence for the idea at the high level; the rules behind it go to a sub-design's list. The two
  entries added for scenario 2 are at rule level and may deserve the same treatment; offered to him.
- 2026-12-02: scenarios 4, 5, 9 and 10 done, each as one sentence at the idea level in the design; scenario 8 filed in
  the charts list. REMINDER, learned again today: an answer from Roland on the substance is not a yes to wording he has
  not seen. Show the sentence, then edit. Left: scenario 11 (a public view of coverage for outreach).

**STOP POINT 2026-12-02 (late).** The pass over the eleven scenarios from past fixes is finished; summary table at the
end of SCENARIOS_FROM_FIXES_2026-12-02.md. New this evening: docs/field_data_management_design.md (a stub beside the
store's design). Two working rules reinforced by Roland today: (1) at the high level state the idea in one sentence and
file the rules behind it in a sub-design's list; (2) show the wording before editing the design, even when he has
answered the substance. Still to do: sort the remaining rules from the closed-issues research by where they belong;
his review of lines 240 onward of the design; then the parts split, the shared library, the roadmap.

**STOP POINT 2026-12-02 (final).** The closed-issues research is fully worked through: eleven scenarios (table in
SCENARIOS_FROM_FIXES_2026-12-02.md) and the 24 rules (sorted; table at the end of the research report). Five high-level
ideas from the rules are IN the design, each as one sentence on his yes: whatever loses data says how much; a tool that
keeps running sees the store change; the same recording is never counted twice; the same inputs give the same product;
an export never claims a finer resolution than the data supports. A summary of the day was sent to his home session on
deadpool at its request. Owed by Roland: review of the design from about line 240 (line numbers have shifted since his
first round; the review window highlights changes). Next after that: the parts split, the shared library, the roadmap.
- 2026-12-02: at Roland's request the agent reviewed the whole design. Pass 1 DONE: details moved unedited to the field
  data management, navigation data, bathymetry and charts designs (commit efc4d42f; the design is 591 lines). Pass 2
  written up, NOT applied: REVIEW_2026-12-02_agent.md (9 wordings that invite a wrong reading, 11 repeated statements,
  7 structure findings, a suggested section order). Proposed to him: four small fixes on his yes, and a tightened copy
  drafted BESIDE the design for him to compare in the review window, the design itself untouched until he says.

**STOP POINT 2026-12-03 (Roland power-cycling the machine).** Since the last stop point: the agent's review of the
design (REVIEW_2026-12-02_agent.md); details moved to the four sub-designs (efc4d42f); four wording fixes on his yes
(84451f8c); a TIGHTENED DRAFT written beside the design for comparison, NOT applied:
review/world_store_design_TIGHTENED_DRAFT.md. Honest result: it is about the same length as the design (593 lines
against 589; 6,537 words against 6,627; 133 entries against 139). The agent's estimate of 480 to 520 lines was wrong.
What it gains is that each idea is stated once and the sections are coherent (table "What this draft changes" at its
end), not fewer words. Next with Roland: compare the two in the review window
(review_viewer.py <draft> --previous docs/world_store_design.md) and decide whether to adopt it, in whole or in part;
then his review of the rest of the design; then the parts split, the shared library, the roadmap.

- 2026-12-08: Roland opened the review window on the tightened draft and closed it with no notes: "We need to
  find a better way for me to digest something this big." New method, which worked: the draft's 14 changes one
  per message (before and after, a few lines; keep, reject or reword), mechanical ones batched. All 14 decided
  (review/TIGHTENED_DRAFT_DECISIONS_2026-12-08.md, db53a679) and applied to docs/world_store_design.md with his
  four fixes (cc10b73f). Unlisted in the draft's table, shown to him: "Writing tiles" folded into "Building";
  "Named uses" moved up after the goals. Not shown separately: "Identifying recordings and other sources" renamed
  "Sources and the records about them" (in the change-log entry).

**STOP POINT 2026-12-08.** Next with Roland, one per message: the four items the draft left open (whether the
store "holds" the recordings; whether the build's index and the reader's index are one thing; which tiles the
boat's list is of; that a project can span several deployments' layers). Then his review of the rest of the
design (a one-page map of sections first, one sentence each, so he picks what to read), then the parts split,
the shared library, the roadmap.

- 2026-12-08 (later): the four open items done, one per message, each wording shown before the edit:
  the store does not hold the recordings (830f0657); two lookups, with a recording's footprint as a record that
  moves with the store (7cd063a5; field data management item 10); the boat's live list is of its live tiles
  (0e813ec5); a project spans several deployments' layers, read by tags (fe842eb0; bathymetry item 19).

**STOP POINT 2026-12-08 (late).** Next: Roland's review of the rest of the design, starting from a one-page map
(one sentence per section saying what it decides; he marks what to open). Then the parts split, the shared
library, the roadmap.

- 2026-12-09: section map written (review/SECTION_MAP_2026-12-08.md, b6e03afc); Roland opened section 6, "How
  tools read the store", one entry per message. Kept: one shared reader, products found by asking, consumer owns
  the order, running tools see changes, bands by meaning, format version, unreadable kept apart from no data.
  Changed: a tool says when a recording is not on this machine; the three kinds of data take earlier live
  sessions into "gathered so far" and drop "ours"; domain access is built on the shared reader and is defined in
  Terms; bounded reads in one sentence. Dropped to the consumers: the shoal rule (stays in the bathymetry design
  as a starting point, settled by testing with planner and costmap; bathymetry item 20, coarse depth as a range)
  and coarse-cell display (queued for the shared library). Terms lists footprints. Queued: the reader's
  languages, a third lookup (source to products), coarse-cell display, the reader's read behaviour.

**STOP POINT 2026-12-09.** Section 6 done. Next: Roland picks the next section from the map (suggested: 7, what
every gridded type has; then 11, open questions, where source tracking is partly answered by the footprint).
Then the parts split, the shared library, the roadmap.

- 2026-12-09 (later): Roland asked where we are in the big picture ("still chewing on too large of a bite"). One-page
  draft (review/ONE_PAGE_DRAFT_2026-12-09.md) -> his notes (review/ONE_PAGE_NOTES_2026-12-09.md): the 14 promises
  read as a grab bag; much approved wording is "clever sounding AI style" hiding his intent; purpose line is his:
  "Provide a common data backbone supporting seafloor mapping with marine robotics." He asked how to make sure months
  of discussion and field attempts are covered -> NEEDS REGISTER (review/needs_register/, README has the method):
  950 raw rows from four source groups; structure agreed by Roland: P, R (rules for every theme), T1 during a
  mission, T2 after a mission, T3 sources and builds, T4 data working together, T5 several machines and links (new),
  T6 room for research (new); OUT-work / OUT-roadmap / OUT-scope outside the design. Merged: P 13, R 18, T1 65,
  T2 58, T3 176, T4 171, T5 37, T6 16 (554 needs); each merged file ends with "For Roland" (conflicts, agent-only
  candidates to drop, field lessons not covered, dropped needs still supported).

**STOP POINT 2026-12-09 (register merged, 83936316).** Next: walk the register with Roland, P then R then T1..T6,
each theme as its topic headings first (structure), then its For Roland items one per message, in plain words.
Sub-design-level rows go to their sub-design lists, not to him. The one-page design is rewritten from the result.

**STOP POINT 2026-12-09 (evening, 5c19faac).** Groups P and R closed; every decision is in
review/needs_register/DECISIONS.md. Plain style from now on (memory plain-technical-prose; agent_workspace#742).
Next: T1, opening with Roland's live-layer conditions (live tiles written and read only by the live process; other
layers fixed during operations, chart updates allowed) and the costmap's source of current-session depth; then T1's
topic headings, conflicts and uncovered field lessons, and its agent-only keep/drop list.
