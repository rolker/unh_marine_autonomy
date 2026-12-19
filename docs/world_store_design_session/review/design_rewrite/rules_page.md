# World store design: rules for every theme

Draft, assembled 2026-12-19 from the wording Roland kept on 2026-12-09 (DECISIONS.md, groups
P and R). Nothing on this page counts as kept here until he has seen it in place; each rule
carries its own mark. Changes agreed since then are applied: "flag" for soundings, "can"
for abilities, no dates or plans.

## 1. Misleading data

*(kept 2026-12-19)*

A client needs to be able to tell what data the store holds for a place and what it
doesn't. When the reader answers a request, it reports each of these cases separately from
real data and from each other:

- a place that was never surveyed;
- a place that was surveyed where nothing was found;
- a product built from older inputs than the store now holds, which needs a rebuild;
- a tile that could not be read, or a layer the reader does not recognise;
- a store that could not be found at the configured location.

The reader doesn't pass any of these on as a depth or as an empty result. A build or
download that failed must not be recorded as current. For sources fetched from outside,
such as charts, the store records when they were last checked against the publisher. Every
value is stored with the date it was observed, so a client can judge its age itself. The
store doesn't decide when data is too old. What a client does in each case is its own
decision; for example, whether unsurveyed water is an obstacle is up to the costmap.

## 2. Losing data

*(kept 2026-12-19)*

Most of the store is built from recordings, so a lost or damaged tile can usually be
rebuilt. A few things can't be rebuilt and need protecting:

- corrections, exclusions, tags and footprints, and the flags a person has put on
  soundings, which are written by people or tools and aren't kept anywhere else;
- tiles on a machine that can't reach the recordings they came from, such as live tiles on
  the boat before the bags have been copied off;
- data a builder holds in memory that hasn't been written to disk yet.

The store's tools must not delete or overwrite the records and tiles in the first two
cases. A builder writes its data to disk before it drops that data from memory. Keeping the
recordings themselves safe is handled by field data management.

## 3. Running on the boat

*(wording kept 2026-12-09; not yet reviewed on this page)*

On the boat, real-time navigation comes first. The store's programs must leave it the
memory and processor time it needs, so their memory use and message sizes have fixed limits
that don't grow with the size of the store. The boat can lose power at any moment: after a
power loss, every tile that was complete before it is still readable; after a restart, live
collection carries on, and the data gathered before the restart is still there. When a
layer is updated while programs are using it, for example a chart update during a mission,
a program reading a tile gets either the old tile or the new one, not a partial file.

## 4. Reporting instead of restricting

*(wording kept 2026-12-09; not yet reviewed on this page)*

The store does not stop the boat or an operator from using data. If something about a
product is unusual, for example its date is unknown, it failed a check during the build, or
its layer is part-way through a rebuild, the product's record says so, and the person or
program using it decides what to do. There are two kinds of exception: rules that protect
data (recordings are not rewritten, and a writer must not save over a tile it could not
read); and a reader that finds a store in a format it doesn't understand reports that and
reads nothing from it, because guessing could return wrong values.

## 5. What clients need

*(wording kept 2026-12-09, under group P; not yet reviewed on this page)*

The store gives its clients the data they need to do their jobs. We look at what the uses
need (safety of navigation, 3D visualization, and others) to find extra layers, or ways of
expressing the data, that serve more than one of them. We don't add a layer made for a
single client. Each client makes its own decisions, such as safety margins, from that data.

Example: at Lake Massabesic, a charted area between zero and the next contour was read at
its shoal limit, which made the whole area no-go. Storing the middle value and half the
range lets the planner allow the area with caution.

## 6. Reuse and restraint

*(wording kept 2026-12-09; not yet reviewed on this page)*

Where a choice makes no difference to our goals, we do it the way established hydrographic
practice does, NOAA's in particular. We use the parts of traditional hydrographic
processing that make sense, and build our own only where our needs require it. We don't add
support for all of a format or standard, such as all of BAG or S-102, just to be complete;
a feature is added when one of our uses needs it. We don't keep anything that no person or
program reads; for example, the labels section was removed for that reason. The store is
not a general GIS: one frame, no styling, and no external spatial database.
