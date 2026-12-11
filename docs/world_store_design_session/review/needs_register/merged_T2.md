# Needs register, group T2 merged: after a mission (processing and analysis)

Merged from the 98 rows of `group_T2.md` into 58 rows (2026-12-09). Topic headings use
Roland's words from `../ONE_PAGE_NOTES_2026-12-09.md` note 3 where they fit. Origins by
merged row: 27 include `roland`, 15 include `field`, 6 are `roland-approved` only, 12 are
`agent` only.

## What stays with the traditional hydrographic chain

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-01 | Replacing the traditional hydrographic processing chain is not a goal. | roland | A049 | theme | design (Not goals) | He questioned it on 2026-12-09 (see T2-25): unsure whether the line should change or go. |
| T2-02 | Use the existing parts of traditional hydrographic processing that make sense; do not re-invent them unless to make them more suitable for our needs. | roland | A050 | theme | design, partly ("Established practice as the default") | Belongs in R? Same spirit as A181. |
| T2-03 | Writing hydrographic formats such as BAG or S-102 is for interoperability only, not a requirement; the design does not grow to hold everything BAG holds. | roland | C023 | theme | design (Not goals); queue (BAG contents, parked) | "I don't want to support everything at the cost of making the design more complex than it already is." |
| T2-04 | A product can be exported to BAG per NOAA's HSSD (chart datum through VDatum, contributing-point count, a tracking list from sounding-level marks, licence) and to S-102. | agent | D115 | part | dropped (design Not goals: interoperability, not a requirement) | Roland 2026-12-02 "leaning keep it as is". |
| T2-05 | A BAG tracking list is derived at export from sounding-level marks, never stored, because a stored one goes stale under relink. | field | D116 | detail | notes only (prior art) | Prototype component 6 found the staleness. |
| T2-06 | On export to BAG or S-102, uncertainty is given at 95 % (1.96 times one standard deviation) with its type declared. | agent | D221 | detail | design, partly ("An uncertainty band says what it means") | |

## Collected once on the boat, not twice: raw data a traditional pipeline can ingest

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-07 | Make the data usable to others in its raw form, so it is collected once on the boat, not twice: export the recordings to hydrographic formats such as GSF and XTF that a traditional pipeline can ingest. This works around missing drivers (the survey software has no driver for the Garmin sidescan) and lack of people to run the survey side, since the ROS side always recorded. NOAA does not recognise ROS bags as raw data, so a NOAA deliverable needs a listed form alongside. | roland; field; agent | A054, A055, A056, C019, B066, D192 | theme | design (goal 4); sub-design: field data management ("Why export matters") | Field: the 2026 season. The NOAA part is the agent's (prior art). |
| T2-08 | Recordings can be exported in three forms: as recorded; with filters applied but no further corrections; with corrections applied. None needs a built store: raw-data exports (XTF, GSF) come from the bags alone, the third also uses the correction records. | roland | A057, A058, A059, C171 | part | design (Export) | |
| T2-09 | Which navigation records a traditional pipeline needs in GSF or XTF, and whether today's recordings hold them. | agent | C257 | sub-design | open (navigation data item 9) | |
| T2-10 | An export is tested against a real downstream reader, not only a synthetic round trip. | field | B067 | detail | notes only (history review) | mt#58: an XTF that passed a pyxtf round trip could not be read by PINGVerter. |

