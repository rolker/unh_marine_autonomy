# Uncertainty for coarser bathymetry levels: what established practice does (research, 2026-11-30)

A research pass by an agent, run while Roland was away from the session. It is the
prerequisite queued for the open question "The uncertainty of a coarse cell" in the design
document. **Roland has not read or ruled on any of it, and nothing here is in the design.**

His criterion (2026-11-30): "Whatever we decide, it should be statistically robust and agree
with common practice if practical and common practice is correct."

How far to trust it: every statement is marked **[read]** (the source was opened and the
passage read), **[memory]** (not verified) or **[not opened]**. The session's own agent
spot-checked one source afterwards, the GDAL BAG driver page, through a second fetch: the
shoalest and mean rules, the default and the overview behaviour are as quoted in section 6.
Nothing else was re-checked. The BAG specification pages were read through a summarising
fetch, so quotes from them are short fragments.

## Headline findings

- No standard that could be read prescribes how to compute uncertainty when a grid is
  down-sampled. BAG variable resolution explicitly declines to say; S-102 3.0.0 removed its
  gridding and multi-resolution annexes; HSSD 2026 has no re-gridding rule.
- The only documented, concrete down-sampling rules found are in GDAL's BAG driver: the
  shoalest depth is paired with the uncertainty of the node that supplied it, and the mean
  depth is paired with the largest uncertainty of the nodes under it.
- A BAG variable-resolution "overview" exists (the low-resolution grid pair). "Resampled" is
  a GDAL driver mode, not a BAG specification term.
- "Greater of standard deviation and a priori uncertainty" is real, but only in the lidar
  section of HSSD 2022 and as a CARIS option. It is not in HSSD 2026.
- NOAA's own 2024 paper says the reported node uncertainty is the spread of the soundings,
  chosen over the standard error of the mean because users found the latter too small. That
  is a stated convention, not a derived rule.

## 1. BAG Format Specification Document (Open Navigation Surface)

Sources: https://bag.readthedocs.io/en/master/fsd/FSD-BAGStructure.html and
https://bag.readthedocs.io/en/master/fsd/FSD-Extension-VRGrid.html

- **[read]** The uncertainty layer: "The values are expressed as positive quantities in units
  of meters." and "the uncertainty grid supports multiple definitions of vertical
  uncertainty." No confidence level was found stated on that page.
- **[read]** Enumerated uncertainty types (Table 1.1):
  - rawStdDev: "Raw standard deviation of soundings that contributed to the node"
  - cubeStdDev: "Standard deviation of soundings captured by a CUBE hypothesis (i.e., CUBE's
    standard output of uncertainty)"
  - productUncert: "NOAA standard product uncertainty V1.0 (a blend of CUBE uncertainty and
    other measures)."
  - noaaProduct_2024: "NOAA standard product uncertainty version 2024"
  - historicalStdDev: "Estimated standard deviation based on historical/archive data."
  - averageTPE: "Average of all of the contributing sounding TPE's within the node."
  - unknown
