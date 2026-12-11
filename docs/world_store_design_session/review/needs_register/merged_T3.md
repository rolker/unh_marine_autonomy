# Needs register, group T3 merged: sources and what is built from them

Merged from `group_T3.md` (283 raw rows) on 2026-12-09. One row per distinct need. A rule and
an exception to it are kept as two rows. Superseded or reversed needs keep their own row,
marked `dropped`. Where a note points at another row it names that row's raw ids, for example
"the row with C234".

"In the design now" values: `design` is the body of `world_store_design.md`; `sub-design:`
names one of the bathymetry, charts, navigation data or field data management designs;
`queue` is `SIDE_THOUGHTS_QUEUE.md`; `notes only` is roadmap notes, the prototype log,
registers, research, ADRs or `sonar_processing_chain.md`; `open` is an open question in a
design.

## What the store is built from

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-01 | Sources are ROS bags for collected data and native formats for supporting data (ENCs, datum grids). Be agnostic to the source format where possible, but not at the cost of complicating ROS bag support. | roland | A085 | theme | notes only (one-page notes 2026-12-09); the design names bag files but not the agnostic clause | His words of 2026-12-09, not yet in the design. |
| T3-02 | The store includes the data needed to support collecting and processing data for the stores (charts, datum grids, sound-speed measurements, earlier surveys); that is the line between what goes in and what stays out. Imported material can be both in the store and beside it. | roland; roland-approved | A012, C038 | theme | design (Principles, "Scope") | A012's "S-57 vector data sits beside" was superseded for charts by the row with C234 (a chart is imported as depths and features). |
| T3-03 | The store does not hold the recordings or other source material, because it is not practical to keep all the source bags everywhere. Material as received is never changed and can be on another machine or a shared drive; a machine can hold and use a product whose sources are elsewhere. | roland | A098, C055 | theme | design (What the store holds) | Decided 2026-12-08. |
| T3-04 | Sound speed is a big topic and is named in the store's scope. | roland | A100, C039 | part | design (Principles, "Scope") | No sound-speed sub-design exists yet. |
| T3-05 | The store holds products made from other products, such as a seafloor classification. | roland-approved | C061 | part | design (What the store holds) | belongs in T4? |
| T3-06 | Vendor engineering files (the Kongsberg M3 .all files) are kept beside the sources and indexed so they can be found, but nothing in the store is built from them. QINSy files belong to the traditional processing path. | roland; agent | B101, D020 | part | notes only (prototype log 2026-09-21, roadmap notes) | No current design mentions engineering data. |
| T3-07 | Other raw ping formats (.all, .kmall, .s7k, .xtf) are ingested if those formats ever matter. | agent | D166 | detail | notes only (prior art) | Would follow from the format-agnostic clause (A085). Conflicts with the row with B101 for .all files. |
| T3-08 | Avoid closed formats for intermediate products: the closed format is the problem. | roland | D185 | theme | notes only (prior art, 2026-09-21) | Quote is the agent's report of his view. Implicit in the design (COG, export to common formats), not stated. belongs in R? |
| T3-09 | Non-sonar survey data needs a place. A magnetometer anomaly map, reprocessed with a signal gate and per-line levelling, is a product built from recordings; lidar bathymetry and ROV or camera imagery are each checked against the store's categories. | field; agent | B194, D240 | sub-design | notes only | Field: 2026-09-02 magnetometer v1 map contaminated by out-of-lock samples. No magnetometer, lidar, ROV or camera in any current design. Would need a sub-design for non-sonar sensors. |
| T3-10 | Information in the recordings is reachable through an index, without storing per-ping data in the store. | roland-approved | B204 | part | design (Building: footprint record and the two lookups) | Form changed by the 2026-12-08 decision that the store does not hold the recordings. |
| T3-11 | The index from a place to recordings is fine enough that loading a box reads only the pings near the box: the tile-level index read 4,714 pings to fill a box holding a fraction of that. | field | B056 | detail | design (place-to-recordings lookup); granularity not stated | Timing 2026-10-01, box C. |

## Recordings stay as recorded

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-12 | The raw recording files are never rewritten, not even to fix a writer bug. Corrections to field-gathered data are applied in a structured, predictable way: kept apart from the recordings and applied when products are built. The corrections fall out of the goal to never rewrite the raw files. | roland; field; roland-approved | A082, C018, D001, B075, B080, D037 | theme | design (goal 4; Sources, "Corrections are records, applied at build") | His first stated purpose (2026-10-01). Field: the 2026-07-02 in-place rewrites of the June M3 bags duplicated nearly every detection and left no originals; eb#342 and eb#307 were fixed by rewriting bags. Prototype: the correction path reproduced the retrofit's tiles exactly (43,217 of 43,217 cells) and applied the 13.5 cm offset without touching the bag. B075's writer-fix half is also the row with C259. |
| T3-13 | Consider setting a bag file read-only once it is written, before it leaves the boat. | roland | A083 | detail | notes only (GOALS 2026-10-02) | The agent added a checksum at close. Not implemented, not filed. belongs in T5 (field data management)? |
| T3-14 | Tools that edit files in place (`mcap add`) are not used on sources; `mcap doctor`/`recover` is the accepted repair. | agent | D152 | detail | notes only (prior art) | |
| T3-15 | The bag-retrofit tool that rewrites bags in place is retired, not updated. | roland | A084, D234 | detail | notes only (session README 2026-09-18) | Never filed as an issue; the tool still rewrites in place by default. FDM item 7 touches it. |
| T3-16 | Recovering the M3 originals replaced by the 2026-07-02 rewrites is deferred ("Not now"). | roland | D235 | detail | notes only (session README 2026-09-18) | |
| T3-17 | For the 2026 bags already rewritten in place, decide which copy counts as received, and make sure a correction is not applied again to a bag that already carries the fix. Such bags carry a note ("rewritten 07-02, original not retained"). | field | B078, C265 | sub-design | sub-design: field data management (item 7, open) | eb#342, eb#307 retrofits in place by default; an interrupted retrofit on gabby left the 06-24 bag half fixed. |
| T3-18 | Recordings whose message layout went stale are fixed by a one-off offline step, not by compatibility code kept in the pipeline; older message versions stay migratable. | field | B213 | sub-design | notes only (sonar_processing_chain.md) | eb#489, cube#158. Conflicts with the never-rewrite row (A082) unless the step writes new bags and keeps the originals, or is done as a decode revision. Sonar data design. |

