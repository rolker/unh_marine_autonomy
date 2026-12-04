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
  ament_add_pytest_test(test_lifecycle_check test/test_lifecycle_check.py
    TIMEOUT 60
  )
  add_launch_test(test/test_mission_command_flow.py)
  add_launch_test(test/test_mission_navigation_flow.py)
  add_launch_test(test/test_mission_navigation_failure.py)
  add_launch_test(test/test_mission_navigation_rejection.py)
  add_launch_test(test/test_mission_navigation_override.py)
endif()

ament_package()
