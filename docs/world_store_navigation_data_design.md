# World store: navigation data design

**Status: started 2026-12-02 as a place to put navigation-data questions. Nothing here is
decided except the entries moved from the store's design, below.** Roland, in the review of the store's design: "we need a sub-design for the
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
  Tracked in rolker/unh_echoboats_project11#495 (opened 2026-12-02). Today the SBG driver's
  config on BizzyBoat has no raw log enabled; the driver offers `log_gps1_raw`, published
  as `sbg_driver/SbgGpsRaw` (a header and bytes).
- **Decide how raw GNSS data is carried in a bag.** Tracked in
  rolker/unh_marine_autonomy#444 (opened 2026-12-02).
- **The second receiver, the CUAV C-RTK 2HP**, cannot supply raw data through the flight
  controller as connected today (a Unicore UM982 over DroneCAN; ArduPilot's raw logging
  covers u-blox and Septentrio only). Whether one of its own ports can output raw
  observations is not verified. Findings and sources are in issue 495.

## Decided, moved from the store's design (2026-12-02, unedited)

These were entries of `world_store_design.md`; their history is in its change log.

*From "The store's frame":*

- **Every source declares its frame and epoch.** For an RTK position that is the correction
  network's frame, read from the recorded correction stream where possible.
- **Costs accepted with this choice:** US products and correction networks are NAD83(2011),
  so a time-dependent transformation is needed in any case; holding a fixed epoch means
  correcting for plate motion, about 12 cm in New Hampshire for 2026 data; and expecting
  NATRF2022 to be close to this frame is a bet until NOAA publishes.

*From "Live tiles and rebuilt tiles" and "Building from recordings":*

- **A rebuild is as complete as the recording allows.** A ping with no usable position is
  left out, and the build's report holds the counts: pings used, pings dropped, and why. The
  reader looks across the boundary between one bag and the next for position data, so a
  ping at the start of a bag is not dropped when the previous bag could place it.
- **A build checks what it can.** It compares sensor clocks against each other and flags a
  recording whose offset is outside a threshold.

*From the store design's open questions:*

- **Whether intermediate results are stored**: the boat's position against time, and sensor
  samples before a position is applied. Set aside on 2026-10-01. Finished soundings are
  stored (2026-12-01); these earlier stages are not.

## What rolker/ice_cube learned (read 2026-12-02)

Roland: "My experience with rolker/ice_cube has me want to record raw GPS data from the SBG
next season so we can post-process it." The agent read, in a clone of the public
repository: `docs/howto/base-station.md` and `docs/howto/rtk-test-2026-10-26.md` in full,
the first 135 lines and the limits of `docs/howto/ice-cube.md`, and the lines of
`docs/log.md` and `logger/README.md` that mention raw data, post-processing or frames. The
code was not read. Numbers are that project's own, from a land survey with a pole, on a
state network about 25 km from the nearest station and later on a base of its own.

**Why raw data has to be recorded**

- A log of positions without raw measurements "cannot be reprocessed". That project's
  first RTK test had only such a log.
- Real-time and post-processed heights agreed to about 3 cm once a fix was more than 90 s
  old. The first one to two minutes after a re-fix from a long float could be 10 to 30 cm
  off while reporting fixed.
- A link that drops data hurts post-processing more than the real-time fix: Bluetooth lost
  0.8 % of positions and about 11 % of raw epochs, and only 35 % of epochs then fixed in
  post-processing. Raw data is logged at the receiver, or over a link that does not drop.
- Raw logs are never changed, and always hold the antenna's position.

**What the receiver's own accuracy figure misses**

- On the network, height drifted 8.4 cm over 10 minutes while the receiver reported RTK
  fixed with about 1 cm vertical accuracy. Short-term scatter was about 0.5 cm, so
  averaging longer at a point did not remove it.
- The reported sigma matched the scatter within a stretch and missed both the drift over
  minutes and the offsets between correction sources.
- Switching correction source left lasting offsets of several centimetres, not short
  transients. After a switch the receiver kept reporting fixed for 5 to 20 s on
  corrections from the old stream. Stale corrections biased height a few centimetres low.
- So: a position's fix state, the age of its corrections and the identity of its
  correction source are part of the record, and the reported sigma is not the position's
  uncertainty.

**Frames**

- The network's positions were in NAD83(2011) at epoch 2010.00; the project's own base is
  in ITRF2020 at the epoch of observation. At that site the two differ by more than a
  metre in north and in height. Measured on one spot with both, the difference matched
  the published transformation within 5 cm.
- "Record which, with the frame and epoch, next to every coordinate", including whether a
  height is at the antenna's phase centre or its reference point.
- A frame check by label is not enough: two surveys labelled with the same frame on
  different base coordinates will be differenced as if they agreed.
- A base's survey-in average was 1.5 m too high while claiming 1.2 cm. Its coordinate came
  from PPP on days of raw data (RINEX made with RTKLIB, submitted to CSRS-PPP).
- Every coordinate put into a receiver is logged, and checked against what the receiver
  then transmits.

**A bias shared by a whole pass**

- That project's estimator (after CUBE) treats the dominant error as a slowly varying
  vertical bias shared by every point of a pass. It estimates one bias per pass from
  where passes cross, with a prior so that a pass with too little overlap is held at zero
  and reported as such; without the prior, an earlier tool "invented about 15 cm of drift"
  on a stable session.
- "The bias part does not average down inside a pass: ten points from one pass are not ten
  independent measurements." A node's uncertainty keeps a noise part and a bias part.
- This is the same point as the shared-error floor in the bathymetry design's list (item
  1), reached from a different direction.

**What this suggests for our recordings** (the agent's reading, not decided)

- Record the raw GPS measurements on the boat, and the base's or network's raw or
  correction data needed to process them.
- Record with every position: fix state, correction age, correction source, and the frame
  and epoch of the corrections.
- Treat the time since a re-fix as a quality input: positions in the first minutes after
  one are suspect.
- Carry a pass-wide position bias as its own part of a sounding's uncertainty.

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
