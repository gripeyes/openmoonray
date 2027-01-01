# Minimal imported-target config for the USD SDK bundled with Houdini.
# B002: see building/MAINTAINERS.md#b002 (Python usage and recovered link graph).

set(PXR_MAJOR_VERSION 0)
set(PXR_MINOR_VERSION 26)
set(PXR_PATCH_VERSION 5)
set(PXR_VERSION 2605)
set(pxr_VERSION "0.26.5")
set(PXR_INCLUDE_DIRS "/Applications/Houdini/Houdini22.0.508/Frameworks/Houdini.framework/Versions/Current/Resources/toolkit/include")

# USD's public headers use Python, even in consumers that do not call its Python API.
set(Python_INCLUDE_DIR "/Applications/Houdini/Houdini22.0.508/Frameworks/Python.framework/Versions/3.13/include/python3.13")
set(Python_LIBRARY "/Applications/Houdini/Houdini22.0.508/Frameworks/Python.framework/Versions/3.13/lib/libpython3.13.dylib")
find_package(Python REQUIRED COMPONENTS Development)

if(APPLE)
    set(_houdini_library_suffix ".dylib")
    find_program(_houdini_inspector otool REQUIRED)
    set(_houdini_inspector_args -L)
else()
    # B040: recover ELF dependency edges without executing SDK libraries.
    set(_houdini_library_suffix ".so")
    find_program(_houdini_inspector readelf REQUIRED)
    set(_houdini_inspector_args -d)
endif()
file(GLOB _houdini_pxr_libraries "/Applications/Houdini/Houdini22.0.508/Frameworks/Houdini.framework/Libraries/libpxr_*${_houdini_library_suffix}")
if(NOT _houdini_pxr_libraries)
    message(FATAL_ERROR "No USD libraries found in /Applications/Houdini/Houdini22.0.508/Frameworks/Houdini.framework/Libraries")
endif()

set(PXR_LIBRARIES)
foreach(_houdini_pxr_library IN LISTS _houdini_pxr_libraries)
    get_filename_component(_houdini_pxr_name "${_houdini_pxr_library}" NAME)
    string(
        REGEX REPLACE "^libpxr_(.*)\\.(dylib|so)$" "\\1" _houdini_pxr_target "${_houdini_pxr_name}"
    )
    if(NOT TARGET "${_houdini_pxr_target}")
        add_library("${_houdini_pxr_target}" SHARED IMPORTED GLOBAL)
        set_target_properties(
            "${_houdini_pxr_target}"
            PROPERTIES
                IMPORTED_LOCATION "${_houdini_pxr_library}" INTERFACE_INCLUDE_DIRECTORIES
                                                            "${PXR_INCLUDE_DIRS}"
                INTERFACE_LINK_LIBRARIES Python::Python
        )
    endif()
    # Every USD library brings in Houdini's Python framework, whose install name is
    # @rpath/Python. Library-directory rpaths do not cover it, so record its location.
    if(APPLE AND NOT "/Applications/Houdini/Houdini22.0.508/Frameworks/Python.framework/Versions/3.13" STREQUAL "")
        set_property(
            TARGET "${_houdini_pxr_target}"
            PROPERTY INTERFACE_LINK_OPTIONS "LINKER:-rpath,/Applications/Houdini/Houdini22.0.508/Frameworks/Python.framework/Versions/3.13"
        )
    endif()
    list(APPEND PXR_LIBRARIES "${_houdini_pxr_target}")
endforeach()

# Houdini supplies no USD CMake dependency graph. Recover it from SDK libraries so
# consumers link the USD libraries referenced by their public headers.
foreach(_houdini_pxr_target IN LISTS PXR_LIBRARIES)
    get_target_property(_houdini_pxr_library "${_houdini_pxr_target}" IMPORTED_LOCATION)
    execute_process(
        COMMAND "${_houdini_inspector}" ${_houdini_inspector_args} "${_houdini_pxr_library}"
        RESULT_VARIABLE _houdini_inspect_result OUTPUT_VARIABLE _houdini_inspect_output
        ERROR_VARIABLE _houdini_inspect_error
    )
    if(NOT _houdini_inspect_result EQUAL 0)
        message(
            FATAL_ERROR
                "Could not inspect USD library ${_houdini_pxr_library}:\n${_houdini_inspect_error}"
        )
    endif()
    string(
        REGEX MATCHALL "libpxr_[A-Za-z0-9_]+\\.(dylib|so)" _houdini_pxr_dependencies
              "${_houdini_inspect_output}"
    )
    list(REMOVE_DUPLICATES _houdini_pxr_dependencies)
    foreach(_houdini_pxr_dependency IN LISTS _houdini_pxr_dependencies)
        string(
            REGEX REPLACE "^libpxr_(.*)\\.(dylib|so)$" "\\1" _houdini_pxr_dependency
                          "${_houdini_pxr_dependency}"
        )
        if(_houdini_pxr_dependency STREQUAL _houdini_pxr_target)
            continue()
        endif()
        if(NOT TARGET "${_houdini_pxr_dependency}")
            message(
                FATAL_ERROR
                    "Houdini USD library '${_houdini_pxr_target}' requires missing library '${_houdini_pxr_dependency}'"
            )
        endif()
        set_property(
            TARGET "${_houdini_pxr_target}" APPEND PROPERTY INTERFACE_LINK_LIBRARIES
                                                            "${_houdini_pxr_dependency}"
        )
    endforeach()
endforeach()

set(_houdini_required_targets usd hd usdImaging ar sdr)
# USD 26 merged ndr into sdr.
if(PXR_VERSION LESS 2603)
    list(APPEND _houdini_required_targets ndr)
endif()
foreach(_required_target IN LISTS _houdini_required_targets)
    if(NOT TARGET "${_required_target}")
        message(FATAL_ERROR "Houdini USD is missing required library target '${_required_target}'")
    endif()
endforeach()
