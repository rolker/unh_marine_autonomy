# Existing design documents, found 2026-12-02

**Status: an inventory by the agent. Roland asked for it ("Look for existing docs for
designs and such that already exists") after saying that sonar data is its own topic,
parallel to the store's design, and that "we already have some of the ideas documented and
implemented in various places".**

**How it was made, and its limit.** A search of the Rolling source trees under
`~/project11/rolling` for Markdown files that are designs, decision records or references
(678 Markdown files in all). For each document below the title, opening and section
headings were read; none was read in full for this inventory. `marine_perception_tools`
(the survey explorer) is not checked out on this machine, so its documents are missing
here. Issues and pull requests on GitHub were not searched.

## Sonar data in general

| Document | Size | What it is |
|---|---|---|
| `unh_marine_autonomy/docs/sonar_processing_chain.md` | 969 lines | "How sonar data becomes a stored, shareable product: the stages, which component owns each, what each stage must be fed." Stages: acquisition, projection, uncertainty, georeferencing, estimation, store write; a spine every product shares and a middle per product; the water-body model; the angular-response decomposition; known defects. Read out of source on 2026-09-11, last changed 2026-09-14. It says of itself that it "decides nothing". Three of Roland's directions in it have no decision record yet (the `water/` theme, the units rule, the Calder extension rule), pending uma#381. |
| `unh_marine_autonomy/docs/sonar_ecosystem.md` | 288 lines | A status map ("a tracker, not a spec"): two arcs, coverage and targets, with the issues and decision records that own each stage. Last verified 2026-08-20. |
| `unh_marine_autonomy/docs/sonar_reference.md` | 94 lines | Hardware and protocol facts: the Kongsberg M3, why soundings do not come through QINSy, where the data of record lives. |
| `unh_marine_autonomy/docs/data_flows.md` | 284 lines | Not opened. |
| `unh_marine_autonomy/docs/decisions/0009-sonar-info-message.md` | 183 lines | Proposed 2026-07-16. |

**The first row is most of a sonar data design already.** It is written as a description of
what ships, not as a design, and it predates the store's redirection of 2026-10-01.

## Bathymetry and CUBE

| Document | Size | What it is |
|---|---|---|
| `cube_bathymetry/cube_bathymetry/docs/divergences_from_calder.md` | 426 lines | Where the port intentionally differs from Calder's CUBE, after a line-by-line comparison: datum-aware tide terms, the device error budget, the angle error, the IHO error model not ported, the 99 % constant, touchdown interpolation, nomination uncertainty. This is already a record of following and deviating from established practice. |
| `cube_bathymetry/original_cube/docs/CUBE_Development_Notes.md` | 772 lines | Calder's own notes on the CCOM implementation of CUBE (2003), vendored with the original code: sounding ingestion, devices and vessels, error attribution, mapsheets and nodes, hypothesis handling, the error model. |
| `cube_bathymetry/.../decisions/0008-predicted-surface-interpolation-geometry.md` | 98 lines | Accepted. CUBE's slope correction from a predicted surface. It states that loading an external prior already exists: `primeFromTile` / `loadIntoSheet` seed a node's predicted depth from a Reference or Chart tile (cube#89, cube#96). |
| `cube_bathymetry/.../decisions/0003-staleness-fingerprint.md` | 295 lines | Accepted, amended 2026-09-14 and 2026-11-09. A record of what a store was built from (reference layer, backscatter curve, tiling, tool version), so a changed input marks tiles stale. |
| `cube_bathymetry/.../decisions/0001`, `0002` | | Tile eviction and incremental publish; dirty-tile footprint math. |
| `unh_marine_autonomy/docs/decisions/0002-bathymetric-data-store.md` | 675 lines | Proposed 2026-06-10. |
| `unh_marine_autonomy/marine_bathymetry_store/README.md` | 462 lines | The package as built. |

## Backscatter

| Document | Size | What it is |
|---|---|---|
| `unh_marine_autonomy/docs/decisions/0006-multi-platform-backscatter-store.md` | 350 lines | Proposed 2026-06-20. |
| `unh_marine_autonomy/docs/decisions/0007-mbes-backscatter-store.md` | 395 lines | Accepted 2026-06-20. |
| `cube_bathymetry/.../decisions/0007-mbes-backscatter-store-addendum-phase-b-transition.md` | | An addendum to the above, on the CUBE side. |
| `sonar_processing_chain.md`, "The angular-response decomposition" | | Roland's direction on angular response. |
| Packages `marine_backscatter` and `marine_mbes_backscatter_store` | | Neither has a README at its top level. |

## Sidescan

| Document | Size | What it is |
|---|---|---|
| `unh_marine_autonomy/marine_sidescan_mosaic/README.md` | 306 lines | The mosaic as built, including the mode that uses the depth store to place samples. |
| `sonar_processing_chain.md`, the sidescan row and "The other branches" | | Decode, project, mosaic; needs a nadir altitude. |

## The store, levels and the index

| Document | Size | What it is |
|---|---|---|
| `unh_marine_autonomy/docs/decisions/0010-geospatial-world-model.md` | 791 lines | Accepted 2026-08-20. The world model that the store design grew from. |
| `unh_marine_autonomy/docs/decisions/0011-overview-pyramid.md` | 185 lines | Accepted 2026-07-24. |
| `unh_marine_autonomy/docs/decisions/0013-bounded-lod-navigation.md` | 423 lines | Proposed 2026-08-21. The per-tile geometric error. |
| `unh_marine_autonomy/docs/decisions/0005-multi-platform-provenance-registry.md` | 333 lines | Proposed 2026-06-20. |
| `unh_marine_autonomy/docs/decisions/0008-live-sonar-coverage-transport-and-render.md` | 233 lines | Proposed 2026-06-27. Live tiles to the operator. |
| `unh_marine_autonomy/docs/survey_index_schema.md` | 234 lines | The schema of the index from a place to recordings and passes. |
| `unh_marine_autonomy/marine_tiled_raster_store/README.md` | 330 lines | The shared tile store package. |

## Charts

| Document | What it is |
|---|---|
| `s57_tools/s57_to_geotiff/README.md` | The importer (read on 2026-11-30). |
| `s57_tools/enc_updater/README.md` | Not read. |
| `unh_marine_simulation/marine_charts_to_gazebo_world/S57_FEATURE_REFERENCE.md` | A reference of S-57 features. Not opened. |
| `unh_marine_autonomy/marine_vertical_datum/README.md` | The datum library (read on 2026-12-01). |

## Display (CAMP)

| Document | What it is |
|---|---|
| `camp/docs/bathymetry_render_design.md` | How depths are drawn, and why. |
| `camp/docs/uncertainty_opacity_design.md` | Uncertainty drives opacity, depth drives colour; the ramp is set by a survey standard per cell depth. |
| `camp/docs/decisions/` 0005, 0006, 0007, 0010, 0013, 0014, 0017 | The stores browser, the live tile cache, the raster source interface, the overview pyramid, level selection, viewport-scoped residency, uncertainty-driven opacity. |
| `marine_colormap/docs/` | Three decision records and the palettes. |

## What this changes in what the agent told Roland this week

1. **Priming CUBE with earlier data is implemented, and is in Calder's CUBE.** The practice
   register's row said "not looked up" and "from field experience". Corrected the same day.
2. **CUBE's working state can be checked locally.** The original code and Calder's notes are
   vendored, so the list the agent gave from memory on 2026-12-01 does not have to stay
   unverified.
3. **"Whether a tile is up to date is decided from its record" has an implementation**, the
   staleness fingerprint of cube ADR-0003. The store design does not mention it.
4. **A record of following and deviating from practice already exists for CUBE**
   (`divergences_from_calder.md`). The practice register should point to it, not repeat it.
5. **The water-body model in the chain document** is the origin of the store design's "water
   measurements and estimates", and goes further (rungs of fidelity from a default of
   1500 m/s to a full field).
6. **Several decision records are still "Proposed"** (0002, 0005, 0006, 0008, 0009, 0013),
   some for things that are built.
