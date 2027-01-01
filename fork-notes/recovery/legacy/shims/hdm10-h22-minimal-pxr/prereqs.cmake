find_package(OpenColorIO REQUIRED)
if(NOT TARGET Metal::Metal)
    add_library(Metal::Metal INTERFACE IMPORTED)
    set_target_properties(Metal::Metal PROPERTIES
        INTERFACE_LINK_LIBRARIES "-framework Metal;-framework Foundation"
    )
endif()
