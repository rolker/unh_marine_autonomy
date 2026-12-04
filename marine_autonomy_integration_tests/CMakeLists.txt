cmake_minimum_required(VERSION 3.5.1)

project(marine_autonomy_integration_tests)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

ament_python_install_package(${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  find_package(launch_testing_ament_cmake REQUIRED)
  install(PROGRAMS
    marine_autonomy_integration_tests/mock_navigator.py
    DESTINATION lib/${PROJECT_NAME}
  )
  # Each test gets its own fixed ROS_DOMAIN_ID, so that tests running at
  # the same time (ctest -j, or two builds on one machine) cannot see each
  # other's nodes. It is set for the whole test process: for launch tests
  # that includes launch_ros's own node, which runs the LifecycleTransition
  # handlers, and every launched node inherits it. The values are in 1-101
  # (valid for Fast DDS and Cyclone DDS), avoid 0 (the default), 40 (whose
  # DDS port block 17400-17649 holds rmw_zenoh router ports used on this
  # project's machines) and 60-99 (used by ben_project11's bringup
  # measurement harness).
  ament_add_pytest_test(test_lifecycle_check test/test_lifecycle_check.py
    TIMEOUT 60
    ENV ROS_DOMAIN_ID=51
  )
  add_launch_test(test/test_mission_command_flow.py
    ENV ROS_DOMAIN_ID=52)
  add_launch_test(test/test_mission_navigation_flow.py
    ENV ROS_DOMAIN_ID=53)
  add_launch_test(test/test_mission_navigation_failure.py
    ENV ROS_DOMAIN_ID=54)
  add_launch_test(test/test_mission_navigation_rejection.py
    ENV ROS_DOMAIN_ID=55)
  add_launch_test(test/test_mission_navigation_override.py
    ENV ROS_DOMAIN_ID=56)
endif()

ament_package()
