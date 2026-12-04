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
repository's `rolling` branch; a system on any ROS distribution is set up from
it. This repository is the project's home: it holds the manifest, the top-level
documents and the core packages.

The older `config/repos/*.repos` files are still on each branch. This
repository's CI builds from them, and their pins can differ from the manifest's.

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

`helm_manager` decides which piloting mode is in charge. In standby nothing
reaches the vehicle; in manual or autonomous it passes that mode's commands on
as generic helm commands (`out/helm`), velocity commands (`out/cmd_vel`) or
both. A platform's own helm node turns them into that vehicle's actuator
commands.

- [autonomy_modes.md](autonomy_modes.md), [ADR-0012](decisions/0012-curvature-preserving-speed-regulation.md)
- Device control across the bridge (`marine_control`): [ADR-0003](decisions/0003-bridgeable-device-control.md)

### Missions

`mission_manager` turns the mission items an operator sends from CAMP into a
list of tasks and hands the list to the navigator in `unh_marine_navigation`
through its `run_tasks` action.

- The mission upload and execution diagram in [data_flows.md](data_flows.md), and the `run_tasks` action in [interfaces.md](interfaces.md)
- No design yet. Most of `mission_manager/mission_manager/README.md` describes the older state-machine node.

### Navigation

Path planning, costmaps and line following (`unh_marine_navigation`,
navigation2's costmap), and coverage planning (`manda_coverage`).

- [ADR-0013 bounded LOD navigation](decisions/0013-bounded-lod-navigation.md)
- No design yet for the whole part. Open: costmap as a world-store consumer (#398); coverage planner successor (#403).

### Environment

What the autonomy knows about the world outside the boat: what the sensors see,
charts and other data known beforehand, and the products built from them. This
grouping was proposed in #393.

- World store, the persistent half: the world-store design (`docs/world_store_design.md` and its sub-designs, #391); [ADR-0010](decisions/0010-geospatial-world-model.md), [ADR-0011](decisions/0011-overview-pyramid.md), [ADR-0002](decisions/0002-bathymetric-data-store.md)
- Sonar chain, one producer: [sonar_ecosystem.md](sonar_ecosystem.md) (start here), [sonar_processing_chain.md](sonar_processing_chain.md), [sonar_reference.md](sonar_reference.md), [survey_index_schema.md](survey_index_schema.md); ADRs [0005](decisions/0005-multi-platform-provenance-registry.md), [0006](decisions/0006-multi-platform-backscatter-store.md), [0007](decisions/0007-mbes-backscatter-store.md), [0008](decisions/0008-live-sonar-coverage-transport-and-render.md), [0009](decisions/0009-sonar-info-message.md); CUBE's own ADRs in `cube_bathymetry/cube_bathymetry/docs/decisions/`
- Contacts and perception, the live half (`marine_contacts`, `marine_ais`, `unh_marine_perception`, `unh_marine_radar`): [ADR-0004](decisions/0004-unified-perception-contact.md). No design yet; `unh_marine_perception/docs/perception_capability_report.md` reports what BizzyBoat's perception does today.
- Charts: `s57_tools`; no design yet

### Platforms and site

One repository per vehicle or vehicle family, holding its description, helm node,
launch and configuration. `mru_transform` turns the navigation sensors into the
frames the rest of the system uses. The site layer (`ccomjhc_project11`) holds
CCOM's own operator-station configuration and field project settings.

- BizzyBoat: `unh_echoboats_project11/docs/roadmap.md`
- Others: no design yet

### Operator station

CAMP, the mission planner and map display, plus the rqt tools.

- CAMP: its ADRs in `camp/docs/decisions/`, an older architecture page (`camp/docs/architecture_design.md`) and render notes in `camp/docs/`
- Colour maps: [ADR-0001](decisions/0001-shared-scalar-colormap.md) and `marine_colormap/docs/decisions/`
- Web view (`marine_web_view`): its README; no design yet

### Simulation

`unh_marine_simulation` and the Gazebo worlds, used to check missions and safety
behaviour before they reach the water.

- No design yet. `unh_marine_simulation/marine_simulation/doc/ocean_discovery_day_2026.md` reports the four-boat demo run on it.

### Bringup and release

How the system is launched (`marine_autonomy`'s launch files) and how it is
built and released across ROS distributions (the manifest above).

- Launch: [launch_manager.md](launch_manager.md), a draft that builds on `ros2launch_session` and `ros2launch_gui` in the underlay
- Release across distributions: no design yet; the Rolling port is #396

## Interfaces

The topics, services and actions between parts are listed in
[interfaces.md](interfaces.md).

## Decision records

Decisions are recorded as ADRs next to the code they govern: this repository's in
[decisions/](decisions/), and others in `camp`, `cube_bathymetry` and
`marine_colormap`.
