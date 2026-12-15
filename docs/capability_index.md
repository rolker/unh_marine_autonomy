# project11 capability index

Built 2026-12-15 from these HEADs:
unh_marine_autonomy@99b7cdb, unh_marine_navigation@91c33ad, marine_control@9bea9ad,
marine_ais@4ded14c, s57_tools@ef4cf07, manda_coverage@1906804, cube_bathymetry@dd36299,
mru_transform@28a6468, ben_project11@302593a, ben_description@070b7c0,
unh_marine_simulation@37bb05c, camp@da14e59, marine_colormap@12ba15f,
ros2launch_gui@6afbc8f, ros2launch_session@86fd35f (all `rolling` except the two launch
repos, `jazzy`); udp_bridge@93096b2, ros2_network_monitor@d3ebb2b,
starlink_stats_ros@443158a, unh_echoboats_project11@c0a7c19 (all `jazzy`).

This page lists what project11 can already do and which package does it. Use it to point
the author of new work at an existing package, or to check new outside work against
project11 and find real gaps. Each row was checked against the package's README,
`package.xml` or source at the HEADs above. Repositories in the manifest that were not
available locally are listed at the end by name and URL only.

**Status** comes from [`project11.manifest.yaml`](../project11.manifest.yaml) (branch
`rolling`):

- **Rolling, Lyrical**: the repository has `rolling:` and `lyrical:` entries under
  `distros:`. The manifest notes that no Lyrical build has been done yet, so Lyrical
  status is untested.
- **jazzy only**: no `distros:` entry; the repository has not been ported to Rolling.
  `ros2launch_gui` and `ros2launch_session` are in this group but their `jazzy` branch is
  checked out in the local Rolling underlay.

Third-party underlay repositories (navigation2, grid_map, geographic_info) are not
indexed. References to this repository are relative; others link to
`https://github.com/rolker/<repo>` on the branch the status implies.

## Mission and control

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Control arbitration: only the active piloting mode (standby, manual, autonomous) reaches the vehicle; converts between `Helm` and `TwistStamped` | `helm_manager` (unh_marine_autonomy) | Rolling, Lyrical | [README](../helm_manager/README.md), [autonomy_modes.md](autonomy_modes.md) |
| Joystick to `Helm` or `DifferentialDrive` commands, with piloting-mode buttons | `joy_to_helm` (unh_marine_autonomy) | Rolling, Lyrical | [README](../joy_to_helm/README.md) |
| Converts CAMP mission items into navigation task lists and manages their execution | `mission_manager` (unh_marine_autonomy) | Rolling, Lyrical | [README](../mission_manager/mission_manager/README.md) |
| Task-manipulation services for the mission manager (3 srv) | `mission_manager_interfaces` (unh_marine_autonomy) | Rolling, Lyrical | [package dir](../mission_manager/mission_manager_interfaces) |
| Robot-side and operator-side core launch files, geodesic/WGS84 utilities, GGGS tiling helpers | `marine_autonomy` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_autonomy/README.md) |
| Shared messages: helm, heartbeat, platform, navigation, contacts, survey area and standard, coverage assessment, sonar tiles | `marine_interfaces` (unh_marine_autonomy) | Rolling, Lyrical | [interfaces.md](interfaces.md), [data_flows.md](data_flows.md) |
| View and change a node's parameters from the operator station over topics (`ControlSet` state, `ControlValue` change), C++ and Python libraries | `marine_control`, `marine_control_py`, `marine_control_interfaces` (marine_control) | Rolling, Lyrical | [README](https://github.com/rolker/marine_control/blob/rolling/README.md), [ADR-0003](decisions/0003-bridgeable-device-control.md) |

