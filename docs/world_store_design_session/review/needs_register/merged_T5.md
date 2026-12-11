# Needs register, group T5 merged (several machines and the links between them)

From `group_T5.md` (53 raw rows), merged 2026-12-09 into 37 rows. Origin counts: 15 rows include
`roland`, 11 include `field` (2 of them also `roland`: T5-07, T5-24), 4 are only
`roland-approved`, 8 are only `agent`; T5-21 is `roland-approved; agent`. A raw row that holds
two needs is listed under both (A175, A177, D095, D097, D124).

## Stores on several machines

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-01 | Support stores on more than one machine, some linked by connections with little bandwidth (satellite). This follows from the store being made for marine robots. | roland | A170, C009 | theme | design (Goal 1; "Moving data between machines") | "From that falls out the goal of supporting stores on multiple machines, some linked with bandwidth limited connections." |
| T5-02 | The design speaks of roles (the machine that builds live, the archive, review, a copy), never of actual machines except as examples. Which machine plays which role is written in the platform's own setup. | roland-approved | D113 | part | design ("How a build runs") | Amended 2026-09-16 after a field observation reversed the expected order of work. |
| T5-03 | Store operations are one general process; a platform holds only its configuration. Store scripts kept per platform drift apart and break. | field | B134 | part | design ("How a build runs": no platform keeps its own build script) | eb#352, eb#382 two sibling scripts; eb#465, eb#490 build_bathy_store.sh rejected current layer names and used a stale bag folder. Belongs in T3? It is about building. |

## Several boats in one area

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-04 | Several boats working the same area at the same time should be supported soon. It is on the long-term roadmap and need not be built today, but the design must not rule it out, and decisions made now are checked against it. | roland | A009, B045, C003, D124 | theme | design (opening) | "It should probably support it soon. It is on our long-term roadmap so not something that needs to be implemented today." From closed issues simulation#88, cube#167, mru#49. |
| T5-05 | To settle when several boats are taken up: whether one boat sees another's data during a survey and by what path; a `map` frame anchored differently on each boat; credit for coverage per boat; tiles of one place built on different machines. | roland | D124 | theme | notes only (roadmap notes); partly open (open question on tiles built on different machines; navigation data design item 5) | Coverage credit per boat (simulation#88) and sharing between boats are only in the roadmap notes. |

