# {{cmake.main}}
{{=cmake_antes}}idf_component_register(SRCS app_main.cpp red.cpp{{=fuentes}}
                       INCLUDE_DIRS .
                       REQUIRES esp_timer esp_psram esp_driver_uart esp_driver_usb_serial_jtag{{=requiere}})

# {{cmake.modelo}}
{{=cmake_modelo}}
