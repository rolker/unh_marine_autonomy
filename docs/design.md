# Project11 design

This is the top-level design of Project11, the UNH Marine Autonomy Framework. It
gives the parts of the system, how they fit, and where each part's own design
lives. Most of the detail is in those part designs; this file points at them and
keeps only what crosses between parts. It is one current picture, edited in place.

The goals are in [VISION.md](../VISION.md) and the principles in
[PRINCIPLES.md](../PRINCIPLES.md). The README's north star sums them up: "Tell a
robot to map an area, have it do it safely, and return with good data." The work
ahead is in [roadmap.md](roadmap.md).

## Repositories and layers

Project11 is many repositories built as stacked colcon layers: underlay, core,
platforms, site, sensors, simulation and ui. The list of repositories, their
layer and the groups that select them is `project11.manifest.yaml` on this
repository's `rolling` branch. This repository is the project's home: it holds
the manifest, the top-level documents and the core packages.

## Parts

Each part below says what it does, which repositories carry it, and where its
design is. "No design yet" means the code exists but no document describes it.

### Operator link

Carries commands and data between the operator station and the boat over links
that drop out. `udp_bridge` moves ROS messages over UDP; `command_bridge` resends
a command until the other side acknowledges it.

- Overview: [marine_autonomy/docs/system_architecture.md](../marine_autonomy/docs/system_architecture.md), [data_flows.md](data_flows.md)
- udp_bridge designs: `udp_bridge/udp_bridge/doc/` (QoS, admission control, resend budget, relay)
- Cloud hub for several operators: an issue only, #343

### Helm and piloting modes

`helm_manager` decides which source drives the boat (standby, manual,
autonomous) and passes generic helm commands to a platform's own helm node,
which turns them into that vehicle's actuator commands.

- [autonomy_modes.md](autonomy_modes.md), [ADR-0012](decisions/0012-curvature-preserving-speed-regulation.md)
- Device control across the bridge (`marine_control`): [ADR-0003](decisions/0003-bridgeable-device-control.md)

### Missions

`mission_manager` turns the mission items an operator sends from CAMP into a
list of tasks and hands the list to the navigator in `unh_marine_navigation`
through its `run_tasks` action.

- No design yet. The mission flow diagram in system_architecture.md is the only description, and most of the mission_manager README describes the older state-machine node.

### Navigation

Path planning, costmaps and line following (`unh_marine_navigation`,
navigation2's costmap), and coverage planning (`manda_coverage`).

- [ADR-0013 bounded LOD navigation](decisions/0013-bounded-lod-navigation.md)
- No design yet for the whole part. Open: costmap as a world-store consumer (#398); coverage planner successor (#403).

### Environment

What the autonomy knows about the world outside the boat: what the sensors see,
charts and other data known beforehand, and the products built from them. This
grouping was proposed in #393 and is not decided.

- World store, the persistent half: design draft on PR #392 (`docs/world_store_design.md` and its sub-designs), not merged; [ADR-0010](decisions/0010-geospatial-world-model.md), [ADR-0011](decisions/0011-overview-pyramid.md), [ADR-0002](decisions/0002-bathymetric-data-store.md)
- Sonar chain, one producer: [sonar_ecosystem.md](sonar_ecosystem.md) (start here), [sonar_processing_chain.md](sonar_processing_chain.md), [sonar_reference.md](sonar_reference.md), [survey_index_schema.md](survey_index_schema.md), ADRs 0005 to 0009; CUBE's own ADRs in `cube_bathymetry/cube_bathymetry/docs/decisions/`
- Contacts and perception, the live half (`marine_contacts`, `marine_ais`, `unh_marine_perception`, `unh_marine_radar`): [ADR-0004](decisions/0004-unified-perception-contact.md); no design yet
- Charts: `s57_tools`; no design yet

### Platforms

One repository per vehicle or vehicle family, holding its description, helm node,
launch and configuration. `mru_transform` turns the navigation sensors into the
frames the rest of the system uses.

- BizzyBoat: `unh_echoboats_project11/docs/roadmap.md`
- Others: no design yet

### Operator station

CAMP, the mission planner and map display, plus the rqt tools.

- CAMP: its ADRs in `camp/docs/decisions/` and its notes in `camp/docs/`
- Colour maps: [ADR-0001](decisions/0001-shared-scalar-colormap.md) and `marine_colormap/docs/decisions/`
- Web view (`marine_web_view`): its README; no design yet

### Simulation

`unh_marine_simulation` and the Gazebo worlds, used to check missions and safety
behaviour before they reach the water.

- No design yet

### Bringup and release

How the system is launched and how it is built and released across ROS
distributions.

- Launch: [launch_manager.md](launch_manager.md), a draft
- Distributions and the Rolling port: issues only (#396, #436)

## Decision records

Decisions are recorded as ADRs next to the code they govern: this repository's in
[decisions/](decisions/), and others in `camp`, `cube_bathymetry` and
`marine_colormap`. Interfaces between parts are listed in
[interfaces.md](interfaces.md).
