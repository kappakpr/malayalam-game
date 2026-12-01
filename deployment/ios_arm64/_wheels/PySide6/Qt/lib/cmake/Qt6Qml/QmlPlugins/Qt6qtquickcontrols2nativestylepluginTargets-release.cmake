#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "Qt6::qtquickcontrols2nativestyleplugin" for configuration "Release"
set_property(TARGET Qt6::qtquickcontrols2nativestyleplugin APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::qtquickcontrols2nativestyleplugin PROPERTIES
  IMPORTED_LINK_INTERFACE_LANGUAGES_RELEASE "CXX"
  IMPORTED_LOCATION_RELEASE "${_IMPORT_PREFIX}/qml/QtQuick/Controls/Native/libqtquickcontrols2nativestyleplugin.a"
  )

list(APPEND _cmake_import_check_targets Qt6::qtquickcontrols2nativestyleplugin )
list(APPEND _cmake_import_check_files_for_Qt6::qtquickcontrols2nativestyleplugin "${_IMPORT_PREFIX}/qml/QtQuick/Controls/Native/libqtquickcontrols2nativestyleplugin.a" )

# Import target "Qt6::qtquickcontrols2nativestyleplugin_init" for configuration "Release"
set_property(TARGET Qt6::qtquickcontrols2nativestyleplugin_init APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::qtquickcontrols2nativestyleplugin_init PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/qml/QtQuick/Controls/Native/objects-Release/qtquickcontrols2nativestyleplugin_init/qtquickcontrols2nativestyleplugin_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::qtquickcontrols2nativestyleplugin_init )
list(APPEND _cmake_import_check_files_for_Qt6::qtquickcontrols2nativestyleplugin_init "${_IMPORT_PREFIX}/qml/QtQuick/Controls/Native/objects-Release/qtquickcontrols2nativestyleplugin_init/qtquickcontrols2nativestyleplugin_init.cpp.o" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