- **[read]** There is no "greater of ..." entry in the enumeration.
- **[read]** Optional elevation solution group per node: shoal elevation ("the elevation
  value of the least-depth measurement selected from the subset"), number of soundings, and
  stddev ("the standard deviation computed from all elevation values that contributed to the
  node"). So BAG itself already keeps estimate, shoalest, count and spread side by side.
- **[read]** Variable resolution: the mandatory elevation and uncertainty layers become "a
  low resolution "overview" elevation/uncertainty grid pair", "taken to represent a best
  estimate for the depth at a relatively low resolution". On how to compute them: "Note that
  this proposal is neutral as to how the estimates in the grid are constructed."

## 2. CUBE and CHRT

Sources: Calder, "Automatic Statistical Processing of Multibeam Echosounder Data",
International Hydrographic Review 2003:
https://journals.lib.unb.ca/index.php/ihr/article/download/20603/23765/29361 ; and the NOAA
2024 paper in section 3.

- **[read]** "At each point, or node, we maintain an estimate of the true depth and the a
  posteriori variance of this depth, which we update as more data becomes available in the
  area."
- **[read]** Figure 15 caption: "The colour-coding is 95 per cent confidence interval
  predicted from the posterior variance of the depth estimate ... Prediction variance is a
  function of the number of soundings assimilated and their component uncertainties." So
  CUBE's native output is the uncertainty of the estimated depth, which shrinks as soundings
  are added.
- **[read]** The estimator assumes soundings are unbiased: "under the null hypothesis that
  all of the depth soundings in the area are unbiased ... it does not matter in what order
  we process the data."
- **[not opened]** Calder & Mayer 2003 (doi 10.1029/2002GC000486) and Calder & Rice 2017
  (CHRT, Computers & Geosciences 106:49-59): nothing read about combining nodes or coarser
  levels.
- **[memory]** CHRT builds a low-resolution first pass to choose the refinement resolution,
  then estimates depth independently in each refinement.

## 3. NOAA: HSSD and the 2024 uncertainty paper

### HSSD version 2026.0.02

https://www.nauticalcharts.noaa.gov/publications/documents/HSSD_2026-0-02.pdf

- **[read]** 6.8 Grid Uncertainty: "The uncertainty value for the grid node must be
  reflective of the survey system as a whole, including all instrument, measurement, and
  environmental uncertainty sources, and represent the hydrographer's best understanding of
  the Total Vertical Uncertainty of the final depth estimate presented for the grid node.
  These uncertainty values may consist of an a priori and a posteriori calculation or
  explicitly empirical values (e.g. based on a standard deviation of vertical depths)."
- **[read]** "For NOAA ISD surveys, final uncertainty values must be based on a TPU model
  based on the Hare-Godin-Mayer model ..., and 95% of all the uncertainty values reported in
  the grid nodes must not exceed the maximum allowable TVU".
- **[read]** Standard-deviation-based values are allowed "in some rare cases" and need "no
  less than 3 independent measurements"; examples of independence are different vessels,
  sensors, days, water level stages, datum separation models, GNSS orbits. This recognises
  that soundings from one pass share errors.
- **[read]** "the BAG Uncertainty Type must be populated with "Product_Uncert"". The
  uncertainty layer "must only contain positive values and no zeros".
- **[read]** 5.8: point uncertainty is "reported at the 95% Confidence Level" and must
  include "residual systematic" components such as sound speed, draft, and "tidal
  measurement, zoning, or translation from one datum to another".
- **[read]** 6.2: finalized grids derived from source grids must be recomputable from the
  point cloud. "Point cloud data ... must not be downsampled."
- **[read]** 6.10: a designated sounding "must represent the most reliable least depth of the
  feature in question"; the override list keeps the original elevation and uncertainty.
- **[read]** The whole text was searched for "greater of", "generaliz", "resampl",
  "downsampl", "coarser", "shoal-bias". There is no rule on re-gridding to a coarser
  resolution, and no "greater of" rule in this edition.

### HSSD 2022

https://nauticalcharts.noaa.gov/publications/docs/standards-and-requirements/specs/HSSD_2022.pdf

- **[read]** Multibeam grids (5.2.1.2.4): "The uncertainty value for the grid node shall be
  either a) the computed uncertainty derived from a mix of a priori and real-time
  uncertainty estimates, or b) the standard deviation of the soundings contributing to the
  depth solution."
- **[read]** Lidar section: "The uncertainty value for the grid shall be the greater of the
  standard deviation and the a priori computed uncertainty estimate."
- **[read]** "The nautical chart is then created from scale-appropriate generalizations of
  the Navigation Surface elevation model." No rule is given for the uncertainty of those
  generalisations.

### NOAA "Multibeam Echosounder Uncertainty" paper, April 2024

https://repository.library.noaa.gov/view/noaa/61830/noaa_61830_DS1.pdf

- **[read]** The BAG specification "does not prescribe how those list items should be
  generated", and vendors differ: "interpretations of this definition using an arithmetic
  mean of propagated uncertainties, while others use a harmonic mean, resulting in
  fundamentally different results".
