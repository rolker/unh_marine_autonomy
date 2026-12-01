# Sound speed from models since 2020, and from the sonar data itself (research, 2026-11-30)

A follow-up research pass by an agent, started after Roland said the first report
([`sound_speed_sources_2026-11-30.md`](sound_speed_sources_2026-11-30.md)) was behind:
"Others have done more work since then. A student in the ASV lab wrote a master's thesis
related to this. One aspect I'm interested in is also using MBES data which John Houghs Clark
has done." **Roland has not read or ruled on any of it, and nothing here is in the design.**

How far to trust it: **[read]** means the source was opened and read; **[snippet]** means
seen only in a search-result summary; **[memory]** means not verified; **[inference]** is the
research agent's own reasoning. Nothing was re-checked by the session's own agent. One thing
to know about method: the University of New Brunswick Ocean Mapping Group site refused the
https connection the fetch tool forces, so the research agent fetched its plain-http
addresses with `curl`. It did not change a User-Agent.

## A. Work since 2020 on sound speed from models, forecasts or fewer casts

### The thesis: one strong candidate, to be confirmed by Roland

**Natalie Cook, "Assessing NOS Operational Oceanographic Forecast System Predictions to
Reduce Sound Speed Cast Frequency on Uncrewed Surface Vehicles"**, master's thesis defense,
M.S. Ocean Engineering: Ocean Mapping, University of New Hampshire, 14 September 2026. [read,
event page]

- https://www.ccom.unh.edu/event/2026/09/assessing-nos-operational-oceanographic-forecast-system-predictions-reduce-sound-speed-cast
- Defense recording, not watched: https://youtu.be/IWRXMs2xeYM
- Advisor not shown on the page. The bio says she did the degree "with the ASV team". [read]
- Abstract, in close paraphrase [read]: casts are typically taken every 2 to 4 hours; they
  delay operations and add risk on uncrewed vessels far from shore; synthetic casts can be
  derived from NOAA's 3D forecast systems; the study compares observed casts in the Gulf of
  Maine with the nearest nowcast and forecast from STOFS-3D-ATL (the 3D Surge and Tide
  Operational Forecast System) to test whether model profiles can replace casts for
  refraction correction.
- The abstract states no results. The thesis document itself was not found; it may not be
  deposited yet.

Other theses considered: Cordero Ros (2018, advisor Hughes Clarke; see part B, item 10);
Manda (2016), on autonomous survey vessels, with nothing found on sound speed [snippet].

### Other work since 2020, any group

| Item | What it is | Status |
|---|---|---|
| Masetti, Mayer, Johnson, Kelley (2020), AMS 100th Meeting. https://scholars.unh.edu/ccom/1627/ | Describes Sound Speed Manager and SmartMap. States ongoing work to use coastal models to supplement or replace casts, and to use modelled uncertainty to predict when to profile. | [read, abstract] |
| Nistad & Westfeld (2022), Int. Hydrographic Review 27, doi 10.58440/ihr-27-a03 | Baltic surveys with an underway profiler about every 2.6 minutes. Regional-model profiles gave depth bias above 1 % of depth at 65°, against a 0.25 % limit. Interpolating a thinned set of measured casts in space and time gave a modest gain. | [read, summary of the article page] |
| Church (2020), Marine Geodesy, doi 10.1080/01490419.2020.1717695 | Hydrodynamic model of the Port of Saint John against underway casts. Model profiles within specification out to about 60° most of the year; worse during the spring freshet. | [snippet] |
| University of South Florida with Saildrone (news, 19 Nov 2025) | Gliders profile beside uncrewed surface vehicles; profiles compared with a shelf model. No results reported. | [read] |
| Keyzer, Mohammadloo, Snellen et al. (2021), doi 10.1121/2.0001508 | Follow-up to the Delft overlap inversion: a profile per ping, expressed by a few shapes from historical data. Simulation only. | [read, abstract] |
| Gourret, Brander, Hjelmervik (2024), arXiv 2409.01933 | Inverts the profile from travel times over a known seafloor. Synthetic data. Motivated by avoiding probes on unmanned vessels. | [read, abstract] |
| Zwolak et al. (2021), Energies 14(16), 4774 | Detects water-mass boundaries in multibeam water-column data (R2Sonic 2024) and proposes adjusting the profile from them. No quantitative validation. | [read, summary] |
| Machine-learning prediction of profiles (several, 2024 to 2025) | Predict profiles from history or surface data. None seen tested as a replacement for a cast. | [snippet] |

Not found: a published follow-up to SmartMap after the 2020 talk, or any peer-reviewed study
of forecast-model profiles on an uncrewed survey vessel. The Cook thesis appears to be the
first.