## Corrections and exclusions

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-19 | A correction is a record applied at build: it names what it corrects, over which recordings or time window, and why (a sensor clock offset, the real frame of a position source, a value the recorder missed). | roland-approved | C086 | part | design (Sources) | The goal behind it is Roland's (the row with A082). |
| T3-20 | A fault found weeks later (a 6 s clock error, a wrong mount offset, a 23 dB gain step) is fixed by declaring it once; the store says which products it affects and rebuilds those and nothing else. | field | A090, B065, C088 | part | design (Sources); queue (a source-to-products lookup, 2026-12-09) | eb#342, eb#307, cube#176, all fixed in 2026 by rewriting bags. Roland: "yes" (scenario 4). |
| T3-21 | A correction's time window can be left open at its end, so a known defect is corrected in each new recording until a record of the fix closes it, without anyone extending it by hand. | roland-approved | A089, C087 | part | design (Sources) | |
| T3-22 | A correction for a recorder defect covers the recordings made before the fix and nothing after; once the fix is in, the data stands on its own. | roland | A088, C258 | part | sub-design: field data management (moved entry) | Fits the open window above: the fix closes it. |
| T3-23 | A recorder or bag-writer fix is not finished until a correction record exists for the recordings made before it. | field; roland-approved | C259, D021 | part | sub-design: field data management (moved entry) | Field: the 2026-07-02 rewrites. |
| T3-24 | Corrections are derived rules where possible, so applying one twice does nothing: a constant "-6 s" record would double-apply to a bag already retrofitted, while the derived rule measured 0 on it. | field | B079 | detail | notes only (prototype log, component 7) | Roland preferred derived rules (component 7 KEEP). Bears on the rewritten-bags row (B078). |
| T3-25 | The season's defects sort into kinds handled differently: reader bugs by rebuilding with the code version recorded; mounting geometry as dated platform-description revisions; datum per recording; automatic gates as marks; correction records proper (per-recording facts, decode revisions keyed by producer and version). Lost data is a note on the source, not a correction. | roland-approved | B082 | part | notes only (prototype log 2026-09-18) | Roland: "sounds good". The 46-row season list behind it is unreviewed by him. |
| T3-26 | A schema for correction records and their home is owed. MB-System's .par keywords are the baseline; the cases with no keyword (frame relabel, frame declaration) justify our own. | agent | D143 | detail | notes only (register Q2, prior art) | |
| T3-27 | Excluding a recording is a record: the recording, the reason and who decided, possibly for one data type only. Truncated or unreadable recordings are marked in the sources catalog. | field; roland-approved | A092, B062, C089 | part | design (Sources) | From the hand-kept skip list (eb#367, eb#382). A092's second half (an outcome per recording) is in the build report row (C109). |
| T3-28 | Withdrawing a source: inside the store it is an exclusion record and a rebuild; an exported copy carries its build record, and the store does not track who received it. Withdrawal from an issued product is open, shared with NBS. | agent | D090 | part | design (exclusion record); notes only (exported copies) | |

## Tags and projects

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-29 | Recordings carry free-form, optional tags that can be edited later (Summer Hydro, turret search, M3 testing), because one season mixes a class, extra outings and a search mission. A campaign or project is a selection by tag, not a label fixed at recording time. | roland | A093, C090 | part | design (Sources) | |
| T3-30 | A project can span several deployments; what it has collected so far is read across those deployments' layers by its tags, with no standing layer of its own. | roland-approved | A094, C091 | part | design (Sources) | Roland's need: "sometimes we may need to just extend a previous project's coverage". Not chosen: a campaign layer in the field; revisit if reading across layers is too slow on the boat. belongs in T4? |
| T3-31 | What a store holds is known per recording and per tile, not from a store-level label: one store's survey label was overwritten when a second campaign was added, and once everything is in one store the source behind a value (platform, sensor, frequency, campaign) matters. | field | B177, B047 | part | design (per-tile record of what built it); the source behind a single value is not stated | mpt#36, uma#366. Per-cell source was built (uma#178) and then dropped (uma#248). belongs in T4? |

## Source identity and tracking

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-32 | A source is identified by its content, never by its name, path, size, file date or a label: two copies on different machines are the same source, and a rewritten bag is a different source. Today's survey index (path, size, modification time) has to move to this. | field; roland-approved | B076, C079, D027 | theme | design (Sources); sub-design: field data management (item 10) | Roland decided spine decision 1 (2026-09-21). Field: the 07-02 rewrites were invisible under the same name; uma#375 mtime always 0 so stale bags were never re-indexed; mpt#53 size-only cache (open). |
| T3-33 | What helps find a recording (platform, recorder, start time, producer versions) is for looking it up, not its identity. | roland-approved; agent | C080, D024 | detail | design (Sources) | |
| T3-34 | Reprocessing never changes a source's identity; it changes the record of what was built from it. | roland-approved; agent | C081, D025 | detail | design (Sources) | |
| T3-35 | The exact form of a source's identity is not set in stone; lean to a plain sha256 rather than the git-annex key. | roland | A096, C187, D023 | detail | open (design, Open questions) | |
| T3-36 | A recording's identity covers its data files and their names but not the regenerated metadata.yaml, since a reindex is a legitimate repair that changes only that file. A recording has no identity until it is closed; a repaired file is a new source with a note on where it came from. Bag identity is re-keyed before any correction record is written, because cube ADR-0003 hashes metadata.yaml. | field | B077, D022 | detail | open (the design's open question points to the roadmap notes; these points are only there) | Prototype 2026-09-21: `ros2 bag reindex` left every .mcap byte-identical. |
| T3-37 | Source tracking: before a rebuild, check that the sources are present and say what is missing; sync when the receiver lacks sources; keep locations like git remotes (the identity fixed, the location per host, a shared list plus per-host paths). There is probably an existing solution. | roland | A095 | part | queue (does not block; git-annex "maybe") | belongs in T5? |
| T3-38 | A missing source is reported, not treated as a failure: products made on the boat or copied there may not be rebuildable there, and they stay usable. | roland | C083 | part | design (Sources) | Qualifies the rebuildability row (A119). |
| T3-39 | The store holds the records that change how source material is read (corrections, exclusions, tags, footprints), and they move between machines with the store as tiles do. | roland-approved | C056 | part | design (What the store holds; Moving data) | belongs in T5? |

