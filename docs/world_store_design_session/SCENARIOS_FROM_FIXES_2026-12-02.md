# Scenarios from past fixes, gone over with Roland (started 2026-12-02)

The eleven scenarios come from the closed-issues research
(`research/closed_issues_and_the_store_2026-12-02.md`, section 4). For each: what the agent
put to Roland, his words, and the outcome.

## 1. The multi-day campaign loop

Put to him: the design keeps a live session in its own layer, so the August bug (uma#308)
cannot recur; unstated are a deadline for the overnight rebuild and a limit on disk space.
Asked: should the design say each night's rebuild is finished before the next day's survey?

Roland: "I think so. The whole story is full of details, such as how to best get the data
from the boat to the operator station, or a separate machine for the processing. Last
season, much was done with scritps that ran manually and no automatic process was in place
for the processing to a product ready for the next deployment. Par of the issue with disc
space is not having a system to make sure the data makes it to the shared drive at CCOM."

Outcome: the overnight target is in the design document. Three things from his answer are
not in it yet:
- which machine processes (the boat, the operator station, or a separate one) and how the
  recordings reach it;
- that last season the chain from recordings to products ran as scripts started by hand,
  with nothing automatic;
- that disk filled up partly because nothing made sure the recordings reached the shared
  drive at CCOM.

The agent then proposed a store-design entry: each machine knows which of its recordings
have a verified copy in the archive. Roland: "I think so, if it belongs here and not is
some other place we haven't created yet about field data management." The agent judged it
belongs there: the store's design itself says how recordings move "is separate". Created
`docs/field_data_management_design.md` as a stub beside the store's design, with this as
item 1 and his three details as items 2 to 4. Nothing added to the store's design.

## 6 and 7. The archive moves; a borrowed sonar with a return date

Not discussed: both are about recordings, and were filed as items 8 and 9 of
`docs/field_data_management_design.md`.

## 2. The operator station restarts or loses the link mid-survey

Put to him: the design has the periodic complete list and bounded messages; unstated are
that the list is of the whole store on disk and not of memory (cube#106), and that a quiet
link is visible (eb#484, camp#169). Roland: "yes". Outcome: two entries in "Moving data
between machines".

## 3. The boat's software restarts, or loses power, mid-survey

Put to him: an entry with three rules (save before a tile leaves memory; a reloaded tile
behaves as if it never left, guide included; what a power cut costs). Roland: "Sure, but we
are going into implementation details of a higer level idea which is the rlive data
collection part is robust to a power cycle." Outcome: the idea is one sentence in "Holding
up in the field"; the rules are item 17 of the bathymetry design's list.

LESSON FOR THE REST OF THIS LIST: bring him the higher-level idea a scenario stands for,
in one sentence, and file the rules behind it in a sub-design's list.

The agent offered to raise scenario 2's two entries to one sentence at the idea level (the
operator's view recovers on its own after a restart or a lost link). Roland did not take it
up; they stay as written.

## 4. A sensor fault found weeks later

Put to him as an idea: a fault found later is fixed by declaring it once, and the store
rebuilds what it affects and nothing else. Roland: "yes". Outcome: one sentence added to
"Corrections are records, applied at build". Rules filed: a clock correction that steps
inside one recording (navigation data design, item 6); calibration and unrecorded sensor
state (side-thoughts queue, for a backscatter design); bags already rewritten (field data
management design, item 7).

## 5. Moving to a new site with different priors

Put to him as an idea: what is known about a place is data in the store, in one place, so
going to a new site changes no settings or code. Roland: "Yes, I think that sounds right. A
lot of the work in the field was done to get things working and I didn't have time to make
sure things worked seamlesly when changing sites despite my desire to do so." Outcome: one
entry in "What follows from the goals". Rules filed as item 11 of the charts design's list.
Scenario 8 (updating charts in a region) is filed in the same item and in the charts
design's item 4, and is not brought to him.

## 9. A transit planner, or a display, zoomed far out

Put to him as an idea: wherever the store has data it has an answer at every coarser level.
Roland: "yes". Outcome: one sentence added to "Level of detail". Rules filed in the
side-thoughts queue for the shared-library discussion.

## 8. Updating charts in a region

Not brought to him: filed in the charts design's list (items 4 and 11).

## 10. Several boats in one store

Asked whether the design should support several boats in one area now, or only not rule it
out. Roland: "It should probably support it soon. It is on our long-term roadmap so not
something that needs to be implemented today. So my answer is in between your prosed
options I think". A sentence for the opening paragraph was drafted and put to him; not
written into the design document until he says yes to the wording.
Roland said yes to the wording; the sentence is in the opening paragraph and a note is in
the roadmap notes.

## 11. A public view of coverage, for outreach

Put to him as one more named use. Roland: "yes. One detail about that work is that it was
also a toe in the water for a web-based operator station where that would not be
read-only." Outcome: added to "Named uses"; his detail is in the roadmap notes.

## Summary of the pass (2026-12-02)

| Scenario | Outcome |
|---|---|
| 1 Multi-day campaign loop | overnight rebuild target, in the design |
| 2 Operator station restarts or loses the link | two entries on live delivery, in the design |
| 3 Boat restarts or loses power | "robust to a power cycle", in the design; rules in the bathymetry list |
| 4 Sensor fault found weeks later | a changed correction says what it affects, in the design |
| 5 Moving to a new site | "changes no settings", in the design; rules in the charts list |
| 6 The archive moves | field data management design, item 8 |
| 7 A borrowed sonar with a return date | field data management design, item 9 |
| 8 Updating charts in a region | charts design, items 4 and 11 |
| 9 Zoomed far out | an answer at every coarser level, in the design |
| 10 Several boats | named in the opening; roadmap note |
| 11 Public view for outreach | a named use; roadmap note on a web-based operator station |

Not done: the 24 rules from the same research have not been sorted by where they belong.
Several were filed along the way (in the bathymetry, charts, navigation data and field data
management lists and the side-thoughts queue); the rest are still only in the research
report.

## High-level ideas from the rules (started 2026-12-02)

The 24 rules were sorted (table at the end of the research report). Nineteen are in a
design or a list already. Five ideas were judged high-level and are put to Roland one at a
time, each as one sentence:

- A. Whatever loses data says how much, and a recording that went in with pings and came
  out with nothing is a failure (rules 1 and 19).
- B. A tool that keeps running sees the store change, without restarting (rule 4).
- C. The same recording is never counted twice (rule 12).
- D. The same inputs give the same product, on any machine and in any order (rule 13).
- E. An export never claims more resolution than the data has (rule 23).

A: Roland "yes". Two sentences added to "A build reports an outcome for every recording it
looked at".

B: Roland "yes". One entry in "How tools read the store"; the mechanism is queued for the
shared-library discussion.

C: Roland "yes". One sentence added to the entry on rebuilding and continuing a tile.

D: Roland "yes". One sentence added to "A build records what went into it"; what "the same"
means between machines is queued.

E: Roland "yes". One sentence added to the export entry. All five ideas are in the design.
