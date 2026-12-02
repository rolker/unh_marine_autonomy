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