## Support data from outside

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-40 | Outside public sources (datum grids, ENCs) may need to be copied locally; automatic retrieval is already partly implemented. | roland | A099, C084 | part | design (Sources) | |
| T3-41 | Support data (datum grids, the chart corpus, S-102 products, user datum polygons) has one known place under the store root, the same on every host, kept current by an updater on each host; a build records which edition of each item it used. | field; roland-approved | A121, B131 | part | design (the edition is in the product's record); queue (one known place, parked); keeping it current per host is not stated | Field: uma#288, uma#310 store root moved across three hosts; on gabby the prior was found only in a legacy directory. |
| T3-42 | The store's location is a setting, never written into code, so a test or a simulator uses its own. | agent | D019 | detail | design (What the store holds) | Also owed: the store root parameter in every tool. belongs in T4? |
| T3-43 | Material fetched from outside is checked before it is kept (checksums, nonzero cells, plausible depths), and the updater reports the chart layer's age and health so repeated failures are loud. | field | B127, C245 | part | sub-design: charts (item 13) | camp#177: a server error was cached as a tile and stayed; uma#356: a failed fetch left last run's tile, called current. |
| T3-44 | Forecast fields for the survey period have a short shelf life, so they are fetched and kept as sources at the time; nobody fetches them yet. | agent | D230 | part | design (forecasts are named as sources); who fetches them and when is notes only | |
| T3-45 | A source received from outside says the terms (licence) it came under, or that they are unknown, and an export lists them. | roland-approved | A122, C085 | part | design (Sources; Export) | |
| T3-46 | Received data is taken from its originator, not from a distributor that may have changed it without saying so. | agent | D188 | part | notes only (prior art) | The licence part is the row above. |
| T3-47 | A datum model is a source like any other, identified by content and edition; user-defined datums (as at Lake Massabesic) are kept as sources. The existing marine_vertical_datum already handles VDatum grids and user-defined datums. | roland; roland-approved | C176, D241 | part | design (Export) | Which datum models are held, for which waters, is not decided. |
| T3-48 | An import uses the datum its source declares, never a site constant left in a script. | field | B123 | part | design (The store's frame: every source declares its frame) | 2026-08-26: the lake's 48.88 m offset was applied to an already-ellipsoidal Shoals chart, about 130 m too high. |

## What a recording must carry

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-49 | The ROS bags include all the data needed to process them (datum information, sonar settings, vessel configuration, other metadata), so in post-processing nobody has to supply anything extra to produce store products or to export the formats a traditional hydrographic pipeline ingests. What a recording lacks is supplied as a record kept with the corrections. | roland; field | A086, C082, B086 | theme | design (Sources); sub-design: field data management (item 6) | Roland calls this "slightly upstream of the stores". Field: offline tools ran with zero lever arms and generic error terms (uma#385, cube#145 open); seven times in 2026 something needed was not recorded (eb#375 and others). |
| T3-50 | Moving to a new site should work seamlessly: what is known about a place (charts, datum, earlier surveys, where the land is) is data in the store with one home, so changing site changes no settings or code; a place the store knows nothing about says so. | roland | A087, B130 | theme | design (Principles) | The sentence is the agent's; Roland said yes and added his own words, later called the wording "clever sounding AI style" and restated it as the row above (A086). belongs in R or T4? |
| T3-51 | The topics a system actually uses are recorded, raw sensor output included, so a recording can be reprocessed and faults diagnosed. | field | B087 | sub-design | sub-design: field data management (item 6, in general terms) | eb#112: the fused position stream was not recorded; eb#396: raw AML sentences added to diagnose marine_tools#90. |
| T3-52 | A recording says which producer and driver software wrote it, with versions. For the 2026 recordings this is supplied as a record, inferred from dates and the deployment log. | field; roland-approved | B084, C260, D026 | part | sub-design: field data management (moved entry) | The inference from dates and logs is notes only. |
| T3-53 | Recordings are stamped at record time with platform, mounting revision, position source and datum frame (rosbag2 custom data), rather than these being supplied afterwards. | agent | D151 | part | notes only (prior art) | |
| T3-54 | A recording says which store build was in force when it was made. | agent | B085 | part | notes only | From the Autoware section of the prior art. |
| T3-55 | Recordings carry what re-ray-tracing needs: two-way travel time per beam; steering angles and the surface sound speed used to form them; transmit sector per beam; full-rate attitude and heave; the surface sound-speed series; mount angles and stabilisation settings; every cast logged apart from line files. The 2026 recordings are checked against this list. | agent | D165 | sub-design | notes only (research); the design and FDM state the principle only | Follows from the row with A086. |
| T3-56 | Whether water-column data is recorded is decided before the fact: methods that need it (imaging the thermocline) cannot be applied to a deployment that did not record it, and it costs disk on the boat. A recorded single-beam echogram may be a cheap middle way. | agent | C201, D229 | part | notes only (research; lab story) | The design names midwater targets only as a future case. |
| T3-57 | When an instrument is borrowed and returned, products still come out right afterwards without it. | field | B100 | sub-design | sub-design: field data management (item 9) | eb#482: survey time outranked fixes on a borrowed sonar. belongs in T5? |

## Sonar recordings and soundings

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-58 | Each sensor is recorded at the earliest point in the chain it can be, never only as a derived point cloud, so a change to the derived format leaves recordings untouched. | field | B211 | sub-design | notes only (sonar_processing_chain.md) | M3 recorded as detections plus SonarInfo survived a cloud contract change; DeltaT bags hold only the cloud. Sonar data design. |
| T3-59 | Recordings hold the latched sensor-description message next to the raw stream (settings, what intensity values mean, which corrections are already applied). Unknown is the honest default (NaN where a float is unknown), and data already received (pulse length) is not thrown away. | field | B212 | sub-design | notes only (ADR-0009, proposed) | Sonar data design. |
| T3-60 | The recording carries full per-ping sensor metadata (sample rate, range scale, beamwidths, frequency, pulse length, calibration curves) so export and reprocessing are exact. | field | B088 | sub-design | notes only | mt#58, mt#41 (sample0 hard-coded 0), eb#254 (frequency 0.0). Sonar data design. |
| T3-61 | A driver records what the sensor reported, flagging invalid beams rather than dropping them, so a later reprocess can decide differently. | field | B089 | sub-design | notes only | mt#83 / marine_tools PR#86; CUBE still does not read the flag. Sonar data design. |
| T3-62 | Units, statistical meaning (variance or standard deviation) and conventions (full or half beamwidth, which angle a correction curve was built against) are declared for what comes out of recordings, not only for tile bands. | field | B090, B217, B220 | sub-design | queue (sonar data item, B090); notes only | cube#147, #144 (57x angular sigma), #149; DeltaT wrote standard deviations into variance fields (cube#158 open); rviz_sonar_image#9 draws fans twice as wide (open). |
| T3-63 | Missing-value markers are declared and kept: a frequency or sound speed of 0 means unavailable, an intensity of NaN means not reported. | agent | B219 | sub-design | notes only (sonar_processing_chain.md) | A sound speed of 0 projects every beam to the origin. |
| T3-64 | Nothing is defaulted on ingest: data without its required quality fields is rejected and counted, never guessed. | agent | B216 | sub-design | notes only (sonar_processing_chain.md) | Tension with the row with B212 ("unknown is the honest default") and with B061 (a NaN in one term must not void the depth). |
| T3-65 | A missing device constant (a beamwidth) belongs in configuration read by the stage that needs it, not filled in by a per-ping node that hides where it came from. | agent | B221 | sub-design | notes only | marine_tools#82 device table unpublished. |
| T3-66 | Internal interfaces use ROS units (radians, metres, z up); user-facing configuration uses the field's usual units; an external format keeps its convention only inside the code that reads it. | roland-approved | B218 | sub-design | notes only (sonar_processing_chain.md; #381 pending) | "Operator direction, 2026-09-11"; the operator is likely Roland. |
| T3-67 | Recordings contain the transforms that place data on the earth at each ping time; a ping without them is dropped; exact-time or latest-transform lookup is an explicit setting, the same live and offline. | field | B230 | sub-design | notes only | cube#146: five copies of the same calculation, "each difference has already produced a defect"; cube#63 drops on exact-time lookup. |
| T3-68 | Soundings carry intensity, beam angle and slant range when a backscatter product is wanted, besides depth and both variances; sidescan recordings include a timestamped nadir altitude. | agent | B233 | sub-design | notes only | The DeltaT cloud lacks beam angle. |
| T3-69 | Recordings keep element-level or beam-sample data where available, so our own beamforming or bottom detection can be tried later. | roland-approved | B234 | sub-design | notes only | The link to recording is the helper's inference. belongs in T6? |
| T3-70 | Older recordings may hold message types the current code neither writes nor reads (AcousticSlice, AcousticLayer). | agent | B236 | sub-design | notes only | Weak: the source only says nothing uses them now. |
| T3-71 | Sidescan samples are kept as recorded with per-ping sample rate, first sample and sample count, since these change with range scale; range and position are worked out at build from measured sound speed and pose, not from what the driver baked in. | field; agent | B112, D041 | sub-design | notes only (prototype log; roadmap notes) | The driver's 1500 m/s placeholder would misplace the outer sample by up to 0.36 m; marine_tools PR#43. No sidescan design exists. |
| T3-72 | Sound speed comes from the water measurements, never from a value a driver reports. | field | D039 | part | notes only (roadmap notes) | The sidescan driver reports a placeholder 1500 m/s. The bathymetry design says a sounding's record names the sound speed used. |
| T3-73 | A sounding is identified by the recording and ping it came from (its source, raw receive time and beam; the raw time stays raw, never the corrected stamp), so corrections and marks can point at it, duplicates can be found, and soundings can be joined to other records. Exact duplicates are dropped at build. A sounding carries its uncertainty. | field; roland-approved; agent | B073, B074, D038, C204 | sub-design | sub-design: bathymetry (a sounding names its recording and ping); raw receive time, beam and dropping duplicates are notes only | 2026-07-02 rewrites held nearly every detection twice; mt#94 (parked): duplicates found only by identical receive times, no ping-for-ping join to QINSy. mt#94 says receive-time identity breaks under clock skew; the raw receive time is not changed by the skew. |
| T3-74 | Cleaning marks stay relevant for automatic filters and also support marks from a person (manual cleaning). Marks are kept per sounding so they survive a re-link: area marks applied by position picked only 71% of the person's soundings after a 1.1 m shift. | roland; field | A053, B072 | part | design (Not goals: automatic marks are part of the design, a person's mark can be recorded); sub-design: bathymetry (a mark refers to a sounding by its name) | Prototype 2026-09-18, 8.6 M soundings; a node-level tracking list went stale on 47 of 47 cells. |
| T3-75 | A cleaning mark records the original value, a reason, the reviewer and the date (BAG tracking list, MB-System edit ledger), so a cleaned product round-trips to BAG. | agent | D144 | detail | notes only (prior art) | Roland keeps BAG as interoperability only (queue, 2026-12-02). |
| T3-76 | The build writes its corrected, positioned soundings as a stored product, in tiles on the same grid as everything else; depth surfaces are built from them and a tool shows them as a point cloud, so points and surface agree. | roland-approved | A123, C058 | sub-design | design (What the store holds); sub-design: bathymetry (Soundings) | Roland: "let's go with b" (the agent's option). Field reason: in October a box of pings took 13 to 15 s, over 90% opening bags. |
| T3-77 | The recordings stay the authority over stored soundings: soundings can always be rebuilt, and when a correction changes, the affected recordings' soundings are rewritten and then the surfaces built from them. | roland-approved | C205 | sub-design | sub-design: bathymetry (Soundings) | |
| T3-78 | A sounding's record says which corrections, position and sound speed it was made with, like a tile's. | roland-approved | C206 | sub-design | sub-design: bathymetry (Soundings) | |
| T3-79 | What stored soundings cost in disk and build time, and their file format. | roland-approved | C218 | sub-design | open (bathymetry item 9) | Not measured. |
| T3-80 | Whether every rejected sounding is kept with a mark (decided only for soundings rejected against a guide). | agent | C224 | sub-design | open (bathymetry item 7) | |
| T3-81 | Whether a sounding carries its backscatter value. | agent | C225 | sub-design | open (bathymetry item 8) | Not asked for. |
| T3-82 | Where stored per-ping data exists, it follows Kluster's variable names, sensor-frame-first layering and stage attributes, so a hydrographer who knows Kluster reads it without a glossary. | agent | D043 | detail | notes only (roadmap notes, prior art) | Stored observations are set aside (the row with D017). |

## Navigation data

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-83 | Record raw GPS data from the SBG before the 2027 season so positions can be post-processed (the lesson of rolker/ice_cube); this has to happen at recording time. Also record the base station's or network's data needed to process it. This needs a navigation data sub-design. | roland; field; agent | A102, C247, D162 | sub-design | sub-design: navigation data (Needed before 2027) | eb#495, uma#444. ice_cube: a position log without raw data cannot be reprocessed. The base-station part is the agent's reading. |
| T3-84 | Decide how raw GNSS data is carried in a bag. | agent | C248 | detail | sub-design: navigation data (uma#444) | Filed by the agent; no ruling. |
| T3-85 | Check whether the second receiver (CUAV C-RTK 2HP, Unicore UM982 over DroneCAN) can output raw observations from one of its own ports, since ArduPilot's raw logging does not cover it. | agent | C249 | detail | sub-design: navigation data (Needed before 2027) | |
| T3-86 | Raw GNSS data is logged at the receiver or over a link that does not drop data; raw logs are never changed and always hold the antenna's position. | field | C252 | sub-design | sub-design: navigation data (What ice_cube learned; not decided) | ice_cube: Bluetooth lost 0.8% of positions but about 11% of raw epochs. |
| T3-87 | Record with every position its fix state, the age of its corrections and which correction source it used, since the receiver's reported sigma is not the position's uncertainty; positions in the first minutes after a re-fix are suspect. | field | C253 | sub-design | sub-design: navigation data (What ice_cube learned; not decided) | ice_cube: height drifted 8.4 cm in 10 min while reporting about 1 cm. |
| T3-88 | What a post-processed trajectory is in the store's terms (source, correction record or product), how a build chooses between recorded and post-processed positions, and how tiles built from each are told apart. | agent | C255 | sub-design | open (navigation data item 1) | |
| T3-89 | A trajectory declares its frame, height, attitude convention (ENU or NED) and the platform-geometry revision it was built with; without these it is not a valid input for re-linking. | field | B107 | sub-design | sub-design: navigation data (item 4, the frame only) | Prototype heading check: FCU minus SBG heading median -117 deg; SBG quaternion NED before 06-27; SBG mounting (eb#155) never applied. |
| T3-90 | The frame an RTK position is really in is worked out from what the bag recorded (the base station position in the correction stream) plus one curated table of casters and their frames, since the stream itself never states the frame. | field | B083 | sub-design | design (every source declares the frame it is actually in; example "the frame a position source was really in"); sub-design: navigation data (item 4); the caster table is notes only | Prototype 2026-09-18: RTCM 1005/1006 decoded in 142 bags, ITRF-year field 0 in all; an 18-day wrong-caster episode 509 km away. |
| T3-91 | Which navigation source was primary over which time is a declared interval record when the recording cannot show it. | field | B109 | sub-design | notes only (prototype log) | SBG primary 06-27 to 06-29 then FCU; active_sensor recorded only from 08-20; PR#463 contradicts PR#341. |
| T3-92 | Known errors in the 2026 recorded positions are corrected by per-interval records applied at build: RTK positions in NAD83(2011) labelled WGS84 (+1.19 m in height); a +0.626 m geoid round-trip bias before 2026-08-21; an EKF-origin height 12 to 13 m off from 04-28 to 05-19; velocity in the wrong frame before 04-22; a sea-surface estimate low by the waterline offset. | field | B110, D031 | sub-design | design (the mechanism: corrections are records); the specific corrections owed are notes only | The store's Massabesic tiles carry the +0.626 m bias. |
| T3-93 | The EGM96 correction rule derived in the prototype is wrong (it measured the antenna lever arm) and must be redone with echo_helm's GPSRAW method. | field | D032 | detail | notes only (roadmap notes; session README) | Never filed as an issue. |
| T3-94 | The transducer's draft and every sensor mount are recorded or supplied as geometry revisions; corrections are owed for the sidescan mount and the transducer draft, neither of which is in the 2026 bags. | field | B111, D117 | sub-design | notes only; the design has the general "a value the recorder did not capture" | The draft was assumed at 0.3 m. |
| T3-95 | A build compares sensor clocks against each other and flags a recording outside a threshold; a clock fault is fixed by a correction record applied at build, never by rewriting a bag; live detection stays outside the store. Measured latency per motion sensor also needs a home. | field | A091, B092, C250 | part | sub-design: navigation data (moved entry; item 6); queue (time offsets) | eb#338: M3 stamps +6.03 s for days, about 9 m smear, found only by offline forensics. Roland: "yes, that split is right". belongs in T2 (quality assessment)? |
| T3-96 | A clock correction can be a rule per message, not only a constant offset over a window: the sonar clock jumped in whole seconds inside one bag, and a windowed correction undershot on a sparse, drifting stream. | field | B081 | sub-design | open (navigation data item 6) | eb#342, eb#367. The design's example assumes a constant offset over a window. |
| T3-97 | A rebuild is as complete as the recording allows: a ping with no usable position is left out and counted with the reason, never interpolated across a gap; the reader looks across the boundary into the previous bag for position and pose so a ping at the start of a bag is not lost. A few dropped pings are acceptable if recovering them is not practical. | roland; field; roland-approved | A103, B108, C124 | part | sub-design: navigation data (moved entry) | Prototype: 7,648 pings (12.2%) in a 120 s gap had no pose. Exception to the general rule that every ping that could be positioned is used. |
| T3-98 | Position tracks keep gaps as gaps, never interpolated across more than 2 s ("a lunch stop is a gap"); SBET-shaped columns with per-epoch uncertainty; SBET as an export readable by Qimera and POSPac. | agent | D164 | sub-design | notes only (roadmap notes, prior art, register Q3) | Stored tracks are set aside (the row with D017). |
| T3-99 | A fused position track from two GNSS/IMU sources plus post-processed positions, with uncertainty per epoch. | agent | D163 | sub-design | notes only (prior art) | The navigation design notes the second receiver cannot supply raw data. |
| T3-100 | Stored trajectories and sensor observations stay set aside; revisit if rebuilds prove too slow or post-processing needs a stored trajectory. | roland; roland-approved | A107, C251, D017 | sub-design | sub-design: navigation data (moved; item 3, open) | Finished soundings are stored (the row with C058). |

## Water measurements

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-101 | Water measurements are a named type with the same rules as the others. | roland-approved | D238 | part | design (What the store holds) | Register Q7 decided. |
| T3-102 | Support sound speed modelled from our own multibeam data or taken from forecast models, as well as measured, following recent work (an ASV-lab master's thesis; John Hughes Clarke on using MBES data). Each profile and water level says how it was obtained (cast, surface sensor, climatology, model, estimated from our data) and carries its uncertainty; padded, extrapolated or gap-filled values are marked and nothing unmeasured passes as measured; the tile's record names which one a build used. | roland; roland-approved | A101, D066, C059, B226 | sub-design | design (What the store holds) | His question of 2026-11-30 prompted it; the research reports are unread by him. Challenged by the rows with D223 and D224. |
| T3-103 | The store only needs casts findable by time and position. Which sound speed applies to which ping is a processing choice the build makes and names in the tile's record. Cast file formats are not settled and follow, or explain differences from, HydrOffice Sound Speed Manager. Say "sound speed", never "sound velocity". | roland; agent | B115, D073 | sub-design | design (the record names the profile used); open (bathymetry item 13, the rule) | Quote is the prototype log's record of his words (2026-09-21). |
| T3-104 | Use Sound Speed Manager as a library for reading cast formats and for model profiles, rather than writing that code. | agent | D227 | detail | notes only (research) | |
| T3-105 | Where sound speed is estimated from depths and the depths are then rebuilt with it, the records show the loop, so a depth tile never counts as evidence for the sound speed that produced it. | roland-approved; agent | C220, D068 | sub-design | open (bathymetry item 13); queue (loop, not ruled) | The loop part is the agent's, not ruled. belongs in T2? |
| T3-106 | The padded part of a cast is never ray-traced; below the cast an explicit extrapolation is flagged as estimated, with uncertainty growing with distance. | field | B113, D071 | sub-design | design (padded or extrapolated values are marked); "never ray-traced" and "growing uncertainty" are notes only | Prototype 2026-09-21: the AML .asvp export pads to 12,000 m and writes 1595.07 m/s at the cast's bottom as if measured; up to 1.2 m artifact; 16.9% of soundings below the cast. |
| T3-107 | A surface sound-speed series per platform per survey day, with each sample's status (measured, estimated from temperature, interpolated) and uncertainty, gaps filled by a versioned rule; the boat's own transducer reading beats an older cast at the surface. | field; agent | B114, D072 | sub-design | notes only (prototype log; roadmap notes) | Roland decided this as the first water product (2026-09-18). AML brownouts (marine_tools#90). |
| T3-108 | A derived water-column sound-speed layer is wanted as a product. | field | B116 | sub-design | notes only (field log) | 2026-09-02 operator proposal; eb#396, cube#121. |
| T3-109 | A stored sound-speed profile records: its kind of origin (measured; model with name and edition; derived from sonar data); for a model, the position and time asked, the model run, the grid node used and its distance; position, UTC time, original file, vessel and survey; a source and validity flag per sample; the deepest measured sample; whether temperature and salinity were measured or filled and by which equation; a processing history. | agent | D222 | sub-design | notes only (research) | |
| T3-110 | Sound-speed uncertainty depends on how far and how old the profile is relative to the ping, so it is assigned when a build chooses a profile for a ping, not fixed in the stored profile; keep per swath the time to the previous and next profile used. | agent | D223 | sub-design | notes only (research) | Conflicts with the design's "Each carries its uncertainty"; the report says that sentence should be revisited. |
| T3-111 | A sound speed estimated from our own multibeam data is a speed (or a two-layer correction) against time for given lines, with the lines and settings used; it is its own kind, not a profile. | agent | D224 | sub-design | notes only (research) | Conflicts with the design's "sound-speed profiles ... estimated from our own data". |
| T3-112 | A forecast is a field over an area and a time span, not a point cast. | agent | D067 | sub-design | queue (sound-speed item) | |
| T3-113 | Export rules for profiles (thinning, the 0 m entry, the 12,000 m pad, the 1400 to 1700 m/s limits) belong to export and are never stored in the profile. | agent | D225 | detail | notes only (research) | |
| T3-114 | For a small lake (Massabesic) no model exists, so the sources are casts and estimates from sonar data, and what works there is an open research question; for the Gulf of Maine the forecast was tested and does not replace casts. Temperature-only profiles use a fixed salinity per lake. | agent | D226 | sub-design | notes only (research) | belongs in T6? |
| T3-115 | Water level (lake level, tide) is a series in the store and an input to navigable boundaries and depth decisions. The boat's own recorded height is one way to get it; a gauge record or a tide prediction are others. A Shoals tidal series and the navigable boundary built on it are owed. | field; agent | B042, D069, D089 | sub-design | design (water level as a measurement or estimate; nothing assumes RTK); the Shoals series is notes only | Prototype: Massabesic 06-22 fcu 48.81 m, sbg 48.71 m against a configured full pool of 48.88 m. |

## Charts

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-116 | A chart is imported both as a depth raster and as features, both converted to the store's frame on the way in; the features carry the rest and the compilation scale; the chart file is kept as received for anyone who needs the original values. A chart therefore gives more than one layer. | roland-approved | C234 | sub-design | sub-design: charts (moved entry; item 2) | Replaced the row with C235 on 2026-12-02. |
| T3-117 | (Replaced) Charts are imported as their features (depth areas with both limits, soundings, compilation scale), and a chart raster is a derived product. | roland-approved | C235 | sub-design | dropped (replaced 2026-12-02 by the row with C234; design change log) | Roland: "yes" 2026-11-30. It was meant to settle the importer's midpoint depths and largest-scale clipping (queue). |
| T3-118 | Chart features stay thin until S-100: the chart corpus is the feature store, and the design stays open to S-101 and S-102. A strategy for adopting S-100 products gradually (S-102 now, S-101 features later) is owed. | roland-approved | B190, D139 | sub-design | notes only (ADR-0010 D11; register R24, Q11) | S-100 and S-101 appear in no current design; "thin" may be superseded by the row with C234. |
| T3-119 | A new chart edition is an authoritative replacement: a hazard removed in the new edition must vanish; the new edition replaces the old one whole after its preconditions are checked; renamed and retired cells are handled; the chart layer is rebuilt and swapped in, never merged cell by cell. | field | B125, C238 | sub-design | open (charts items 4, 11) | ADR-0010 context 2: re-import left tiles outside the new footprint stale forever; s57_tools#28, #39. |
| T3-120 | The result of importing several sources does not depend on import order; partial imports that share a tile merge and never replace each other; a superseding import removes what it no longer covers. | field | B094, C244 | sub-design | design (same inputs give the same product; a write never replaces a tile with a partial one); sub-design: charts (item 12) | uma#339: coverage 15.3% where about 58% was expected; uma#316 open. The first half goes away if each chart is its own layer. belongs in T4? |
| T3-121 | A rebuild scoped to one region does not drop data outside that region. | field | B095 | part | notes only (not in any design) | uma#316 comment, uma#275: one chart layer with a region-scoped updater. belongs in T4? |

## Layers and definitions

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-122 | A layer is everything one definition built; within a layer there is at most one tile for a place and level. | roland-approved | C063 | part | design (How the parts fit) | belongs in T4? |
| T3-123 | A layer's definition states its type, which sources it takes, and the rule and settings that turn them into data; the store keeps the definition with the layer. | roland-approved | C064 | part | design (How the parts fit) | Roland: "The middle option works". |
| T3-124 | What defines a layer is called its "definition", not its "recipe". | roland | A112 | detail | design (How the parts fit) | He asked for another word and picked it from the agent's table. |
| T3-125 | A definition can be revised in place but never silently: the layer keeps numbered revisions, each tile's record names the revision that built it, the reader says whether the layer is all at one revision, and keeping the old result is a deliberate copy of the definition under a new name. | roland-approved | A111, C070 | part | design (How the parts fit) | Its "no revisions during a deployment" part was withdrawn the same day; the design now says a layer can be revised during a deployment. |
| T3-126 | A layer's definition can take part of a recording, by time window, not only whole recordings. | roland-approved | C068 | detail | design (How the parts fit) | Needed for pass layers. |
| T3-127 | A layer can be removed (its tiles deleted) while its definition is kept, so it can be built again. | roland-approved | C072 | part | design (How the parts fit) | |
| T3-128 | Which layers exist depends on where the store is used: in the field, the live sessions and then a layer per deployment; at the office, a layer of all the data per type; a layer for one project or deployment is made only when someone needs it. | roland | C067 | part | design (How the parts fit) | |
| T3-129 | A layer can be a source for another layer's build, and a product's record names the other layers, at which revision, it was built with: the sidescan build places samples using the depth surface. | roland-approved | A114, C065 | part | design (How the parts fit; Building) | Open, left to a sidescan design: whether a small depth change forces a sidescan rebuild, and the build order that follows. |
| T3-130 | How a layer takes in new data is part of its definition, so it can differ by type ("maybe different data can have different rules"). | roland | C078 | part | design (How the parts fit) | |
| T3-131 | (Superseded) Rebuilds are done by "site", a scope for a rebuild. | roland-approved | D011 | part | dropped (replaced by layers and definitions, design "How the parts fit") | "Site" was never defined. |
| T3-132 | What counts as a pass, and what decides where one ends and the next begins; a calendar day must not be the boundary. | roland-approved | C186 | part | open (design, Open questions); queue (calendar day) | Midnight UTC split one evening's survey in two while unrelated same-day surveys fused (uma#221, cube#69). Weak record of origin. |

## How a build runs

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-133 | The build is one general process configured per platform; no platform keeps its own build script. The design names roles (the machine that builds live, the one with the archive), never hosts, and each platform's setup document says which machine plays which role. | roland-approved; agent | A124, C107, D114 | part | design (Building) | From his PR#392 review (rev 2); echoboats#490 platform scripts retire. |
| T3-134 | The pipeline (recordings plus corrections in, tiles out) is kept separate from the store. | roland-approved | D007 | part | design, partly (build and reader are separate); the pipeline section was never written | The word "pipeline" is a leftover. |
| T3-135 | Products are built by reading recordings directly, not by replaying them in real time. | agent | B202 | detail | notes only (ADR-0006 D3, ADR-0007 D1) | |
| T3-136 | A build can be stopped and resumed, skipping a tile whose record already matches what it would use; borrow ideas from resumable tools such as rsync and make. | roland; roland-approved | A105, C110, D098 | detail | design (Building) | The tool is not chosen. |
| T3-137 | A build reports an outcome for every recording it looked at, per data type (used, excluded, nothing to process, incomplete), with counts of pings used and dropped and why; whatever loses data says how much. A recording that had pings and produced nothing is a failure; counts are taken after the last step that can drop. The live builder reports its drops the same way. A NaN in one uncertainty term must not silently void the depth. | field; roland-approved | A125, B060, B061, C109 | part | design (Building); the NaN rule is not in any design | cube#63: 351,545 pings in, no tiles, a healthy report; cube#188 live drops uncounted; 2026-09-02 rebuild dropped 58,501 of 20,997,822 pings; NaN vessel speed made every depth NaN (cube PR#68). Roland: "yes" (idea A). belongs in T2? |
| T3-138 | One can tell "not processed yet" from "nothing to process" for every recording and data type; how the store reports recordings that no build has looked at yet. | field; roland-approved | B063, C184 | part | design ("nothing to process" outcome); open (recordings not yet looked at) | eb#479: 42 bags of sidescan unconverted since 07-01 and 20 bags with no sidescan, no marker. belongs in T2? |
| T3-139 | When a recording is first read, its footprint and passes are written as a record about it, which moves between machines with the store, so a machine without the recording can still say what covered a place and where that recording is. | roland-approved | C111 | part | design (Building); open (field data management item 10: format, how conservative, where written) | |
| T3-140 | Earlier data can guide a build without supplying its values (CUBE primed with an earlier surface, so soundings from a fish school or a wrong range setting are rejected); a guide never counts as data. The tile's record names the guide layer; a sounding rejected against the guide is kept, marked and counted, since a real seabed change looks like bad data. How best to do it is settled by implementing and testing. | field; roland-approved | B179, C151 | sub-design | design (What every gridded type has); sub-design: bathymetry (Building depth surfaces) | The example is Roland's own; cube#96. belongs in T4? |
| T3-141 | A build says per tile whether its guide was actually applied, and a guide works whatever level it is at. | field | B180 | sub-design | sub-design: bathymetry (item 17, listed from research, not decided) | cube#115, #119, #118: the gate was off three times with no message; 14.5% of one Lewes tile's cells deeper than 60 m in water charted 2 to 46 m. |
| T3-142 | A build combines only data made comparable first; for backscatter the angular response is removed first. | roland-approved | C150 | sub-design | design (What every gridded type has) | belongs in T4? |
| T3-143 | A calibration fitted from our own recordings is a product with its sources, never fitted across a change of sensor state; sensor state that was not recorded is a dated record; pings outside every declared state follow a stated policy and are counted. | field | B091 | sub-design | queue (backscatter item) | cube#172, #176, #170: range gain counted twice; five pulse modes 10 to 17 dB apart; a 23 dB receiver gain drop recorded nowhere. |
| T3-144 | The multibeam backscatter store can be rebuilt only while the soundings recordings are retained. | roland-approved | B183 | sub-design | notes only (ADR-0007 D1) | |
| T3-145 | A decoded observation keeps only what is a pure function of the recorded bytes and a versioned decoder; anything that depends on a correction, a trajectory or another store is applied later, at build. Expensive build results (sound-speed correction, sidescan ground range) may be cached beside the raw values, keyed by their inputs, labelled as a cache and never replacing them; a tool may ignore a cache whose key it cannot reproduce. | roland-approved; agent | B106, D040, D042 | part | notes only (prototype log spine decision 4; roadmap notes); the design has corrections applied at build, and display caches only | Roland: "it all makes sense". Held for sidescan without exception (prototype 2026-09-21). Main input for the pipeline section, never written. The stored soundings (row with C058) are in effect such a cached result. |
| T3-146 | Position is applied late: reprocessing navigation (RTK now, PPK later) or changing a mounting is a re-link at build, not a reimport from the recordings. | field; roland-approved | B105, D135 | part | design, in substance (corrections applied at build) | Prototype 2026-09-18: the known 13.5 cm sonar offset reproduced (median +0.133 m over 54,671 cells) without touching the bag. Reverses ADR-0006 D2 (baked pose). Roland: KEEP. |

## Writing tiles

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-147 | A writer adding to a tile never saves over a tile it could not read: it reports the tile and leaves it, and a rebuild from all the tile's inputs may replace it. A failed reload aborts before any write. | field | C115, B145 | part | design (Building, Writing tiles) | cube#135: a truncated tile made the load fail, the node started empty and its saves replaced good tiles, erasing earlier surveys; uma#253. belongs in R (never lose data)? |
| T3-148 | A write never replaces a tile with a partial one: it either rebuilds the tile from all its recorded inputs or merges into what is there. | field | C116 | part | design (Building, Writing tiles) | cube#135. |
| T3-149 | A half-written tile is never in use: a tile is written beside the old one and renamed into place. Building a whole store beside the old one and swapping it in is optional, and the user decides, knowing it needs room for two copies. | roland; field; roland-approved | A108, B144, C117 | part | design (Building, Writing tiles) | Write-beside-then-rename comes from his rsync/make idea. Field (B144) asked that a rebuild always build beside and swap (2026-07-01 incomplete rebuild; 2026-09-02 rebuild into depths_new); the whole-store part was made optional on his word. A reader with the old file open still holds old data (queue, uma#189). |
| T3-150 | Data can be added to a tile without all its previous inputs, and the tile is marked as not a from-scratch rebuild: the boat processes its own data for its best result, later replaced; or a host uses an external tile as a base plus local data and regenerates when a newer base arrives. | roland | A109 | part | design (Building, Writing tiles) | "All details for later, as long as the design is open to those possibilities." Exception to the rebuild-default row (A110). |
| T3-151 | A tile can be continued with new data; its record says it was continued, from what, and whether the result equals a rebuild; a rebuild may always replace a continued tile. | roland-approved | C076 | part | design (How the parts fit) | Earlier wording read as a prohibition and was reworded 2026-12-01. |
| T3-152 | Whether a continued CUBE tile equals a rebuilt one (order may matter; to be measured), and what working state to save (every hypothesis per node, the outlier filter's queue, the recordings already in, the definition's revision). | agent | C223 | sub-design | open (bathymetry item 6) | The working-state list is from memory, unchecked. |
| T3-153 | The same recording is never counted twice: a recording already in a tile is never added to it again, and the tile's own record tells which recordings are in it. | field | A126, B093, C077 | part | design (How the parts fit) | eb#352: avoided only by a hand-kept list on each host; eb#465; mpt#36: re-import gave "more confident wrong answer, no visible symptom". Roland: "yes" (idea C). |
| T3-154 | Soundings can be added to and removed from a tile by their container (the recording), not only appended. | agent | D172 | detail | notes only (prior art); the design has continued tiles and exclusions leading to rebuilds | |

## A product's record

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-155 | Every product records exactly what built it: which recordings, corrections and exclusions, which edition of each datum grid, sound-speed profile or other material, which other layers at which revision, and which code; and whether it came from the live stream (pings may be missing), the full recording, or a continued tile. Records are per tile, replacing one build record per site. | roland-approved | A117, C099, D018 | theme | design (Building) | Roland on per-tile records: "I think so" (2026-11-24). The form is open (row with C188). |
| T3-156 | The code is named by its exact commit, and the record says whether it had uncommitted changes, so trial builds from code still being written are allowed and traceable. | roland-approved | A113, C100 | detail | design (Building) | Roland: "Yes, and don't restrict what the boat can use in the field". |
| T3-157 | Every product says when its data was observed, as an interval taken from its sources (the union over them), never from a file's date. An operator may state the interval for material that does not record one. | field; agent | B196, C103, D101 | part | design (Building); the operator-stated interval is notes only | 2026-09-22: the rev 3 implementation wrote "datetime": null with nothing beside it. D101's "not written if it cannot be dated" was reversed (next row). |
| T3-158 | A product whose data cannot be dated is still written and says its date is unknown; it is never given a date from somewhere else. | roland-approved | A115, C104 | detail | design (Building) | Reversed the refusal (row with C105), found by checking blocking rules against "the store informs and never blocks": a clock failure would stop the boat using its own data. |
| T3-159 | (Reversed) A product with no derivable observation interval is a provenance defect and the writer refuses it. | roland-approved | C105 | detail | dropped (2026-12-01, replaced by the row with C104) | 2026-09-22 "decided by the operator". |
| T3-160 | The form of a tile's record is open: in the tile file, beside it, or in a catalog, and in which format (STAC is the candidate and waits). An agent position: the record goes inside the file, so a tile arriving on the boat says what it was built from without a sidecar. | roland-approved; agent | C188, D064, D175 | detail | open (design, Open questions) | belongs in T4? |
| T3-161 | Every record has two separate fields: state (draft, reviewed, published) and origin (surveyed, imported); releasing a product changes its state and never makes a second copy. | roland-approved | B171 | part | dropped in part: goal 4 says the store has no "published" state; "the state and origin axes" are still named in "Direction as of 2026-10-01" | Roland chose the names ("curated" rejected as museum-like). belongs in T4? |
| T3-162 | The same inputs give the same product on any machine, because the build takes its sources in a fixed order, not the order they arrived; rebuilding from the source data removes undocumented, subjective work. | field; agent | A127, C106, D190 | part | design (Building); queue (what "the same" means between machines) | uma#339: chart cells staged in order, the last one won. Not promised: bit-identical results. |

## Out of date and rebuilding

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-163 | Every product can be built again from the recordings and the records kept with them; the store is a derived cache over the recordings that can be wiped and rebuilt. | field; roland-approved | A119, B005, C035, D091 | theme | design (Governing principle, "the invariant") | uma#248. NOAA HSSD 6.2 states the same rule. "And provably so" was dropped 2026-11-24. Qualified by the missing-source row (C083). |
| T3-164 | A changed process (the frame, the file format, every rule that computes a value) means a rebuild, never a migration of stored data. | roland-approved | A118, C034 | theme | design (Principles) | Agent wording. |
| T3-165 | Rebuilding from all the data is the robust default way to take in new data, unless all the metadata needed to continue building a tile is kept (the CUBE case). | roland | A110, C075 | theme | design (How the parts fit) | The continuing exceptions are the rows with A109 and C076. |
| T3-166 | Out of date means newer or changed sources exist than the data was built from (a new recording, a changed correction, a revised definition, a layer it used that was rebuilt for the same place); it depends on the availability of new source data, and is decided from the product's record, never a file's date. | roland; roland-approved | A116, C044 | theme | design (Principles) | His question ("that might depend of the availability of new source data?") shaped it; the wording is the agent's, with his fix "rebuilt for the same place". "Too old to trust" is a separate question. |
| T3-167 | Whether something changed is keyed by content, not by a version or timestamp: in the prototype, changing one tile rebuilt exactly 10 parents, and touching every tile's date rebuilt nothing once the fingerprint ran first. | field | B103, D237 | detail | design, in effect ("Out of date is decided from a product's record") | Live transport at Massabesic used a version/timestamp key; ADR-0008 D3 and ADR-0002 D6 never reconciled (register R4). |
| T3-168 | Whether a tile is up to date already has an implementation (cube_bathymetry's staleness fingerprint, ADR-0003) that the store design should build on. | field | B104 | detail | notes only (EXISTING_DOCS 2026-12-02) | The store design does not mention it. |
| T3-169 | When an estimator defect is found, the affected products are found and rebuilt, and data from before and after the fix never sits mixed with nothing to tell them apart. | field | B064 | part | design (out of date includes a revised definition; the record names the code) | cube#144/PR#153: beamwidth degrees used as radians; pre-fix stores not purged, two uncertainty scales about 800x apart mixed; cube PR#50 not reprocessed. |
| T3-170 | Results that depend on the depth surface (sidescan placement, backscatter footprint and incidence) are out of date when the depth layer changes, and can be re-derived without re-reading the recordings. | field | B181 | part | design (out of date when a layer it used is rebuilt); re-deriving without the recordings is not stated | uma#297, uma#306 (6.5x wall-clock). belongs in T4? |
| T3-171 | A build declares its dependencies as it runs (which recordings touched a tile is a query), and a rebuild stops cascading when an output comes out identical. | agent | D176 | detail | design, partly (the store says which products a correction affects); the cascade stop is notes only | |
| T3-172 | Rebuild speed decides how much bookkeeping is needed ("I don't think fingerprints would matter if full rebuilds were quick"): measure whether a full rebuild finishes in 30 to 60 minutes on the operator machine and on the boat; if it cannot, tracking each tile matters again. | roland; field | A106, D012 | part | notes only (roadmap notes); the design's review-time targets are unmeasured | Dev machine 2026-10-01: about 106,000 pings a minute per import process, about 80% of time in CUBE insertion. belongs in T2? |
| T3-173 | A parallel importer is needed for rebuild speed; none exists. | field | D013 | detail | notes only (roadmap notes) | Four processes ran 3.0 times faster than one. belongs in T2? |

## Keeping the recordings safe

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T3-174 | Sources keep a verified second copy; the NAS alone is not trusted. | field | D096 | part | design (goal 4); sub-design: field data management (item 1) | salmon verified 3,374 of 3,374 files against the NAS on 2026-09-21. belongs in T5? |
| T3-175 | Routine integrity audits run over the archive, including detecting silent corruption on a NAS without ZFS. | agent | D153 | part | notes only (prior art) | belongs in T5? |
| T3-176 | Bags can be read without ROS on the archive side (NAS, CI, a container) while the boat keeps its reader, and the two never disagree. | agent | D154 | detail | notes only (prior art) | The design's reader without ROS is for tiles. belongs in T4? |

## For Roland

**Conflicts between needs**

1. **Sound speed in the stored profile.** The design says each sound-speed profile "carries its
   uncertainty" and that profiles can be "estimated from our own data" (A101, D066, C059, B226,
   which answer your question of 2026-11-30). The research behind it says the opposite on both
   points: uncertainty depends on how far and how old the profile is relative to each ping, so
   the build assigns it (D223), and an estimate from our multibeam data is a speed against
   time for given lines, not a profile (D224). Both research reports are unread by you.
2. **Rewriting stale recordings.** The sonar processing chain document wants recordings with a
   stale message layout fixed by a one-off offline step (B213). That fits "the raw files are
   never rewritten" (A082, C018, D001) only if the step writes new bags and keeps the
   originals, or is done as a decode revision at build.
3. **Kongsberg .all files.** You said they are engineering data, kept and indexed but never a
   store source (B101). The prior art lists ingesting .all, .kmall, .s7k and .xtf "if those
   formats ever matter" (D166), and your 2026-12-09 note asks for the store to be
   format-agnostic where that costs bags nothing (A085).
4. **Whole-store swap.** Field logs ask that a rebuild always be built beside the old store and
   swapped in (B144: an incomplete rebuild on 2026-07-01). On your word the whole-store copy is
   optional and only the per-tile write-beside is required (A108, C117).
5. **Missing values on ingest.** One agent rule says data without its required quality fields
   is rejected and counted, never guessed (B216). Another says unknown is the honest default,
   with NaN where a float is unknown (B212), and a field lesson says a NaN in one uncertainty
   term must not silently void the depth (B061).
6. **Where corrections are applied.** The prototype's decode/link split keeps decoded
   observations free of corrections and applies position late (B106, D040, B105; your "it all
   makes sense" and KEEP). Since then corrected, positioned soundings are written as a product
   (A123, C058) and the store does not hold the recordings (A098). These can live together
   (soundings as a rebuilt cache), but the design does not say so and the pipeline section
   that was to carry the decode rule was never written.
7. **Charts.** On 2026-11-30 you said yes to importing charts as features with the raster as a
   derived product (C235); on 2026-12-02 that was replaced by importing both a depth raster
   and features (C234). ADR-0010 still says chart features stay thin until S-100 (B190).
8. **State and origin fields.** You chose the names for separate state (draft, reviewed,
   published) and origin (surveyed, imported) fields (B171). Goal 4 now says the store has no
   "published" state, while "Direction as of 2026-10-01" still lists the state and origin axes
   as staying.
9. **Clock corrections.** The design's example of a correction is a constant clock offset over
   a window. The field shows the sonar clock jumping in whole seconds inside one bag, and a
   windowed correction undershooting (B081).

**Needs with only `agent` origin** (no sign of your words or a field event behind them;
candidates to drop or to confirm)

- Following from something you asked, so likely keep unless you say otherwise: raw GNSS in
  a bag, the second receiver check, what a post-processed trajectory is (C248, C249, C255;
  from your raw-GPS request); the re-ray-tracing list and the water-column recording decision
  (D165; C201, D229; from "bags carry all the data needed"); the sound-speed research rows
  (D222, D223, D224, D067, D225, D226, D227, D230; from your sound-speed question); a fused
  and post-processed track and SBET-shaped tracks (D163, D164).
- Tracing to nothing you said and no field event: other raw ping formats (D166); no in-place
  mcap tools on sources, `mcap doctor` as the repair (D152); a correction-record schema based
  on MB-System .par (D143); withdrawing a source and exported copies (D090); the store root as
  a setting (D019, already in the design); taking data from the originator, not a
  distributor (D188); stamping recordings at record time with rosbag2 custom data (D151); a
  recording names the store build in force (B085); missing-value markers, nothing defaulted on
  ingest, device constants in configuration (B219, B216, B221); soundings carry intensity,
  beam angle and slant range (B233); old message types AcousticSlice and AcousticLayer (B236,
  weak); cleaning marks with original value, reviewer and date for BAG round-trip (D144);
  every rejected sounding kept, and a sounding's backscatter value (C224, C225, both open);
  Kluster variable names (D043); reading recordings directly, not by replay (B202); the CUBE
  continued-tile question (C223); adding and removing soundings by recording (D172); the
  cascade stop (D176); integrity audits for silent corruption (D153); reading bags without
  ROS on the archive side (D154).

**Field lessons the design does not cover** (not in the design body, a sub-design or the
queue, or only as a general principle)

- Recording side, for a sonar data design that does not exist yet: record each sensor at the
  earliest point (B211); the latched sensor-description message (B212); full per-ping sensor
  metadata (B088); flag invalid beams rather than drop them (B089); transforms in the
  recording with an explicit exact-time or latest lookup, the same live and offline (B230);
  stale message layouts (B213). Only units and meaning (B090) is queued.
- Sidescan: samples kept as recorded with per-ping rate, and range worked out at build from
  measured sound speed rather than the driver's 1500 m/s (B112, D041); sound speed never taken
  from a driver's value (D039).
- Sounding identity by raw receive time and beam, duplicates dropped at build (B073, D038), and
  cleaning marks that survive a re-link (B072): only "a sounding names its recording and ping"
  is in the bathymetry design.
- Navigation: which source was primary over which time (B109); the specific 2026 position
  errors owed as corrections (B110, D031: NAD83 labelled WGS84, the +0.626 m geoid bias in the
  Massabesic tiles, the EKF height, the velocity frame); the prototype's EGM96 rule is wrong
  and must be redone with GPSRAW, never filed (D032); the sidescan mount and transducer draft
  owed (B111, D117).
- Corrections: derived rules so applying one twice does nothing (B079); a recording's identity
  must leave out metadata.yaml and be re-keyed before any correction record is written,
  because cube ADR-0003 hashes it (B077, D022; only an open question points to it).
- Water: the surface sound-speed series per platform per day, which you decided on 2026-09-18
  as the first water product (B114); padding never ray-traced, with growing uncertainty below
  the cast (B113, D071, only "marked" is in the design); a derived sound-speed layer (B116);
  the Shoals tidal series (B042, D089).
- Building: a NaN in one uncertainty term must not void the depth (B061); a region-scoped
  rebuild must not drop data outside the region (B095, uma#316 still open); cube_bathymetry's
  existing staleness fingerprint is not mentioned (B104); rebuild speed on the boat and the
  operator machine is unmeasured and no parallel importer exists (A106, D012, D013); depth-
  dependent results re-derived without re-reading recordings (B181).
- Non-sonar products such as the magnetometer map (B194).
- The index granularity for box loads (B056).

**Needs marked dropped that a field lesson or your own words still support**

- Charts as features with the raster derived (C235): you said yes on 2026-11-30, and it was
  meant to settle the importer's midpoint depths and largest-scale clipping (queue). The
  replacement keeps features and the chart file, but the raster is now imported, so check
  whether those importer problems are still settled.
- Refusing an undatable product (C105): "decided by the operator" on 2026-09-22, reversed
  2026-12-01 by the agent's check against "the store informs and never blocks". The field
  event behind the original (rev 3 wrote "datetime": null with nothing beside it) is still
  answered by "says its date is unknown".
- "And provably so" in the rebuild invariant (D091, register R7 and NOAA HSSD 6.2), dropped
  2026-11-24.
- The per-value source (B047): per-cell source was built and dropped (uma#248), and the next
  campaign showed store-level metadata too coarse (uma#366). The design keeps the source per
  tile and per layer; per value is not stated.
- Rebuilds by "site" (D011) has no remaining support; it was never defined and layers replace
  it.
