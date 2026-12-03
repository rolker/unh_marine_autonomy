# The Navigation Surface compared with the world-store design (research, 2026-12-02)

**Status: a research agent's report, saved by the session agent with light trimming. Not
read by Roland yet. Nothing in the design document was changed because of it.** Asked by
Roland: "We should also research the details of the Navigation Surface and see how we can
incorporate the ideas we might have missied if practical. This aligns with my wish to
incorporate CCOM research into project11."

## How far to trust this

Read in full:
- Smith, Alexander, Armstrong, "The Navigation Surface: A New Database Approach to Creating
  Multiple Products from High-density Surveys", Int. Hydrographic Review 3(2), Aug 2002.
  https://journals.lib.unb.ca/index.php/ihr/article/download/20584/23746/29342
- Armstrong, Brennan, Smith, "Implications of the Navigation Surface Approach for Archiving
  and Charting Shallow Survey Data", FIG Working Week 2004.
  https://fig.net/resources/proceedings/fig_proceedings/athens/papers/wsh1/WSH1_4_Armstrong_et_al.pdf
- Calder, Smith, "A Time Comparison of Computer-Assisted and Manual Bathymetric
  Processing", Int. Hydrographic Review 5(1), Apr 2004.
  https://journals.lib.unb.ca/index.php/ihr/article/download/20644/23806
- Rice, Wyllie, Gallagher, Geleg, "The National Bathymetric Source", OCEANS 2023 (accepted
  manuscript, text only). https://repository.library.noaa.gov/view/noaa/71706/noaa_71706_DS1.pdf

Read in part:
- NOAA "Hydrographic Survey Specifications and Deliverables" 2026.0.02 (HSSD): sections
  1.5, 5.4-5.9, 6.1-6.11, 7.1, 12.
  https://www.nauticalcharts.noaa.gov/publications/documents/HSSD_2026-0-02.pdf
- Open Navigation Surface Working Group, BAG Format Specification Document v1.0.0 (2006),
  sections 1 and 2.4-2.9. https://www.ngdc.noaa.gov/mgg/bathymetry/noshdb/ons_fsd.pdf

