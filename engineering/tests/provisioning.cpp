#include "../../firmware/siedle-1n/provisioning.h"

#include <cassert>
#include <fstream>

int main(int argc, char **argv) {
  assert(argc == 2);
  std::ifstream image(argv[1], std::ios::binary);
  image.seekg(0x3ff000);
  siedle::UnitSettings unit{};
  image.read(reinterpret_cast<char *>(&unit), sizeof(unit));
  assert(image && siedle::valid_settings(unit));
  assert(std::strcmp(unit.wifi_name, "isolated-build-fixture") == 0);
  assert(std::strcmp(unit.target, "bench-phone") == 0);
  unit.target[0] ^= 1;
  assert(!siedle::valid_settings(unit));
  std::memset(&unit, 0xff, sizeof(unit));
  assert(!siedle::valid_settings(unit));
}
