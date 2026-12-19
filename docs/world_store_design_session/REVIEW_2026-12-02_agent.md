# The agent's review of the store design, 2026-12-02

Asked by Roland: "Can you run a review on the design, and if you find details that can move
to sub-designs, do so. Then, re-review the design to see if it's consistent, makes sense,
elegeant, conscise, etc."

The whole current design was read (the document's sections up to "About this document").
Line numbers below are from commit efc4d42f, after the moves.

## Pass 1: details moved to sub-designs (done, commit efc4d42f)

| To | What |
|---|---|
| Field data management | a correction for a recorder defect covers the recordings made before the fix; a recorder fix is not finished until a correction exists; a recording says which software wrote it; "Why export matters"; how recordings moved in 2026 |
| Navigation data | the costs accepted with the frame; an RTK position's frame read from the correction stream; "A rebuild is as complete as the recording allows"; "A build checks what it can"; the open question on stored intermediate results |
| Bathymetry | the "Today" note on the live CUBE node and the costmap; open questions on manual cleaning and on which water measurement a build uses; the soundings entry, now one clause in "What the store holds" |
| Charts | how a chart is imported |

The current design went from 624 to 591 lines and from 142 to 140 entries.

Not moved, because no document exists to take them:
- Sidescan and backscatter: "Sidescan is kept pass by pass"; "Backscatter and sidescan are
  not averaged across passes"; "For backscatter, the angular response is removed first";
  and the paragraph "Left to each type's own design".
- Rules about the shared reader and writer: the four entries under "Writing tiles"; the
  inner rules of "Each tile says how much is lost by drawing it without the finer tiles";
  the two live-delivery entries of 2026-12-02; the counts in "Unreadable tiles are
  reported".

## Pass 2: is it consistent, does it make sense, is it elegant and concise?

**Overall.** The model is coherent: sources and records about them, a definition, a build,
a layer of products each with its record, one reader. No two entries were found that
contradict each other outright. The weaknesses are repetition, two sections that have
become grab bags, and a few places where wording invites a wrong reading.

### Wording that invites a wrong reading

1. **The opening paragraph (lines 5 to 11).** "For example, nothing should assume that
   navigation comes from RTK GPS" now follows the sentence about several boats, added on
   2026-12-02, and reads as an example of that. It is an example for underwater vehicles
   and belongs right after "nothing here should stand in their way".
2. **"One frame" (line 112):** "Conversion to chart datum happens only at import and where a
   person reads a value". At import the conversion is from chart datum, not to it.
3. **"The consumer owns the order" (reader section):** "The store does not rank its layers".
   True between layers. Inside a layer a definition does rank its sources (the bathymetry
   design: one survey supplies the value by an order the definition states). One clause
   would keep the two apart.
4. **"Every tile says what it was built from" (line 304)** names two values, the live stream
   or the full recording. Since 2026-12-01 there is a third, continued.
5. **Does the store hold the recordings?** "What the store holds" lists them first. Since
   2026-12-02 the design also says a source need not be where its products are, and that
   how recordings move is another document's subject. "Holds" should probably become
   "is built from" for the first two lines.
6. **Two indexes or one?** "An index is derived, never the authority" (reader section: a
   list of what covers a place, rebuilt on each machine) and "The build keeps an index
   from a place to the recordings and passes" (building section). The text does not say
   whether these are the same thing.
7. **Live delivery.** The boat "pushes changed live view tiles" and "sends the complete list
   of what it holds"; the next entry says the list is of everything its store holds. Live
   view tiles are stated not to be part of the store. Which tiles the list is of should be
   said once.
8. **Project and deployment.** Goal 2 and the reader speak of data "gathered so far in the
   project"; "Which layers exist" gives the field one layer per deployment. That a project
   can span several deployments' layers is not said.
9. **Loose terms.** "Pipeline" is defined and used four times, once in a leftover sentence
   ("Reading the recordings is part of the pipeline"); "support item" is defined and used
   once; "domain library" and "domain access" name one thing; "host" and "machine" both
   appear; "bags", "bag files" and "recordings" alternate.

### The same thing said more than once

| What | Where |
|---|---|
| A tile says what it was built from | "Live tiles" (twice: lines 304 and 334), "Building" (426), "Moving data" (559), Terms (244) |
| The frame | "One frame" under "What follows" and the section "The store's frame" |
| Levels and resolution | "Level of detail" (125), "Mixed levels" (367), "Coarse cells", "Resolution follows the data" (465), "A coarse cell says how much of it has data", "Coarser levels are built by a rule" |
| Out of date | 'Kinds of "no value"', "Each tile's record" (a tile built with another layer), "Whether a tile is up to date is decided from its record" |
| Unreadable | 'Kinds of "no value"', "Moving to a new site" (a store that cannot be found), "Format version", "Unreadable tiles are reported" |
| Export | goal 4 (two bullets), two entries under "What follows", "The reader and the export do not depend on ROS", the terms of sources under "Identifying" |
| The operator's three kinds of data | goal 2 and the reader section |
| A project is a selection by tag | "How the parts fit" and "Building" |
| "A rebuild, not a migration" | four times |
| Recordings are never rewritten | goal 4, "What the store holds", the diagram, "Corrections are records" |
| REP 156 | goal 1 and "What follows" |

### Structure

10. **"What follows from the goals" is a grab bag** of 14 entries: principles, scope, the
    frame, field behaviour, recordings, export, and one entry that is only a pointer
    ("Moving data between machines is described generically, in its own section below").
11. **"Live tiles and rebuilt tiles" holds four entries that are about building**, not about
    live against rebuilt: where a surface is built, the two time targets, and "A build
    records what went into it".
12. **"What the store holds" ends with a rule and a setting** (every product says when it
    was observed; the store's location).
13. **"Named uses" is now three things in one paragraph**: the uses, the two stories that
    shaped the design, and the wider aim for CCOM's research. The aim would read better as
    its own short paragraph near the top.
14. **"Terms" comes after "How the parts fit"**, which uses the terms.
15. **Uncertainty is in two places**: a two-line entry under "What follows", and three
    entries under "What every gridded type has", although uncertainty growing with age
    applies to features and soundings as well.
16. **"About this document" still says "design draft"**, and the stub "Direction as of
    2026-10-01" remains because older issue comments point at it.

### A shape that would fix most of the above (a suggestion, not done)

Goals; the aim and named uses; principles (about eight, one sentence each); terms; how the
parts fit; sources and records; building; live data; reading; what every type has;
features; moving data; export; open questions. Each idea stated once, in the section it
belongs to, with the others pointing to it. The agent's estimate is 480 to 520 lines for
the same content, against 591 now. It is an estimate, not a measurement.
