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
