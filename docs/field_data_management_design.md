# Field data management design

**Status: started 2026-12-02 as a place to put questions about recordings in the field.
Nothing here is decided except the entries moved from the store's design, below.** It sits beside the world store's design
([`world_store_design.md`](world_store_design.md)), not under it: it is about the
recordings themselves, which the store is built from. Roland, when asked whether a rule
about archived recordings belongs in the store's design: "if it belongs here and not is
some other place we haven't created yet about field data management."

## What this document is for

What is recorded on a platform, how recordings get from the boat to the machines that
process them and to the archive, how anyone knows they arrived, and when disk on the boat
can be freed. The store's design says only that the raw recordings are kept and a second
copy is verified (its goal 4), and that "how the recordings themselves move is separate".

Whether this document belongs in this repository or with the platforms is not decided.

## What Roland said about last season (2026-12-02)

"The whole story is full of details, such as how to best get the data from the boat to the
operator station, or a separate machine for the processing. Last season, much was done with
scritps that ran manually and no automatic process was in place for the processing to a
product ready for the next deployment. Par of the issue with disc space is not having a
system to make sure the data makes it to the shared drive at CCOM."

## Decided, moved from the store's design (2026-12-02, unedited)

These were entries of `world_store_design.md`; their history is in its change log.

- **A correction for a recorder defect covers the recordings made before the fix and
  nothing after.** (This was the last sentence of "A recording carries what reprocessing
  and export need".)
- **A recorder fix is not finished until a correction exists** for the recordings made
  before it.
- **A recording says which software wrote it**, with versions. The 2026 recordings do not,
  and that is supplied as a record.
- **Why export matters.** In 2026 the ROS side recorded on every deployment and the survey
  software did not, and the survey software has no driver for the Garmin sidescan. Export
  works around a missing driver or nobody being available to run the survey side.
- From "Moving data between machines": "How the recordings themselves move is separate. In 2026 full bag files were trickled over a satellite link while the boat was deployed and copied over faster wifi at the dock; that technology will change."

## To deal with when this design is worked on

Nothing below is decided.

1. **Knowing which recordings are safely archived.** Proposed by the agent, not ruled: each
   machine knows which of its recordings have a verified copy in the archive; a recording
   without one is reported, so nothing is deleted to make room before it is safe, and a
   recording that never arrived is noticed.
2. **Getting recordings off the boat**: to the operator station, to a separate processing
   machine, and to the shared drive at CCOM. In 2026 full bag files were trickled over a
   satellite link during a deployment and copied over wifi at the dock.
3. **One automatic chain from the end of a day's survey to products ready for the next
   day.** Last season it was scripts started by hand. The store's design has the targets
   (review between an hour and the same evening; in a campaign, the rebuild finished before
   the next day's survey) and says the build is one general process; the chain around it is
   not designed.
4. **Which machine processes**: the boat, the operator station or a separate one.
5. **Disk space on the boat and the operator station**, including builds that have to fit
   on a nearly full disk (unh_marine_autonomy#253, cube_bathymetry#92).
6. **What a recording must carry.** The store's design says a recording carries what
   reprocessing and export need, and that the recordings alone are enough to export to the
   formats a traditional hydrographic pipeline ingests (Roland, 2026-12-02, who called this
   "slightly upstream from the scope of the stores"). Seven separate times in 2026
   something needed was not being recorded (unh_echoboats_project11#375 and six others,
   listed in the closed-issues research). Raw GPS data is the next
   (unh_echoboats_project11#495, unh_marine_autonomy#444).
7. **Recordings already rewritten.** Two fixes in 2026 rewrote bags, in place by default
   with a backup (unh_echoboats_project11#342, #307). Which copy counts as "as received",
   and how a correction record avoids being applied to a bag that already carries the fix.
8. **The archive moves.** When bags went to the NAS, every stored path dangled
   (unh_marine_autonomy#375). The store's design identifies a recording by its content and
   says a source need not be where its products are; how a machine finds a recording that
   moved is its open question "Source tracking".
9. **A deployment under time pressure**, such as a borrowed sonar with a return date: live
   data was deleted where it should have been archived (unh_echoboats_project11#482).
10. **A recording's footprint record** (from the store's design, 2026-12-08): what it holds
   (footprint and passes), its format, how conservative the footprint is, and where it is
   written when a recording is first read. Today's `marine_survey_index` computes
   conservative footprints from recorded navigation and identifies a bag by path, size and
   modification time, not by its content.

Material: `world_store_design_session/research/closed_issues_and_the_store_2026-12-02.md`
and `world_store_design_session/SCENARIOS_FROM_FIXES_2026-12-02.md`.
