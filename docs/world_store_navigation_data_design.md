# World store: navigation data design

**Status: started 2026-12-02 as a place to put navigation-data questions. Nothing here is
decided.** Roland, in the review of the store's design: "we need a sub-design for the
handling of navigation data. My experience with rolker/ice_cube has me want to record raw
GPS data from the SBG next season so we can post-process it."

## What this document is for

How position, attitude and time reach the store: what is recorded, how it is corrected or
post-processed afterwards, and how its uncertainty is carried. What every type shares is in
[`world_store_design.md`](world_store_design.md).

## Needed before the 2027 field season

- **Record the raw GPS data from the SBG**, so that positions can be post-processed. This
  is a change to what is recorded, so it has a date: recordings made without it cannot be
  given it later. The store design's rule applies: a recording carries what reprocessing
  and export need.

## To deal with when this design is worked on

Nothing below is decided. Each item says where its material is.

1. **Post-processed navigation.** What a post-processed trajectory is in the store's terms
   (a source, a correction record, or a product), how a build chooses between the recorded
   and the post-processed position, and how tiles built from one are told from tiles built
   from the other. What was learned in rolker/ice_cube was not looked at by the agent.
2. **What the raw GPS data is**, exactly: which messages the SBG can log, at what rate, and
   whether the base station's data is also needed and recorded.
3. **The boat's position against time as a stored intermediate.** Set aside on 2026-10-01
   (an open question in the store's design, "Whether intermediate results are stored").
   Post-processing may be the reason to bring it back.
4. **The frame a position is really in.** The store's design says every source declares its
   frame and epoch, and for an RTK position that is the correction network's frame.
5. **Nothing stored passes through the `map` frame.** From closed issues (mru_transform#49,
   the open mru_transform#48, unh_echoboats_project11#459 and #471): the map frame is
   anchored at the first fix and is a flat plane, which put the boat 34 m below the datum
   plane. See `world_store_design_session/research/closed_issues_and_the_store_2026-12-02.md`,
   rule 6.
6. **Clocks and latency.** A clock that steps by whole seconds inside one recording
   (unh_echoboats_project11#342); measured latency per motion sensor (#441). Same report,
   rule 10.
7. **Position uncertainty**, and how it becomes the horizontal uncertainty of a sounding
   and of a tile (the bathymetry design's list, item 3).
8. **Navigation that is not RTK GPS.** The store's design says nothing should assume it:
   underwater vehicles are meant to be supported.
9. **Export.** Which navigation records a traditional hydrographic pipeline needs in GSF or
   XTF, and whether today's recordings hold them.
