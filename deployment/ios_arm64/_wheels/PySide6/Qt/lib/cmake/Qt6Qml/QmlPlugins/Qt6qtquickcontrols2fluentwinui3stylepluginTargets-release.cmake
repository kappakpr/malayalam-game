#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "Qt6::qtquickcontrols2fluentwinui3styleplugin" for configuration "Release"
set_property(TARGET Qt6::qtquickcontrols2fluentwinui3styleplugin APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::qtquickcontrols2fluentwinui3styleplugin PROPERTIES
  IMPORTED_LINK_INTERFACE_LANGUAGES_RELEASE "CXX"
  IMPORTED_LOCATION_RELEASE "${_IMPORT_PREFIX}/qml/QtQuick/Controls/FluentWinUI3/libqtquickcontrols2fluentwinui3styleplugin.a"
  )

list(APPEND _cmake_import_check_targets Qt6::qtquickcontrols2fluentwinui3styleplugin )
list(APPEND _cmake_import_check_files_for_Qt6::qtquickcontrols2fluentwinui3styleplugin "${_IMPORT_PREFIX}/qml/QtQuick/Controls/FluentWinUI3/libqtquickcontrols2fluentwinui3styleplugin.a" )

# Import target "Qt6::qtquickcontrols2fluentwinui3styleplugin_init" for configuration "Release"
set_property(TARGET Qt6::qtquickcontrols2fluentwinui3styleplugin_init APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::qtquickcontrols2fluentwinui3styleplugin_init PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/qml/QtQuick/Controls/FluentWinUI3/objects-Release/qtquickcontrols2fluentwinui3styleplugin_init/qtquickcontrols2fluentwinui3styleplugin_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::qtquickcontrols2fluentwinui3styleplugin_init )
list(APPEND _cmake_import_check_files_for_Qt6::qtquickcontrols2fluentwinui3styleplugin_init "${_IMPORT_PREFIX}/qml/QtQuick/Controls/FluentWinUI3/objects-Release/qtquickcontrols2fluentwinui3styleplugin_init/qtquickcontrols2fluentwinui3styleplugin_init.cpp.o" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
