# Walking the "product for someone not versed in ROS" story (agent's draft, 2026-12-01)

**Status: the agent's own walk, written before discussing it with Roland. Nothing here is
decided and nothing was changed in the design document because of it.**

The story, in Roland's words (2026-11-30): "Another user story is someone who is not versed
in ROS who wants a product from the data. That could be surfaces that are processed, so
geotiffs that can easily be used in traditional software for example, or exports of the raw
data into formats commonly used for that data product."

## The steps

1. **The person says what they want: a depth surface for a project's area.**
   Has: a project is a selection of recordings by tag; a layer for one project is made when
   someone needs it; products are found by asking the reader.
   Gap: none in the store. Who runs the export is not said (see the questions).

2. **They receive a file their software opens.**
   Has: goal 4, "a store product can also be exported as a single file for sharing or for
   viewing in other software. That is a copy of what the store holds, with its frame and
   build record."
   **Gap, the largest in this story.** A copy "of what the store holds, with its frame" is
   in ITRF2020 at epoch 2020.0 with ellipsoidal heights, on the store's tile grid, possibly
   at mixed levels. Someone working in traditional software usually wants a projected
   coordinate system they name, depths relative to a chart datum, and one resolution. The
   design says conversion to chart datum happens "only at import and where a person reads a
   value" ("What follows from the goals"); it does not say an export converts, or what the
   exported file then says about itself.

3. **The file says what it is.**
   Has: the export carries the build record; every product says when its data was observed.
   Gap: the build record is written for the store. Whether the person gets something they
   can read (which survey days, which corrections, what uncertainty means) is not said.

4. **They want the uncertainty and the coverage with it.**
   Has: bands by meaning; an uncertainty says which kind it is.
   Gap: none found, if the export keeps the bands.

5. **They want the sidescan as an image.**
   Has (since 2026-12-01): sidescan kept pass by pass, the mosaic a layer built from them.
   Gap: none found. The same frame question as step 2.

6. **They want the points, not the surface.**
   Has (since 2026-12-01): corrected, positioned soundings are a product.
   Gap: export of soundings in a common point format is not mentioned. The design names
   only exports of recordings (GSF, XTF) and of a store product "as a single file".

7. **They want the raw data in the format their processing software reads.**
   Has: export of recordings has three forms (as recorded; with filters applied; with
   corrections applied), to formats such as GSF and XTF.
   Gap: none at this level. Which formats exist today is roadmap work.

8. **They want the contacts.**
   Has: features are vector data with identity, versions and position uncertainty.
   Gap: export of features is not mentioned.

9. **Later they ask which version they were given.**
   Has: there is no "published" state; a frozen version is an export with its build record;
   a layer's definition has numbered revisions.
   Gap: nothing says the store remembers that an export was made, so the question can only
   be answered from the file the person kept.

## What the walk shows

- The store side of this story is supported: finding, selecting by project, bands, the
  three forms of recording export.
- The largest gap is what an exported product looks like to someone outside: its
  coordinate system, its vertical reference and its resolution (step 2).
- Smaller gaps: export of soundings and features is not mentioned (steps 6, 8); a readable
  description with the file (step 3); whether the store remembers its exports (step 9).

## Questions this leaves for Roland

1. Does an export convert to the coordinate system and vertical reference the person asks
   for, or hand over the store's own frame and leave conversion to them?
2. Who runs the export: someone who knows the system, on the person's behalf, or the person
   themselves with a tool that needs no ROS?
3. Should soundings and features be exportable in common formats, the same as surfaces?
4. Should the store keep a record of each export made?

## Discussed with Roland, 2026-12-01

Question 1: the agent recommended that export converts and that the file names the
transformation and datum model used. Roland: "yes, export should convert". Wording for the
design document proposed, waiting for his yes.

Written into the design document on his yes, with his note: "we already have tools to use
vdatum as well as user defined datums which we used for massabesic". The agent read
`marine_vertical_datum/README.md` in the Rolling tree: a ROS-free library that resolves
chart datum (MLLW, optionally MHHW) by a chain of lake value, override polygons, VDatum
grids, fallback polygons. Two things seen there, not raised with Roland yet: its README
states heights "relative to the WGS84 ellipsoid", which is the ambiguous label the design's
frame section rules out; and it says conversion happens at import time only, while the
design now also converts at export.

Question 2 (2026-12-01): the agent set out "someone exports for them" against "they export
it themselves" and recommended a middle position: the reader and the export do not depend
on ROS, so self-service stays possible, without promising a self-service tool. Roland: "the
middle position works, they'd mostly ask for a file for now". Wording proposed, waiting for
his yes.

Question 2 written into the design document on his yes. Questions 3 and 4 (2026-12-01),
Roland: "yes to both". Question 3: one sentence added to the export entry (every kind of
product, no formats named). Question 4: the store keeps no list of exports; row added to
the side-thoughts queue. Step 3's gap (a description a person can read, with the file) was
not raised with him. This walk is finished.
