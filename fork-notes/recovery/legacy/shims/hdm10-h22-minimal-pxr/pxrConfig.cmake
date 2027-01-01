set(pxr_FOUND TRUE)
set(PXR_VERSION "2605")
set(PXR_INCLUDE_DIRS "$ENV{PXR_INCLUDE_PREFIX}")

foreach(_pxr_target hd hdsi usdImaging)
    if(NOT TARGET ${_pxr_target})
        add_library(${_pxr_target} SHARED IMPORTED)
        set_target_properties(${_pxr_target} PROPERTIES
            IMPORTED_LOCATION "$ENV{PXR_LIB_PREFIX}/libpxr_${_pxr_target}.dylib"
            INTERFACE_INCLUDE_DIRECTORIES "$ENV{PXR_INCLUDE_PREFIX}"
        )
    endif()
endforeach()