## B. Hughes Clarke and students: using the sonar data to learn about the water column

### The session agent's four recollections, checked

1. "A 2003 paper on refraction artifacts, 'ironing out the creases'": **needs correcting.**
   The paper exists but is about motion-integration errors. Two of its seven error cases
   involve surface sound speed at the transducer.
2. Kammerer, about 2000: **confirmed.** PhD thesis, June 2000, supervisor Hughes Clarke.
3. Imaging the thermocline and internal waves with multibeam water-column data:
   **confirmed.** Hydrographic Journal 2006, with later work.
4. Refraction "noise" from turbulence or a wavy thermocline, about 2017: **confirmed.** US
   Hydrographic Conference 2017.

### Per item

**(1) Kammerer & Hughes Clarke (2000)** [read: paper in full; thesis abstract and conclusion]

- "New Method for the Removal of Refraction Artifacts in Multibeam Echosounders Systems",
  Canadian Hydrographic Conference 2000, http://www.omg.unb.ca/omg/papers/KAMMER.PDF ; PhD
  thesis of the same title, University of New Brunswick, June 2000,
  http://www.omg.unb.ca/omg/papers/kammerer.pdf
- **Needs:** bathymetry only, navigation, and neighbouring lines: three parallel lines whose
  swaths reach each other's nadir, or crossing check lines near perpendicular. No
  water-column imagery.
- **Produces:** a correction: the two coefficients of a two-layer step profile, per segment
  along the line, that bring the outer swath onto the neighbours' nadir depths. The thesis
  says these give "characteristics of an equivalent water mass", not the real profile.
- **Limits stated:** nadir assumed free of refraction error; averaging to suppress real
  relief; suited to non-critical surveys. Test area relatively flat, 10 to 60 m.
- **Uncertainty:** none on the correction.

**(2) Hughes Clarke, Lamplugh & Kammerer (2000)** [read]

- "Integration of near-continuous sound speed profile information", Canadian Hydrographic
  Conference 2000, http://www.omg.unb.ca/omg/papers/HUGHES.PDF
- Not a method that uses the sonar data; it is the basis for reprocessing with a water
  column that varies in time.
- **What must be kept for later re-ray-tracing** (their list): the full orientation time
  series; the full surface sound speed time series; the sonar-relative steering angles and
  the surface sound speed assumed for them; the exact sonar mount alignment; a record of any
  mechanical stabilisation; the two-way travel time per beam. Profiles should be logged on a
  separate system, not inside line files.
- **Uncertainty:** proposes keeping, per swath, the time to the previous and next profile
  used, as an input to the uncertainty estimate.

**(3) Cartwright & Hughes Clarke (2002)** [read, abstract and part of results]

- Fraser River delta, a salt wedge with a step of more than 20 m/s, flat array, underway
  profiler about every 10 minutes. http://www.omg.unb.ca/omg/papers/Fraser_River.pdf
- Uses measured casts, not the sonar data. Finding: for a flat steered array with the anomaly
  in a thin surface layer the errors partly cancel, but nadir depth is biased by the wrong
  mean sound speed.

**(4) Hughes Clarke (2003)** [read, abstract and relevant passages]

- "Dynamic Motion Residuals in Swath Sonar Data: Ironing out the Creases", International
  Hydrographic Review 4(1), http://www.omg.unb.ca/omg/papers/Lect_26_paper_ihr03.pdf
- **Needs:** bathymetry and motion time series. **Produces:** a diagnosis of across-track
  ribbing by cause, including heaving through a near-surface gradient and rolling with a
  wrong surface sound speed. Not a correction. No uncertainty.

**(5) Beaudoin, Hughes Clarke & Bartlett (2004)** [read, abstract]

- International Hydrographic Review 5(3). A post-processing correction for a wrong surface
  sound speed. Needs the surface probe series and which transmit sector each receive beam
  belongs to; the abstract says that is often not recorded well enough.

**(6) Hughes Clarke (2006)** [read, abstract and oceanographic section]

- "Applications of multibeam water column imaging for hydrographic survey", The Hydrographic
  Journal 120, http://www.omg.unb.ca/omg/papers/HJ_water_column_JHC.pdf
- **Needs:** multibeam water-column backscatter, every ping, plus sparse casts to say which
  scattering layer is the thermocline.
- **Produces:** an along-track picture of the layer that follows the main thermocline, and
  from the across-track image the layer's slope, giving an internal wave's direction in one
  pass.
- **Limits:** called "strictly only a qualitative indicator". The echo is scattering, not a
  reflection from the interface. A layer must be present. No uncertainty.

**(7) Hamilton & Beaudoin (2010)** [read]

- "Modelling uncertainty caused by internal waves on the accuracy of MBES", International
  Hydrographic Review, November 2010.