Seen only through a fetch tool's automatic summary: BAG 2.0.x documentation
(https://bag.readthedocs.io/en/master/fsd/); the BlueTopo specification; Bongiovanni,
Lippmann, Calder, Armstrong, "Identifying Future Hydrographic Survey Priorities", IHR 2021
(equations not captured, https://ihr.iho.int/?p=1255); a CARIS help page on generalizing a
surface; two CCOM web pages.

Abstract or search snippet only: Calder and Rice on CHRT (US Hydro 2011,
https://scholars.unh.edu/ccom/841); Allen and Ferguson, the "biased deep" paper.

**Not obtained: Smith's 2003 thesis.** No accessible copy was found, so the description
rests on the 2002 paper and the two follow-ups. Also not obtained: the CUBE user's manual.

Items marked [memory] are the research agent's recollection, not from a source it read.

## 1. The Navigation Surface as the sources describe it

### Core idea
- The master database sits "not at the cartographic level but at the model level": a
  high-resolution grid with an uncertainty at each node, from which contours, selected
  soundings, depth areas and DTMs are extracted (2002).
- The motive is statistical. Shoal-biased sounding selection keeps the noisiest
  measurements. Worked example: with a standard deviation of 0.15 m and 8000 measurements
  of flat seafloor, the shoalest sounding is on average 0.55 m shoaler than the mean (2002,
  p. 22).
- "If a margin of safety is required for charting, that should be accomplished at the
  product level, not by imposing a bias in the database" (Armstrong et al. 2004, p. 3).
- The survey is archived as a certified DTM "rather than as a set of verified or certified
  soundings" (2004, p. 2).

### How the surface is built
- Resolution is "the highest resolution reconciled surface model that the source
  measurements can support", roughly the sonar footprint. The 2002 study used a regular
  grid "for simplicity"; "Future implementations may incorporate variable grid node
  spacing".
- "The specific methodology that is used is not critical to the process, except that it
  must be a most probable surface, not a shoal-biased binned surface" (2002, p. 15).
- CUBE and the Navigation Surface are "complementary": CUBE makes the depth estimates; the
  Navigation Surface takes that surface "as the foundation of a bathymetric database, along
  with any other sources" (Calder and Smith 2004).

### Least depths and overrides
- Where the most probable surface "is not adequate for navigation ... the DTM node at the
  location of interest is changed to the new value". Three cases (2002, p. 15): features of
  critical navigational significance; wrecks and obstructions with fine structure a
  modelled depth cannot represent; measurements of high certainty, such as a diver's.
- "Point targets were honored in the data wherever they occurred (even if covered by MBES)"
  (Calder and Smith 2004, p. 16).
- BAG calls this "Hydrographer Privilege". Its tracking list stores per modified node: row,
  column, original depth, original uncertainty, a reason code and a series id.
- NOAA today: a "designated sounding, or golden sounding" "should be exclusive", must be
  "the most reliable least depth of the feature", and needs a tracking list (HSSD 6.10).

### Uncertainty model (2002, pp. 15-17)
- The question changes from "How good was that measurement?" to "How well do we know the
  depth at this location?".
- Forward (predicted) error: a per-sounding prediction, reduced where there are multiple
  soundings only as far as they are independent. Soundings share a sound-speed cast, tide,
  draft and calibration, so the study set a floor of 0.2 m on node uncertainty.
- Backward error: the standard error about the weighted mean. It cannot separate slope or
  roughness from error.
- How the two are combined: the paper gives no formula. [memory] the thesis and CARIS take
  the greater of the two; not verified.
- Interpolated areas: a linear TIN merged with the weighted-mean grid. Its uncertainty
  equals the measurement uncertainty at measured nodes, grows with distance from the
  nearest measurement, and grows faster on rough seafloor. Where sidescan covered the gap,
  uncertainty was "capped at the largest size of an insignificant contact (e.g., 1m)".
- Time-dependent uncertainty: a "changeability coefficient" per node is "multiplied by the
  age of the survey and added to the original uncertainty", then "capped at some reasonable
  value". An event (storm, earthquake, construction) can add uncertainty to an area.

### Combining and superseding (2002, p. 17)
- Example rules, to be put in a stated hierarchy: a lower-uncertainty node supersedes a
  higher one; a newer node supersedes an older one; a shoaler node supersedes a deeper one.
- Non-standard sources are admitted by inflating uncertainty, for example by the tidal
  range if no tide was applied.

### Product generalization
- Defocusing for horizontal uncertainty: "For each node in the model, adjacent nodes are
  adjusted in the shoal direction if they are deeper and fall within the horizontal error
  circle of the node." Important where horizontal error exceeds 20 m.
- Three-dimensional double buffering for product scale: honours shoal features and smooths
  over small depressions; the result is everywhere equal to or shoaler than the original.
- Generalization "will be applied to the original surface each time, not the next lower
  level generalization" (2004, p. 10).
- Product uncertainty is separate from survey uncertainty.

### BAG format
- "Navigation Surface" is reserved for "a final product BAG destined specifically for
  safety-of-navigation".
- Values are node-based: they "describe the elevation only at the exact node locations, and
  offer no information about the elevation between the nodes".
- Uncertainty type is declared in metadata (rawStdDev, cubeStdDev, productUncert,
  historicalStdDev, and in 2.x averageTPE, noaaProduct_2024, unknown). No confidence level
  is part of the declaration, as far as seen. Unknown uncertainty is written as 0.0.
- Optional layers: nominal elevation, shoal elevation, standard deviation, number of
  soundings, hypothesis strength, number of hypotheses, vertical datum correctors.
- Variable resolution (since 1.6): a coarse base grid, each cell with one optional regular
  refinement grid. How a base cell's value and uncertainty come from its refinement was not
  found.
- Georeferenced metadata (2.0), NOAA profile fields: significant_features,
  feature_least_depth, feature_size, feature_size_var, coverage, bathy_coverage, horizontal
  uncertainty (fixed and variable), survey dates, source institution, survey id, license.

### NOAA practice (HSSD 2026.0.02)
- BAG and CUBE are required for NOAA's own surveys; capture distance no more than
  resolution divided by root 2.
- Resolution: half the smallest feature claimed detected, then by depth (1 m at 0-40 m,
  doubling to 256 m beyond 5120 m). Density: 95 % of nodes need at least 5 soundings.
  Variable resolution: density estimation at 15 points per cell.
- Uncertainty: horizontal and vertical per point at 95 % confidence, including the
  datum-transformation uncertainty. A standard-deviation basis needs at least 3 independent
  measurements.
- Interpolated nodes must be flagged. Grids must be recomputable from the point cloud;
  point clouds must not be down-sampled.
- Features are delivered apart; each least depth must agree with the grid within one node.

### National Bathymetric Source (Rice et al. 2023)
- Rebuilt "from source data" for reproducibility.
- Each source gets a quality score that "is decayed as a function of time and location".
- Compilation is per location. Tie-break order: "(1) Highest decayed quality score, (2)
  Finest resolution, (3) Least Depth, (4) Name of the source".
- No blending: averaging or smoothing "obfuscate[s] the lineage".
- Charts and global grids are "rated at the lowest quality"; chart soundings contribute
  only where the underlying survey is not itself present.
- Output: elevation, vertical uncertainty and a contributor index into a table.
- Compilation in NAD83(2011); vertical transformation to the product datum happens at
  extraction, using VDatum.
- The decay function itself is not given.

### Related age models (Bongiovanni et al. 2021, summary only)
- NOAA's Hydrographic Health Model reduces a score by an exponential decay with age,
  weighted by a changeability term.
- The proposed alternative works in metres: present uncertainty is initial uncertainty plus
  a seafloor change rate times elapsed time.

## 2. Comparison with the design

| Idea | In the design | Note |
|---|---|---|
| Master store at model level, products derived | yes | |
| Most probable surface in the store; safety margin applied at the product or the read | partly | Shoalest and mean are kept side by side, but nothing says "shoalest" is the shoalest estimate and not the shoalest raw sounding, which is biased by noise |
| Resolution the data support | yes | No stated rule (next row) |
| A stated resolution rule (soundings per node, feature size, density) | missing | |
| Variable resolution | yes, differently | Mixed tile levels |
| Node-based values, nothing implied between | not declared | The design does not say whether a pixel is a point estimate or covers its area |
| Uncertainty per node with declared type | yes, stronger | The design also declares the confidence; empty when unknown, where BAG writes 0.0 |
| A floor on node uncertainty for shared errors | missing | Bears on the open coarse-cell question |
| Forward and backward uncertainty kept distinct | partly | |
| Interpolation with distance- and roughness-dependent uncertainty | missing | |
| Measured or interpolated, per cell | partly | "A cell that was filled in says so" is in the design |
| Sidescan coverage caps the uncertainty of a gap | missing | |
| Feature-detection capability per area (smallest detectable object, was a search done) | missing | |
| Time-dependent uncertainty, apart from measured | yes, rule open | The 2002 paper gives a rule |
| Supersede by a stated hierarchy, no blending across surveys | missing | The design has no position on blend against supersede |
| Contributor per cell | partly | Per tile today; undecided in the roadmap notes |
| Source trust classes; charts lowest; no double counting of a chart and its survey | partly | |
| Override with audit trail | missing, acknowledged | Fits "a mark made by a person can be recorded" |
| Point features honoured in the surface | missing | |
| Feature and grid consistency check | missing | |
| Defocusing for horizontal uncertainty | missing | The safety rule is vertical only |
| Double buffering, contours, selected soundings | does not fit | Chart making |
| Generalize from the original, never from the previous level | partly | |
| Shoal-preserving down-sampling | yes | |
| Archive the grid in place of soundings | does not fit | The design keeps soundings; NOAA now also requires the point cloud |
| Certification and signature | does not fit | |
| Lineage sufficient to recompute | yes, stronger | |
| Convert datum at extraction with VDatum | yes | Add the datum model's uncertainty at export |
| CUBE hypothesis count and strength as layers | partly | |

## 3. The research agent's five ideas most worth adopting

1. Supersede, do not blend, across surveys of different dates, by a stated order, and
   record the contributor per cell.
2. Take the 2002 age rule as the starting candidate: measured uncertainty plus a
   per-location coefficient times age, capped, with events as separate records. In metres,
   so it fits "measured kept apart". Avoid a dimensionless decayed score as the stored
   quantity.
3. Define the override as a separate record with an audit trail, applied at build, with the
   tile keeping the algorithmic value; features with a measured least depth applied to the
   depth layer, with a check that feature and cell agree.
4. Carry what was searched and not only what was measured: measured or interpolated,
   whether a feature search was done, smallest detectable feature, sidescan coverage.
5. Tighten the safety rule: horizontally, a safety read takes the shoalest value within the
   horizontal uncertainty of the data; vertically, "shoalest" at coarse levels is the
   shoalest fine-level estimate, never the shoalest raw sounding. For the coarse-cell
   question: shared errors do not shrink with count, so carry the uncertainty of the node
   that supplied the shoalest value, with spread as its own band.

Two smaller ones: declare point or area meaning per band; state a soundings-per-cell target
for choosing a tile's level and record the count achieved.

Where the design should deliberately differ: keep soundings as a stored product; keep
declaring the confidence with every uncertainty; keep empty for unknown; leave out double
buffering and certification; keep one frame with ellipsoidal heights and convert on export.

## 4. Open points and unverified claims

- The thesis was not read. Unconfirmed from it: the exact weighting, how forward and
  backward uncertainty are combined, the interpolation-uncertainty algorithm, and whether
  rejected soundings are retained.
- The "biased deep" paper is known from a search snippet only.
- The NBS decay function, and the Hydrographic Health Model's equations, were not obtained.
- BAG 2.0.x details come from tool summaries.
- CHRT is known from an abstract and a web page only.

## What this means for the design (the session agent's notes, not ruled by Roland)

- It confirms two decisions made this week: computing the age allowance from the date and
  keeping it apart from the measured value (the 2002 paper has exactly that, in metres);
  and converting to chart datum at export (NBS does the same).
- It gives a starting candidate for two open questions: the rule for how uncertainty grows
  with age, and the uncertainty of a coarse cell.
- It raises a decision the design has not faced: when surveys of different dates cover the
  same place, blend them or let one supersede. The design's "depth combines passes
  statistically" is about passes; it says nothing about surveys years apart.
- The parked "searched, nothing found" question returns in a standard form: per-area
  feature-detection capability is an attribute NOAA and BAG already carry.
- The session agent's earlier memory of NOAA's health model is confirmed in outline (a
  score that decays with age, weighted by changeability); its equations were not read.
- Roland, as a member of CCOM, can probably obtain the thesis directly.

## Discussed with Roland, 2026-12-02: idea 1 (supersede or blend)

The agent recommended one survey supplying the value at each place as the default for the
all-data depth layer, with blending as a definition's choice. Roland: "I think that makes
sense for a default, but we should still consider alternatives as part of the research
angle if we have a good reason. One place where previous data is combined is in priming
cube to reject invalid data during a new survey. Invalid data has been seen in practice
from fish schools masking the true bottom, or range settings in the sonar causing large
errors in bottom detections."

The agent's reading: a third relation between old and new data, beside "supplies the value"
and "is blended in": earlier data guides the build of the new data without supplying its
values. The design already carries the mechanism (a layer can be a source for another
layer's build; a tile's record names the other layers it was built with). What it adds: a
sounding rejected against the guide should be kept and marked, since a real change in the
seabed looks the same as bad data. Wording put to him.

## Discussed with Roland, 2026-12-02: ideas 1 and 2, and BAG coverage

Idea 1 written into the design (one survey supplies the value by default; earlier data as a
guide). Idea 2 written into the design as a feature carrying a depth, honoured by the
planning depths.

Roland then asked whether the design supports everything a BAG contains. The agent answered
with a table and named four gaps (horizontal uncertainty per area; feature detection; the
CUBE hypothesis layers; whether a value is a point or an area), and asked whether the
non-goal "publishing in BAG or S-102 is interoperability, not a requirement" should become
a firmer aim. Roland: "I'm not sure about your question, I'm leaning keep it as is. I don't
want to support everything at the cost of making the design more complex than it already
is."

So: the non-goal stands. A BAG feature is taken up only where one of the design's own goals
needs it. Not pursued for BAG's sake: the CUBE hypothesis layers (left to depth's own
design), ISO metadata, datum correctors stored with the grid, feature detection (already
parked on 2026-12-01).