## Where a product is built, and copies of it

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-06 | Where a surface is built depends on the link. When the link is expensive (BizzyBoat docked overnight far from the operator station, all transfer over Starlink charged by use), the boat and the operator station each build from the recordings they hold. Otherwise one machine builds and the others copy the result. The same build runs in either place. | roland | A171, C108 | part | design ("How a build runs") | Comes from the 2026 season. |
| T5-07 | A copied product can stand in for a rebuild, and two machines can tell whether they hold the same surface or which is more complete. | roland; field | C102, B139 | part | design ("What the record is for") | Field: stores on salmon, gabby and the development machine drifted apart; one rebuild was left incomplete and a hand copy fixed a prior by accident (2026-07-01, 2026-09-02, eb#491). |
| T5-08 | A boat can add its own data to a tile it received from elsewhere; the tile is marked as not the same as a rebuild from scratch. When a newer version of that tile arrives, the boat builds again from the newer one plus its own data not yet in it. | roland | C118 | part | design ("Writing tiles") | Quote is the queue's summary of your 2026-10-05 point: "design must stay open to it". |
| T5-09 | Copying stores moves files and settles nothing. Which copy is more complete is decided from what each was built from (a build whose inputs include all of the other's wins); copies that cannot be compared are both kept and a person decides. | field; agent | B137, D093 | part | design, partly (a product's record tells which copy is newer or more complete); the "more inputs wins" rule dropped (roadmap notes "not carried over") | Prototype component 11: the more-complete side was copied over cleanly (114 files); when both sides corrected a tile, 372 conflict pairs, judged not comparable. D093 was proposed 2026-09-17 "Roland to confirm" and never confirmed. The open question in T5-11 proposes a rebuild instead. |
| T5-10 | A build with more inputs but older code or provisional position data counts as not comparable, not as the winner; the rule says which record fields take part. | agent | D094 | detail | dropped (with T5-09's rule, roadmap notes) | |
| T5-11 | Open, proposed and not decided: tiles of the same recording built on different machines are never added together; the answer is a rebuild. The same for two copies of a tile where neither was built from everything the other was. | agent | C190 | part | open ("Tiles of the same recording built on different hosts") | Agent 2026-10-05, "not ruled". |

## Copying stores between machines

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-12 | Two ways of moving data are fine if that is easiest: the present scheme for live data, and file copying for the rest, each with an existing tool where possible. Between machines that hold stores, tiles, soundings and features are copied as files with a tool such as rsync or rclone; the store has no transport of its own. | roland; roland-approved | A173, C167 | part | design ("Moving data between machines", "Store sync") | "if an easy path is rsync for non-live data but what we have now for live data works, then that sounds like two models to me. Can we use existing tools for either scenario?" Live delivery stays in T1. |
| T5-13 | Do not dismiss a tool for the wrong reason: Zenoh could be used outside the ROS middleware. It is an implementation detail and does not belong in the design. | roland | A174 | detail | queue (Zenoh as one tool for live delivery and store copying; research first) | |
| T5-14 | Borrow ideas from rsync and make, which resume where they stopped (write beside then rename, skip finished work). | roland | D097 | detail | design ("A build can be stopped and resumed"; the tool not chosen) | D097 also calls git-annex a "maybe" for source tracking; that part is T5-24. |
| T5-15 | A product's record tells which copy is newer or more complete, and a receiver never deletes a tile it did not get from that sender: a machine's own data is safe from another machine's list. | field | C164 | theme | design ("Moving data between machines") | cube#106: a boat listed only the tiles in its memory, and the operator's display deleted the rest. |
| T5-16 | Which layers are copied is chosen per machine. A layer made for a trial or one project goes to another machine only when someone sends it. A layer can be removed and its definition kept. | roland-approved | A176, C168 | part | design ("Moving data between machines"; "How the parts fit") | |
| T5-17 | The folder layout is part of the agreement between copies: a store folder is never renamed on one side, because file copying does not track renames (one rename became 184 deletes and 184 copies). | field; agent | B136, D095 | detail | notes only (prototype log; roadmap notes) | Prototype component 11, 2026-09-21. Not in the design. |
| T5-18 | Write only the records that changed, and never copy derived files that are not the same byte for byte on every build, or every build looks like a change to everything. | field; agent | B138, D095 | detail | design, partly (the two lookups are derived and never copied); "write only changed records" notes only | Prototype component 11: the catalog writer rewrote every item each build; only 14 of 153 conflicts differed in content; index files differed byte for byte. |
| T5-19 | For the boat leg, copy in one direction only, to avoid accidental two-way failures; comparisons ignore boat clocks. | agent | D157 | detail | notes only (prior art) | Live delivery is one-way in effect; the copying rule is not in the design. |

## Records added on two machines

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-20 | Records about sources (corrections, exclusions, tags, footprints) move between machines the same way tiles do. | roland-approved | A175 | part | design ("Moving data between machines"; "Building", footprint records) | |
| T5-21 | Records are added, never edited in place, so copies from two machines combine without one overwriting the other (names carry where they were made). Where two records disagree, both are kept, the build reports it and a person decides. A feature changed on two machines keeps both versions. Corrections written offline on a boat merge with conflicts found. | roland-approved; agent | A175, C169, B140, D160 | part | design ("Two machines can each add records"; "Store sync") | B140 from ADR-0005 D4, D7; D160 from the prior-art notes. |
| T5-22 | Open: which record a build uses when two disagree, until a person has decided. | roland-approved | C183 | part | open | |

## Sources that are not on this machine

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-23 | Sources will not always be in one place (moved to a share drive at the office, moved off the boat). Products made on or copied to the boat may no longer be rebuildable there, so missing sources must be OK and handled gracefully. | roland | A097 | theme | design (a tool says when a recording is not on this machine; footprint records work where the recordings are not) | "products that are generated on the boat, or copied there, may no longer be rebuildable there. So missing sources should be OK and handled gracefully." Belongs in T3? It is also about sources. |
| T5-24 | Open: how a machine knows where a source that is not present can be found. Your idea: identify it by content, a rebuild checks sources first, locations listed per machine like git remotes, git-annex "maybe". When the archive moves, indexes and records must not be left pointing at dead paths. | roland; field | C189, B099, D097 | part | open ("Source tracking"); sub-design: field data management (item 8) | uma#375: bags moved to the NAS and every stored path dangled. Quote is the queue's summary of your 2026-10-05 point. |

## Getting recordings off the boat (field data management)

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-25 | How recordings get from the boat to the operator station, a processing machine and the CCOM shared drive is handled outside the store, in field data management, and kept generic in the goals because the technology changes. In 2026 full bags were trickled over Starlink while the boat was deployed and copied over faster wifi at the dock. | roland | A172, C170 | sub-design | sub-design: field data management (item 2) | "Such technology can change, so keeping the details generic in the goal seems right to me." |
| T5-26 | Decide which machine processes the data (the boat, the operator station or a separate one) and how recordings reach it. Last season much was done with scripts run by hand and nothing was automatic. | roland | A177, B050, C262 | sub-design | sub-design: field data management (items 2, 3, 4; nothing decided) | "The whole story is full of details, such as how to best get the data from the boat to the operator station, or a separate machine for the processing." |
| T5-27 | Each machine knows which of its recordings have a checked copy in the archive (the CCOM shared drive), because disks filled partly when nothing made sure recordings got there. Nothing is deleted to free space before it is safe, and a recording that never arrived is noticed. | roland | A177, B051, C261 | sub-design | sub-design: field data management (item 1, proposed, not decided) | "Par of the issue with disc space is not having a system to make sure the data makes it to the shared drive at CCOM." The mechanism is the agent's proposal; you said "I think so, if it belongs here". |
| T5-28 | salmon is the checked second copy; the NAS is not trusted. Raw recordings are kept because some stores (multibeam backscatter among them) can only be rebuilt from them. | roland | B096 | sub-design | notes only (prototype log; ADR-0007 D1); the goal is in the design (Goal 4, R-08) | Your ruling of 2026-09-18 as the log records it. Field check 2026-09-21: all 3,374 common files identical between salmon and the NAS. |
| T5-29 | Copying recordings off the boat is partial and unreliable today (copies cut off mid-transfer, wrong paths, machines that cannot push); an incomplete copy must be detected. | field | B097 | sub-design | sub-design: field data management (item 1 only in part, not decided) | 2026-09-02 salmon: four files cut off mid-copy; eb#425 bags landed elsewhere; eb#476 mercat cannot push; rsync missing on a Windows machine. |
| T5-30 | Moving recordings to shore over Starlink leaves room for the live link; docked wifi is tried first; no cloud credentials on the boat. | agent | B098 | sub-design | notes only (prototype log) | From a 2026-09-18 conversation; no sign of your approval. |
| T5-31 | Archived recordings are read-only, so a fix written into them in place fails; trusting a copy enough to drop the local one is your policy call. | field | B102 | detail | notes only (prototype log) | git-annex trial 2026-09-18: appending gave "Permission denied"; dropping was refused. You asked on 2026-10-02 whether a bag should be set read-only once written. |
| T5-32 | Decide whether salmon's logs are put under git-annex in place. | agent | D119 | detail | notes only (roadmap notes) | |
| T5-33 | Manage disk space on the boat and the operator station; builds must fit on a nearly full disk. | field | C264 | sub-design | sub-design: field data management (item 5) | uma#253, cube#92. |
| T5-34 | Under time pressure (a borrowed sonar with a return date) live data is still archived, not deleted. | field | C266 | sub-design | sub-design: field data management (item 9) | eb#482. |

## What a boat holds, and moving data without a link

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T5-35 | Say what a boat should hold: an area, a range of levels, and when to refresh, decided by comparing records. | agent | D158 | part | design, partly (which layers are copied is chosen per machine); area and levels notes only (prior art) | |
| T5-36 | A build can be taken to a boat with no link (on a removable disk), sending only the files that changed. | agent | D155 | part | notes only (prior art) | |
| T5-37 | A boat's copy can be one package per field trip (tiles, features, index), with a defined step for reconciling it afterwards. | agent | D156 | detail | notes only (prior art) | |

## For Roland

**Conflicts between needs**

- T5-09 and T5-11: the prototype compared copies by what each was built from, and the more
  complete one won (field result, agent rule, never confirmed by you). That rule was dropped; the
  open question now proposes a rebuild whenever two copies cannot be compared. The design keeps
  only "the record tells which copy is newer or more complete", with no rule for which one a
  machine uses.
- T5-06 and T5-11: when the link is expensive, boat and station each build from what they hold
  (your rule); the open proposal says tiles of the same recording built on different machines
  are never added together. With several boats (T5-04, T5-05) both cases arise at once.
- T5-08 and T5-11: a boat adding its own data to a tile it received is a tile built partly
  elsewhere; check the proposal does not forbid what you asked the design to stay open to.
- T5-12 and T5-13: two ways of moving data, each with an existing tool, against Zenoh as one tool
  for both (queued for research).
- T5-19 and T5-21: copying the boat leg one way only would stop corrections written on the boat
  from coming back.

**Agent-only needs (candidates to drop)**

- T5-10 (dropped already), T5-11 (open proposal), T5-19, T5-30, T5-32, T5-35, T5-36, T5-37. None
  traces to words of yours or a field event.

**Field lessons the design does not cover**

- T5-17: never rename a store folder on one side (one rename recopied every tile); only in the
  roadmap notes.
- T5-18: write only records that changed; only in the notes (the design says derived lookups are
  not copied).
- T5-29: copies cut off mid-transfer must be detected; field data management item 1 touches it,
  undecided.
- T5-31: archived recordings are read-only, and dropping a local copy is your policy call; only
  in the prototype log.
- T5-33, T5-34: disk space and archiving under time pressure; listed in the field data
  management stub, nothing decided.
- T5-24: the archive moving (uma#375); still an open question.

**Dropped needs still supported**

- T5-09: the "more complete copy wins" rule was dropped from the roadmap notes, but the prototype
  result (component 11) and your own wish that one machine build and others copy (T5-06, T5-07)
  both need some rule for which copy a machine uses. Today the design says only that the record
  tells which is more complete. T5-10 went with it.