- **[read]** On the standard error of the mean: "This value reduces with the number of
  observations considered ... While this is technically correct, evidence has shown that
  most users do not find this a useful summary of uncertainty". Footnote 10: "With the
  caveat that the observations are not truly independent estimates, of which most methods
  do not compensate".
- **[read]** The adopted rule: "compute and report the variance of only the observations
  used to generate the depth estimate", then report the standard deviation "multiplied by a
  scale factor of 1.96", with the number of soundings stored per node. "The choice of the
  scale factor is essentially arbitrary so long as it is documented".
- **[read]** The earlier blend of statistics and source uncertainty was dropped: "more recent
  practice has demonstrated that these estimates are not reliable".
- **[read]** Small-sample standard deviations underestimate by "order 30% at N=5, dropping to
  13% at N=10, and <5% at N=30".
- **[read]** This spread "will automatically accommodate for higher uncertainties on slopes".

## 4. NOAA National Bathymetric Source and BlueTopo

Sources: https://www.nauticalcharts.noaa.gov/learn/docs/nbs/The_National_Bathymetric_Source.pdf ;
https://nauticalcharts.noaa.gov/data/bluetopo_specs.html ;
https://nauticalcharts.noaa.gov/data/bluetopo_faq.html

- **[read]** Sources are not averaged; one source wins per location. Tie-break hierarchy:
  "(1) Highest decayed quality score, (2) Finest resolution, (3) Least Depth, (4) Name of
  the source."
- **[read]** Reason given: "It may be appropriate for some compilations to average or smooth
  data, but these methods obfuscate the lineage between the final compilation and the source
  information."
- **[read]** Uncertainty is carried from the winning source: "Uncertainty values are derived
  from source data according to the equipment that was used and water depth." Every cell has
  a contributor index.
- **[read]** Interpolated cells: "most interpolation uncertainty estimates are biased toward a
  conservative, larger estimate"; the FAQ calls the calculation "rudimentary at this time".
- **[read]** Coarser sources are "upsampled" to keep a sense of coverage. No statement was
  found of how uncertainty is computed when fine data are reduced to a coarser product
  resolution.
- **[read]** "Neither BlueTopo nor modeling products are suitable for navigation".

## 5. IHO S-44 Edition 6.0.0 and S-102 Edition 3.0.0

S-44 6.0.0: https://www.transpordiamet.ee/sites/default/files/documents/2021-08/S-44_Edition_6.0.0_EN.pdf
(6.1.0 not opened).

- **[read]** TVU: "a one-dimensional quantity with all contributing vertical measurement
  uncertainties included."
- **[read]** "the 95% confidence level for 1D quantities (e.g. depth) is defined as 1.96 x
  standard deviation", assuming normal errors. "The uncertainties at the 95% confidence
  level must be recorded with the survey data."
- **[read]** Annex D.5 Grid Uncertainty lists raw standard deviation, standard deviation
  estimator (CUBE), product uncertainty and historical standard deviation. "Methods for
  uncertainty estimation should be documented within the accompanying grid metadata."
- **[read]** D.5 warns: "a node uncertainty value may be higher than anticipated along sharp
  sloping bathymetry" when the grid is too coarse for the terrain. That is the
  spread-of-depths term appearing at coarse resolution.
- **[read]** D.4: "The use of shoalest depth values is often used for safety of navigation
  purposes." D.3.4: gridding can "omit a significant shoal depth". Nothing on the
  uncertainty of a shoalest value.

S-102 3.0.0: https://iho-ohi.github.io/S-102-Product-Specification/documents/3.0.0/document.pdf

- **[read]** "In this document an S-102 uncertainty is always considered to be 1-dimensional
  and at the 2-sigma or 95% confidence level."
- **[read]** Revision history for 3.0.0: "Removed annexes on ... Multi-Resolution Gridding,
  and Gridding Source Bathymetry" and "Removed gridding method from product specification
  entirely."
- **[read]** Where two values exist for one cell, the display "should choose the shoalest
  adjusted depth" as "the most conservative description to the mariner".