## A product for someone not versed in ROS

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-11 | Someone not versed in ROS can get a product in a form their own software reads: processed surfaces (GeoTIFFs for traditional software) or raw data exported to formats usual for that data. | roland | A067, C029 | theme | design (The aim: one of two stories) | |
| T2-12 | Two kinds of export are named apart: recordings to hydrographic formats, and a store product as one file, or a set of files where that is more practical (as the XTF exporter splits files), for sharing or other software, with its record. A shared product is not a hydrographic deliverable. | roland; roland-approved | A060, A061, C020 | part | design (goal 4) | "Set of files" is his (2026-12-02). |
| T2-13 | The store has no "published" state: a frozen version handed to someone is an exported file, not a second stored copy. | field; roland-approved | C021, D123 | detail | design (goal 4) | Rev 2 double storage defect; rev 3's draft/reviewed/published states dropped 2026-11-24. |
| T2-14 | Exporting a product converts to the coordinate system and vertical reference the person asks for, with the store's frame as one choice, and every kind of product is exported in a format usual for it: surfaces as rasters, soundings as points, features as vectors. | roland-approved | A062, C172 | part | design (Export) | Roland: "yes, export should convert". |
| T2-15 | Use the existing datum tools (VDatum and user-defined datums, as used for Lake Massabesic) for conversion on export. | roland | A063 | detail | design (Export: "A datum model is a source like any other") | |
| T2-16 | An export never claims a finer resolution than the data supports and is bounded in size; a whole-area GeoTIFF of what the store holds is wanted for sharing. | field | A065, B068 | part | design (Export) | uma#370. Roland 2026-12-08: "most likely an agent's wording, no need to keep it as is". |
| T2-17 | An exported file says what it is: its coordinate system and vertical reference by specific codes, the transformation and datum model used, the uncertainty the conversion adds (the datum model's own included), and the terms of every source. The store informs and does not stop an export. | roland-approved; agent | C173, D203 | part | design (Export) | |
| T2-18 | Each product has a machine-readable licence field, for sharing products built from received data (HSSD requires one; CC0 for public release). | agent | D099 | part | notes only (roadmap notes; the design says only "the terms of every source") | |
| T2-19 | An exported file comes with a description a person outside the project can read (which survey days, which corrections, what the uncertainty means), not only the store's record. | agent | C174 | detail | notes only (product story walk) | Never raised with Roland. |
| T2-20 | An exported surface keeps its uncertainty and coverage. | agent | C175 | detail | notes only (product story walk) | |
| T2-21 | Export does not depend on ROS. For now a person asks for a file; nothing in the store prevents a tool they run themselves. | roland | C177 | part | design (Export) | "the middle position works, they'd mostly ask for a file for now". |
| T2-22 | The store keeps no list of the exports made; the exported file carries its own record. Add a list only if an outside party needs it (such as a deliverable under contract). | roland-approved | A064, C178 | detail | queue (parked) | Roland: "yes to both". |
| T2-23 | If "reviewed" is ever needed (for a product handed to someone who asks whether a person checked it), first decide what is reviewed: the input data (survives a rebuild) or a result (lapses on rebuild). | roland-approved | D122 | part | notes only (roadmap notes) | Labels removed on his "why do we need labels?"; the condition is the agent's. |
| T2-24 | A source can be withdrawn from an issued product. | agent | B199 | part | notes only (history review; not in the design) | Belongs in T3? Undescribed in NOAA's NBS too. |

## Processing the data automatically to good representative products, without manual labour

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-25 | Process the data automatically, without manual labour, into good representative products, enough to judge its quality and show gaps. It gives a hint of what a final product would look like, to judge whether the data being collected is good enough for hydrographic processing or the end purpose. | roland | A046, A047, A048, C013 | theme | design (goal 2) | "Processing in the store is justified only when it helps judge quality or explore" is agent wording accepted with the goals. He would not oppose the hydrographic community adopting this, which strains T2-01. |
| T2-26 | One automatic chain from the end of a day's survey to products ready for the next deployment. Last season it was scripts started by hand, and daily shore-side processing did not happen; processing on the boat was raised. | roland; field | A074, B049, C263 | theme | sub-design: field data management item 3 (the chain is not designed) | "no automatic process was in place for the processing to a product ready for the next deployment". |
| T2-27 | Outliers (false deeps to -4305 m, flyers) do not survive into products or flatten a display's colour ramp; the blunder gate does not let false deeps through because deep reads as safe. | field | B058, D142 | part | notes only (not in the design) | eb#488 (open): 14,354 Massabesic cells, CAMP ramp flat; cube#110; cube#98. Belongs in R (never mislead)? |
| T2-28 | A full rebuild fits between deployments: target 30 to 60 minutes on the operator machine and the boat. Measured 2026-10-01: about 106,000 to 122,000 pings a minute per process; four processes reach about 3x; about 42 minutes extrapolated for a 12 M-ping campaign. | field | B052 | part | notes only (timing results; the design has the time targets, not these figures) | Extrapolated beyond four processes. |
| T2-29 | Rebuild time grows with the new data, not with the whole campaign: a rebuild touches only what changed. | field | B053 | part | design (only touched tiles rebuilt; "A build can be stopped and resumed") | cube#111 (open): full regeneration about 1.4 h. |
| T2-30 | A parallel rebuild gives the same result as a serial one, although CUBE depends on sounding order and soundings reach neighbouring tiles. | field | B054 | detail | design, partly ("The same inputs give the same product") | Unverified for parallel builds. |
| T2-31 | Parallel regeneration needs local copies of the recordings: eight cores need about 530 MB/s; the NAS gives 112 to 245 MB/s. | field | B057 | detail | notes only (prototype log; timing) | Belongs in T5? |
| T2-32 | One replayable acceptance record of which checks ran, with parameters, inputs and results; grid checks (holidays, fliers, IHO order) run after a rebuild. | agent | D177 | part | notes only (prior art) | The build report covers recordings used and dropped, not quality checks. |
| T2-33 | A navigation adjustment computed from overlapping swaths is written back as a correction, so a navigation reprocess is a rebuild. | agent | D159 | part | sub-design: bathymetry item 16 (partly) | Belongs in T3? |
| T2-34 | Corrected soundings are kept as a product and surfaces are rebuilt from them (following current NOAA rather than the 2002 Navigation Surface). | agent | D150 | sub-design | sub-design: bathymetry (Soundings) | Belongs in T3 or T4? |
| T2-35 | Earlier data can guide a build without supplying values, as when priming CUBE to reject data from fish schools masking the bottom or sonar range settings that cause large detection errors. | roland | A080, D207 | sub-design | design ("Earlier data can guide a build"); sub-design: bathymetry (item 5) | Field events behind it, in his words. |
| T2-36 | A sounding rejected against a guide surface is kept and marked, because a real change in the seabed looks the same as bad data. | roland-approved | D208 | sub-design | sub-design: bathymetry (Building depth surfaces; item 7) | |
| T2-37 | Two-pass CUBE: use the first full result to guide a replay, so a fish school hitting a node first does not set its start value. | roland | A078 | sub-design | queue | Earlier rejected for fear of bias. Quote is the queue's paraphrase. |
| T2-38 | Several detections per beam (our own bottom detection, such as from water column) can feed several hypotheses from one ping. | roland | A079 | sub-design | queue | Agent's caveat: weight so one ping does not count as several. |

## Explored shortly after a mission, with all the data seen together

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-39 | After a mission, see and explore the types of data together (sidescan, bathymetry, backscatter), so a feature found in one product can be compared with the others. | roland | A044, C014 | theme | design (goal 3) | C014 was raw theme T4; belongs in T4? |
| T2-40 | One common store that existing and new processing methods can work on, including methods that use several passes and several data types. | roland | C016 | theme | design (goal 3) | Belongs in T6 (room for research)? |
| T2-41 | Operational tempo: the combined data can be explored within the robot's turn-around time, quickly enough to plan the next deployment, which may be the next day or a few hours later. | roland | A045, C012 | theme | design (goal 2) | The "between deployments" half of T1-38 (C010) is the same need. |
| T2-42 | A deployment's data (soundings and the three gridded types, rebuilt from recordings) is ready for review between an hour after it ends and the same evening. An unattended build starting at the end of the deployment is enough; a first look from live tiles may come sooner. | roland | A071, C113 | part | design (Building, "When it has to be done") | Not measured against today's build. |
| T2-43 | Shortly after a deployment, review the data in a 3D viewer where corrected sidescan and backscatter are shown with the soundings, as point clouds or surfaces. Coarser levels (pyramids) and indexes exist to make that fast. | roland | A066, C031 | theme | design, partly (coarser levels; lookups); the 3D review is not named as a use | The story that "drove a lot of this" in 2026. |
| T2-44 | An explorer shows each store's processed data with the source data behind it, to see the big picture and find where processing needs improvement. | roland-approved | D138 | part | design (the place-to-passes lookup) | |
| T2-45 | Per-deployment layers serve the operator in the field; at the office, layers of all the data are generally what is needed, with per-deployment or per-project layers made when needed. | roland | A070 | part | design (How the parts fit) | |
| T2-46 | Sidescan is kept pass by pass and any one pass can be viewed; the mosaic is a layer built from the passes. | roland; roland-approved | A075, C152 | sub-design | design (What every gridded type has) | His: "We did have to look at individual passes." "Always pass by pass" is the agent's step. Disk cost not measured. |
| T2-47 | Recording where someone searched and found nothing, and what could have been detected (as BAG's NOAA profile does): keep the door open, do not design it now. | roland; agent | A076, C163, D148 | sub-design | queue (parked); sub-design: bathymetry (parked list) | |
| T2-48 | Repeat surveys locate change over time (siltation, scour, a new object). The workflow is deferred, and when it comes it brings back a way to tell surveys of different dates apart. | field | B069 | part | sub-design: bathymetry, partly (one survey supplies a cell's value and says which) | uma#147 per-day epochs built, then removed by uma#221. |
| T2-49 | Loading a small box of pings for exploration is quick. Measured 13 to 15 s for a 50 m box, over 90 % of it opening each pass's bag, so cost grows with passes, not soundings. | field | B055 | detail | notes only (timing results) | A cache of open readers was suggested, not designed. |

## Reference data to go back on the boat for the next deployment

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-50 | Produce reference data to go back on the boat (or produce it on the boat), ready for the next deployment, so the boat can use the processed data to plan remaining coverage and for safety of navigation. | roland | A073 | theme | design, partly (Building: nightly target); getting it onto the boat is not designed | Ties to T1-15 (priors on the boat; eb#491 on hold). |
| T2-51 | In a campaign of several days, each night's rebuild is finished before the next day's survey, so the boat and operator plan from rebuilt data and not yesterday's live tiles. | roland; field; roland-approved; agent | A072, B048, C114, D112 | part | design (Building, "When it has to be done") | uma#308 "the store gets worse by surveying"; eb#491 no shore build made it back to the boat. Roland: "I think so." |

## Cleaning and a person's review

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-52 | Data cleaning is not a goal or a workflow. Marks made by automatic filters are part of the design, and a mark made by a person can still be recorded. | roland | A051, C024 | theme | design (Not goals) | |
| T2-53 | Nobody wants to clean by hand, but target searching and marine archaeology may need it to make data usable; how much weight that gets is open. | roland | A052, C219 | sub-design | open (bathymetry Open questions) | |
| T2-54 | Cleaning, by an automatic gate and by a person, needs a place: an interactive review tool (swath and CUBE-hypothesis review tied to reprocessing) was called the biggest unbuilt human-facing gap; marks accept both a gate and a person, and the explorer is the candidate home. | roland-approved; agent | B071, D092, D187 | part | dropped as a goal (design Not goals); open in bathymetry | Conflicts with T2-52. He cleaned only in Qimera, whose edits stay in its formats. |
| T2-55 | A person's mark on a sounding refers to it by name (recording and ping), and the surface is rebuilt after a mark the same way as after a correction. | roland-approved | C202 | sub-design | sub-design: bathymetry (Soundings) | Naming decided 2026-12-01; the rebuild clause is the walk's reading. |
| T2-56 | Human interventions are recorded for lineage, and alternate interpolations are kept with the operator's choice preserved. | agent | D189 | detail | design, partly (records say who decided an exclusion); alternate interpolations notes only | |
| T2-57 | A reviewer can edit correction and cleaning records in a GIS working copy (QGIS). | agent | D161 | detail | notes only (prior art) | |

## Tuning processing settings on a small area

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T2-58 | Before applying a method everywhere, pick a small box, run the real build code on its soundings with trial settings, look at the result, keep the settings as a new revision, and have the full build apply them with the same code. What gets tuned is the algorithm's settings, never the data. | roland; field; roland-approved | A077, B203, C071, D009 | part | design (How the parts fit) | mpt#36: CUBE lab settings died with the dialog. Whether it is the first thing built is not settled. |

## For Roland

**Conflicts between needs**

- T2-01 against T2-25: "replacing the traditional chain is not a goal" against your
  2026-12-09 note that automatic processing gives a hint of the final product and you would
  not oppose the hydrographic community adopting it. You were unsure whether the non-goal
  should change or go.
- T2-52 against T2-54: cleaning is not a goal, but the September verdict (R7) said a
  cleaning layer "must be added" and a review tool was called the biggest gap. The design
  keeps marks and leaves the weight of hand cleaning open (T2-53).
- T2-03 against T2-05 and T2-06: BAG is interoperability only, yet two rows set rules for
  BAG export (tracking list derived at export; 95 % uncertainty). They matter only if BAG
  export is built.

**Agent-only needs (candidates to drop)**

- T2-04 BAG and S-102 export per HSSD (already dropped).
- T2-06 95 % uncertainty on BAG or S-102 export.
- T2-09 which navigation records GSF and XTF need (open question, sensible to keep with
  T2-07).
- T2-18 a machine-readable licence per product.
- T2-19 a plain description with each exported file; T2-20 an exported surface keeps
  uncertainty and coverage (both from the product story walk, never raised with you).
- T2-24 withdrawing a source from an issued product.
- T2-32 an acceptance record of quality checks.
- T2-33 a navigation adjustment from crossings written back as a correction; T2-34
  corrected soundings as a product (both already in the bathymetry design).
- T2-56 alternate interpolations kept; T2-57 editing records in QGIS.
- Parts of merged rows: the NOAA part of T2-07 (bags are not a recognised raw type).

**Field lessons the design does not cover**

- T2-27: false deeps and flyers getting into products and flattening the display's colour
  ramp (eb#488, still open); a gate that lets false deeps through because deep reads safe.
  Nothing in the design body speaks of outliers.
- T2-26 and T2-50: the chain from survey to products back on the boat. Daily shore-side
  processing did not happen and no shore build reached the boat in 2026 (eb#491). The
  design has the targets; the chain and the trip back to the boat are not designed.
- T2-28 and T2-49: measured rebuild and box-load times are not in the design, and whether
  today's build meets "an hour to the same evening" is not measured.
- T2-10: exports tested against a real downstream reader (mt#58).
- T2-31: parallel builds need local copies of the recordings (NAS too slow).
- T2-48: change over time between repeat surveys; per-day epochs were built and removed,
  and the replacement is deferred.

**Dropped needs that a field lesson or your words still support**

- T2-54: the review and cleaning tool was dropped as a goal, but your own words (T2-53:
  target search and marine archaeology may need hand cleaning) keep the question alive.
- T2-05: only in notes and tied to the dropped BAG export (T2-04), but it comes from a
  prototype finding (a stored tracking list goes stale under relink); worth keeping if BAG
  export ever returns.
