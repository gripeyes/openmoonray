# B002: see building/MAINTAINERS.md#b002 (SDK layout/version validation).
# B007: see building/MAINTAINERS.md#b007 (minimum supported USD).

function(_moonray_houdini_require_sdk_file path)
    if(NOT EXISTS "${path}")
        message(FATAL_ERROR "Houdini SDK file not found: ${path}")
    endif()
endfunction()

function(
    _moonray_houdini_validate_sdk usd_include library_dir python_include python_library interpreter
    suffix
)
    foreach(
        path
        "${usd_include}/pxr/pxr.h"
        "${library_dir}/libpxr_ar${suffix}"
        "${library_dir}/libpxr_usd${suffix}"
        "${library_dir}/libpxr_sdr${suffix}"
        "${library_dir}/libpxr_hd${suffix}"
        "${library_dir}/libpxr_usdImaging${suffix}"
        "${python_include}/Python.h"
        "${python_include}/pyconfig.h"
        "${python_library}"
        "${interpreter}"
    )
        _moonray_houdini_require_sdk_file("${path}")
    endforeach()
endfunction()

# B002/B040: SDK checks must not initialize Houdini or check out a license.
function(_moonray_houdini_read_versions sdk_root)
    set(config "${sdk_root}/toolkit/cmake/HoudiniConfig.cmake")
    _moonray_houdini_require_sdk_file("${config}")
    file(READ "${config}" config_text)

    string(REPLACE "." "\\." version_regex "${MOONRAY_HOUDINI_VERSION}")
    if(NOT config_text MATCHES "VERSION=\"${version_regex}\\.[0-9]+\"")
        message(FATAL_ERROR "Expected Houdini ${MOONRAY_HOUDINI_VERSION} metadata in ${config}")
    endif()
    if(CMAKE_SYSTEM_NAME STREQUAL "Linux" AND NOT config_text MATCHES "_GLIBCXX_USE_CXX11_ABI=1")
        message(FATAL_ERROR "Expected Houdini's Linux SDK to use _GLIBCXX_USE_CXX11_ABI=1")
    endif()

    file(READ "${sdk_root}/toolkit/include/pxr/pxr.h" header)
    foreach(component MAJOR MINOR PATCH)
        if(NOT header MATCHES "#define[ \t]+PXR_${component}_VERSION[ \t]+([0-9]+)")
            message(FATAL_ERROR "Missing PXR_${component}_VERSION in Houdini's pxr.h")
        endif()

        set(${component} "${CMAKE_MATCH_1}")
        set(MOONRAY_HOUDINI_PXR_${component}_VERSION "${CMAKE_MATCH_1}" PARENT_SCOPE)
    endforeach()

    set(version "${MAJOR}.${MINOR}.${PATCH}")
    if(version VERSION_LESS 0.25.5)
        message(FATAL_ERROR "Houdini USD ${version} is too old; hdMoonray requires 0.25.5")
    endif()

    math(EXPR number "${MAJOR} * 10000 + ${MINOR} * 100 + ${PATCH}")
    set(MOONRAY_HOUDINI_PXR_VERSION "${number}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_PXR_VERSION_STRING "${version}" PARENT_SCOPE)
endfunction()

function(moonray_configure_houdini_usd)
    if(NOT MOONRAY_USE_HOUDINI_USD)
        return()
    endif()

    if(NOT MOONRAY_HOUDINI_VERSION)
        message(FATAL_ERROR "Profile ${MOONRAY_PROFILE} does not support Houdini USD")
    endif()

    if(NOT HOUDINI_INSTALL_DIR OR NOT IS_DIRECTORY "${HOUDINI_INSTALL_DIR}")
        message(
            FATAL_ERROR
                "Set HOUDINI_INSTALL_DIR to a Houdini ${MOONRAY_HOUDINI_VERSION} installation to use its USD libraries"
        )
    endif()

    cmake_path(ABSOLUTE_PATH HOUDINI_INSTALL_DIR NORMALIZE OUTPUT_VARIABLE install_dir)
    # Houdini ships the Python version of its reference platform.
    string(REGEX MATCH "^[0-9]+\\.[0-9]+" python_mm "${PYTHON_VERSION}")

    if(APPLE)
        set(houdini_framework "${install_dir}/Frameworks/Houdini.framework")
        set(sdk_root "${houdini_framework}/Versions/Current/Resources")
        set(usd_include "${sdk_root}/toolkit/include")
        set(library_dir "${houdini_framework}/Libraries")

        # sysconfig may report SideFX build-machine paths; use the installed framework.
        set(python_root "${install_dir}/Frameworks/Python.framework/Versions/${python_mm}")
        set(interpreter "${python_root}/bin/python${python_mm}")
        set(python_include "${python_root}/include/python${python_mm}")
        set(python_library "${python_root}/lib/libpython${python_mm}.dylib")
        set(suffix ".dylib")
    elseif(CMAKE_SYSTEM_NAME STREQUAL "Linux")
        set(sdk_root "${install_dir}")
        set(usd_include "${install_dir}/toolkit/include")
        set(library_dir "${install_dir}/dsolib")
        set(python_include "${usd_include}/python${python_mm}")
        set(python_library "${install_dir}/python/lib/libpython${python_mm}.so")
        find_program(
            interpreter NAMES python${python_mm} python3 PATHS "${install_dir}/python/bin"
            NO_DEFAULT_PATH NO_CACHE REQUIRED
        )
        set(suffix ".so")
    else()
        message(FATAL_ERROR "Houdini SDK integration supports only macOS and Linux")
    endif()

    # Check the release first, so a wrong Houdini is reported as such.
    _moonray_houdini_read_versions("${sdk_root}")
    _moonray_houdini_validate_sdk(
        "${usd_include}" "${library_dir}" "${python_include}" "${python_library}" "${interpreter}"
        "${suffix}"
    )

    _moonray_houdini_require_sdk_file("${python_include}/patchlevel.h")
    file(READ "${python_include}/patchlevel.h" python_header)
    string(REPLACE "." "\\." python_regex "${python_mm}")
    if(NOT python_header MATCHES "#define[ \t]+PY_VERSION[ \t]+\"${python_regex}\\.")
        message(FATAL_ERROR "Expected Houdini Python ${python_mm} headers")
    endif()

    set(MOONRAY_HOUDINI_USD_INCLUDE_DIR "${usd_include}")
    set(MOONRAY_HOUDINI_LIBRARY_DIR "${library_dir}")
    set(MOONRAY_HOUDINI_PYTHON_INCLUDE_DIR "${python_include}")
    set(MOONRAY_HOUDINI_PYTHON_LIBRARY "${python_library}")
    # On macOS the library's install name is @rpath/Python, relative to this directory.
    set(MOONRAY_HOUDINI_PYTHON_RPATH "")
    if(APPLE)
        set(MOONRAY_HOUDINI_PYTHON_RPATH "${python_root}")
    endif()

    if(APPLE)
        include("${MOONRAY_BUILDING_DIR}/cmake/HoudiniTBB.cmake")
        moonray_configure_houdini_tbb("${usd_include}" "${library_dir}")
        set(MOONRAY_TBB_ROOT "${MOONRAY_TBB_ROOT}" PARENT_SCOPE)
    endif()

    set(config_dir "${MOONRAY_WORK_ROOT}/context/${MOONRAY_PROFILE}/houdini-pxr")
    file(MAKE_DIRECTORY "${config_dir}")
    configure_file(
        "${MOONRAY_BUILDING_DIR}/cmake/houdini-pxrConfig.cmake.in" "${config_dir}/pxrConfig.cmake"
        @ONLY
    )

    set(HOUDINI_INSTALL_DIR "${install_dir}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_USD_INCLUDE_DIR "${usd_include}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_LIBRARY_DIR "${library_dir}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_PYTHON_INCLUDE_DIR "${python_include}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_PYTHON_LIBRARY "${python_library}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_PYTHON_EXECUTABLE "${interpreter}" PARENT_SCOPE)
    set(MOONRAY_HOUDINI_PXR_CONFIG_DIR "${config_dir}" PARENT_SCOPE)
endfunction()
