# UNH Marine Autonomy Framework

[![ROS 2 Jazzy](https://img.shields.io/badge/ROS_2-Jazzy-blue)](https://docs.ros.org/en/jazzy/)

Welcome to the **UNH Marine Autonomy Framework** repository. This is the home of the autonomous control software developed at the Center for Coastal and Ocean Mapping / Joint Hydrographic Center (CCOM/JHC) at the University of New Hampshire (UNH), also known as *Project11*.

> **North Star**: "Tell a robot to map an area, have it do it safely, and return with good data."

## Vision
The framework is a multi-domain, community-driven platform for marine robotics.
**[Read the Vision & Strategic Pillars](./VISION.md)**

## Repository Structure

This repository is a collection of packages that form the core of the autonomy system.

*   **[`marine_autonomy`](./marine_autonomy/)**: The meta-package and core documentation for the legacy "Project11" logic.
*   **`helm_manager`**: Arbitrates control commands to the hardware.
*   **`mission_manager`**: High-level mission execution and state machine.
*   **`camp`** (External): The CCOM Autonomous Mission Planner (UI).

For what project11 can do across all its repositories, and which package does it, see the
[capability index](./docs/capability_index.md).

## Getting Started
This repository is typically part of a layered workspace setup.

### Quick Build
```bash
colcon build --symlink-install
```

### Workspace Integration

This repository works standalone — clone it, build with `colcon`, and run. It can
also be used with the
[ros2_agent_workspace](https://github.com/rolker/ros2_agent_workspace), which
provides layered workspace management, CI tooling, and AI-agent support. The
`config/` directory contains `.repos` files that the workspace uses to pull in
dependencies across seven layers (underlay, core, platforms, site, sensors, simulation, ui).
See the workspace repo for setup instructions.

`project11.manifest.yaml` (branch `rolling`) is the source of pins for setting up a
system:
`repos-manifest init https://github.com/rolker/unh_marine_autonomy.git --manifest-ref rolling
--manifest-path project11.manifest.yaml --role <role> --distro <distro>` (for example
`--role developer --distro jazzy`). `repos-manifest` is in
[rolker/agent_workspace](https://github.com/rolker/agent_workspace) (`tools/repos-manifest`).
CI (`ros-base-docker.yml`, which imports `underlay.repos` and `core.repos`) and the
bootstrap consumers (`setup_layers.sh`, `manifest_fallback.sh`, the agent_workspace
adapter) still read the `config/repos/*.repos` files; they are not kept in step with the
manifest.

### Community & Contributing
Contributions from the marine robotics community are welcome.
- **Issues**: Please use GitHub Issues for bug reports and feature requests.
- **Pull Requests**: The project follows a standard PR workflow.
