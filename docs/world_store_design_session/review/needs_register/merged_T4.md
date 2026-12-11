# Needs register, group T4 merged: making the data work together

Merged 2026-12-09 from `group_T4.md` (263 raw rows) into 171 rows under 12 topic
headings, in the format of the README's "Merging" section. Every raw row appears in exactly
one merged row's `from` column.

Counts by origin: 34 rows include `roland`; 41 include `field`; 37 are only
`roland-approved`; 51 are only `agent`.

How "in the design now" was filled: from the raw rows' notes first; where they did not say,
by searching the design body (`world_store_design.md` above "## Change log"), the
bathymetry, charts and navigation data designs, and `SIDE_THOUGHTS_QUEUE.md`. "Notes only"
means the need lives only in roadmap notes, registers, ADRs, the prototype log, research or
`sonar_processing_chain.md`. Rows that left the top-level design on 2026-12-09 as consumer
behaviour say "moved 2026-12-09". A row that reads as if it belongs to another group says
"belongs in <G>?" in its notes and stays here. Rows starting "(Earlier)" are needs that were
replaced; they are kept so the reviewer sees what was dropped.

## Rows

### Keeping all the data together

What T4 is for as a whole, and which data it covers.

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-01 | Keep all the data together, in one collection organised by type, so it can be explored the way the globe is explored in Google Maps or Earth. Do not carve it out by geographic area, campaign or project; sub-areas may be defined for processing, but the data does not live apart. | roland; roland-approved; agent | A129, C015, B175, D140, D186 | theme | design (goal 3) | Citing the Qimera/CARIS complaints as a stated divergence (D186) is in the prior-art appendix only. |
| T4-02 | A common store in which existing and new processing techniques can use several passes and several types of data together. | roland | A130 | theme | design (goals) | belongs in T2? |
| T4-03 | Related but different data types, vector as well as raster, can be worked with together efficiently, and the design stays flexible enough to course-correct. Where the design describes making the data work together, vector data is named beside the tiles for rasters. | roland | A131, D004, A132 | theme | design (goal 3, Features) | A132 is his 2026-12-09 note that the one-page summary named tiles for rasters but not vector data. |
| T4-04 | Check whether tiles belong at the top level of the design, since tiles were settled before the design was worked out. | roland | A133 | theme | open | His question of 2026-12-09; the grid and "a tile is one file" are at the top now (T4-29, T4-32). |
| T4-05 | Depths, backscatter and sidescan are different data but stored the same way. What holds for every gridded type is in the store design; what is specific to one type (for depth: least depth, quality score, decay by time and place, chart datum) goes in that type's own design. | roland; roland-approved; agent | C137, B193, D035 | theme | design; sub-design: bathymetry |  |
| T4-06 | One store library for every gridded type, in which a type is described by its bands and its rule for building coarser levels, instead of one implementation per type. | roland-approved | D006 | part | design (partly) | "Band description" as a term is not in the design. |
| T4-07 | The gridded types are depths, backscatter and sidescan (the summer's data). | roland | C057 | theme | design |  |
| T4-08 | Backscatter is a full product, treated like depth: coarser levels, mixed levels, live and processed layers, work across datasets. | roland-approved | D131 | sub-design | design |  |
| T4-09 | Backscatter and sidescan are separate products; anything that combines them (a merged mosaic, a seafloor classification) is a third product built from them. A name was proposed for the combination: "seafloor reflectance". | roland-approved | D130 | sub-design | design; name in notes only | The name awaits Roland (register Q12). |
| T4-10 | The store's location is a setting, never fixed in code, so a test or a simulator uses its own; the default is ~/data/world. The prototype builds elsewhere so that nothing quietly hard-codes the default. | roland; roland-approved | A178, B133, C062 | detail | design | belongs in R? or OUT-scope? It is deployment and configuration, which no group covers; Roland said himself it might not belong at this level. |

### The common frame and vertical reference

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-11 | RTK is a detail of the current pipeline: support what is needed to bring data from different pipelines into the common frame, and use uncertainty so the data does not have to lie about how well it was placed. | roland | A145 | theme | design (The store's frame) | See For Roland, conflict 5. |
| T4-12 | All stored positions and heights are in one frame and epoch, with ellipsoidal heights. Working choice: ITRF2020 at epoch 2020.0 (EPSG:9989). | field; roland-approved | B119, C092 | theme | design | Field: RTK positions were NAD83(2011) labelled WGS84 (+1.19 to +1.31 m in height at three sites); about 12 cm of plate motion. Roland: "I think ITRF2020 makes sense". |
| T4-13 | The frame choice stands but stays open to revision if not using NAD83(2011) proves too painful; follow the ROS WGS84 convention while dealing with NAD83(2011) and other frames. Changing the frame is a rebuild, because sources and tiles declare their frame. | roland | A146, C093 | part | design; queue |  |
| T4-14 | Every source declares the frame and epoch it is really in. ROS labels positions WGS84 without saying which realisation; an RTK position is in its correction network's frame, read from the recorded correction stream where possible. | roland-approved | C094 | part | design; sub-design: navigation data |  |
| T4-15 | Record the frame and epoch next to every coordinate, including whether a height is at the antenna's phase centre or its reference point. Checking a frame by its label is not enough; every coordinate put into a receiver is logged and checked against what the receiver then transmits. | field | C254 | sub-design | sub-design: navigation data | Field: ice_cube base survey-in 1.5 m too high while claiming 1.2 cm. belongs in T3? (what recordings must carry) |
| T4-16 | Every import converts into the store frame on the way in, states the uncertainty the conversion adds, and names the transformation in the tile's record. Live data is converted at its source (mru_transform#47). | roland-approved; agent | C095, D029 | part | design; live part in sub-design: navigation data | The live part belongs in T1?; mru_transform#47 status is not in the design. |
| T4-17 | Stored heights are ellipsoidal. Chart datum is converted at import, and converted back only where a person reads a value; every interface names its vertical reference. Then a lake level change (17 cm over a summer) has no effect on stored data. | field; roland-approved | A147, B121, C096 | theme | design | Field: eb#482, eb#488. |
| T4-18 | The boat's runtime stays in the GNSS ellipsoidal frame: no tide tables, gauge feeds or datum grids in the navigation loop; datum conversion happens once, at import. | roland-approved | B031 | sub-design | notes only (ADR-0010 D5, ADR-0002 D4) | belongs in T1? See For Roland, conflict 5. |
| T4-19 | A value passed between components says which vertical quantity it is: a water depth or a stored ellipsoidal height. | field | B122 | detail | design (partly: "every interface names its vertical reference") | Field: uma#388 (open), depthAdaptiveLevel fed an ellipsoidal height at the UNH pier; five plan reviews missed it. A reference datum and a kind of quantity are not the same thing, so kept apart from T4-17. |
| T4-20 | A tile states its frame with a specific code (EPSG:9989, geographic 3D), never an ambiguous label such as "WGS84" or a bare 4326, and writes both epochs: the coordinate epoch 2020.0 and ITRF2020's own frame epoch 2015.0. | roland-approved; agent | C097, D028 | detail | design; both epochs in notes only | marine_vertical_datum's README still says "relative to the WGS84 ellipsoid". |
| T4-21 | Check each EPSG code in PROJ before it is written, and check the frames each import declares case by case. | agent | D118 | detail | notes only | belongs in OUT-work? |
| T4-22 | Accept what the frame choice costs: US products and RTK networks are NAD83(2011), so a time-dependent transformation is needed anyway; a fixed epoch means correcting plate motion (about 12 cm in New Hampshire for 2026 data); NATRF2022 being close to ITRF2020 at 2020.0 is a bet until NOAA publishes. | roland-approved; agent | C098, D030 | detail | sub-design: navigation data |  |
| T4-23 | The design must not depend on REP 156 being accepted; it is a proposal, open since March 2024. | agent | C008 | detail | design |  |
| T4-24 | Nothing stored passes through the boat's local map frame, which is anchored at the first fix and flat. | field | B120, C256 | sub-design | sub-design: navigation data (item 5) | Field: mru_transform#49, #48 (open), eb#459, #471: the boat placed 6.7 m, later 34 m, below the datum plane. |
| T4-25 | A datum value has one home. A wrong lake datum sat in the store for days and existed as 52.3 m in one repository and 48.88 m in another. | field | B117 | sub-design | design ("what is known about a place has one home"); sub-design: charts (item 11) | belongs in R? (it is the "moving to a new site changes no settings" principle) |
| T4-26 | A datum conversion fails loudly outside its model's coverage; it never returns a wrong value and never silently falls back to no conversion. | field | B118, C242 | sub-design | sub-design: charts (items 6, 11) | Field: uma#315, mru_transform#25/#26, simulation#78, eb#459. |
| T4-27 | A product not yet converted to the store frame declares the georeferencing it actually carries and the conversion still owed; a false claim in a record is worse than an honest gap. | agent | D100 | detail | notes only | A transition rule for the parked implementation (uma#397). belongs in OUT-roadmap? |
| T4-28 | (Earlier) Tiles carried no datum label and stores stayed in WGS84, with the real-time frame converted to WGS84 at the source. | roland-approved | D239 | detail | dropped (superseded by ITRF2020 and "a tile states its frame with a specific code") |  |

### The tile grid and resolution

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-29 | One tile grid (GGGS) for every gridded type, covering the whole globe including the poles, so a place has the same tile address in every type. | roland-approved | C139, A167 | theme | design | A167 also carries "a tile is one file" (T4-32) and "a filled-in cell says so" (T4-80). |
| T4-30 | One GGGS-tiled store holding a value and its uncertainty per cell; no PostGIS for the pixel store. | roland-approved | D127 | theme | design (GGGS); "no PostGIS" in notes only |  |
| T4-31 | Polar deployments are first class: placing polar tiles correctly is a pass/fail test for every format, catalog or tool adopted. | roland; agent | B173, D048 | part | design (poles included); the test is in notes only | Roland: "polar deployments are first-class". Field: STACTA and STACIT read polar tiles at the wrong width (33% valid). |
| T4-32 | A tile is one file. Working choice: Cloud Optimized GeoTIFF. | roland-approved | C140 | detail | design |  |
| T4-33 | The tile format allows partial reads and range fetches (the boat, a web view); files that third parties read leave sparse writing off. | agent | D169 | detail | notes only |  |
| T4-34 | The grid has a machine-readable definition (OGC TileMatrixSet) so standard tools understand it; compare it with WorldCRS84Quad first. | agent | D170 | detail | notes only |  |
| T4-35 | The set of tiles and their resolutions is kept in an authoritative registry, because it is expected to change (BlueTopo's pattern). | agent | D168 | detail | notes only | See For Roland, conflict 2. |
| T4-36 | A tile is written at the resolution its data supports (depth, positioning error), so a store holds tiles at mixed levels and every reader handles them side by side. Each tile states the resolution it was built at and why it could not be finer. A uniform fine grid is false precision in deep water and too big to sync. | field; roland-approved | A158, C141, B172 | part | design | Field: uma#369 every tile written at 0.9 m whatever the depth; uma#386; uma#383 backscatter store could not read mixed levels. |
| T4-37 | Sidescan's level is set by its data, as for every other type, not fixed. | roland-approved | D136 | sub-design | design | Register R16 withdrawn. |
| T4-38 | A tile's resolution respects the data's native footprint: the sidescan drape kept the nearest sample and threw away about 5 of every 6 across-track samples. | field | B164 | sub-design | design (partly, "Resolution follows the data") | Field: mpt#39 (open). |
| T4-39 | Choosing a level is one general strategy plus what each type needs; depth's depth-adaptive levels are compared with the chart ladder and with data that does not go through CUBE (S-102, reference grids, sidescan). | roland-approved | D065 | part | design (formula left to each type); the comparison in notes only |  |
| T4-40 | The formula that picks a tile's resolution, and which bands a type has, are each type's own design. | roland-approved | C155 | sub-design | design ("left to each type"); open (bathymetry items 10, 11) |  |
| T4-41 | A stated target for soundings per cell when choosing a depth tile's level (NOAA: at least 5 per node, 15 per cell for variable resolution), with the count achieved recorded. | agent | D213 | sub-design | open (bathymetry item 11); recording the count achieved in notes only |  |
| T4-42 | A tile records its cell size north-south and east-west separately: the grid is equal-angle, so cells are narrower east-west (about 0.73 at this latitude), and a reader comparing with a square grid must resample. | agent | B224 | sub-design | notes only (sonar_processing_chain.md) |  |

### Coarser levels

How levels are built and used; what a coarse cell holds follows in the next heading.

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-43 | Carefully designed pyramids support level of detail in the tools, built the same way for all the data, so the data can be explored like a globe and a tool picks a level from what is on screen. | roland | A134, B150, D002, C045 | theme | design (Level of detail) | His words: "carefully designed pyramids to support LOD in tools"; "built the same way for all data" is the note's paraphrase. |
| T4-44 | Wherever the store has data there is an answer at every coarser level, also where a layer's data sits at different levels in different places, so a view or a plan zoomed far out never goes blank. | field | A142, B149, C046 | theme | design | Field: uma#331, camp#194, uma#337; camp#102/#103 whole-store load froze the UI. Roland "yes" to the scenario 2026-12-02. |
| T4-45 | Where native tiles exist they win; a coarser tile built from finer ones never replaces real data that exists at that same level. The live (boat cache) and processed cases are to be listed separately. | roland-approved | D062 | part | queue (uma#331 rule); "native wins" and the two cases in notes only | B149 states the same rule; merged there for its main need. |
| T4-46 | Overview levels are rebuilt beside the old ones and swapped in only after every level succeeds, so a reader never sees a truncated set as complete; derived levels never mix with native data. | roland-approved | B146 | detail | design (partly: tiles written beside and renamed; swapping a whole store is optional) | ADR-0011, accepted 2026-07-24. |
| T4-47 | A coarser level is out of date when anything beneath it changes or is removed, and that must be detectable, including in the operator's cache. | field | B147 | part | design ("out of date is decided from a product's record"); queue (writer of coarser levels) | Field: uma#389 stale overviews kept a -4305 m blunder after the native tiles were fixed; eb#490, eb#469. |
| T4-48 | Coarser levels are built by a rule that belongs to the type, and the same rule says how passes combine. | roland-approved | C142 | part | design |  |
| T4-49 | Each coarser product is generalised from the original surface, never from the level before it. | agent | D202 | detail | notes only | See For Roland, conflict 3. |
| T4-50 | Each tile states, as one number, how much is lost by drawing it without the finer tiles beneath it. A parent's number is never smaller than its children's; a tool refines until the loss is under a pixel; a tile without the number says so and never states zero. It is for display, not the data's uncertainty. | roland-approved; agent | A166, C144, D103 | part | design | Restored 2026-12-02 by the check that nothing with a good use is removed. |
| T4-51 | A pyramid cell stands for one pixel of a view: the level where a whole lake is one cell is meant for a view where the lake is one pixel on screen. | roland | A138 | part | queue (shared library: display of coarse cells, 2026-12-09) |  |
| T4-52 | A voyage planner plans at coarse levels and drops to finer ones at the ends of a route; the query needs an optional bound on the resolution wanted. | roland-approved | B192 | part | design ("a planner's choice of level") | belongs in T1? |
| T4-53 | Coarse sidescan tiles use a default image zoom-out as a placeholder; it and alternatives are tested when it is implemented. | roland | A141, C154 | sub-design | design ("left to each type"); queue |  |

### What a coarse cell keeps, and how coarse cells are shown

Rows marked "moved 2026-12-09" were taken out of the top-level design that day as consumer behaviour.

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-54 | A coarse cell keeps more than one number where a single number would hide what a decision needs, and says how much of it has data. Marking a coarse cell valid if any child is valid makes unsurveyed water look surveyed. | field; roland-approved | C143, B153 | part | design | Field: mpt#43 coverage 1.5x the real area by level 3; camp#237 light rectangles over Massabesic and onto an airport. How a display shows coverage left the design 2026-12-09. |
| T4-55 | A coarse depth cell keeps the shoalest value as well as the mean, with a count and an uncertainty (the BAG variable-resolution precedent), never one folded value; a mean hides the shoalest depth by more than its own uncertainty in many cells. | field; roland-approved | B151, D049, D050 | sub-design | design (shoalest as well as mean); sub-design: bathymetry (four bands, items 10, 20) | Field: Massabesic, 56% of 7.2 m cells. Roland: "follow BAG VR's precedent". |
| T4-56 | (Earlier) Depth's coarser levels fold one representative value (mean or median); a conservative shoalest overview for a voyage planner is deferred until a planner needs it. | roland-approved | D133 | sub-design | dropped (superseded by spine decision 2: both kept, T4-55) |  |
| T4-57 | The shoalest value of a coarse cell is the shoalest of the finer cells' estimates, not the shoalest single sounding, which gets shoaler with the number of soundings whether or not the seabed does (0.55 m for 8000 soundings with 0.15 m noise). | roland-approved | A169, C215 | sub-design | sub-design: bathymetry | From the 2002 Navigation Surface paper; Roland "Sure". |
| T4-58 | The stored shoalest value is biased shoal by selection: it is not read as the expected depth, and it is not corrected deeper. | agent | D219 | sub-design | sub-design: bathymetry (partly); "not corrected deeper" in notes only |  |
| T4-59 | The shoalest value of a coarse cell is paired with the uncertainty of the cell that supplied it (GDAL's documented rule). | agent | D217 | sub-design | open (bathymetry item 1, as material) |  |
| T4-60 | For a coarse cell, keep three quantities apart: the uncertainty of the mean, the spread of depths, and the uncertainty of the shoalest value; for the mean, a measurement part and a depth-spread part. | agent | D216 | sub-design | open (bathymetry item 1, as material) |  |
| T4-61 | Alternative: store a coarse depth cell as the middle of its shoalest and deepest with half the spread, like a charted depth range, so a planner reads charts and coarse survey cells one way; how that combines with the uncertainty is open. | roland-approved | C232 | sub-design | open (bathymetry item 20) | Moved 2026-12-09 from the top-level design. |
| T4-62 | When zooming in with only a coarse tile loaded, show its value and its coverage until better data loads: children with coverage take the parent's value, children without stay transparent. This is the tool's display business, not the store design's. | roland; roland-approved | A139, C136 | part | queue (shared library) | Moved 2026-12-09. His words of 2026-10-05; needs to know which children have data, more than the coverage fraction (T4-54, T4-63). |
| T4-63 | A cell can carry its children's coverage a few levels down (for example a 16x16 mask) to speed exploring. | roland | A140 | detail | queue | Queue row signed Roland 2026-10-05. |
| T4-64 | A coarse fill shown under a finer selection is marked (ECDIS overscale practice), so a display can say it is not the same product. | agent | B154 | detail | notes only (ADR-0013, proposed) | Display behaviour; moved out 2026-12-09 with "Coarse cells". |
| T4-65 | The display never blocks and the picture never gets worse: there is always a valid, if blurry, picture; anticipating what to load is earned by first measuring load latency. | agent | B161 | detail | notes only (ADR-0013, proposed) | Display behaviour, consumer side. belongs in T1? |
| T4-66 | A display of quality data does not invent values or hide outliers: nearest neighbour by default, an operator-set colour range, and an automatic range that one outlier cannot wash out. | field | B059 | detail | notes only | Field: camp#132, camp#142 (one outlier of 925 collapsed the range), camp#138. Consumer (viewer) behaviour; belongs in OUT-scope? |

### Reading depths for safety

On 2026-12-09 the rule below left the top-level design for the bathymetry design as consumer behaviour.

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-67 | A safety question (least depth, clearance) never decides from a value that can hide a shoal: at a coarse level it reads the shoalest value and how much of the cell has data, a mean never clears water, and where a coarse cell does not clear, the reader looks finer or stays out. | field | B032 | sub-design | sub-design: bathymetry (as a starting point); moved 2026-12-09 | Field: mean fold hid the shoalest by more than its uncertainty in 56% of 7.2 m cells. Roland decided R19 "on evidence" 2026-09-21. |
| T4-68 | How the planner and the costmap read depths is the consumer's business, settled by testing with them; what the store owes them is the shoalest value and the coverage at coarse levels. | roland-approved | A036 | sub-design | design (what the store owes, under "Coarser levels"); sub-design: bathymetry | The 2026-12-09 decision itself. |
| T4-69 | A source ranked higher or more recent that is deeper must not hide a shallower reliable value from a lower-ranked source. | agent | B035 | sub-design | notes only (ADR-0005, proposed) | The design leaves ordering to consumers (T4-103); this would be a rule for domain access. See For Roland, conflict 6. |
| T4-70 | The store holds the most probable surface; any safety margin is applied in a product or at the read, not built into the store as a bias. | agent | D196 | sub-design | notes only (practice register) |  |
| T4-71 | A shoal smaller than the finest cell, or never sounded, is covered by feature detection and coverage attributes, not by the uncertainty value. | agent | D220 | sub-design | notes only | Tied to a parked item (D148). |

### Bands, and what a value says about itself

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-72 | Every band declares, in the tile, its name, the quantity it holds, its units and its no-data value; no-data is never inferred from a value. A tool can then scale a band and pick bands sensibly. | field; roland-approved | A160, C145, B157 | part | design | Field: camp#122 shader discarded v<=0 and mis-ranged signed and uncertainty bands; camp#121, camp#145. |
| T4-73 | An uncertainty band says what it is the uncertainty of and at what confidence; one standard deviation versus 95% is never left to guess. | roland-approved | C146 | part | design |  |
| T4-74 | A tool asks for a band by what it holds (such as the uncertainty of depth), not by its position in the file, and a band is named for what it holds (shoalest), not by a number-sense name (MIN stores the largest number for heights). | roland-approved; agent | C132, D051 | detail | design |  |
| T4-75 | A record lists only the fields its file actually holds; a field named but absent is a promise the store cannot keep. | agent | D102 | detail | notes only (close to "Bands describe themselves") |  |
| T4-76 | Layer names are consistent across types (the backscatter store's names do not match depth's). | agent | B223 | sub-design | notes only (sonar_processing_chain.md) |  |
| T4-77 | Time is stored as ROS-native integer nanoseconds. | field | B195 | detail | notes only | Field: uma#178. Per-cell time was later dropped (uma#248). |
| T4-78 | Decide which bands a depth tile has at its finest level and whether they match the coarse levels, so a pyramid has one band layout; this includes what CUBE produces (number of hypotheses, hypothesis strength). | agent | D052, C226 | sub-design | open (bathymetry items 10, 11, 12) | C226 also covers the soundings-per-cell target (T4-41) and point or area (T4-79). |
| T4-79 | Each band declares whether a value is a point (a node) or stands for its cell's area; it matters most for the shoalest value. | agent | D212 | sub-design | open (bathymetry item 12) |  |
| T4-80 | A value that was filled in (interpolated) rather than measured is marked and never passes as surveyed; per-cell traceability of what made a cell is hydrographic practice. | roland-approved; agent | B198, C148, D047 | part | design |  |
| T4-81 | Each cell can say which source contributed its value, either by a cheap band of source class or by an index into a per-tile table (BlueTopo's pattern), the cost chosen per type. | agent | D045, D171 | part | open | Adopted 2026-09-18, undecided since 2026-11-30 ("no goal needs it yet"). See For Roland, conflict 1. |
| T4-82 | Per-cell source and time stay out of tiles; the uncertainty carries the quality. | roland-approved | D046 | detail | notes only (register R8, "partly") | See For Roland, conflict 1. |
| T4-83 | Survey coverage is a flag separate from depth coverage: a place covered by sidescan is surveyed even without depths. | agent | D191 | detail | notes only | Related use in bathymetry item 15. |
| T4-84 | "Why is this cell this depth?" can be answered, and tiles and marks open in QGIS with no custom code. | agent | D182 | detail | design (partly: tile records); the per-cell answer in notes only |  |
| T4-85 | Anything put in for a missing value (invented variances, a made-up uncertainty) is stamped into the product, not only noted in configuration, and is never done silently. | field | B214 | sub-design | notes only (sonar_processing_chain.md) | Field: imagenex_deltat#2; bag_to_geotiff invents uncertainty. Related: "a tile never carries a guessed value" (design). belongs in T3? |
| T4-86 | A product records where its uncertainty came from (the vendor's model or ours) and which processing inputs were present, since a run without odometry silently drops a term. | field | B215 | sub-design | notes only (sonar_processing_chain.md) | Field: cube#145. belongs in T3? (a product's record) |
| T4-87 | "Known to be land" is a statement of its own: never "no data" and never a depth value. | field | B129, C241 | sub-design | sub-design: charts (item 11) | Field: uma#216, #220, s57#21, #34, eb#481, eb#482: land stored as elevation 1.0 became navigable at a tide above 1 m. The design's "kinds of no value" do not list land. belongs in R? |

### Uncertainty

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-88 | Every value carries how good it is, because safe navigation and automated coverage planning both need it; unknown quality is distinct from a large but finite uncertainty. | roland; field | C041, B197 | theme | design | Field: cube#47, #144, #150, #155, #156. belongs in R? (it holds for every theme) |
| T4-89 | Tile contents are revised to what users need; whether uncertainty is required for every data type is to be debated. | roland-approved | D128 | part | design (answered broadly by "Values carry their uncertainty") |  |
| T4-90 | Old data is less certain: adjust its uncertainty instead of leaving its age to the consumer. Keep the measured uncertainty as measured and add a separate allowance computed from the date by a stated rule; the reader applies it so every tool gets the same answer, and a build that combines data of different ages applies it and names the rule. | roland | A152, C042 | theme | design | Replaced "too old to trust is the consumer's judgement" (2026-12-02). |
| T4-91 | Open: the rule for how uncertainty grows with age and how its rate varies by place (sand or ledge, storms, dredging), researched against common practice. Starting candidate: a per-place rate times age, added and capped, with events such as storms or dredging as separate records. | roland-approved; agent | C182, D199 | part | open (design open questions; bathymetry item 2) | Research not started. |
| T4-92 | Whatever rule is chosen for a statistical value (first, a coarse cell's uncertainty) is statistically robust and agrees with common practice where that is practical and the practice is correct. | roland | A150, D053 | theme | sub-design: bathymetry (open questions) | His standing criterion; also applied to uncertainty growing with age. |
| T4-93 | Open: how the uncertainty of a coarse cell is computed. A display can do without it; planning from coarse levels needs the uncertainty of the shoalest value. | roland | C217 | sub-design | open (bathymetry item 1) |  |
| T4-94 | Uncertainty needs much more thought; until he has thought about it deeply, use a good placeholder (pooled only over children that carry an uncertainty). | roland | A151, D054 | sub-design | dropped in mechanism (the design writes no placeholder values; T4-95) | See For Roland, conflict 4. |
| T4-95 | A band with no agreed rule is left empty and says so; no guessed value is written, and tiles are rebuilt when the rule is decided. The first pyramids may leave the uncertainty band empty for now. | roland; field; roland-approved; agent | A137, D058, B152, C147, D055 | part | design | Roland "ok for now" (2026-10-02). Field: prototype 2026-09-22, the mean-of-children candidate under-claimed the spread in one parent in six; pooled arithmetic gave 0.03 m from a child with no uncertainty (2026-09-25). |
| T4-96 | In a pooled uncertainty fold, a child without an uncertainty is left out, and a parent whose children have none stays empty. | roland-approved | D056 | detail | notes only | Attributed to Roland inside an agent's formula. |
| T4-97 | Errors that soundings share (tide, sound speed, draft) do not shrink with the number of soundings, so a node's uncertainty has a floor (0.2 m in the 2002 study); never divide by N. | agent | D197 | sub-design | open (bathymetry item 1, as material) |  |
| T4-98 | A position bias shared by a whole pass does not average down within the pass: a node's uncertainty keeps a noise part and a bias part, with one bias per pass estimated from where passes cross, and a prior that holds a pass with too little overlap at zero. | field | C228 | sub-design | open (bathymetry item 16; navigation data design) | Field: ice_cube without the prior "invented about 15 cm of drift" on a stable session. |
| T4-99 | The uncertainty of interpolated cells grows with distance from data and with roughness, and is capped where sidescan shows no significant contact. | agent | C227, D198 | sub-design | open (bathymetry item 15) |  |
| T4-100 | A source that does not meet the standard can be admitted by inflating its uncertainty (for example by the tidal range if no tide was applied). | agent | D200 | sub-design | notes only |  |
| T4-101 | A survey acceptance limit is never stored as if it were a measured uncertainty. | agent | B235 | sub-design | notes only (sonar_processing_chain.md) |  |
| T4-102 | Unknown uncertainty is left empty and says so, though BAG writes zero and HSSD forbids zeros. | agent | D193 | detail | design; deviation in the practice register |  |

### Layers, passes and surveys: who combines what

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-103 | The store owns no preference order between layers: each consumer (CAMP, the explorer, the costmap, a future 3D viewer) combines them its own way, two consumers may show different data for the same tile, and the order a consumer used is an input to what it builds. | roland; roland-approved | B168, D033, C130 | theme | design | Roland: "I don't think the stores should decide how to handle the layers." Field: camp and the explorer want different orders (camp#104, mpt#36). Cited 2026-12-09 to move the shoal rule. |
| T4-104 | Two levels of access: store access to the individual layers in no order, and optional domain access, one common library built on the shared reader that combines layers for a use (such as the planning depths) so everyone shares one understanding; a tool such as CAMP can show both the layers and the combined surface. | roland | A143, C129 | part | design |  |
| T4-105 | (Earlier) Consumer rule sets are named, versioned views (a navigation-surface view for the costmap and chart display, others for geology or bottom type), each stating selection, order, which statistic of a coarse level and output datum; the store stays view-agnostic. | roland-approved; agent | B169, D034 | part | dropped (superseded by domain access; "views" dropped as a term) | Which statistic of a coarse level and output datum per view are not in the design. |
| T4-106 | NOAA's compile rule (decayed quality score, then finest, then least depth) is a candidate default for a consumer; NOAA rejects averaging in a compile, so our averaged coarse levels must be explained as overviews, not the product. | agent | B170 | sub-design | notes only (prototype log) |  |
| T4-107 | Inside a layer, its definition ranks its sources; between layers, the consumer decides. The wording keeps the two apart. | agent | D211 | detail | design; sub-design: bathymetry |  |
| T4-108 | The depths a planner reads are not called "Navigation Surface", a name established practice already uses. | agent | D149 | detail | design (Terms: "planning depths") |  |
| T4-109 | The navigable-water boundary depends on the consumer's depth and on the time (water level), so it is a product of domain access, not of the store. | agent | D084 | part | notes only | belongs in T1? |
| T4-110 | The stores and the shared libraries for them are two components; one-off consumer implementations are acceptable as prototypes for later libraries. | roland-approved | D137 | part | design (domain access library); the prototype clause in notes only |  |
| T4-111 | How passes combine is stated per data type. Backscatter and sidescan are not averaged across passes by default, because averaging washes out the faint contacts and shadows that detection needs. Only data made comparable is combined (for backscatter, the angular response removed first); first-version values are relative, not calibrated. | roland-approved | A157, C149, B182 | part | design | Field for the angle part: raw M3 reflectivity falls about 24 dB nadir to edge (cube PR#84). |
| T4-112 | The seafloor's own angular response stays in the stored product; the sonar's system term travels with the sonar, and absorption comes from the water model; one lumped per-sonar curve is not applied across water bodies. | roland-approved | B228 | sub-design | notes only (sonar_processing_chain.md) | Operator direction 2026-09-11, confirmed on PR #374. |
| T4-113 | Open, for backscatter: whether a tile keeps one best sample or passes are kept apart as for sidescan, and whether old passes are ever dropped. | roland-approved | C153 | sub-design | open (design "left to each type") |  |
| T4-114 | Sidescan is kept pass by pass, so any single pass can be shown and the mosaic rebuilt without reading recordings. | agent | B185 | sub-design | design |  |
| T4-115 | Keeping several versions of a tile (sidescan passes stacked) costs nothing for data written once. | agent | D174 | part | notes only |  |
| T4-116 | For "which sidescan pass wins in this cell", reuse MB-System's priority (grazing angle, look azimuth, heading) or state why keeping every pass is better; test whether the priority picks what a person would. | agent | D173 | sub-design | notes only | Practice register: "not looked up". |
| T4-117 | Sidescan tiles will be finer than depth tiles for the same place; draping one on the other, including on bathymetry that arrives later, is done by the viewer at query time, not by the store. | agent | C203, D167 | detail | notes only |  |
| T4-118 | Depth combines the passes of one survey statistically. Across surveys of different dates, one survey supplies the value by default, chosen by an order the layer's definition states, and each cell says which; blending stays open as a definition's choice and as research if there is good reason. | roland-approved | A081, C207, D205 | sub-design | sub-design: bathymetry | Roland: "that makes sense for a default, but we should still consider alternatives as part of the research angle if we have a good reason". Default from NBS practice. |
| T4-119 | Open: what counts as one survey (possibly one deployment for our own data), and the order by which one survey supplies the value across dates (NBS: best quality after allowing for age, finest resolution, least depth; needs a quality measure per survey). | roland-approved | C221 | sub-design | open (bathymetry item 4) |  |
| T4-120 | The store keeps one combined grid per layer, not one per day, and does not split position data by day; users look data up by time interval. | roland-approved | D129 | part | design (partly: layers, search by time) | Register R5. |
| T4-121 | (Earlier) Consumers can tell our own surveys from material received from outside, and order by it. | agent | D036 | detail | dropped 2026-12-01 (Roland: "why do we need labels?"); the design derives "reference" from tile records and project tags |  |
| T4-122 | Data from several platforms and sensors is tagged by platform, sensor and kind, so a user can ask "only the DriX EM2040 backscatter" or "what did BizzyBoat see here last week"; a central server can be a third tier merging what boats and operators push. | agent | B046 | part | notes only (ADR-0005, proposed); design partly (recordings carry platform and tags) | belongs in T3? (tags) and T5? (central server) |

### Charts

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-123 | A chart is imported as a raster for its depths and as vector for the rest, both converted to ellipsoidal heights; the original charts stay available for anyone who needs the original data. | roland | A148 | sub-design | design ("a chart supplies both depths and features"); sub-design: charts | Supersedes 2026-11-30 "chart imported as its features". |
| T4-124 | Each chart is kept whole at its own level; precedence between scales lives in the consumers, which can rank a coarse value without destroying it. | field | B126 | sub-design | sub-design: bathymetry, charts | Field: uma#337 / s57#49, clipping deleted 64.6% of the charted survey area. |
| T4-125 | A place can be covered by several charts of different scales; each states its compilation scale, the reader lists what covers a place, and which chart a plan uses and when it steps to a finer one is the planner's choice (a long transit on a small-scale chart, larger scales only at the ends). | roland; field | C209, D088 | sub-design | sub-design: bathymetry (Depths from charts) | Field: Shoals coastline came from the 1:80,000 chart because the 1:20,000 one stops short. |
| T4-126 | Open: how charts are arranged into layers (one per chart, one per scale band, or one for all), given that a layer has one tile per place and level and charts overlap. | roland-approved | C236 | sub-design | open (charts item 1) | Roland: "I think this belongs into it's own design"; the options are the agent's. |
| T4-127 | The chart rasteriser becomes the builder of one raster product, so its midpoint depths and level choices are that product's choices; the chart layer is regenerated wholesale from the chart collection, never merged; footprint clipping is withdrawn. | agent | D076, D132 | sub-design | open (charts items 1 to 4, 12) | Register R10 never re-examined. |
| T4-128 | Chart depths carry a coarse, honest uncertainty from their quality category: low-quality cells get a large finite uncertainty so they cost as go-slow, never keep-out; an infinite uncertainty is kept for genuinely unknown quality. | roland-approved | B038 | sub-design | open (charts item 3: uncertainty from CATZOC) | Field behind it: uma#276 cost-model rework. |
| T4-129 | A charted depth range is stored as its middle value and half its width, and the raster says the uncertainty is a half-width, not a standard deviation, so a planner can tell "might be too shallow" (allow with caution) from "is too shallow" (no-go). | field | C210 | sub-design | sub-design: bathymetry (Depths from charts) | Field: Lake Massabesic, the area from 0 to the next contour was no-go when read conservatively. Not checked whether importer and costmap agree. |
| T4-130 | Open: review the chart importer's own choices (middle value of a depth area, uncertainty from CATZOC, tile level from compilation scale at 0.5 mm) and the position uncertainty of chart features, which a chart gives only through its zone of confidence. | agent | C237 | sub-design | open (charts items 3, 8) |  |
| T4-131 | Open: charts beside our own surveys. NBS rates charts lowest and uses chart soundings only where the survey behind them is not present, so the same data is not counted twice. | agent | C239 | sub-design | open (charts item 5) |  |
| T4-132 | Open: which chart objects become features, and how a boundary from a chart says what lies beyond it. | agent | C240 | sub-design | open (charts item 7) |  |
| T4-133 | Depth is never smoothed by resampling on import (nearest value, not bilinear): bilinear reprojection of a chart prior cut the maximum depth from 16.76 m to 13.72 m. | field | B124 | sub-design | notes only (corrections log) | Field: 2026-07-01 salmon log; the redo was never confirmed. Not found in the sub-designs. |

### Features

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-134 | Contacts, shorelines, boundaries and chart objects are stored as vector data, with the same kind of record as gridded data. Robot decisions use objects as well as grids; midwater targets fit here. | roland | C060 | theme | design | Roland: "opening the door for vector data"; "Vector support already covers midwater targets." |
| T4-135 | The vector is the record: a raster made from features is a product of them, with a record of which features and which rule, made as needed; it may be stored and rebuilt. A feature keeps its identity so an operator can waive one restricted area. | roland; roland-approved; agent | B189, C156, D075 | part | design | Reverses ADR-0010 D2 (rasterised chart layer as the record); softened from "on demand only". |
| T4-136 | Objects need only display-time generalisation, not a pyramid; tile ids are a column for joins and per-tile sync, not the storage structure. | agent | D081 | detail | notes only |  |
| T4-137 | A feature has an identity that does not change and names the data it was found in (a contact names the pings it was marked on), so when that data is corrected the feature moves with it. | field; roland-approved | C157, A168, B187, D078 | sub-design | design | Field: all 86 real contacts had empty observation ids, covariance 0 and per-session ids. A168 also lists versions, position uncertainty, boundaries and a depth override (T4-138, T4-139, T4-142, T4-144). |
| T4-138 | A feature's position carries its uncertainty; unknown is stated as unknown, never as zero. | roland-approved | C160 | sub-design | design | B187 and D078 (in T4-137) give the field evidence. |
| T4-139 | A change to a feature is a new version: earlier versions are kept, a rejection stays on record, human-confirmed and automatically proposed features are told apart, and a feature changed on two machines keeps both versions. | roland-approved; agent | C158, B188, D077 | sub-design | design | The two-machine part belongs in T5? |
| T4-140 | Contacts so far are marked by people and live in the operator's recordings, which are read-only; changes to contacts are separate append-only records; the result is a database of contacts that can be filtered by confidence, status and origin. A contacts redesign is a separate issue, after the stores land. | roland | B186 | sub-design | notes only (prototype log) | belongs in OUT-roadmap? for the redesign order. |
| T4-141 | The planned contact manager with its own store (unh_marine_autonomy#157, #167, plan PR 169) must be reconciled with the world store. | agent | D079 | sub-design | notes only | The manager node was not found in the repository on 2026-11-30. belongs in OUT-roadmap? |
| T4-142 | A feature can carry a depth (least depth over a wreck, rock or obstruction) with its uncertainty, how it was obtained and by whom; a person's override of a depth is held this way, with an audit trail, and the planning depths honour it while the depth layer keeps its computed value. | roland-approved | C159, D209 | sub-design | design; sub-design: bathymetry | Deviates from Navigation Surface practice (which edits the grid node); recorded in the practice register. |
| T4-143 | A feature's least depth and the grid are checked to agree (HSSD: within one node). | agent | D210 | sub-design | notes only |  |
| T4-144 | A boundary says what lies beyond it: shallower water (a contour), land (coastline) or the end of the data. "The survey stopped here" never reads as "it is shallow here", nor as open water. | field; roland-approved | B040, C161 | sub-design | design | Field: prototype 2026-09-21, the 2.5 m "contour" came out as 2,373 fragments tracing the coverage edge. Roland: "Looks good". |
| T4-145 | The shoreline is kept as separate records the store never fuses: an imported coastline (the consumer's fallback, meaning land beyond), a navigable-water boundary derived from depths at the current water level, and a water-level series from the boat's own height. Each boundary segment says its kind; the consumer combines them. | roland-approved; agent | B041, D083 | sub-design | design (partly: boundaries, consumer order); prototype log | Prototype-backed (Massabesic NHD polygon, Shoals ENC coastline). |
| T4-146 | The store holds a real shoreline, because the costmap uses "unsurveyed is lethal" as a stand-in for the shore, and surveys do not reach the shore. | field; roland-approved | D082, D086 | sub-design | design (Features: shorelines); the measurement in notes only | Field: Massabesic near-shore band 98.6% unsurveyed within 20 m of shore. |
| T4-147 | A shoreline estimated from our own camera data (segmentation from the collision-avoidance cameras, recorded on twelve days) becomes a coastline record from our own data. | agent | D087 | sub-design | notes only |  |
| T4-148 | Vector reads bound their input size and never fetch remote data through driver strings. | field | B166 | detail | notes only | Field: camp#229, camp#236. |

### Reading the store

| id | need | origin | from | level | in the design now | notes |
|---|---|---|---|---|---|---|
| T4-149 | One shared reader, so tools use the data without each rewriting that functionality and chasing its own version of the same bugs; level selection and coarse-fill rules live in that one library. | roland; field; roland-approved | A135, D003, C125, B155 | theme | design | Roland: "without rewriting that functionality for each tool". Field: camp and the explorer each hand-ported a level selector and shipped the same bug (mpt#43, mpt#35, camp#237); uma#395. |
| T4-150 | The reader and the export do not depend on ROS, so tools outside the robot's software can use them; people not versed in ROS will mostly ask for a file for now. | roland-approved | A165 | part | design | Roland: "the middle position works, they'd mostly ask for a file for now". |
| T4-151 | The shared reader serves C++ (CAMP) and Python (processing scripts), likely as a C++ reader with Python bindings. | agent | A205 | detail | queue | Roland asked to file it; not ruled. |
| T4-152 | Tiles can be read generically, but pings are system-specific, so no single generic ping reader is promised. | roland | A104 | part | queue | belongs in T3? |
| T4-153 | Products are found by asking the reader (by type, place, time, level and what they were built from), never by listing directories or parsing file names; what a store holds is declared, not found by scanning. | field; roland-approved; agent | B156, A163, C126, D106 | part | design | Field: camp#112 a *.tif scan mis-loaded companion tiles; camp#126, mpt#40, mpt#57. |
| T4-154 | A tool reads the store for what it holds and reads the recordings only for what the store does not hold (such as raw sensor samples or a point cloud); when a recording is not on this machine, the tool says so. | roland-approved; agent | C127, D105, A164 | part | design | Replaced rev 1's "consumers never read sources" after Roland's review. |
| T4-155 | Keep the index from a place to the recordings and passes that cover it, because the interactive data explorer needs it. There are two lookups, each named by the question it answers (place to recordings and passes, built from footprint records that move with the store; place, type, time and level to products), both derived, rebuilt on each machine, never copied and never the authority. | roland; roland-approved; agent | A161, A162, C112, D008, D063 | part | design | Roland: "the index is important for the interactive data explorer". D008's single index over tiles, features and pings is superseded in form. |
| T4-156 | A third lookup, from a source to the products built from it, for example to find the tiles one recording touched when a correction arrives. | agent | A206 | detail | queue | Roland asked to file it; not ruled. |
| T4-157 | Anything on screen can be traced back to the recordings that made it: from a place to the passes (recording and time window) that saw it, and the recording opened at that interval. | field | B163 | part | design (partly: footprints and passes as records, two lookups) | Field: mpt#17, #19, #21. |
| T4-158 | A read costs what was asked (bounded by the box and level), never the size of the store, and can be stopped at any time; a partial update or view costs only what it touches. | roland-approved; agent | C133, B176 | part | design | Roland made it one sentence on 2026-12-09. |
| T4-159 | The reader reports progress, runs off the display thread and gives usable partial results when stopped; reads never block a display. | field; roland-approved | A159, B160 | part | queue (shared library, moved 2026-12-09) | Field: mpt#44 window close blocked 20+ minutes; camp#224 GDAL reads on the GUI thread; camp#187; CAMP freezes. |
| T4-160 | A reader's memory is bounded by its view, and the budget really bounds it. | field | B158 | part | design ("memory and message sizes are bounded"; reads bounded) | Field: camp#153 crashed the operator station; camp#208 (open) a 64 MiB budget gave 6 GB. |
| T4-161 | A tool that keeps running sees the store change: when a tile is written or replaced, a long-running reader such as the costmap learns of it and reads the new one without restarting. | field | A042, B026 | part | design; mechanism in the queue | Field: eb#482 / uma#365 (open) the planner's bathymetry frozen at startup; an open file handle keeps the old file after a rename (uma#189). belongs in T1? |
| T4-162 | The reader copes with many unreadable tiles, not just one: it reports each, with a count of how many it could not read out of those it tried, and the tool or the operator decides when to stop trusting the store. | roland | A153 | part | design | Roland: "What if it's a dozen bad tiles?" |
| T4-163 | A reader tolerates sparse coverage: an absent tile inside the covered extent is not an error. | field | B174 | detail | notes only (prototype log) | Field: STACTA failed on sparse coverage (138 tiles in a 5953 by 12439 box). |
| T4-164 | No backward compatibility for anything before the baseline for the 2027 field season; from then on the store handles format changes: a store declares its format version, and the reader checks it, refuses loudly what it cannot read, and keeps "unreadable" apart from "no data". | roland; roland-approved | A155, C134 | part | design |  |
| T4-165 | Format versions are dotted, and compatibility is broken only when a certain level of the version changes. | roland | A156 | detail | queue | Queue row signed Roland 2026-10-05. |
| T4-166 | Layout and record schema change only by a deliberate structural decision; file containers may change by a rebuild, and the record says which container a product is in. | agent | D104 | theme | design (partly: governing principle, "Format version") |  |
| T4-167 | A tool can ask for the value at a point (the depth under the cursor) from store layers. | field | B162 | part | notes only (history review) | Field: camp#180, the cursor readout silently omitted depth when only stores were open; mpt#47. Not in the design. |
| T4-168 | Reading recordings for exploration uses the same projection code as building, and failures are reported, not silent. | field | B165 | part | notes only | Field: mpt#56, a 30 s TF cache fell back to end-of-recording attitude, "wrong data, reported healthy"; mpt#49, mpt#51. belongs in T3? |
| T4-169 | The same processing code serves live use and replay of recordings; a recording reader gives pings and transforms for the same moment together. | agent | B232 | sub-design | notes only (sonar_processing_chain.md) | belongs in T3? |
| T4-170 | A reader that rebuilds a record carries every field through, so a field added later is not lost. | field | B231 | sub-design | notes only (sonar_processing_chain.md) | Field: marine_perception_tools#49 dropped beam angle and slant range (fixed PR#50). |
| T4-171 | A reader asks for a water property (sound speed) with its uncertainty at a position and time and gets an honest answer at whatever level of knowledge exists, without knowing which source answered; "nothing known" is 1500 m/s with a large stated uncertainty that grows with distance and time from a cast. | roland-approved | B227 | sub-design | notes only (sonar_processing_chain.md; #381 pending) | Consumers: ray tracer, error model, absorption, sidescan range, simulator replay. |

## For Roland

### Conflicts between needs

1. **Which source each cell came from.** T4-81 (each cell can name its source, BlueTopo's
   pattern) and the bathymetry design ("each cell says which survey it came from", T4-118)
   against T4-82 (register R8: per-cell source and time stay out of tiles, the uncertainty
   carries the quality). R8's verdict was "partly", and since 2026-11-30 the per-cell source
   has been undecided ("no goal needs it yet").
2. **Who holds the set of tiles.** T4-155 (the lookups are derived, rebuilt on each machine,
   never the authority) against T4-35 (BlueTopo keeps its tile set in an authoritative
   registry because it changes). T4-35 is agent-only.
3. **What a coarser level is built from.** T4-48 and T4-96 build each level from the one
   below it; T4-49 (from the Navigation Surface research) says each coarser product is
   generalised from the original surface, never from the level before.
4. **Placeholder or empty.** T4-94, your words of 2026-09-22/25 ("do what's a good
   placeholder until that happens"), against T4-95 (a band with no agreed rule is left
   empty, no guessed value written). The design followed T4-95; your 2026-10-02 "ok for
   now" on leaving the band empty sits with it. Not yet stated anywhere that the empty band
   is the placeholder you asked for.
5. **RTK and the vertical.** T4-11 (RTK is a detail of the current pipeline; nothing should
   assume it) against T4-18 (ADR-0010: the boat's runtime stays in the GNSS ellipsoidal
   frame, no tides or datum grids in the navigation loop), which assumes heights good
   enough from GNSS. Noted as a tension in the 2026-10-02 review; not resolved.
6. **A deeper source hiding a shallower one.** T4-69 (ADR-0005, proposed: a higher-ranked
   or newer deeper source must not hide a shallower reliable value) is a ranking rule; T4-103
   (the store owns no order) puts any such rule in the consumer or domain access. If kept,
   it belongs with the planning depths, not in the store.
7. **Tiles at the top.** T4-04 (your question whether tiles belong at the top level) is
   open, while T4-29, T4-32 and most of "The tile grid and resolution" sit at the top of the
   design now.
8. **Charts, wholesale or per chart.** T4-127 (the chart layer regenerated wholesale from
   the collection, one raster product) against T4-124 and T4-125 (each chart kept whole at
   its own level, the reader lists what covers a place). Charts item 1 (T4-126) is where
   this is open.

### Agent-only needs (no word of yours and no field event behind them): candidates to drop

51 rows. Grouped; those with some tie to your words or the field are marked.

- Frame bookkeeping: T4-21 (check EPSG codes in PROJ; belongs in OUT-work?), T4-23 (REP 156
  is only a proposal; a fact, in the design), T4-27 (unconverted products declare what they
  carry; a transition rule for parked code).
- Tile grid and format: T4-33 (partial reads, sparse writing off), T4-34 (OGC
  TileMatrixSet), T4-35 (authoritative tile registry; conflict 2), T4-42 (cell size
  north-south and east-west).
- Levels and coarse cells: T4-41 (soundings-per-cell target; open in bathymetry), T4-49
  (generalise from the original; conflict 3), T4-58 (shoalest biased, not corrected
  deeper), T4-59 (shoalest paired with its cell's uncertainty), T4-60 (three quantities
  kept apart), T4-64 (overscale marking), T4-65 (display never blocks or gets worse).
- Safety: T4-69 (deeper source must not hide shallower; conflict 6; the Massabesic
  measurement is about folding, not about ranking), T4-70 (most probable surface, margin at
  the read), T4-71 (sub-cell shoals are for feature detection).
- Bands: T4-75 (a record lists only fields it holds), T4-76 (consistent layer names),
  T4-78 (finest-level bands; open in bathymetry), T4-79 (point or area; open in
  bathymetry), T4-81 (per-cell source; conflict 1), T4-83 (survey coverage flag), T4-84
  ("why is this cell this depth", QGIS).
- Uncertainty: T4-97 (floor for shared errors), T4-99 (interpolated cells; open in
  bathymetry), T4-100 (inflate a non-standard source), T4-101 (acceptance limit is not an
  uncertainty), T4-102 (unknown left empty though BAG writes zero; in the design).
- Combining: T4-106 (NOAA compile rule), T4-107 (definition ranks inside a layer, consumer
  between layers; in the design), T4-108 (not "Navigation Surface"; in the design), T4-109
  (navigable-water boundary is a domain product), T4-114 (sidescan kept pass by pass; in
  the design), T4-115 (stacked passes cost nothing), T4-116 (MB-System priority), T4-117
  (draping is the viewer's work), T4-121 (own versus outside surveys; already dropped by
  you), T4-122 (tag by platform and sensor; ADR-0005).
- Charts: T4-127 (rasteriser and wholesale regeneration; conflict 8), T4-130 (review the
  importer's choices), T4-131 (charts beside our surveys), T4-132 (which chart objects
  become features).
- Features: T4-136 (no pyramid for objects), T4-141 (reconcile the planned contact manager),
  T4-143 (feature least depth agrees with the grid), T4-147 (shoreline from our cameras).
- Reading: T4-151 (C++ with Python bindings; you asked to file it), T4-156 (a third lookup;
  you asked to file it), T4-166 (layout changes only by deliberate decision; close to the
  governing principle), T4-169 (same code for live and replay).

Several of these are already in the design or a sub-design (T4-23, T4-102, T4-107, T4-108,
T4-114 and the open bathymetry and charts items) with no record of your yes to them as
needs. Dropping them there is a separate question from dropping them here.

### Field lessons the design does not cover

- T4-167: asking for the value at a point (camp#180: the cursor depth readout silently left
  out depth when only stores were open). Not in any design.
- T4-133: depth never smoothed by resampling on import (bilinear cut the maximum depth of a
  chart prior from 16.76 m to 13.72 m). Not in the bathymetry or charts design.
- T4-163: an absent tile inside the covered extent is not an error (STACTA failed on
  sparse coverage). Prototype log only.
- T4-168: exploring recordings uses the same projection code as building and reports
  failures (mpt#56: "wrong data, reported healthy"). Notes only.
- T4-170: a reader that rebuilds a record carries every field (mpt#49 dropped beam angle
  and slant range). sonar_processing_chain.md only.
- T4-85 and T4-86: anything invented for a missing value is stamped into the product, and a
  product says where its uncertainty came from (imagenex_deltat#2, cube#145).
  sonar_processing_chain.md only; the design's "a tile never carries a guessed value" is
  close but does not cover values invented upstream of the tile.
- T4-148: vector reads bound their input and never fetch remote data (camp#229, camp#236).
- T4-77: time as ROS integer nanoseconds (uma#178). Not stated.
- T4-66: how a display shows quality data (camp#142: one outlier of 925 collapsed the
  colour range). Consumer side; nowhere in the designs or the queue.
- Partly covered: T4-19 (a value says whether it is a depth or an ellipsoidal height;
  uma#388 still open), T4-38 (sidescan drape threw away 5 of 6 samples; mpt#39 open),
  T4-87 ("known to be land" is in the charts design but not among the design's kinds of
  "no value"), T4-45 and T4-47 (a coarser tile never replaces real data at its level, and
  staleness reaches the operator's cache; queue only), T4-146 (the near-shore measurement
  behind needing a real shoreline is in notes only).

### Dropped needs that a field lesson or your own words still support

- T4-94 (placeholder uncertainty): your own words. Replaced by the empty band (T4-95), which
  you accepted for the first pyramids; see conflict 4.
- T4-105 (named, versioned views): decided in conversation with you on 2026-09-21. Domain
  access replaced it, but two of its parts were not carried over: which statistic of a
  coarse level a consumer reads, and its output datum.
- T4-82 (R8, per-cell source out of tiles) is not marked dropped but is not in the design
  either; your register verdict was "partly".
- T4-56 (fold one representative value) and T4-28 (WGS84 stores) were replaced on field
  evidence; nothing found supports them now. T4-121 (own versus outside labels) you dropped
  yourself; no field event supports it.

### Field evidence bearing on the 2026-12-09 move

On 2026-12-09 "a safety decision never reads a value that can hide a shoal" (T4-67) and the
display of coarse cells (T4-62, with T4-51, T4-63, T4-64, T4-65 and the reader behaviour in
T4-159) left the top-level design as consumer behaviour. The field evidence in this group
that bears on that, listed without comment:

- Prototype 2026-09-21, Massabesic: a mean fold hid the shoalest depth by more than its own
  uncertainty in 56% of 7.2 m cells on a smooth lake bed; you decided R19 "on evidence"
  (T4-67, T4-55).
- mpt#43 and camp#237: marking a coarse cell valid if any child is valid grew coverage to
  1.5 times the real area by level 3 and drew light rectangles 116 to 925 m across over
  Massabesic and onto an airport (T4-54).
- mpt#43, mpt#35, camp#237: CAMP and the survey explorer each hand-ported a level selector
  and shipped the same display bug; uma#395 made a shared selection core (T4-149).
- uma#331, camp#194, uma#337: reference and chart depths went blank when zoomed out
  (T4-44).
- camp#102 and camp#103: loading the whole store (3.6 GB, about 14 million pings) froze
  the display; mpt#44: closing a window blocked for over 20 minutes; camp#224: reads on the
  display thread (T4-44, T4-159).
- uma#388 (open): the costmap's depth-adaptive level was fed an ellipsoidal height at the
  UNH pier, so levels were one to two steps too coarse; five plan reviews missed it (T4-19).
- eb#482 and uma#365 (open): the costmap read a tile again only after eviction, so the
  planner's depths were frozen at startup (T4-161).
- uma#337 and s57#49: clipping coarse charts by finer footprints deleted 64.6% of the
  charted survey area; precedence between scales was moved into the consumers (T4-124).
- Lake Massabesic: read conservatively, the charted area from 0 to the next contour was
  no-go (T4-129); uma#276: low-quality chart cells reworked to cost as go-slow, not
  keep-out (T4-128).
- uma#216 and uma#220: a tide setting of 0 made the whole lake lethal; land stored as an
  elevation of 1.0 became navigable at a tide above 1 m (T4-87).
- Massabesic near-shore band: 98.6% unsurveyed within 20 m of the shore, where the costmap
  uses "unsurveyed is lethal" as its shoreline (T4-146).
- camp#104 and mpt#36: CAMP and the explorer want different layer orders (T4-103), the
  reason given for "the consumer owns the order".
