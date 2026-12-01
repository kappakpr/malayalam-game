#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "Qt6::QAppleNetworkInformationPlugin" for configuration "Release"
set_property(TARGET Qt6::QAppleNetworkInformationPlugin APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::QAppleNetworkInformationPlugin PROPERTIES
  IMPORTED_LINK_INTERFACE_LANGUAGES_RELEASE "CXX;OBJCXX"
  IMPORTED_LOCATION_RELEASE "${_IMPORT_PREFIX}/plugins/networkinformation/libqapplenetworkinformation.a"
  )

list(APPEND _cmake_import_check_targets Qt6::QAppleNetworkInformationPlugin )
list(APPEND _cmake_import_check_files_for_Qt6::QAppleNetworkInformationPlugin "${_IMPORT_PREFIX}/plugins/networkinformation/libqapplenetworkinformation.a" )

# Import target "Qt6::QAppleNetworkInformationPlugin_init" for configuration "Release"
set_property(TARGET Qt6::QAppleNetworkInformationPlugin_init APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::QAppleNetworkInformationPlugin_init PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/plugins/networkinformation/objects-Release/QAppleNetworkInformationPlugin_init/QAppleNetworkInformationPlugin_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::QAppleNetworkInformationPlugin_init )
list(APPEND _cmake_import_check_files_for_Qt6::QAppleNetworkInformationPlugin_init "${_IMPORT_PREFIX}/plugins/networkinformation/objects-Release/QAppleNetworkInformationPlugin_init/QAppleNetworkInformationPlugin_init.cpp.o" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
