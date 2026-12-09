# Needs register, group R merged (rules for every theme)

From `group_R.md` (29 raw rows), merged 2026-12-09 into 18 rows. Origin counts: 5 rows include
`roland`, 9 include `field`, 4 are only `roland-approved`, 0 are only `agent`.

## Never mislead

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-01 | Missing, stale, failed or misconfigured data must never look like "nothing there" or like safe water. Unknown, no-data, over-uncertain or out-of-date cells are never treated as deep or safe water. | field; roland-approved | A154, B033, B036 | theme | design (Principles, "Kinds of no value") | Field: eb#422 no-information drawn as free; eb#488 false deeps survive because deep reads as safe; eb#364, uma#223, uma#354, cube#113; uma#356 failed fetch reported current; uma#389 stale coarse levels. A154 is the agent's finding 1, which you placed below the goals. Builder and fetch failures are only partly covered. |
| R-02 | A reader can tell apart: never surveyed; surveyed and nothing found; out of date; and a store or tile that could not be read. What to do with each is the consumer's choice. Data that is just old is not "no value". | roland-approved | C043 | theme | design (Principles, "Kinds of no value") | The list of four is the agent's wording, accepted 2026-11-24. |
| R-03 | No information must not read as lethal either. Treating everything unsurveyed or unrecognised as lethal made the costmap unusable. | field | B034 | sub-design | design, partly (the consumer chooses what to do with each kind of no value; the rule itself is not stated) | Field: eb#364 all-lethal costmap; prototype: unsurveyed-is-lethal made 98.6% of the 20 m shore band and 45% of Massabesic lethal; Lewes 2026-08-05 whole costmap lethal (uma#294). uma#398 on hold until the design settles. A costmap rule, so its home may be the navigation surface (T4). |
| R-04 | A tile that cannot be read is reported as unreadable, never hidden and never shown as "no data", and the rest of the store stays usable. The reader also reports how many tiles it could not read out of those tried, so one bad tile and a damaged store can be told apart; neither looks like an empty store. | field | C135 | part | design ("How tools read the store") | cube#135: one truncated tile made the whole load fail and the node started empty. The count came from your question "What if it's a dozen bad tiles?". The writer's side is R-09. |
| R-05 | A missing or wrong store location is reported, never shown as empty. A place the store knows nothing about says so. | field; roland-approved | B132, C048 | part | design (Principles, "Moving to a new site changes no settings"; "How tools read the store") | Field: uma#310 and mpt#40 defaults matched nothing on disk; mpt#57 one bad link stopped all discovery; camp#206 seven of eight configured stores missing after a migration were listed as live; eb#481. |
| R-06 | A change to the store's layout or layer names under deployed machines must not fail dangerously: a layer the reader does not recognise is an error, not "no data". | field | B135 | part | design, partly ("Format version": the reader refuses loudly what it cannot read; layer names are not covered) | eb#364: the store held only chart/, the loader knew survey/ and reference/, read zero coverage, and the costmap painted everything lethal. eb#364 still open. |
| R-07 | The end of a survey must never read as a depth contour (or as open water). | field | D085 | part | design ("Features": "The survey stopped here" never reads as "it is shallow here") | Massabesic 2.5 m contour came out as 2,373 pieces tracing the line ends. Belongs in T4? It is about features and boundaries. |

## Never lose data

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-08 | Keep the raw recordings, and keep a second copy that has been checked. | roland-approved | A120, C017 | theme | design (Goal 4) | Found by the agent's history review, accepted 2026-11-24. How it is done goes with source tracking and field data management (T5-24, T5-27, T5-28). |
| R-09 | A writer that adds to a tile never saves over one it could not read; it reports the tile and leaves it. A rebuild from all the tile's inputs may replace it. One bad tile must not make the store look empty. | field | A128, B143 | part | design ("Writing tiles") | cube#135, cube#21, cube#74: a truncated tile, an empty load, then saves that erased earlier surveys. You were "not sure" about a blunter rule and said yes to this narrower one. |

## Holding up in the field

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-10 | A tile can be read while it is being written: a reader never sees a half-written tile. | field | B141 | part | design (Principles, "Holding up in the field"; "Writing tiles") | cube#135: the costmap could hit a truncated tile and lose its depth source for a cycle; uma#189, uma#256; camp#102. cube#135 and uma#256 still open. |
| R-11 | A power loss does not destroy a good tile; power loss is a normal event on boats. Store writes are durable, and survey stores never lose data. | field; agent | B142, B222 | part | design (Principles, "Holding up in the field") | uma#334: no fsync in the coarse-level builder and the manifest. The sonar chain document notes the live builder's draft write is checked but still not crash-safe (B222). |
| R-12 | Hold up in the field: bounded memory and message sizes, safe to read while being written, survives power loss. | roland-approved | A032 | theme | design (Principles, "Holding up in the field") | The agent's finding 3, placed by you below the goals ("That fits"). Its second and third parts are R-10 and R-11; this row stands for bounded memory and message sizes and for the rule as a whole. |

