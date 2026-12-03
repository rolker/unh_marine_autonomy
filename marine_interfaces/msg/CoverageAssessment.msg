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
# in the same vertical datum as the grid's elevation (ellipsoid height for
# the CUBE grid). Depth is h_surface - elevation, positive down, and is
# negative for a cell above that surface (drying at the current tide).
# A cell is covered by a source when that source has a finite elevation for
# it, whatever the sign of the depth: seafloor that dries at low tide is
# surveyed seafloor. Uncertainty is not required for coverage, only for
# meeting the standard. A cell is covered when any source covers it.
# Missing data must arrive as NaN: the assessor tests only that a value is
# finite, so a finite nodata sentinel (e.g. -9999) would count as a
# measured elevation, covering the cell, and as a measured uncertainty.
# The standard is judged at max(depth, 0), the judged depth: a cell above the
# surface gets the allowance at depth 0, which is a, the smallest allowance
# anywhere. That clamp is the assessor's fail-closed choice, not prescribed
# by IHO S-44 6.1.0; it is consistent with 3.2.2, which caps the uncertainty
# in a drying zone at that allowed in the adjacent submerged area. To test
# the standard, only sources with both a finite elevation and a finite
# uncertainty >= 0 in that cell compete (NaN or infinite values and a
# negative uncertainty do not).
# The one with the smallest uncertainty supplies the judged depth, and the
# cell meets the standard when that uncertainty is at most
# standard.allowed(max(depth, 0)). Ties for the smallest uncertainty go to
# the shallower judged depth (the smaller one, depth being positive down),
# the fail-closed choice, since allowed(depth) grows with depth. The clamp is
# applied before the tie-break and before the standard test, for the union
# and per source alike. A covered cell where no source competes does not
# meet the standard.
# For consumers: area_covered, and each source's area_covered and
# area_unique, do not depend on the water surface at all. As the tide falls,
# every judged depth and so every allowance shrinks, so this message's
# area_meeting_standard and each source's can only stay the same or fall
# (and only rise as it rises). A wrong tide, datum or sign cannot show in
# any area_covered; it can show only in area_meeting_standard and in the
# assessor's above-surface WARN, which counts cells more than 1 m above the
# surface it was given. A surface set too high never trips that WARN,
# however large the error: it deepens every judged depth and only loosens
# the standard. Only a surface set too low by more than 1 m can trip it, and
# only where surveyed seafloor then lies more than 1 m above it.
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
