//
// SPDX-FileCopyrightText: Paranoid Android
// SPDX-License-Identifier: Apache-2.0
//

#include <dlfcn.h>
#include <string.h>
#include <sys/system_properties.h>

// The ArcSoft libraries fail when a spoofing module changes the phone's model or
// manufacturer, which crashes the camera HAL. Always give them the real values.
extern "C" int __system_property_get(const char* name, char* value) {
    static const auto real = reinterpret_cast<int (*)(const char*, char*)>(
            dlsym(RTLD_NEXT, "__system_property_get"));
    if (!strcmp(name, "ro.product.model")) {
        name = "ro.product.vendor.model";
    } else if (!strcmp(name, "ro.product.manufacturer")) {
        name = "ro.product.vendor.manufacturer";
    }
    return real(name, value);
}