## The store reports; the person or tool decides

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-13 | Do not restrict what the boat can use in the field. If something about a product is unusual, its record says so, and the person or tool decides. Rules that protect data stay (never rewrite a recording, never save over an unreadable tile). | roland; roland-approved | A033, A180, C040 | theme | design (Principles, "The store informs and never blocks") | Your words: "Yes, and don't restrict what the boat can use in the field" (2026-12-01). The heading "informs and never blocks" and the general form are the agent's, adopted 2026-12-08. On it you withdrew "a layer the robot decides from is not revised during a deployment" and "a product that cannot be dated is not written". |

## Established practice by default

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-14 | Where a choice makes no difference to the goals, follow established hydrographic practice, NOAA's in particular, and state it without a reason that singles out any one source of support. Study what the industry knows and what it complains about. | roland; roland-approved | A181, C036, D184 | theme | design (Principles, "Established practice as the default") | Your words: "still OK to opt to do things the NOAA way when it doesn't matter otherwise in our case"; "I like the established practice working". "Where that works against a goal, the goal wins" is the agent's clause. Replaced the NBS purpose (P-12). D184 also asked whether the framework can serve NOAA-style uncrewed operations: not carried into the design. |
| R-15 | Follow robotics standards: the robots run ROS 2, raw data is recorded in ROS bags, units and axes follow REP 103, frames REP 105 and the proposed REP 156 for marine frames. | roland-approved | C007 | theme | design (Goal 1) | No quote of yours found; your 2026-12-08 fix kept the REP list in goal 1 only. Belongs in T3? Recordings as ROS bags are T3's. |

## No added complexity for completeness

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-16 | Do not support everything (all of BAG or S-102, for example) at the cost of making the design more complex than it already is. Keep those as interoperability, and take up a feature only where one of the design's own goals needs it. | roland | A182, D204 | theme | design, partly ("Not goals": BAG and S-102 are interoperability); queue (BAG contents parked) | Your words: "I don't want to support everything at the cost of making the design more complex than it already is." "Only where a goal needs it" is the agent's reading. The general rule is not written anywhere in the design. |

## Nothing kept that nothing reads

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-17 | Nothing is kept unless something reads it ("why do we need labels?"). | roland | A183 | theme | design (the labels section was removed 2026-12-01) | The rule itself is not stated in the design. The same reason parked a list of exports (side-thoughts queue: "nothing would read the list"). You said on 2026-11-24 it was something to "think about more after we sleep on it". |

## Lessons from the field

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| R-18 | The design must not break anything already fixed in the field; closed issues are searched for scenarios and rules. | roland | A185 | theme | notes only (research/closed_issues_and_the_store_2026-12-02.md) | "I want to make sure we don't break something I already had to fix." How the work is checked, so it may belong in OUT-work? |

## For Roland

**Conflicts between needs**

- R-01 and R-03 (and P-13): unknown water must not look safe, and must not look lethal either.
  The design leaves the choice to the consumer, and the costmap rule (uma#398) waits on it.
  ADR-0002 D7 ("no-data, stale or over-uncertain is an obstacle") is on the owed safety review
  list.
- R-13 and R-06: the store does not block, yet the reader refuses loudly a store format it cannot
  read. The design treats this as a data-protecting rule, like R-09; say if you see it otherwise.
- R-14: your words make established practice the default where it makes no difference; the clause
  "where that works against a goal, the goal wins" is the agent's.

**Agent-only needs (candidates to drop)**

- No row is agent-only. Agent parts inside rows: B222's note on the live draft write (R-11), the
  "goal wins" clause (R-14), "only where a goal needs it" (R-16), and the heading wording of R-13.

**Field lessons the design does not cover**

- R-03: "no information must not read as lethal" is not stated as a rule; only "the consumer
  chooses" is.
- R-06: a renamed or unrecognised layer after a layout change (eb#364, still open). The format
  version covers store versions, not layer names.
- R-11: the live builder's draft write is still not crash-safe (sonar_processing_chain.md).
- R-01: builder and fetch failures that report success (uma#356 failed fetch shown as current,
  uma#389 stale coarse levels) are only partly covered.

**Dropped needs still supported**

- None dropped in this group. Two of your rules are not written in the design as rules, only
  applied once: R-16 (no added complexity for completeness) and R-17 (nothing kept that nothing
  reads). R-18 (do not break what was fixed) lives only in the research notes.