## 6. Tool behaviour documented publicly

- **GDAL BAG driver [read, and spot-checked]** https://gdal.org/en/stable/drivers/raster/bag.html
  Resampling a variable-resolution BAG to a coarser grid:
  - Shoalest (elevation MAX, the default): "the corresponding uncertainty will be the
    uncertainty of the source node where this maximum elevation is reached".
  - MEAN: "uses the mean value of the elevation of intersecting nodes, and the maximum
    uncertainty of those nodes."
  - COUNT gives node counts. Overviews use the same value population rules, not
    nearest-neighbour resampling, and "The last overview level is the low-resolution grid".
  - From the spot-check: the page does not say what the uncertainty is in MIN mode.
- **CARIS [read]**
  https://docs.teledynecaris.com/docs/7.3/base%20editor/CARIS%20BASE%20Editor%20Help/CARISBatch_VR.48.5.html
  Finalize uncertainty source: "UNCERT: Uncertainty", "STD_DEV: Standard deviation (scaled to
  95% CI)", "GREATER: Greater of the two values", plus a minimum uncertainty floor. This is
  finalisation at the same resolution, not down-sampling.
- **MB-System [search snippet only]**: `mbgrid -M` writes a count grid and a standard
  deviation grid per bin. Nothing on down-sampling.
- **QPS Qimera, Pydro/HydrOffice**: nothing found.

## Comparison of the rules found

| Source | Depth value | Uncertainty rule | Estimates what | Derived or convention |
|---|---|---|---|---|
| CUBE native (2003) | Estimated depth | Posterior variance, falls with sounding count | Uncertainty of the mean, assuming independent unbiased soundings | Derived; too small when errors are shared |
| NOAA 2024 product uncertainty | CUBE/CHRT estimate | 1.96 x standard deviation of contributing soundings, count stored | Spread of soundings (noise plus slope within the node) | Convention, stated as such |
| HSSD 2022 lidar; CARIS "GREATER" | Node depth | Larger of standard deviation and a priori model | Upper envelope of two different quantities | Convention |
| HSSD 2026 | Node depth | Best understanding of TVU, all sources including systematic; 95 % | Total uncertainty of the node depth | Requirement, no formula |
| BAG VR overview | "Best estimate" at low resolution | Not specified | — | Left open |
| GDAL resample, shoalest | Shoalest fine node | Uncertainty of that same node | Measurement uncertainty of the selected value | Sensible pairing; ignores selection bias |
| GDAL resample, mean | Mean of fine nodes | Largest fine-node uncertainty | Conservative bound, no defined quantity | Convention |
| National Bathymetric Source | One winning source per cell | Carried from that source; interpolation inflated | Uncertainty of the selected source | Selection, deliberately no averaging |
| S-44 / S-102 | Any | 1.96 sigma (S-102: "2-sigma or 95%"); type declared in metadata | — | Reporting convention |

## Assessment against basic statistics (the research agent's)

Three different quantities are in play, and practice mixes them:

1. **Uncertainty of the mean depth of the area.** With independent errors it is roughly
   sigma / sqrt(N). But sound speed, tide, draft and datum errors are shared by neighbouring
   cells of one survey and do not average down. The correct form is the shared part squared,
   plus the independent part squared divided by N. With only one sigma per cell the two
   parts cannot be separated. NOAA's footnote 10 and the HSSD "3 independent measurements"
   rule both concede this.
2. **Spread of depths in the area.** This is the law of total variance: the mean of the
   child variances plus the count-weighted variance of the child means. It is exact as a
   description of how far a depth somewhere in the cell may be from the stored mean. It
   matches the direction of NOAA 2024 (spread, not standard error) and the S-44 remark on
   slopes. It is not the uncertainty of the mean.
3. **Uncertainty of the shoalest depth.** Not addressed by any standard that was read.

On the four candidates in the roadmap notes:

- **Pooled variance**: statistically exact for quantity 2, and composes exactly across
  levels if mean, count and variance are kept. It mixes measurement error and terrain relief
  into one number, which is its main weakness.
