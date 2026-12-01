#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "Qt6::QQmlProfilerServiceFactoryPlugin" for configuration "Release"
set_property(TARGET Qt6::QQmlProfilerServiceFactoryPlugin APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::QQmlProfilerServiceFactoryPlugin PROPERTIES
  IMPORTED_LINK_INTERFACE_LANGUAGES_RELEASE "CXX"
  IMPORTED_LOCATION_RELEASE "${_IMPORT_PREFIX}/plugins/qmltooling/libqmldbg_profiler.a"
  )

list(APPEND _cmake_import_check_targets Qt6::QQmlProfilerServiceFactoryPlugin )
list(APPEND _cmake_import_check_files_for_Qt6::QQmlProfilerServiceFactoryPlugin "${_IMPORT_PREFIX}/plugins/qmltooling/libqmldbg_profiler.a" )

# Import target "Qt6::QQmlProfilerServiceFactoryPlugin_init" for configuration "Release"
set_property(TARGET Qt6::QQmlProfilerServiceFactoryPlugin_init APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::QQmlProfilerServiceFactoryPlugin_init PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/plugins/qmltooling/objects-Release/QQmlProfilerServiceFactoryPlugin_init/QQmlProfilerServiceFactoryPlugin_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::QQmlProfilerServiceFactoryPlugin_init )
list(APPEND _cmake_import_check_files_for_Qt6::QQmlProfilerServiceFactoryPlugin_init "${_IMPORT_PREFIX}/plugins/qmltooling/objects-Release/QQmlProfilerServiceFactoryPlugin_init/QQmlProfilerServiceFactoryPlugin_init.cpp.o" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
