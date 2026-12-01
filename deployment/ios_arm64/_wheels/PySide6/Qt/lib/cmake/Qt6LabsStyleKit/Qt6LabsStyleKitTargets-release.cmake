#----------------------------------------------------------------
# Generated CMake target import file for configuration "Release".
#----------------------------------------------------------------

# Commands may need to know the format version.
set(CMAKE_IMPORT_FILE_VERSION 1)

# Import target "Qt6::LabsStyleKit" for configuration "Release"
set_property(TARGET Qt6::LabsStyleKit APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::LabsStyleKit PROPERTIES
  IMPORTED_LINK_INTERFACE_LANGUAGES_RELEASE "CXX"
  IMPORTED_LOCATION_RELEASE "${_IMPORT_PREFIX}/lib/QtLabsStyleKit.framework/QtLabsStyleKit"
  )

list(APPEND _cmake_import_check_targets Qt6::LabsStyleKit )
list(APPEND _cmake_import_check_files_for_Qt6::LabsStyleKit "${_IMPORT_PREFIX}/lib/QtLabsStyleKit.framework/QtLabsStyleKit" )

# Import target "Qt6::LabsStyleKit_resources_1" for configuration "Release"
set_property(TARGET Qt6::LabsStyleKit_resources_1 APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::LabsStyleKit_resources_1 PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/qml/Qt/labs/StyleKit/objects-Release/LabsStyleKit_resources_1/.qt/rcc/qrc_qmake_Qt_labs_StyleKit_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::LabsStyleKit_resources_1 )
list(APPEND _cmake_import_check_files_for_Qt6::LabsStyleKit_resources_1 "${_IMPORT_PREFIX}/qml/Qt/labs/StyleKit/objects-Release/LabsStyleKit_resources_1/.qt/rcc/qrc_qmake_Qt_labs_StyleKit_init.cpp.o" )

# Import target "Qt6::LabsStyleKit_resources_2" for configuration "Release"
set_property(TARGET Qt6::LabsStyleKit_resources_2 APPEND PROPERTY IMPORTED_CONFIGURATIONS RELEASE)
set_target_properties(Qt6::LabsStyleKit_resources_2 PROPERTIES
  IMPORTED_COMMON_LANGUAGE_RUNTIME_RELEASE ""
  IMPORTED_OBJECTS_RELEASE "${_IMPORT_PREFIX}/qml/Qt/labs/StyleKit/objects-Release/LabsStyleKit_resources_2/.qt/rcc/qrc_LabsStyleKit_raw_qml_0_init.cpp.o"
  )

list(APPEND _cmake_import_check_targets Qt6::LabsStyleKit_resources_2 )
list(APPEND _cmake_import_check_files_for_Qt6::LabsStyleKit_resources_2 "${_IMPORT_PREFIX}/qml/Qt/labs/StyleKit/objects-Release/LabsStyleKit_resources_2/.qt/rcc/qrc_LabsStyleKit_raw_qml_0_init.cpp.o" )

# Commands beyond this point should not need to know the version.
set(CMAKE_IMPORT_FILE_VERSION)