- A simulation. In 90 m, running oblique to the wave, bias beyond about 40° exceeded IHO
  Order 1. Tracking the thermocline depth per ping removed almost all bias only when the
  line ran parallel to the wave; otherwise it helped only near nadir, because the tilt is
  not corrected.
- **Limits stated:** simulation only; depends on willingness to record water-column data
  continuously and on the layer being visible above noise.

**(8) Hughes Clarke (2017)** [read in full]

- "Coherent refraction 'noise' in multibeam data due to oceanographic turbulence", US
  Hydrographic Conference 2017,
  http://www.omg.unb.ca/projects/ex1305_html/JHC_USHC_2017_paper_format.pdf
- **Needs:** multibeam water-column imagery for the amplitude, wavelength and direction of
  the undulations; sparse casts for the size of the step; and a reference surface from
  heavily overlapping lines to measure the depth error.
- **Produces:** a two-layer ray model through an undulating interface that predicts the size
  and pattern of the false roughness. It explains and warns; it does not correct. The paper
  says the method "is not capable of providing a quantitative real-time sound speed field".
- **Findings:** short, steep undulations matter more than their size suggests and are worse
  on weak thermoclines. A shallow example: 30 m depth, a 1.5 m/s step at 12 m, waves 50 m
  long and 3 to 8 m high, depth errors of 0.75 m (about 2.5 % of depth). An underway
  profiler at about 600 m spacing could not capture it.
- **A conclusion useful here:** a single-beam echogram slice "is often enough to recognize"
  that the thermocline is being disturbed.

**(9) Hughes Clarke, Sheehan, Quinlan, Sacchetti (2018)** [read, slide text only]

- "Quantifying the Impact of Internal Wave Activity on Multibeam Bathymetry", Canadian
  Hydrographic Conference 2018.
- By wavelength: 5 km and longer can be handled by an underway profiler; 0.5 to 5 km
  "requires means of tracing thermocline acoustically"; under 0.5 km is hard to identify and
  is the main cause of false relief.

**(10) Cordero Ros (2018), advisors Hughes Clarke, Armstrong, Masetti.** The closest item to
tracking the thermocline between casts and deciding when to cast. [read: abstract, seminar
abstract, conference slides. The thesis body could not be opened.]

- *Improved Sound Speed Control Through Remotely Detecting Strong Changes in the
  Thermocline*, M.S. thesis, University of New Hampshire, Fall 2018,
  https://scholars.unh.edu/thesis/1245
- **Needs:** echograms from a **single-beam** scientific echosounder (EK60 at 18, 38 and 120
  kHz), not multibeam water column; plus underway casts to tie the layer to the thermocline.
- **Produces:** thermocline depth against time and position between casts; a continuously
  updated estimate of the profile; an estimated seabed depth bias per ping; and from that a
  cue that a new cast is needed.
- **Results (slides):** at least two of three frequency picks matched the cast 85 % of the
  time by day, 81 % at twilight, 54 % at night.
- **Limits (slides):** needs a clear scattering layer; fails with a diffuse layer or two
  horizons; poor at night. Depths were 65 to 135 m, not very shallow water.

**(11) Hughes Clarke (2018)**, Geosciences 8(4), 109: a review that repeats the 2017 result.
[read, summary]

**Related, not by Hughes Clarke:** Beaudoin (2010), "Real-time Monitoring of Uncertainty Due
to Refraction in Multibeam Echo Sounding", The Hydrographic Journal 134 [read, abstract]. It
compares each pair of consecutive casts by simulated ray tracing for the actual sonar
geometry, and maps the resulting depth uncertainty so the operator can tune how often to
cast. It needs casts, not sonar data, but it is the only item here whose output is
explicitly an uncertainty.

## Methods that use the sonar data

| Method | Needs | Produces | Uncertainty given |
|---|---|---|---|
| Nadir of neighbours as reference (Kammerer & Hughes Clarke 2000) | Bathymetry; three parallel lines reaching each other's nadir, or cross lines | A two-coefficient correction per segment | No |
| Swath-overlap inversion (Delft 2019; Keyzer et al. 2021) | Bathymetry; overlap between adjacent lines | A sound speed, or a profile per ping, that minimises overlap mismatch | Not in what was read |
| Known-seafloor inversion (Gourret et al. 2024) | Travel times; a known seabed; historical profiles | A profile | On synthetic data only |
| Ribbing diagnosis (Hughes Clarke 2003) | Bathymetry; motion; surface sound speed series | The cause, including a surface sound speed error | No |
| Multibeam water-column imaging of the layer (Hughes Clarke 2006, 2017, 2018; Hamilton & Beaudoin 2010; Zwolak et al. 2021) | Multibeam water-column data every ping; sparse casts | Layer depth, slope, wave direction and wavelength; a predicted error pattern; a warning. Not a profile | No |
| Single-beam echogram tracking (Cordero Ros 2018) | A single-beam echogram, ideally several frequencies; periodic casts | Thermocline depth against time and position; an updated profile; a depth bias per ping; a cue to cast | A bias estimate; detection rates 54 to 85 % |
| Reference-surface differencing (used in Hughes Clarke 2017) | Bathymetry; a heavily overlapped reference area | A map of residuals that reveals refraction patterns | No |