- **Largest child sigma**: a conservative bound on per-cell measurement uncertainty; agrees
  with GDAL's MEAN rule; not an estimator of any defined quantity, and it ignores relief.
- **Mean child sigma**: defensible as the uncertainty of the mean only if errors are fully
  shared between cells; use root-mean-square, not the arithmetic mean, if that is the
  intent. It understates wherever one child is much worse.
- **Two numbers**: the only option that keeps measurement uncertainty and terrain spread
  apart, and BAG already sets the precedent (uncertainty layer plus separate stddev, shoal
  and count per node).

## Recommendation (the research agent's; not ruled)

### To pair with the mean

Keep two numbers, both as variances internally:

- **Measurement variance**: the count-weighted mean of the child sigma squared. This assumes
  errors are shared between neighbouring cells and so do not average down. It never claims
  precision the data may not have, and it stays stable from level to level.
- **Depth spread variance**: the count-weighted variance of the child means about the parent
  mean, plus the carried-up spread of the children.

Their sum is the law-of-total-variance figure; report its square root when a single value is
needed (for export to BAG or S-102, multiply by 1.96 and declare the type). This agrees with
NOAA 2024 (spread-based, count stored) and S-44 D.5, is exact and not a convention, and can
be recomputed at any level from mean, count and the two variances. Do not divide by N. If
storage allows one number only, store the total. Largest child sigma is acceptable as a
simpler conservative convention (GDAL precedent) but loses relief on slopes.

### To pair with the shoalest value

- **The minimum that matches practice**: carry the sigma of the child that supplied the
  shoalest depth (GDAL's documented rule; also how a designated sounding keeps its own
  uncertainty).
- **Better for a planner**: also store, per coarse cell, the shoalest of (depth minus k
  times sigma) over all children, with k fixed and documented (1.96 to match S-44 and
  S-102). It composes exactly up the levels (a minimum of minimums) and catches the case the
  first rule misses: a slightly deeper child with a much larger sigma. The planner should
  test this bound, not the shoalest value minus its own sigma.
- **Selection bias**: the minimum of N noisy values is biased shoal. For N equal true depths
  with independent noise sigma, the expected minimum is shoaler than truth by about 1.03
  sigma (N=4), 1.77 (N=16), 2.34 (N=64), 2.83 (N=256), computed by the research agent by
  numerical integration and not re-checked. So the stored shoalest is already conservative
  on flat ground and the bias grows with level; it must not be read as the expected depth.
  It should not be "corrected" deeper: on real relief the shoalest cell may be a true
  feature, and shared errors do not produce this bias at all.
- **A limit no formula fixes**: a shoal smaller than the finest cell, or never sounded, is
  not in the data. The standards cover that with feature-detection and coverage attributes,
  not with the uncertainty value.

## What this means for the design's open question (the session agent's reading)

- Roland's criterion can be met, but not by copying a standard: there is no standard rule to
  copy for coarser levels. What exists is a tool's documented behaviour (GDAL) and NOAA's
  stated convention for a single node.
- For the mean, the statistically sound rule (total variance, kept as two parts) is
  compatible with NOAA's 2024 convention and can be exported in its form.
- For the shoalest value, GDAL's rule is the practice, and the stored bound "shoalest of
  depth minus k sigma" is the addition a planner needs. That is a fifth band for depth, a
  cost to weigh in depth's own design.
- The four-band schema in the roadmap notes (shoalest, mean, count, sigma) would become
  shoalest, mean, count and two or three uncertainty numbers. That is a change to depth's
  own rule, not to the cross-type design.
- The measurement in the roadmap notes compared candidates against the spread of depths
  (quantity 2). Pooled variance is exact for that by construction, which is why it "covered"
  nearly every cell; the table could not have told us about quantities 1 or 3.

## Could not verify

Calder & Mayer 2003 and Calder & Rice 2017 full texts; S-44 6.1.0; Qimera, Pydro/HydrOffice
and CARIS resample or combine behaviour; BlueTopo's confidence level.
