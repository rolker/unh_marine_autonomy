# Walking the target-search story through the design (agent's draft, 2026-11-30)

A first pass by an agent, written while Roland was away from the session, for him to read and
correct. **Not discussed with him; nothing here is decided.** The story, in his words
(2026-11-30):

"We were out mapping using ss and mbes to try to find a sunken object. I wanted to be able to
shortly after a deployment is to review the data in a 3D interface where corrected products
such as sidescan and backscatter could be viewed in context with the soundings as either
pointclouds or surfaces. That is where the pyramids and indexing comes from, to be able to
efficiently explore the data."

Each step says what the design document provides ("has"), what was agreed on 2026-11-30 and
is not in the document yet ("agreed, not written"), and what is missing ("gap"). Code facts
were read on 2026-11-30 from the Rolling tree on this machine; the survey explorer
(`marine_perception_tools`) is not checked out here, so what is said about it comes from the
October inventory in `RESUME_HERE.md` section 5 and was not re-checked.

## The steps

1. **The deployment ends and its recordings reach the machine used for review.**
   Has: where a surface is built is a choice (the boat builds and tiles are copied, or the
   review machine builds from the recordings it holds); store sync by an existing tool.
   Gap: "shortly after" has no number, and rebuild speed has not been measured on the boat
   or the operator machine.

2. **The corrections that are already known apply to the new recordings without anyone
   editing anything.**
   Has: corrections are records applied at build; a correction for a recorder defect covers
   the recordings made before the fix.
   Gap, small: nothing says a correction can be open-ended ("from this date until a fix"),
   which is what makes it apply to a recording made today.

3. **The day's sound-speed cast is brought in and used.**
   Has: water measurements say how they were obtained; which one a build uses is the
   pipeline's choice and the tile's record names it.
   Gap: none at this level. The choice rule itself is not designed.

4. **Depth, backscatter and sidescan are built for this deployment.**
   Agreed, not written: a layer per deployment in the field.
   Has: a build reports an outcome for every recording; backscatter is made comparable
   before combining.
   Gap: the sidescan build uses the depth surface to place its samples (the mosaic's
   `--bathy-store` mode, read in its README), so the layers have an order and the sidescan
   layer's record has to name the depth layer it used. "A layer can be a source for another
   layer's build" is in the picture draft only.

5. **Coarser levels are built for all three types.**
   Has: every gridded type has coarser levels, by a rule that belongs to the type.
   Gap: the sidescan rule is only a placeholder (default image zoom-out, Roland 2026-10-05,
   in the side-thoughts queue). Today's code: uma#390 (backscatter overviews) and uma#389
   (stale depth pyramids) are open and on hold.

6. **The 3D tool opens the area and shows surfaces.**
   Has: products are found by asking the reader; reads are bounded by the box and level and
   can be cancelled; mixed levels; coarse cells shown until finer data loads; bands by
   meaning.
   Gap: none found.

7. **Sidescan and backscatter are shown on the depth surface.**
   Has: one tile grid for every type, so the same place has the same address; one frame.
   Gap: none in the store. Sidescan tiles will be finer than depth tiles for the same
   place; putting one on the other is the tool's work.

8. **Earlier data and the chart are shown as context, apart from this deployment.**
   Has: store access gives each layer on its own; the consumer owns the order.
   Agreed, not written: this deployment is its own layer, so it is always separable.
   Gap: none found.

9. **The soundings are shown as a point cloud around something of interest.**
   Has: "a tool reads the store for what the store holds, and the recordings only for what
   it does not, such as the individual pings."
   **Gap, the largest in this story.** The store holds no soundings. To show them the tool
   has to find the recordings that cover the place, read the pings, and apply the same
   corrections, position and sound speed that the build applied. In the design:
   - nothing names the index from a place to the recordings that cover it. It exists
     (`marine_survey_index`: pass intervals per tile, read in its README) and it identifies
     bags by path, size and modification time, not by content;
   - nothing says the points a tool shows carry the same corrections as the tiles. In
     October no C++ reader applied a time offset; corrections existed only in scripts that
     rewrite bags;
   - nothing bounds the time. In October a box of pings took 13 to 15 s, over 90 % of it
     opening bags.
   Two ways to close it, for Roland to weigh:
   (a) keep reading recordings, and make the shared part of that reading (finding bags,
   corrections, time, position) part of the design, with the index named and a time budget;
   (b) make corrected, positioned soundings a product the build writes, per deployment, in
   tiles like everything else. That is not rev 3's stored observations (samples before a
   position is applied), which were set aside; it is the finished points. It guarantees the
   points match the surfaces, at a cost in disk and build time that has not been measured.

