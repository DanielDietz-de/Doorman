# Engineering bootstrap
The preserved upstream branches are reference-only. Work from engineering/siedle-1n. Inherited upstream deployment/nightly/stale workflows were removed from this branch to prevent unintended releases and third-party deployments.

Toolchain baseline: Debian 13, KiCad 9.0.2 (including standard libraries), ngspice 44.2, FreeCAD 1.0, OpenSCAD 2021.01, gerbv 2.10, KiKit 1.8.1, ESPHome 2026.11.2, PlatformIO 6.2.0, esptool 5.6.0. Use Python virtual environments and lock dependencies for subsequent builds. Native ESP-IDF toolchain is installed by ESPHome for the ESP32-S3 target.

Run `engineering/check-hardware.sh /absolute/path/to/evidence` to execute both boards' strict ERC/DRC with schematic parity. The original designs contain unresolved findings; CI must remain red until fixed or justified under explicit review. These reports do not certify manufacturing readiness. Keep evidence outside the checkout. The local ESPHome baseline configuration is firmware/configurations/doorman-s3-rev2-audio.ha.standard.local.yaml; use only dummy credentials for non-deployable build tests.
