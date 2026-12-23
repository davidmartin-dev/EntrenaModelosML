# {{cmake.main}}
idf_build_get_property(component_targets __COMPONENT_TARGETS)
if("___idf_espressif__esp-dl" IN_LIST component_targets)
    idf_component_get_property(espdl_dir espressif__esp-dl COMPONENT_DIR)
elseif("___idf_esp-dl" IN_LIST component_targets)
    idf_component_get_property(espdl_dir esp-dl COMPONENT_DIR)
endif()
set(cmake_dir ${espdl_dir}/fbs_loader/cmake)
include(${cmake_dir}/utilities.cmake)

idf_component_register(SRCS app_main.cpp
                       INCLUDE_DIRS .
                       REQUIRES esp-dl esp_timer esp_driver_uart esp_driver_usb_serial_jtag{{=requiere}})

# {{cmake.modelo}}
target_add_aligned_binary_data(${COMPONENT_LIB} modelo/modelo.espdl BINARY)
