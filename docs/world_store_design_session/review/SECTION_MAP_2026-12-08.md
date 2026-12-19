# Map of the world-store design for Roland's review (2026-12-08)

One sentence per section of `docs/world_store_design.md` at b76020f0, saying what it decides. Roland
marks the sections to open; those are taken one at a time, and a section whose sentence looks right is
not read.

Read by Roland in round 1 (2026-12-02, about the first 240 lines), with the 12-08 restructuring decided
change by change since: Goals; The aim, and who the design is for; Governing principle; Principles;
What the store holds; How the parts fit.

Not yet read by him:

| # | Section | Entries | What it decides |
|---|---|---|---|
| 1 | Terms | 11 | The words the design uses, defined once: source, record about a source, type, product, a tile's record, a build's report, level, GGGS, live session, planning depths. |
| 2 | Sources and the records about them | 10 | A source is known by its content, is never changed or required to be present, and everything done to it (corrections with time windows, exclusions, tags, a project as a selection by tag) is a separate record applied at build. |
| 3 | The store's frame | 6 | One frame (ITRF2020 at epoch 2020.0, ellipsoidal heights), every source declares its own, conversion happens on the way in, and chart datum appears only where a person reads a value. |
| 4 | Building | 14 | Every product records exactly what built it; one general build per platform reports on every recording, can stop and resume, and keeps two rebuildable lookups; a deployment is ready the same evening; a tile is never left half-written or replaced by a partial one. |
| 5 | Live data | 3 | Live tiles on the boat are part of the store and survive restarts; a new live session is normal, not a delete; the operator's live view tiles are only a display cache. |
| 6 | How tools read the store | 13 | One shared reader, without ROS, that finds products by asking, keeps unreadable apart from no data, shows changes to running tools, bounds and cancels reads; the consumer, not the store, decides which layer wins; a safety decision never reads a value that can hide a shoal. |
| 7 | What every gridded type has | 12 | Depth, backscatter and sidescan share one global tile grid and one file per tile, at the resolution the data supports, with self-describing bands, per-type rules for coarser levels and for combining passes, and sidescan kept pass by pass. |
| 8 | Features | 8 | Contacts, shorelines, boundaries and chart objects are versioned vector records with a fixed identity and positional uncertainty, and a boundary says what lies beyond it. |
| 9 | Moving data between machines | 6 | Live delivery pushes view tiles and lists the boat's live tiles; everything else is copied as files with an existing tool; records are only added, so two machines' copies combine. |
| 10 | Export | 5 | Recordings export in three forms without a built store; a product exports in the frame, datum and resolution asked for, and says what it is and the terms of its sources. |
| 11 | Open questions | 12 | What is not decided: live-to-rebuilt handover, ADRs or not, the age rule for uncertainty, disagreeing records, what counts as a pass, the form of a source's identity and of a tile's record, source tracking, tiles of one recording built on two hosts. |

Noticed while writing the map (for when the section is opened, not raised separately):

- Open question "Source tracking" (how a machine knows where a source that is not present can be found)
  is partly answered by the footprint record of 12-08, which says "where that recording is". Narrow it or
  close it when section 11 is opened.
