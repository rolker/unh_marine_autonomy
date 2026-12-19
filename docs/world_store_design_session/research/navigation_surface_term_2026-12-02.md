# The term "Navigation Surface" at CCOM and NOAA (looked up 2026-12-02)

**How far to trust this:** four web searches by the agent, read from result summaries and
not from the papers themselves. The citations are confirmed by more than one result; the
descriptions are paraphrases of abstracts and project pages.

Asked by Roland before the design defines "navigation surface": "Look up how the term
Navigation Surface is used in context of CCOM and NOAA reasearch and procedures."

## What the term means there

- Introduced by Shepard M. Smith, Lee Alexander and Andy Armstrong, "The Navigation
  Surface: A New Database Approach to Creating Multiple Products from High-Density
  Surveys", International Hydrographic Review, 2002, and Smith's MS thesis, "The Navigation
  Surface: A Multipurpose Bathymetric Database", University of New Hampshire, May 2003.
- The idea: the master database is kept at the model level and not at the chart level. The
  model is a high-resolution bathymetric grid with an uncertainty value at each node, at
  the best resolution the data support. Charts and other products are made from it.
- NOAA adopted the approach for managing and archiving hydrographic surveys. CARIS's
  implementation is known as BASE surfaces.
- The Open Navigation Surface project and working group (NOAA, the US Navy, UNH JHC/CCOM
  and vendors) made the Bathymetric Attributed Grid (BAG) format to hold it. Its
  documentation says the name Navigation Surface is reserved for a final product BAG
  destined specifically for safety of navigation.

## What that means for the design

- The design uses "the navigation surface" twice, for the depths a planner reads, combined
  from the layers that cover a place (in "Named uses" and under "Store access and domain
  access"). That is a different thing: a combination made for a robot's planner from charts
  and surveys, not a survey's certified grid.
- The store's depth type as a whole (a grid with uncertainty at the resolution the data
  support, from which products are made) is close to the Navigation Surface idea itself.

## Sources

- https://ccom.unh.edu/publications/navigation-surface-new-database-approach-creating-multiple-products-high-density
- https://ccom.unh.edu/publications/navigation-surface-multipurpose-bathymetric-database
- https://scholars.unh.edu/ccom/976
- https://opennavsurf.org/background
- https://bag.readthedocs.io/en/master/fsd/index.html
- https://en.wikipedia.org/wiki/Navigation_surface