## Navigation and positioning

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Nav2 navigator that runs a list of navigation tasks (`RunTasks` action) by ticking a behavior tree | `marine_nav_bt_task_navigator` (unh_marine_navigation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_navigation/blob/rolling/marine_nav_bt_task_navigator/README.md) |
| Behavior-tree nodes for tasks and paths | `marine_nav_behavior_tree` (unh_marine_navigation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_navigation/tree/rolling/marine_nav_behavior_tree) |
| Task and task-list model over `TaskInformation` (C++ and Python) | `marine_nav_tasks` (unh_marine_navigation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_navigation/tree/rolling/marine_nav_tasks) |
| Path following that crabs into wind and current; survey-line end-gate goal checker | `marine_nav_crabbing_path_follower` (unh_marine_navigation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_navigation/blob/rolling/marine_nav_crabbing_path_follower/README.md) |
| Controller decorator that reshapes the followed path around obstacles in the local costmap, then delegates to an inner controller | `marine_nav_avoidance_controller` (unh_marine_navigation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_navigation/blob/rolling/marine_nav_avoidance_controller/README.md) |
| Hover: virtual-anchor station keeping as a Nav2 behavior | `marine_nav_behaviors` (unh_marine_navigation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_navigation/tree/rolling/marine_nav_behaviors) |
| Corridor solver, costmap window, geo/matrix helpers | `marine_nav_utilities` (unh_marine_navigation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_navigation/tree/rolling/marine_nav_utilities) |
| Navigation actions and messages (`ComputeSonarCoveragePath`, `Hover`, `RunTasks`, task messages) | `marine_nav_interfaces` (unh_marine_navigation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_navigation/tree/rolling/marine_nav_interfaces) |
| GNSS/INS (MRU) topics to TF and odometry, with a priority list of sensors and fallback | `mru_transform` (mru_transform) | Rolling, Lyrical | [README](https://github.com/rolker/mru_transform/blob/rolling/README.md) |
| Helper nodes: `chart_datum_node`, `sea_surface_estimator`, `tide_copier`, `nav_sat_fix_to_velocity` | `mru_transform` (mru_transform) | Rolling, Lyrical | [nodes/](https://github.com/rolker/mru_transform/tree/rolling/mru_transform/nodes) |
| Vertical datum resolution (MLLW/MHHW relative to the WGS84 ellipsoid via VDatum/PROJ grids, with a precedence chain); ROS-free library | `marine_vertical_datum` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_vertical_datum/README.md), [ADR-0010](decisions/0010-geospatial-world-model.md) |

## Charts and ENC (S-57, S-102)

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| S-57 chart reading library used by the chart tools | `marine_charts` (s57_tools) | Rolling, Lyrical | [s57_tools README](https://github.com/rolker/s57_tools/blob/rolling/README.md) |
| Lifecycle node that reads S-57 ENC files and publishes `grid_map` and optional `OccupancyGrid` | `s57_grids` (s57_tools) | Rolling, Lyrical | [README](https://github.com/rolker/s57_tools/blob/rolling/s57_grids/README.md) |
| Nav2 costmap layer from charts: depth, overhead clearance, restricted areas | `s57_layer` (s57_tools) | Rolling, Lyrical | [README](https://github.com/rolker/s57_tools/blob/rolling/s57_layer/README.md) |
| S-57 chart messages | `s57_msgs` (s57_tools) | Rolling, Lyrical | [repo](https://github.com/rolker/s57_tools/tree/rolling/s57_msgs) |
| Export ENC bathymetry as (depth, sigma) GeoTIFFs for the bathymetry store's `chart` layer | `s57_to_geotiff` (s57_tools) | Rolling, Lyrical | [README](https://github.com/rolker/s57_tools/blob/rolling/s57_to_geotiff/README.md) |
| Cron-run NOAA ENC updater that keeps a corpus current and regenerates the `chart` layer on change | `enc_updater` (s57_tools) | Rolling, Lyrical | [README](https://github.com/rolker/s57_tools/blob/rolling/enc_updater/README.md) |
| Fetch and convert NOAA S-102 bathymetry tiles into the store (`s102_import` CLI) | `marine_bathymetry_store` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_bathymetry_store/README.md) |

## Coverage and survey planning

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Sonar-coverage path planner (ROS port of Damian Manda's MOOS-IvP sonar-coverage planner), served as the `ComputeSonarCoveragePath` action | `manda_coverage` (manda_coverage) | Rolling, Lyrical | [README](https://github.com/rolker/manda_coverage/blob/rolling/README.md) |
| Sends a survey area to the coverage planner and runs the resulting lines (`multibeam_coverage_adapter.py`) | `mission_manager` (unh_marine_autonomy) | Rolling, Lyrical | [source](../mission_manager/mission_manager/mission_manager/multibeam_coverage_adapter.py) |
| Plan Waypoint, Trackline, Survey Pattern, Survey Area, Search Pattern and Orbit items on the map | `camp` (camp) | Rolling, Lyrical | [user manual §3](https://github.com/rolker/camp/blob/rolling/docs/camp_user_manual.md) |
| Score how much of a survey area one or more bathymetry grids cover and how much meets a survey standard, per source (prototype) | `coverage_assessment` (cube_bathymetry) | Rolling, Lyrical | [README](https://github.com/rolker/cube_bathymetry/blob/rolling/coverage_assessment/README.md) |
| Offline survey index and query CLI: which bags and time windows ensonified a location | `marine_survey_index` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_survey_index/README.md), [schema](survey_index_schema.md) |

## Bathymetry, sidescan, backscatter and sonar processing

Overview documents: [sonar_ecosystem.md](sonar_ecosystem.md),
[sonar_processing_chain.md](sonar_processing_chain.md), [sonar_reference.md](sonar_reference.md).

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Live CUBE bathymetric surface (elevation and uncertainty `GridMap`) from soundings | `cube_bathymetry` (cube_bathymetry) | Rolling, Lyrical | [README](https://github.com/rolker/cube_bathymetry/blob/rolling/README.md) |
| Sonar detections to georeferenced soundings (`detections_to_pointcloud`) | `cube_bathymetry` (cube_bathymetry) | Rolling, Lyrical | [README](https://github.com/rolker/cube_bathymetry/blob/rolling/README.md) |
| Offline gridding and store rebuilds from bags (`bag_to_geotiff`, `import_bag`, `batch_regen_bag`) | `cube_bathymetry` (cube_bathymetry) | Rolling, Lyrical | [README](https://github.com/rolker/cube_bathymetry/blob/rolling/README.md) |
| Persistent multi-source bathymetric store: priority source layers, best-source and shallowest-reliable queries, per-tile GeoTIFF, depth overviews | `marine_bathymetry_store` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_bathymetry_store/README.md), [ADR-0002](decisions/0002-bathymetric-data-store.md) |
| Generic GGGS-tiled raster store core, coverage manifest, `export_geotiff` CLI | `marine_tiled_raster_store` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_tiled_raster_store/README.md), [ADR-0011](decisions/0011-overview-pyramid.md) |
| Nav2 costmap layer from store clearance, so the planner avoids shoals | `bathymetry_layer` (unh_marine_autonomy) | Rolling, Lyrical (Rolling checked by hand, not in CI) | [README](../bathymetry_layer/README.md) |
| Live and offline georeferenced sidescan mosaicking (Garmin GCV), Tier-1 archive, Tier-2 `flat`/`processed` builds, overviews | `marine_sidescan_mosaic` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_sidescan_mosaic/README.md), [ADR-0006](decisions/0006-multi-platform-backscatter-store.md) |
| Shared backscatter core: grazing-angle quality, provenance registry, seabed geometry, bathy-store tile reader | `marine_backscatter` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_backscatter/README.md), [ADR-0005](decisions/0005-multi-platform-provenance-registry.md) |
| MBES backscatter store co-registered with bathymetry, fed by CUBE | `marine_mbes_backscatter_store` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_mbes_backscatter_store/README.md), [ADR-0007](decisions/0007-mbes-backscatter-store.md) |
| Live sonar coverage transport: tile catalog, request and tile messages (`SonarVisualizationTile`) | `marine_interfaces` (unh_marine_autonomy); producer in `cube_bathymetry` | Rolling, Lyrical | [ADR-0008](decisions/0008-live-sonar-coverage-transport-and-render.md) |
| Sonar metadata message (`SonarInfo`) | `marine_interfaces` (unh_marine_autonomy) | Rolling, Lyrical | [ADR-0009](decisions/0009-sonar-info-message.md) |

## Contacts, AIS and collision avoidance

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| AIS messages based on ITU-R M.1371-5 | `marine_ais_msgs` (marine_ais) | Rolling, Lyrical | [README](https://github.com/rolker/marine_ais/blob/rolling/marine_ais_msgs/README.md) |
| AIS NMEA parsing, AIS contact tracking, NMEA relay and replay nodes | `marine_ais_tools` (marine_ais) | Rolling, Lyrical | [repo](https://github.com/rolker/marine_ais/tree/rolling/marine_ais_tools) |
| Nav2 costmap layer from AIS contacts, dead-reckoned forward from the last fix | `ais_layer` (marine_ais) | Rolling, Lyrical | [repo](https://github.com/rolker/marine_ais/tree/rolling/ais_layer) |
| Unified perception contact message (`Contact`, `ContactArray`) | `marine_interfaces` (unh_marine_autonomy) | Rolling, Lyrical | [ADR-0004](decisions/0004-unified-perception-contact.md) |
| Build and curate `Contact` records (box from a footprint, bounding-box query, CDR persistence, GeoJSON export); Qt-free | `marine_contacts` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_contacts/README.md) |
| Collision-avoidance safety brake replacing the Nav2 Collision Monitor: speed-scaled slowdown and reverse-assisted stop, zone display for CAMP | `marine_nav_ca_safety` (unh_marine_navigation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_navigation/blob/rolling/marine_nav_ca_safety/README.md) |

## Operator UI

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| CAMP mission planner and monitor: chart view, boat tracks, heartbeat and mission status, send missions, Standby/Autonomous, Hover/Goto | `camp` (camp) | Rolling, Lyrical | [README](https://github.com/rolker/camp/blob/rolling/README.md), [user manual](https://github.com/rolker/camp/blob/rolling/docs/camp_user_manual.md) |
| CAMP overlays: grids and costmaps, bathymetry render with quality and hill shade, live sonar coverage, AIS, markers, collision zones | `camp` (camp) | Rolling, Lyrical | [user manual §2](https://github.com/rolker/camp/blob/rolling/docs/camp_user_manual.md), [bathymetry_render_design.md](https://github.com/rolker/camp/blob/rolling/docs/bathymetry_render_design.md) |
| Shared scalar-field colormap library and Qt colorbar widgets | `marine_colormap`, `marine_colormap_widgets` (marine_colormap) | Rolling, Lyrical | [README](https://github.com/rolker/marine_colormap/blob/rolling/README.md), [ADR-0001](decisions/0001-shared-scalar-colormap.md) |
| Public read-only web view: vessel position, track, basemap and live coverage written to S3 as static files | `marine_web_view` (unh_marine_autonomy) | Rolling, Lyrical | [README](../marine_web_view/README.md) |

## Simulation

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Python ASV dynamics simulator with platform models and environment | `asv_sim` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/asv_sim/README.md) |
| Simulator services and messages (`SetPose`, `Collision`) | `asv_sim_msgs` (unh_marine_simulation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_simulation/tree/rolling/asv_sim_msgs) |
| Twist or Helm commands to throttle and rudder (PID on surge) | `asv_helm` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/asv_helm/README.md) |
| Multibeam echosounder simulated on a bathymetry grid, feeding the real survey chain | `mbes_sim` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/mbes_sim/README.md) |
| Gazebo Harmonic worlds from S-57 charts; prebuilt Portsmouth NH world | `marine_charts_to_gazebo_world`, `portsmouth_nh_gazebo` (unh_marine_simulation) | Rolling, Lyrical | [repo](https://github.com/rolker/unh_marine_simulation/tree/rolling) |
| WAM-V differential-thrust helm with Nav2 (VRX) | `vrx_project11` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/vrx_project11/README.md) |
| Scenario launches and the multi-boat demo (roster, self-test, demo manager) | `marine_simulation` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/marine_simulation/README.md) |
| BEN standalone sim start (Cyclone DDS, loopback) | `ben_project11` (ben_project11) | Rolling, Lyrical | [README](https://github.com/rolker/ben_project11/blob/rolling/README.md) |

## Comms and link monitoring

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| Selected ROS topics between hosts over unreliable links: rate limiting, compression, fragmentation, resend, multiple connections, relay between remotes | `udp_bridge`, `udp_bridge_interfaces` (udp_bridge) | jazzy only | [README](https://github.com/rolker/udp_bridge/blob/jazzy/udp_bridge/README.md), [relay_design.md](https://github.com/rolker/udp_bridge/blob/jazzy/udp_bridge/doc/relay_design.md) |
| Send-until-acknowledged command delivery with timestamp deduplication, used with udp_bridge | `command_bridge` (unh_marine_autonomy) | Rolling, Lyrical | [README](../command_bridge/README.md) |
| Ping-based network health to `/diagnostics` | `network_tools` (ros2_network_monitor) | jazzy only | [README](https://github.com/rolker/ros2_network_monitor/blob/jazzy/README.md) |
| Teltonika router and MikroTik device status to `/diagnostics` | `teltonika_monitor`, `mikrotik_monitor` (ros2_network_monitor) | jazzy only | [teltonika](https://github.com/rolker/ros2_network_monitor/blob/jazzy/teltonika_monitor/README.md), [mikrotik](https://github.com/rolker/ros2_network_monitor/blob/jazzy/mikrotik_monitor/README.md) |
| Starlink dish diagnostics over gRPC to `/diagnostics` | `starlink_stats` (starlink_stats_ros) | jazzy only | [README](https://github.com/rolker/starlink_stats_ros/blob/jazzy/README.md) |

## Vehicles and platforms

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| BEN (Bathymetric Explorer and Navigator): launch and configuration | `ben_project11` (ben_project11) | Rolling, Lyrical | [README](https://github.com/rolker/ben_project11/blob/rolling/README.md) |
| BEN URDF model | `ben_description` (ben_description) | Rolling, Lyrical | [repo](https://github.com/rolker/ben_description/tree/rolling) |
| BizzyBoat (EchoBoat 240): URDF, launch, configuration, sensor drivers, udp_bridge setup | `bizzyboat_project11` (unh_echoboats_project11) | jazzy only | [README](https://github.com/rolker/unh_echoboats_project11/blob/jazzy/README.md) |
| IzzyBoat (EchoBoat 160): URDF, launch, configuration | `izzyboat_project11` (unh_echoboats_project11) | jazzy only | [README](https://github.com/rolker/unh_echoboats_project11/blob/jazzy/README.md) |

## Launch and tooling

| Capability | Package (repo) | Status | Reference |
|---|---|---|---|
| GUI option for `ros2 launch` (launch tree and per-process output tabs) | `ros2launch_gui` (ros2launch_gui) | jazzy only (jazzy branch in the Rolling underlay) | [README](https://github.com/rolker/ros2launch_gui/blob/jazzy/README.md) |
| Programmatic managed launch sessions: startup, monitoring, shutdown | `ros2launch_session` (ros2launch_session) | jazzy only (jazzy branch in the Rolling underlay) | [README](https://github.com/rolker/ros2launch_session/blob/jazzy/README.md) |
| Prototype persistent launch and lifecycle manager, no marine dependency | `launch_manager_proto` (unh_marine_simulation) | Rolling, Lyrical | [README](https://github.com/rolker/unh_marine_simulation/blob/rolling/launch_manager_proto/README.md), [launch_manager.md](launch_manager.md) |
| Cross-package integration tests for mission and navigation flows | `marine_autonomy_integration_tests` (unh_marine_autonomy) | Rolling, Lyrical | [package dir](../marine_autonomy_integration_tests) |
| Nightly local CI: builds the manifest closure in rootless podman and runs project11's tests | `nightly/run.sh` (unh_marine_autonomy) | Rolling | [README](../nightly/README.md) |
| Source of pins for system setup, read by `repos-manifest` | `project11.manifest.yaml` (unh_marine_autonomy) | branch `rolling` | [manifest](../project11.manifest.yaml), [README](../README.md) |

## Repositories not checked locally

These are in the manifest but had no local copy. None has a `rolling:` entry, so all are
jazzy only. What each provides was not checked.

| Repository | Layer | URL |
|---|---|---|
| audio_common | underlay | https://github.com/rolker/audio_common |
| detection_visualizer | underlay | https://github.com/rolker/detection_visualizer |
| nmea_navsat_driver | underlay | https://github.com/rolker/nmea_navsat_driver |
| norbit | underlay | https://github.com/rolker/norbit |
| ros2sonic | underlay | https://github.com/rolker/ros2sonic |
| vrx | underlay | https://github.com/rolker/vrx |
| seafloor_echoboat_project11 | platforms | https://github.com/rolker/seafloor_echoboat_project11 |
| lr30_project11 | platforms | https://github.com/rolker/lr30_project11 |
| drix_description | platforms | https://github.com/rolker/drix_description |
| mobile_lab | platforms | https://github.com/rolker/mobile_lab |
| unh_marine_radar | sensors | https://github.com/rolker/unh_marine_radar |
| unh_marine_perception | sensors | https://github.com/rolker/unh_marine_perception |
| marine_tools | sensors | https://github.com/rolker/marine_tools |
| garmin_sidescan | sensors | https://github.com/rolker/garmin_sidescan |
| imagenex_deltat | sensors | https://github.com/rolker/imagenex_deltat |
| edgetech_sonar | sensors | https://github.com/rolker/edgetech_sonar |
| ben_gazebo | simulation | https://github.com/rolker/ben_gazebo |
| drix_gazebo | simulation | https://github.com/rolker/drix_gazebo |
| rqt_operator_tools | ui | https://github.com/rolker/rqt_operator_tools |
| rqt_marine_radar | ui | https://github.com/rolker/rqt_marine_radar |
| rqt_udp_bridge | ui | https://github.com/rolker/rqt_udp_bridge |
| rviz_sonar_image | ui | https://github.com/rolker/rviz_sonar_image |
| marine_perception_tools | ui | https://github.com/rolker/marine_perception_tools |
| marine_sonar_widgets | ui | https://github.com/rolker/marine_sonar_widgets |

## Known gaps

Only gaps that a project11 document states, with the source.

| Gap | Source |
|---|---|
| Automated fail-safe behaviors such as return-to-home are future work | [VISION.md](../VISION.md), objective 2 |
| Contact/target manager (store, CRUD, CAMP rendering) is outside the contact ADR; the mark-to-`contact_manager` link is in flight and there is no umbrella issue for the target-detection arc | [ADR-0004](decisions/0004-unified-perception-contact.md); [sonar_ecosystem.md](sonar_ecosystem.md) |
| Cross-store multi-platform provenance (source-id and registry) is deferred | [sonar_ecosystem.md](sonar_ecosystem.md), Arc 1 table (#179) |
| Backscatter GeoCoder radiometry (beam pattern, slope, EGN) is planned; sidescan offline pipeline is still to be validated | [sonar_ecosystem.md](sonar_ecosystem.md), Arc 1 table |
| Draft-to-processed promotion and coverage-QC workflow is thin | [sonar_ecosystem.md](sonar_ecosystem.md), "Longer-term / supporting" |
| Contacts and sidescan on the web map are planned | [sonar_ecosystem.md](sonar_ecosystem.md), "Render — web" |
| Survey-index explorer stages 2-5 are planned | [sonar_ecosystem.md](sonar_ecosystem.md); [marine_survey_index README](../marine_survey_index/README.md) |
| Per-topic priority on the udp_bridge rate limiter is planned | [sonar_ecosystem.md](sonar_ecosystem.md), "Metering" (udp_bridge#19) |
| Store-level synchronization (ADR-0002 D6) is deferred; live chart regeneration under a running consumer is deferred until atomic tile writes land | [ADR-0002](decisions/0002-bathymetric-data-store.md); [ADR-0010](decisions/0010-geospatial-world-model.md) |
| A 3D renderer is deferred | [ADR-0013](decisions/0013-bounded-lod-navigation.md) |
| The `ros2launch_manager` repository does not exist yet; `system_modes`-style modes are deferred | [launch_manager.md](launch_manager.md) |
| Lifecycle nodes are not re-activated after a respawn; a launch-tree policy has no tracker yet | [unh_echoboats_project11 roadmap](https://github.com/rolker/unh_echoboats_project11/blob/jazzy/docs/roadmap.md), "Autonomy robustness" |
| Planning in clutter (costmap delivery, replanning ahead) is deferred | [unh_echoboats_project11 roadmap](https://github.com/rolker/unh_echoboats_project11/blob/jazzy/docs/roadmap.md), "Costmap & planning trust" |
