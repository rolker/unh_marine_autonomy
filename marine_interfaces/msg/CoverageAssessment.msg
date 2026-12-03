# Prototype under #403 (coverage planner design); expect revision.
#
# How much of one SurveyArea is covered, and how much of that meets its
# standard, judged over the union of one or more bathymetry grids.
# Areas are in square metres of the assessment raster: the area was
# rasterised at cell_size (the CUBE cell size), so area_total is the
# rasterised polygon, not its geodetic area. Ratios between the area fields
# compare like with like on one raster, but are not exact against the
# polygon: which cells count as inside it is the assessing node's
# rasterisation rule, not fixed here. The resampling rule from a source grid
# to the assessment raster is the assessor's too, and affects area_covered
# and area_unique. area_total can be 0 (a polygon smaller
# than a cell), so consumers guard the divide. Fractions are left to the
# consumer to compute.
# The per-source areas in sources are measured on this same raster, after
# resampling each source grid to it and clipping to the polygon.
# h_surface is the height of the instantaneous water surface, positive up,
# in the same vertical datum as the grid's elevation; depth = h_surface -
# elevation, positive down.
# A source covers a cell when its elevation there is finite, so coverage
# does not depend on the water surface; uncertainty is not required for
# coverage. A cell is covered when any source covers it. Missing elevation
# must arrive as NaN (a finite sentinel such as -9999 counts as measured).
# For the standard, only sources with a finite elevation and a finite
# uncertainty >= 0 in the cell compete. The standard is judged at
# max(depth, 0), the judged depth, per source and in the union, so a cell
# above the surface gets the allowance at depth 0, which is a (the
# assessor's fail-closed choice, consistent with IHO S-44 6.1.0 3.2.2).
# The union takes the verdict from the competing source with the smallest
# uncertainty, ties going to the shallower judged depth: the cell meets the
# standard when that uncertainty is at most standard.allowed(max(depth, 0)),
# both compared as float32 (the grids carry float uncertainty). A covered
# cell where no source competes does not meet the standard.
# For how these results move with the water surface, see the
# coverage_assessment README in rolker/cube_bathymetry, section "The drying
# rule".
# header.frame_id is the frame of the assessment raster, a projected metric
# frame (metres). The polygon is projected into it and cell_size is metres
# in it. Source grids may be published in other frames (each boat has its
# own map frame, with its own origin); the assessor transforms them into
# this frame before resampling. Projecting the polygon and transforming the
# source frames into the raster frame needs a georeference for each frame (a
# projected frame, or a map frame with a known origin). If any source frame
# has none, the whole assessment for that area fails: the assessor publishes
# no CoverageAssessment (and no coverage_grid) for that area until it is
# resolved. This message cannot represent a failed source, and sources has
# one entry per grid in stable order, so a source is never omitted or left
# as zeros (which would read as uncovered).
#
# Invariant: area_meeting_standard <= area_covered <= area_total. Cells
# outside the polygon are not counted in any of the three.
# The target polygon is area.polygon.points.
std_msgs/Header        header      # stamp: assessment time. frame_id: the assessment raster's frame
SurveyArea             area        # the area and standard this was judged against
float64                cell_size   # metres
float64                area_total              # m^2: the rasterised polygon
float64                area_covered            # m^2: any source covers it (finite elevation)
float64                area_meeting_standard   # m^2: covered and meets the standard
CoverageContribution[] sources     # one per grid, same order every message
