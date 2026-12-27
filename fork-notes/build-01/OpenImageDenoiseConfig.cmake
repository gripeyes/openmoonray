# Use the same OIDN and CPU device library as the Houdini host.
set(_oidn_sdk "$ENV{HOUDINI_INSTALL_DIR}/Frameworks/Houdini.framework/Versions/Current")
set(_oidn_lib "${_oidn_sdk}/Libraries/libOpenImageDenoise.2.3.3.dylib")
set(_oidn_include "${_oidn_sdk}/Resources/toolkit/include")
if(NOT EXISTS "${_oidn_lib}" OR NOT EXISTS "${_oidn_include}/OpenImageDenoise/oidn.h")
    message(FATAL_ERROR "The Houdini SDK is missing OpenImageDenoise 2.3.3")
endif()
if(NOT TARGET OpenImageDenoise)
    add_library(OpenImageDenoise SHARED IMPORTED)
    set_target_properties(OpenImageDenoise PROPERTIES
        IMPORTED_LOCATION "${_oidn_lib}"
        INTERFACE_INCLUDE_DIRECTORIES "${_oidn_include}")
endif()
set(OpenImageDenoise_VERSION 2.3.3)
unset(_oidn_sdk)
unset(_oidn_lib)
unset(_oidn_include)