## What must be recorded now for each method to be applied later

Items marked [inference] are the research agent's reasoning, not statements in the sources.

- **Any re-ray-tracing at all**, the precondition for every correction above [read, Hughes
  Clarke et al. 2000; Beaudoin et al. 2004]:
  - the two-way travel time per beam;
  - the sonar-relative steering angles and the surface sound speed used to form them;
  - the transmit sector per beam, for multi-sector sonars;
  - full-rate attitude and heave, the surface sound speed probe series, mount angles and any
    stabilisation settings;
  - every cast with its time and position, logged apart from the line files.
- **Nadir-reference and overlap-inversion methods:** nothing extra to record. They need a
  survey design decision: overlap between adjacent lines, or cross lines. **No water-column
  data needed.** [read]
- **Ribbing diagnosis:** raw bathymetry with full-rate motion and the surface sound speed
  series. **No water-column data needed.**
- **Multibeam water-column imaging of the layer:** **the water-column data must have been
  recorded**, every ping, for the whole line. It cannot be reconstructed afterwards. Data
  volume is the stated obstacle. [read]
- **Single-beam echogram tracking:** **needs a recorded echogram**: the raw samples of a
  single-beam sounder at ping rate, not only its digitised depth. That is far smaller than
  multibeam water column. Whether a hydrographic single-beam or the multibeam's nadir beams
  would serve as well is not established. [inference]
- **Model-based replacement:** position and time are already recorded. The forecast and
  nowcast fields for the survey period should be archived, since operational products may
  not be kept. [inference]

Only the multibeam water-column methods strictly require water-column data to have been
recorded. The single-beam method requires an echogram. Everything else works from ordinary
raw bathymetry, provided the lines overlap.

## What this means for the design (the session agent's reading)

- **"A recording carries what reprocessing and export need"** has a concrete list behind it
  now, from 2000: travel time per beam, steering angles and the surface sound speed used to
  form them, the surface sound speed series, full-rate motion, mount angles. It is worth
  checking the 2026 recordings against that list (the M3 and the surface probe in
  particular); what is missing would be supplied as a record, as the design already says.
- **Whether water-column data is recorded is a decision with a deadline.** The methods
  Roland pointed at that image the layer cannot be applied to a deployment that did not
  record it. That is a statement about recordings, and a cost in disk on the boat. Not
  checked: whether the M3 can output water-column data and whether any 2026 recording holds
  it.
- **An echogram from the Garmin or a single-beam may be a cheap middle way**, on the
  strength of the 2017 remark that a single-beam slice is often enough to recognise a
  disturbance. Untested for these sensors and for shallow water.
- **The overlap-based methods need nothing extra recorded**, only overlapping lines, which
  the 2026 surveys have. They are the natural first candidates for the lab story: a trial
  recipe over existing data. Each assumes other errors (roll bias, timing) are removed
  first, so they depend on the corrections being right.
- **Forecast fields are support data with a short shelf life.** If model profiles are to be
  tried later on today's recordings, the forecast for the survey period has to be fetched
  and kept as a source at the time. "A build records which edition of each support item it
  used" covers the record; nothing yet says who fetches it.
- **For lakes and very shallow water the published evidence is thin**: one 30 m example. No
  model covers Massabesic. What works there is an open research question, which fits the
  lab story and not the production pipeline.
- The thesis found is about replacing casts with a model on an uncrewed vessel. If it is the
  one Roland means, its results are the most relevant evidence there is for the boats, and
  they are not in the abstract.

## Open questions the research could not resolve

1. The Cook thesis: advisor, results, and whether the document is deposited.
2. The body of the Cordero Ros thesis: how the updated profile is built from the layer depth,
   the bias threshold that triggers a cast, and any formal uncertainty.
3. Whether any published method turns layer tracking into an applied, validated correction on
   field data. Everything read stops at simulation, prediction and warning, or detection
   rates.
4. Very shallow water, under about 30 m.
5. Whether follow-ups after 2018 exist on acoustic thermocline tracking.

## Note, 2026-12-01

Roland confirmed that the Natalie Cook thesis is the one he meant. Still not obtained: the
document itself, its advisor and its results.
