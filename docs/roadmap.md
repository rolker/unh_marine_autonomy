# Project11 roadmap

Where Project11 is going, as paths of work that move independently. The parts
and their designs are in [design.md](design.md); the goals are in
[VISION.md](../VISION.md).

This first version was gathered from the open issues on 2026-12-04 (#393) and
is a draft for the owner to edit.

## Direction

Each path has the lines that must be true on it and the check that says whether
a line is true today. The sit-rep reads this section and runs every check each
time; this section holds no status and no dates. Check paths are relative to
the project root (the folder that holds the layers), so this repository's files
are under `core/src/unh_marine_autonomy/`.

**Path 1, the documents.** One top-level picture that the part designs hang
from, so a reader (or the sit-rep) can find where any part is described and
what state its documents are in.

| Line | Check |
|------|-------|
| The top-level design and this roadmap are merged (rolker/unh_marine_autonomy#393) | `file-exists core/src/unh_marine_autonomy/docs/design.md ; file-exists core/src/unh_marine_autonomy/docs/roadmap.md` |
| The documentation is a tree: every document says what kind it is and which document it sits under (rolker/unh_marine_autonomy#393) | `gh-issue rolker/unh_marine_autonomy#393 closed` |
| The sonar ecosystem page matches what is merged (rolker/unh_marine_autonomy#367) | `gh-issue rolker/unh_marine_autonomy#367 closed` |
| The agent guide's package list covers every package (rolker/unh_marine_autonomy#348) | `gh-issue rolker/unh_marine_autonomy#348 closed` |

**Path 2, Rolling.** Main development moves to ROS 2 Rolling while Jazzy keeps
running on the boats.

| Line | Check |
|------|-------|
| One manifest on the `rolling` branch covers Jazzy, Lyrical and Rolling (rolker/unh_marine_autonomy#436) | `gh-issue rolker/unh_marine_autonomy#436 closed` |
| Project11 is ported to Rolling and main development is on the `rolling` branch (rolker/unh_marine_autonomy#396) | `gh-issue rolker/unh_marine_autonomy#396 closed` |

**Path 3, the world store.** One world model of what the autonomy knows about
the world outside the boat: a set of stores sharing one spatial index and one
provenance registry (ADR-0010), filled from the sonar chain and from data known
beforehand, and read by the planners.

| Line | Check |
|------|-------|
| The world-store design draft is merged (rolker/unh_marine_autonomy#391) | `gh-issue rolker/unh_marine_autonomy#391 closed` |
| The store's layout, items, fingerprints and overviews are built on a data subset (rolker/unh_marine_autonomy#397) | `gh-issue rolker/unh_marine_autonomy#397 closed` |
| The costmap reads the navigation surface from the store (rolker/unh_marine_autonomy#398) | `gh-issue rolker/unh_marine_autonomy#398 closed` |

**Not on a path yet.** The north star is an autonomous survey round-trip; the
BizzyBoat roadmap (`unh_echoboats_project11/docs/roadmap.md`) carries that work
for its boat. Two idea collections feed it and have no decided work yet: the
coverage planner that replans as the survey goes (#403) and the automated MBES
quality check (#404). Parts with no design yet are listed in
[design.md](design.md).
