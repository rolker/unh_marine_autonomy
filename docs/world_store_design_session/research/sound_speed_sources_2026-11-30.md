# Sound-speed sources and established practice (research, 2026-11-30)

A research pass by an agent, run while Roland was away from the session. It covers the
Sound Speed Manager study that the roadmap notes list as owed, and his question of
2026-11-30 whether the design supports sound speed modelled from the multibeam data or taken
from forecast models. **Roland has not read or ruled on any of it, and nothing here is in the
design.**

How far to trust it: **[R]** means read in the source during the research; **[M]** means from
memory, not verified. Nothing was re-checked by the session's own agent. Three sources could
not be opened: the Kongsberg SIS operator manuals, the Hare 1995 error-budget paper (a scan
with no text) and a page on fresh-water sound speed. One thing to know about method: the
research agent fetched one USGS metadata page with a browser-like User-Agent after a plain
fetch was refused; a later attempt of the same kind on other sites was blocked by the
permission system and it stopped. The item that came from that page is flagged below.

## 1. HydrOffice Sound Speed Manager (SSM)

**What it does** [R, https://www.hydroffice.org/manuals/ssm2/stable/in_brief.html]

- "a software application that provides the user with a streamlined workflow to perform
  accurate processing and management of sound speed profiles for underwater acoustic
  systems".
- It merges three earlier tools: Velocipy (NOAA), SVP Editor and SSP Manager.
- Two modes that exclude each other: Operator Mode (convert, edit, export or send) and
  Synthetic Profile Server Mode.

**Input formats** [R; reader list also in the repository under `hyo2/ssm2/lib/formats/readers/`]

- AML (.csv; the reader also registers `.aml`), AOML AMVER-SEAS XBT, CARIS .svp, Castaway,
  Digibar Pro/S, ELAC, Hypack .vel, Idronaut, ISS Fugro, Kongsberg .asvp, AML Moving Vessel
  Profiler (.asvp, .calc, .m1, .s12), Oceanscience, SAIV, Sea&Sun, Seabird .cnv, Sippican
  .EDF, Sonardyne, Turo, UNB, Valeport. The command-line tool also lists csiro_dtc, nemo,
  rbr, tsk.

**Output formats** [R]

- CARIS .svp, .csv, ELAC .sva, Hypack .vel, iXBlue .txt, Kongsberg .asvp/.ssp/.abs, NCEI .nc,
  QPS .bsvp, Sonardyne .pro, UNB. Network send to Kongsberg SIS4/SIS5, QINSy, PDS2000,
  Hypack.

**Extension below the deepest sample** [R,
https://www.hydroffice.org/manuals/ssm2/stable/ssm/app_a_oceanographic_atlases.html, and
`profile.py::extend_profile`]

- Sources: a reference cast chosen by the user, WOA09, WOA13, WOA18, WOA23, Global RTOFS, and
  NOAA's regional forecast systems.
- Regional systems marked supported: CBOFS, DBOFS, GoMOFS, NGOFS2, TBOFS, LEOFS, LMHOFS,
  LOOFS, LSOFS, SSCOFS, SFBOFS, WCOFS.
- In the source code the extension options are only: reference cast, WOA09/13/18/23, RTOFS
  and GoMOFS. Whether the other regional systems can be used to extend was not resolved.
- Lookup is nearest neighbour per depth level: a 3x3 node box for WOA09 ("roughly equivalent
  to a search radius of 1.5°"), 5x5 for RTOFS ("roughly ... 0.2° or 12.5 nmi").
- Stated weakness: "The search algorithm will not respect topographic boundaries and may
  extrapolate profiles using data from a neighboring oceanographic basin."
- Mechanics: samples of the extender deeper than the cast's deepest valid sample are
  appended, and each appended sample has its `source` set to the extension type. There is no
  blending at the join; Beaudoin et al. 2011 note this can leave "an abrupt kink in ray
  paths".

**A synthetic profile with no cast: yes** [R]

- Feature list: "Creation of synthetic sound speed profiles from the model of choice".
- Library call: `lib.atlases.woa18.query(lat=, lon=, datestamp=)`, and the same for RTOFS and
  the regional systems.
- WOA queries return three profiles: the mean, and the mean minus and plus one standard
  deviation of temperature and salinity. This is the only place SSM was found to carry
  anything like an uncertainty.
- Server mode sends such profiles continuously to the sonar. The manual warns: "The Server
  Mode is meant for use in transit, NOT for systematic seabed mapping."

**Flags and metadata** [R, `hyo2/ssm2/lib/profile/dicts.py`, `metadata.py`, `samples.py`]

- Each profile holds three sample sets: `data` (raw), `proc` (processed) and `sis` (thinned
  for output). Each sample has depth, pressure, speed, temperature, conductivity, salinity,
  `source` and `flag`.
- Per-sample `source` values: raw, user, tss (surface sound speed), woa09_ext, woa13_ext,
  rtofs_ext, ref_ext, interp, sis, smoothing, gomofs_ext, woa18_ext, woa23_ext.
- Per-sample `flag` values: valid, direction, user, thin, sis, filtered, smoothed.
- Per-profile `sensor_type`: Unknown, Synthetic, SVP, CTD, XBT, XSV, XCTD, SVPT, MVP.
- Per-profile `probe_type`: the instrument model, or for a synthetic profile the model name.
- Other profile metadata: latitude, longitude, UTC time, original path, institution, survey,
  vessel, serial number, processing time, units, and a free-text `proc_info` built from fixed
  phrases ("ext.from WOA18", "sal.from RTOFS", "added tss", "calc.salinity",
  "recalc.speed").
- **There is no uncertainty field per profile or per sample.**
- The plain .asvp and .svp exports cannot carry the source of a sample; the distinction
  survives only in SSM's own SQLite project database.
- The library refuses to export a synthetic profile in the NCEI format.

**Library form, licence, status** [R]

- Python package `hyo2.ssm2`; the library is `hyo2.ssm2.lib`, entry class
  `SoundSpeedLibrary`. It runs without the GUI (`examples/soundspeed/ex_read_and_write.py`).
- Command line: `SoundSpeedManager convert -i <fmt> -o <fmt> [-x extend] [-r retrieve T/S]`.
- Licence: "LGPLv2.1 or CCOM-UNH Industrial Associate license".
- Repository: https://github.com/hydroffice/hyo2_soundspeed, last push 2026-11-21, not
  archived; `__version__ = '2026.4.2'` on master.
- PyPI is behind: the latest there is 2024.2.1, requires Python >= 3.11 and `numpy<2.0.0`,
  and lists PySide6 as a hard dependency. A current version means installing from the
  repository.

## 2. The Kongsberg .asvp format

**Header.** No Kongsberg document that could be opened defines it.

- [R, SSM writer `formats/writers/asvp.py`] One header line in parentheses, then lines of
  `depth speed`. SSM writes `( SoundVelocity  1.0 0 <YYYYmmddHHMM> <lat> <lon> -1 0 0
  SSM_<version> P <sample count> )`.
- [R, SSM reader] It uses only the time, latitude and longitude tokens and ignores the rest.
- [R, from the USGS page fetched with a browser-like User-Agent,
  https://cmgds.marine.usgs.gov/catalog/whcmsc/field_activities/2011_005_fa/2011-005-FA_mvp.faq.html]
  describes the trailing header fields differently from SSM. The meaning of `1.0 0`,
  `-1 0 0` and `P` is unresolved.

**Why 12000 m** [R]

- Kongsberg EM datagram formats manual
  (https://www.kongsberg.com/contentassets/098bb8dd6793498c8deb72431583958e/160692_em_datagram_formats.pdf),
  sound-speed profile input: depth valid range "0 to 12000.00", sound velocity "1400 to
  1700.00". For profiles taken into use immediately: "an entry for zero depth must be
  present and the profile must be extended to 12000m." Also a limit of 30 kB and 1000 points
  (570 for older sounders).
- None of the sources gives a physical reason. It is an input rule of the acquisition
  software. [M] The usual explanation is that a ray trace must never run off the end of the
  profile.
- **How SSM pads** [R, `soundspeed.py::prepare_sis`]: it inserts a sample at 0 m if missing,
  and if the last depth is under 12000 m it inserts one final sample at 12000.0 m with speed
  1675.8 m/s (temperature 2.46, salinity 34.70, a Challenger Deep value). That sample gets
  source `sis`. It is a default (`apply_12k=True`). This explains an export that pads every
  cast to 12 km, in shallow or fresh water too.

**Marking extrapolated samples.** None exists in .asvp: the body is two columns [R]. No
documented convention was found.

## 3. Modelled and forecast sources, and how accurate they have been found

| Source | Resolution and timing | Marking |
|---|---|---|
| WOA (climatology) | Finest grid 1/4°, monthly fields in the upper ocean, seasonal below | [R] in part |
| Global RTOFS | 1/12°, once a day, nowcast plus 8-day forecast, assimilates data | [R] |
| HYCOM GOFS 3.1 | 0.08° x 0.04°, 40 depth levels, 3-hourly; the page lists data to 2024-09-04 | [R]; current status not checked |
| GoMOFS (Gulf of Maine) | About 700 m, 30 layers, 4 cycles a day, 6 h nowcast plus 72 h forecast; "There is no data assimilation by GoMOFS" | [R] |
| Great Lakes systems | Roughly 200 m to 4 km, hourly, temperature and currents | Search summary only |

**No operational model was found that covers small inland lakes.** Only the Great Lakes have
one.

**Published accuracy for refraction correction** [R unless marked]

- Beaudoin et al. 2011 (https://archimer.ifremer.fr/doc/00115/22615/20329.pdf), a North
  Atlantic section, depth bias at 60°:
  - Climatology only: mean bias -0.40 % of water depth, RMS 1.13 %, dominated by the US
    continental shelf. In the open ocean: -0.05 % and 0.19 %.
  - A cast measured to 100 m and then extended by climatology: RMS 0.23 %; to 200 m: 0.17 %;
    to 500 m: 0.11 %.
  - This is the best quantitative basis found for "a cast extended by a model is much better
    than a model alone".
- Masetti et al. 2020
  (https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2019.00804/full):
  GoMOFS against 329 moving-profiler casts **off New Hampshire**, June 2019. About three
  quarters of model profiles were within NOAA's refraction tolerance in two subsets; in the
  third, 63.8 % exceeded it. Conclusion: "the critical hydrographic practice of collecting
  hydrocasts should never be abandoned". (From a page summary of the full text.)
- Nistad and Westfeld 2022 (https://ihr.iho.int/?p=4530): a German regional model gave an
  expected bias "in excess of 1% of water depth" against a 0.25 % allowance; judged not
  adequate for production. (From a page summary.)
- Masetti et al. 2018 (https://repository.library.noaa.gov/view/noaa/24340): a tool that
  estimates the ray-tracing part of depth uncertainty by tracing each model node against its
  neighbours. A measure of variability, not a validation against casts.
- No published comparison of RTOFS or HYCOM profiles with casts in terms of depth error was
  found, and none for any lake model.

## 4. Estimating sound-speed error from the multibeam data itself

| Method or tool | Needs | Produces | Limits stated | Uncertainty |
|---|---|---|---|---|
| TU Delft inversion (Mohammadloo et al., IEEE Access 2019, DOI 10.1109/ACCESS.2019.2936170) [R] | Overlapping adjacent swaths; cleaned data free of other systematic errors | One constant sound speed for the whole water column, per line, per block of 20 pings. Not a profile | Assumes a constant profile; degrades below 35 % overlap; other errors with a similar signature must be ruled out first | None for the estimate |
| Qimera "TU Delft Sound Speed Inversion" [R, https://qpssoftware.scrollhelp.site/qimera/how-to-tu-delft-sound-speed-inversion] | Paid add-on; "a 35% overlap is advised as a minimum" | A "harmonic sound speed" time series per file, which overrides the profile | "outliers / spikes in the data will influence the calculations" | None described |
| MB-System `mbvelocitytool` [R] | One swath file, a starting profile | A hand-edited profile, or per-beam offsets | Fits each ping with a straight line, so needs a smooth seafloor; manual | Residual spread shown; none on the profile |
| CARIS refraction editor [search summary] | Operator judgement | Refraction coefficients interpolated in time along the line | Manual | None |

Common to all of them [R]:

- They give one equivalent speed or a simple two-layer correction, **not a real profile**.
- They need overlap or a flat seabed.
- They cannot tell a sound-speed error from a roll bias or another angle-dependent error.
- None reports an uncertainty of its own.

## 5. How sound-speed uncertainty reaches depth uncertainty

- The standard model is Hare, Godin and Mayer (1995), not readable here. [M] It has two
  sound-speed terms: the profile error, which grows with beam angle and depth, and the
  surface sound-speed error at the transducer.
- CARIS [R,
  https://docs.teledynecaris.com/docs/5.2/hips%20and%20sips/HIPS%20and%20SIPS/CARISBatch_HIPS.27.07.html]
  asks for two numbers per run, in m/s at one sigma: one for the measured profile, one for
  the surface sound speed. They apply to the whole computation, not per profile.
- NOAA Field Procedures Manual 2020, p. 99 [R,
  https://nauticalcharts.noaa.gov/publications/docs/standards-and-requirements/fpm/field_procedures_manual_2020.pdf]:
  "the measured sound speed uncertainty may range from 0.5 to 4 m/s", lower with casts "every
  15 minutes or less"; surface sound speed "0.2 m/s to 2 m/s". So in practice the number
  says how old or how far away the cast is, not how accurate the probe was.
- The alternative used in the papers above: trace a pair of profiles and take the depth
  difference at a reference beam angle (60° or 65°) as a percentage of depth. SSM contains
  this comparison.

## 6. Fresh water

- [R] The Great Lakes models supply temperature only, so SSM uses a fixed salinity per lake
  (0.06 to 0.5). That is established practice for a temperature-only profile.
- [R] SSM's 12000 m pad uses an ocean value. In a lake that last sample is physically
  meaningless, though harmless if no ray reaches it.
- [R] Kongsberg's input range is 1400 to 1700 m/s. [M] Cold fresh water is about 1402 to
  1422 m/s, close to the lower limit.
- [M] Temperature dominates in lakes, so a sharp summer thermocline is the strongest
  refraction case.
- No model exists for small lakes, so "model only" is not available there. The realistic
  sources are casts and estimates from the multibeam data.

## What established tools record, by kind of source

| Kind | Origin recorded | Flags | Uncertainty recorded |
|---|---|---|---|
| Cast | SSM: sensor type, probe model, serial number, position, time, original file | Per sample: source = raw; flag = valid, user, filtered, smoothed | None per profile. One m/s value per processing run, chosen from cast spacing |
| Cast extended by a model or a reference cast | SSM: still the cast's sensor type; the processing text gains "ext.from WOA18" and similar | Per sample: source names the extension; the pad sample is marked. Lost on export to .asvp or .svp | None. Literature: about 0.1 to 0.25 % of depth at 60° |
| Model only | SSM: sensor type = Synthetic, probe type = model name, position and time of the query | Samples are raw and valid | WOA only: mean and plus or minus one standard deviation. Literature: about 1 % of depth on shelves |
| Estimated from multibeam data | Qimera: a speed against time per file, kept apart from profiles. CARIS: refraction coefficients with times | None | None from any tool |

## What a store would need per profile to be compatible (the research agent's list)

1. The kind of origin: measured, synthetic, or derived from sonar data; the instrument model
   and serial number, or the model name **and edition**.
2. For a model profile: the position and time asked for, the model run, the grid node
   actually used and its distance from the position asked for.
3. Position, UTC time, the original file, vessel and survey.
4. Per sample: depth, speed, temperature and salinity where present, plus **a source per
   sample** (measured, edited by a person, surface-sensor value, extension from a named
   source, interpolation, padding for a file format) and a validity flag. SSM has this, and
   every exchange format drops it.
5. The depth of the deepest measured sample, so a build can tell whether a ping's rays stayed
   in measured water.
6. Whether temperature and salinity were measured or filled in, and which sound-speed
   equation was used.
7. A processing history.
8. Uncertainty. No tool stores one per profile. To match practice: a speed uncertainty in
   m/s at one sigma, separate for the profile and the surface sensor; and optionally a
   depth-bias figure as a percentage of depth at a stated beam angle. In practice the
   uncertainty depends on how far and how old the profile is relative to the ping, so it is
   assigned when a profile is chosen for a ping, not fixed in the profile.
9. An estimate from sonar data is stored as its own kind: an equivalent constant speed, or a
   two-layer correction, against time for given lines, with the lines and settings used. It
   is not a depth profile.
10. Export rules are a separate, lossy step: thinning, the 0 m entry, the 12000 m pad, the
    1400 to 1700 m/s limits. None of these belongs in the stored profile.

## What this means for the design (the session agent's reading)

- The statement written on 2026-11-30 ("each says how it was obtained ... a value that was
  padded, extrapolated or filled across a gap is marked") matches what Sound Speed Manager
  already does per sample. Following it is following established practice.
- **"Each carries its uncertainty" is ahead of practice and partly misplaced.** No tool
  stores an uncertainty per profile, and the uncertainty that matters depends on the distance
  and age of the profile relative to the ping. Part of it belongs to the choice a build
  makes, not to the stored profile. The sentence in "What the store holds" should be
  revisited.
- **An estimate from our own multibeam data is not a profile.** It is a speed against time
  for a line. "Sound-speed profiles ... estimated from our own data" in the design is not
  the right shape for it.
- **For Massabesic, a model is not an option**: no model covers a small lake. For the Isles
  of Shoals, the Gulf of Maine forecast exists and was tested against casts off New
  Hampshire in 2019, with the result that it does not replace casts.
- The 12 km padding seen in the 2026 casts is explained: it is Sound Speed Manager's default
  when preparing a profile for Kongsberg, one sample at 12000 m with a deep-ocean speed. It
  belongs to export, and a stored profile should not carry it.
- Sound Speed Manager can be used as a library without its interface, under LGPL 2.1, and is
  maintained (last push 2026-11-21). Using it for reading cast formats and for model
  profiles would replace code we would otherwise write. It needs Python 3.11 or later and
  an old numpy on PyPI; the current version installs from its repository.
- For the lab story: the multibeam-based methods are published and one is a commercial
  add-on. They are candidates for a trial recipe, and each needs clean data with other
  errors already removed.

## Open questions the research could not resolve

1. The official meaning of the .asvp header fields.
2. Whether current Kongsberg software still demands the 12000 m extension for file import.
3. The exact Hare-Godin-Mayer sound-speed terms (the paper could not be read).
4. What Qimera asks for as sound-speed uncertainty.
5. Whether Sound Speed Manager can extend with regional models other than GoMOFS.
6. Any published comparison of RTOFS, HYCOM or a lake model with casts as depth error.
7. Whether any tool or paper gives an uncertainty for a sound speed estimated from sonar
   data; none was found.
8. A recommended sound-speed equation and salinity handling for small lakes from a
   hydrographic authority; none was found.

## Added after Roland read the summary (2026-11-30)

The 2019 Gulf of Maine test is in-house: Masetti, Smith and Mayer of CCOM / the Joint
Hydrographic Center, with Kelley of NOAA (Frontiers in Marine Science, 14 January 2020;
casts from the UNH Hydrographic Field Course, June 2019, on the R/V Gulf Surveyor). The page
gives 329 casts in total while the three subsets as fetched sum to 291; not resolved.

Roland: "Others have done more work since then. A student in the ASV lab wrote a master's
thesis related to this. One aspect I'm interested in is also using MBES data which John
Houghs Clark has done."

So this report is behind on two counts, both to be followed up: work since 2020, including
that thesis; and John Hughes Clarke's work on using multibeam data, of which the report only
names one 2003 paper as cited by others and unread.