10. **Each pass over the object is looked at separately, from its own direction.**
    Has: backscatter and sidescan are not averaged across passes by default.
    Gap: within one layer there is one tile per place, and whether sidescan keeps one best
    sample or several passes side by side is open (register Q14). A layer per deployment
    does not separate passes within a deployment. An ad-hoc layer for one pass would, if a
    selection can be a time window inside a recording and not only whole recordings. The
    survey index already records pass intervals.

11. **A contact is marked.**
    Has: a feature has an identity, names the data it was found in, carries a position
    uncertainty, and a change is a new version.
    Gap: nothing records where someone looked and found nothing (read-through finding 8).
    For a search that is half the result.

12. **The contact is compared across sidescan, depth and backscatter.**
    Has: goal 3; one grid and one frame.
    Gap: none found.

13. **A bad sounding near the object is marked so it stops distorting the surface.**
    Has: a mark made by a person can be recorded (non-goals); how much weight manual
    cleaning gets is an open question that names target searching.
    Gap: a mark needs a sounding's identity, which is in the roadmap notes and not in the
    design; and the surface has to be rebuilt after a mark, which is the same loop as any
    correction.

14. **The next deployment is planned from what was seen.** Outside the store.

## What the walk shows

- Steps 6, 7, 8 and 12, the display side, are supported. The pyramids and the common grid do
  what the story asks.
- The largest gap is step 9: point clouds of soundings. It is the part of the story that
  most needs what was set aside on 2026-10-01.
- Steps 10 and 11 show two smaller gaps that matter for a search in particular: passes, and
  a record of where was searched.
- Step 4 shows that layers depend on each other, which the document does not say yet.
- "Shortly after a deployment" has no number, and nothing has been measured against it.

## Questions this leaves for Roland

1. Soundings as a product the build writes (b), or read from the recordings each time (a)?
2. How short is "shortly after a deployment": an hour, the same evening, the next morning?
3. Is looking at one pass at a time a need of this story, or is one best image per place
   enough for a first review?
4. Should a search record where was looked and nothing was found?

## Discussed with Roland, 2026-12-01

Question 1 put to him with a table of (a) against (b) and the agent's recommendation of
(b), noting that rebuilding as the default (settled the same morning) and the lab story are
two more reasons for it, and that disk and build time are not measured. Roland: "let's go
with b". So the build writes corrected, positioned soundings as a product. Wording for the
design document proposed to him next; questions 2 to 4 still open.

Written into the design document on his yes the same day (see its change log, 2026-12-01).
Left out and not ruled: the file format, whether a sounding carries its backscatter value,
whether rejected soundings are kept with a mark. The index from a place to recordings (step
9's first missing piece) is no longer needed for the point cloud; whether it is needed for
anything else is not examined.

Question 2 (2026-12-01). Put to him as three rows: within minutes of docking (build on the
boat during the deployment), about an hour (a fast build once the recordings arrive), the
same evening or next morning (an unattended build). Roland: "between an hour and same
evening". A line for the design document proposed, waiting for his yes.

Question 2 written into the design document on his yes (time target entry).

Question 3 (2026-12-01). Put to him as three rows: one best image per place; passes on
request (a layer per pass built when asked, needing selection by time window); passes
always. The agent recommended the middle row. Roland: "We did have to look at individual
passes." The agent then changed its recommendation to keeping sidescan pass by pass always,
because a pass built on request would have to be read from the recordings while he waits;
wording proposed, waiting for his yes.

Question 3 written into the design document on his yes (see its change log). The agent's
disk estimate, two to three times the mosaic for a search pattern, is not measured.

Question 4 (2026-12-01): PARKED, door left open. The agent proposed a reviewed area as a
feature (outline, who, when, which layers, result; a second review is a new version) and
asked whether last season needed it. Roland: "We didn't do a lot of post-review. We did
mark aome targets as they were surveyed. TO be honest, we didn't have all the pieces in
place to do a good target search during or post deplyment so I'm not sure what we will need
if we do this again, so maybe not close the door on this, but not worry too much about it
now." Nothing written into the design document. Nothing in the design prevents it: a
reviewed area would be one more kind of feature. Noted from his answer: targets were marked
during the survey, so marking a contact from live data is a real use.
