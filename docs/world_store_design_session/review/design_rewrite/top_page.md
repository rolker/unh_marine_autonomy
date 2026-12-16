# World store design

## Purpose

*(kept 2026-12-16)*

Provide a common data backbone for marine robotics, starting with seafloor mapping from the
surface.

Marine robotics comes first in that sentence. Seafloor mapping from the surface is the case
we start with. Other cases stay open, such as camera data for collision avoidance, targets
in the water column and underwater vehicles.

## How the parts fit

*(kept 2026-12-16)*

```
 SOURCES                         RECORDS ABOUT SOURCES
 recordings, charts, datum       corrections, exclusions,
 grids, casts, as received       tags, footprints
           \                       /
            v                     v
       BUILD, following a layer's DEFINITION
                     |
                     v
       LAYER: tiles, soundings, features or profiles,
              each with its own record  ----> can be a source
                     |                        for another layer
                     v
       READER  -->  CLIENTS
```

- **Sources** are recordings and other material as received: bag files, charts, datum
  grids, sound-speed casts, forecasts and other people's surveys. A build reads them and
  doesn't change them. The store doesn't hold them, so they can be on another disk or
  another machine.
- **Records about sources** are corrections, exclusions, tags and footprints. They are
  written in the store, and a build applies them when it reads a source.
- **A build** follows a layer's **definition**: the layer's type, which sources it takes,
  and the rule and settings that turn them into data.
- **A layer** is everything one definition made: tiles for the gridded types (depth,
  backscatter and sidescan), soundings, features, or water profiles. Each of these has a
  record of what it was built from. A layer can be a source for another layer's build.
- **Clients** read layers through one shared reader. A client that needs several layers
  combined for its own use, such as a planner's depths, does that on its side.

## What the store is used for

*(shown 2026-12-16, not yet kept)*

The store serves the robot during a mission, the operator during and between missions,
and the people who work with the data afterwards. The uses named so far are examples, and
the list is open:

- the robot's navigation and coverage planning, including the depths its costmap reads;
- the operator's view of charts, coverage and data quality;
- exploring a survey shortly after a mission, with every type of data together;
- a product exported for someone whose software doesn't read ROS data;
- geology and bottom classification;
- marine archaeology and target search, such as the turret search at Lake Massabesic;
- a public view of where a boat is and what it has covered.

**A lab.** Another use of the store is as a lab, where we explore how to take research done
here at CCOM and put it to use in our pipelines for marine robotics. A method is tried on
data we already hold before a pipeline uses it.

**The traditional hydrographic chain.** The store does not set out to replace it; it runs
alongside, and export feeds it. The store processes data automatically to judge its quality
and to show what a final product would look like. If that processing turns out good enough
for others to adopt, that is welcome.
