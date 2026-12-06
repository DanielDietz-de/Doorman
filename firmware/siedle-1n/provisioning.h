#pragma once

#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <iterator>
#include <cstring>

#ifdef ESP_PLATFORM
#include "esp_partition.h"
#endif

namespace siedle {

struct __attribute__((packed)) UnitSettings {
  char magic[8];
  uint8_t noise_key[32];
  char wifi_name[33];
  char wifi_password[65];
  char target[97];
  uint32_t checksum;
};

static_assert(sizeof(UnitSettings) == 239);

inline uint32_t crc32(const uint8_t *bytes, size_t count) {
  uint32_t crc = 0xffffffffU;
  for (size_t i = 0; i < count; ++i) {
    crc ^= bytes[i];
    for (unsigned bit = 0; bit < 8; ++bit)
      crc = (crc >> 1) ^ ((crc & 1U) ? 0xedb88320U : 0U);
  }
  return ~crc;
}

template <size_t N> bool valid_string(const char (&value)[N], size_t minimum, size_t maximum = N - 1) {
  const auto *end = static_cast<const char *>(std::memchr(value, 0, N));
  return end != nullptr && static_cast<size_t>(end - value) >= minimum && static_cast<size_t>(end - value) <= maximum;
}

inline bool valid_target(const char (&value)[97]) {
  if (!valid_string(value, 1, 64) || std::strpbrk(value, "|,;\r\n") != nullptr) return false;
  for (const char *p = value; *p; ++p) {
    const auto c = static_cast<unsigned char>(*p);
    if (c < 32 || c == 127) return false;
  }
  return value[0] != ' ' && value[std::strlen(value) - 1] != ' ';
}

inline bool valid_settings(const UnitSettings &settings) {
  return !std::memcmp(settings.magic, "DMS3CFG1", 8) &&
         valid_string(settings.wifi_name, 1) && valid_string(settings.wifi_password, 8, 63) &&
         valid_target(settings.target) &&
         std::any_of(std::begin(settings.noise_key), std::end(settings.noise_key),
                     [](uint8_t b) { return b != 0; }) &&
         settings.checksum == crc32(reinterpret_cast<const uint8_t *>(&settings), offsetof(UnitSettings, checksum));
}

#ifdef ESP_PLATFORM
inline const UnitSettings *load_unit_settings() {
  // Native API and OTA keep a pointer to the 32 key bytes for the entire boot.
  static UnitSettings settings{};
  const auto *partition = esp_partition_find_first(ESP_PARTITION_TYPE_DATA,
      static_cast<esp_partition_subtype_t>(0x40), "door_cfg");
  if (partition == nullptr || partition->address != 0x3ff000 || partition->size != 4096 ||
      esp_partition_read(partition, 0, &settings, sizeof(settings)) != ESP_OK || !valid_settings(settings))
    return nullptr;
  return &settings;
}
#endif

}  // namespace siedle
