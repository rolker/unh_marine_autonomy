# Needs register: Roland's decisions

One line per decision, in the order made. The one-page design is rewritten from these.

## P, purpose (2026-12-09)

- **Purpose line** (P-01, P-02, P-06, P-07, P-08): "Provide a common data backbone for marine robotics, starting
  with seafloor mapping from the surface." Marine robotics first; seafloor mapping is the starting case, so camera
  data for collision avoidance, midwater targets and underwater vehicles are not shut out. Replaces his draft
  "…supporting seafloor mapping with marine robotics."
- **CCOM research** (P-03, P-04, T6-01): the store's design drops "The aim" as the store's own purpose (the purpose
  line does that job); the research part goes to T6 in his words, the backbone "may include the incorporation of
  CCOM research", so the store leaves room for trying methods; the showcase and reference-implementation idea is
  project11's own goal, carried there, not dropped.
- **How wide the uses go** (P-09, P-10): keep "not a general GIS" as a limit (no arbitrary coordinate systems, no
  styling, no external spatial database), filed with the rules on adding complexity (R); drop ADR-0010 D12's clause
  "an addition that serves no navigation, survey or operator-display use is out of scope", which the named uses
  replace; keep the named uses as examples, not a closed list (P-08). ADR-0010 needs an amendment when ADRs are
  handled.
- **The traditional hydrographic chain** (P-11, T2-01, T2-25): no longer a not-goal; stated as: "**The traditional
  hydrographic chain.** The store does not set out to replace it; it runs alongside, and export feeds it. The store
  processes data automatically to judge its quality and to show what a final product would look like. If that
  processing turns out good enough for others to adopt, that is welcome. The store uses the parts of traditional
  processing that make sense, and builds its own only where our needs require it." The last sentence is also filed
  in R beside "established practice by default" (R-14).
- **Safety is the client's; the store serves its clients** (P-13, R-01/R-03 context): the store does not own safety
  rules. New rule for R, in Roland's direction: "The store gives its clients the data they need to do their jobs.
  We look at what the uses need (safety of navigation, 3D visualization, and others) to find extra layers, or ways
  of expressing the data, that serve more than one of them. We don't add a layer made for a single client. Each
  client makes its own decisions, such as safety margins, from that data." Example kept under it: Lake Massabesic,
  a charted 0-to-next-contour area read at its shoal limit made the area no-go; storing the middle value and half
  the range lets the planner allow it with caution (2026-11-30). Dropped: "the store does not tilt its processing
  toward caution" (covered by the last sentence; the record shows agents' proposals, not a field bug). The owed
  safety review (world_store_register.md) goes to the nav stack and costmap work on the roadmap; the blunder gate
  (eb#488) goes to the depth design's list.
- **Loose ends** (P-06, P-12): the design's opening sentence "The focus is marine robots; that does not mean it
  cannot be used in other domains" (agent wording, no source) is dropped; the purpose line does its job. The NOAA
  NBS testing ground stays dropped; its "go beyond … marine archaeology" half lives in the named uses, and
  "NOAA-style uncrewed operations" is covered by the traditional-chain wording. **Group P closed.**
