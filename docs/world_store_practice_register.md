# World store: established practice, followed or not

Asked for by Roland on 2026-12-02: "It would be good to keep track of when we follow
established practice and when we deviate from it so we can potentially write up research
papers about it later." He also asked that such decisions stay "open for update as we
implement and tests these".

One row per decision in [`world_store_design.md`](world_store_design.md) or its sub-designs
([`world_store_bathymetry_design.md`](world_store_bathymetry_design.md),
[`world_store_charts_design.md`](world_store_charts_design.md)) that has an
established practice to compare with. A row is added when the decision is made and updated
when it is implemented, tested or changed.

**How to read "Source read".** "Read" means the document's own text was read for this
project. "Summary" means only an abstract, a search result or a tool's summary was seen.
"Memory" means nobody checked. A row is not ready to be cited in a paper until it says
"read". The research reports are in `world_store_design_session/research/`.

**Relation**: follows; follows the form (same idea, details still ours to choose); extends;
deviates; none found (no established practice was found to compare with).

| Decision in the design | Established practice | Relation | Why, when not simply following | Source read | Tested by us |
|---|---|---|---|---|---|
| The store is a model (grids with uncertainty) from which products are made | The Navigation Surface: Smith, Alexander, Armstrong 2002 | follows | | read (2002 paper); thesis not obtained | no |
| Corrected soundings are kept as a product and surfaces rebuilt from them | The original Navigation Surface archived the grid in place of soundings; NOAA's HSSD 2026 requires the point cloud and a grid recomputable from it | deviates from the 2002 idea, follows current NOAA | rebuilding is the default, and methods are tried on existing data | read (2002, 2004 papers; HSSD in part) | no |
| A most probable surface, with the shoalest value kept beside the mean | 2002 paper: the database holds the most probable surface and a safety margin is applied to the product | follows the form | the robot reads the store directly, so the shoalest value is kept for it | read | no |
| Resolution follows the data; tiles at mixed levels | HSSD resolution by depth and feature size; variable-resolution BAG; CHRT (Calder and Rice) | follows the form | a fixed tile grid with levels, where BAG allows any spacing per cell; no soundings-per-cell rule stated yet | HSSD read in part; BAG 2.x and CHRT summary only | no |
| An uncertainty says which quantity and at what confidence | BAG declares an uncertainty type, with no confidence level | extends | one standard deviation and 95 % must not be confused | BAG 1.0 read in part; 2.x summary | no |
| Unknown is empty and says so | BAG writes 0.0 for unknown uncertainty | deviates | zero reads as perfect | BAG 1.0 read in part | no |
| Uncertainty grows with age, computed from the date, apart from the measured value | 2002 paper: a changeability coefficient times age, added and capped, with events; NOAA's hydrographic health model decays a score with age; Bongiovanni et al. 2021 | follows the form | the rule and its rates are an open question | 2002 read; health model and 2021 paper summary only | no |
| Across surveys of different dates one supplies the value, by default; each cell says which | NOAA National Bathymetric Source: no blending, a stated order, a contributor per cell (Rice et al. 2023) | follows as the default | blending and other rules stay available to a definition, for research | read | no |
| Earlier data guides a build without supplying values (priming CUBE to reject fish schools and range errors) | Calder's CUBE takes a predicted surface; our port loads one from a Reference or Chart tile (`primeFromTile` / `loadIntoSheet`, cube#89, cube#96; cube ADR-0008) | follows, and extends with a rule the design adds | soundings rejected against the guide are kept and marked, because real change looks like bad data; how best to use earlier data is to be settled by testing | cube ADR-0008's opening read 2026-12-02; Calder's paper and the vendored notes not read for this | implemented; not evaluated for this use |
| The uncertainty of a coarse cell | none prescribed; GDAL's BAG driver has documented rules; NOAA's 2024 convention for a node | none found | open question; shared errors do not shrink with count (2002 paper's 0.2 m floor) | research report of 2026-11-30 (see its trust header) | no |
| Store frame ITRF2020 at epoch 2020.0, ellipsoidal heights | NOAA compiles in NAD83(2011); BAG and survey deliverables are on chart datum | deviates | one global frame for robots working anywhere; working choice, can change by rebuild | NBS paper read | no |
| Conversion to chart datum at export, with VDatum or a user-defined datum | NBS converts at extraction with VDatum | follows | | read | Lake Massabesic used a user-defined datum |
| A charted depth range stored as middle value and half-width, declared as a bound | charts give a range; NBS rates charts lowest and uses chart soundings only where the survey itself is absent | none found for the middle-value form | lets a planner allow an uncertain area with caution (Roland, Massabesic contours) | NBS read; nothing found on the middle value | used on Massabesic, not evaluated |
| A safety decision never reads a value that can hide a shoal (vertical only) | 2002 paper: defocusing for horizontal uncertainty, shoal-preserving generalization | follows in part | horizontal uncertainty is not in the rule yet | read | no |
| A person's override of a depth is a feature carrying a depth; the planning depths honour it; the depth layer keeps its computed value | The Navigation Surface changes the grid node (2002 paper, three cases); BAG's tracking list keeps the original value and a reason; HSSD designated soundings | deviates in mechanism, same effect for a planner | computed values and a person's judgement stay apart, so a rebuild or a trial of a new method needs no re-applying; an export to BAG merges them and writes the tracking list | 2002 paper read; BAG 1.0 and HSSD read in part | no |
| What was searched and what could have been detected | BAG's NOAA metadata profile: feature detection, smallest feature size, coverage | not in the design | parked by Roland on 2026-12-01 | BAG 2.x summary only | no |
| Sidescan kept pass by pass, the mosaic built from the passes | not looked up | unknown | from the 2026 target search | none | no |
| Sound speed: measured, estimated from our own data, or from a model, each saying which | Sound Speed Manager; work by Hughes Clarke and students; Masetti et al. 2020; Cook's UNH thesis (defended 2026-09-14) | follows the form | see the two sound-speed research reports | mixed, see their trust headers; the thesis not obtained | no |
| The CUBE estimator itself | Calder's CUBE; a line-by-line comparison with his reference code | follows, with listed divergences | see `cube_bathymetry/cube_bathymetry/docs/divergences_from_calder.md`, which is the record for CUBE and is not repeated here | that document's opening read 2026-12-02 | compared against the reference (cube#30) |
| "Planning depths" for the depths a planner reads | "Navigation Surface" is taken (Smith 2003; the BAG format) | deviates in name on purpose | to avoid confusion with the established term | summary | n/a |
