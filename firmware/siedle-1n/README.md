# Local Siedle firmware and commissioning

Target: ESP32-S3-MINI-1-N4R2 with 4 MiB flash, quad PSRAM, the ES8311 at 0x19 and the Siedle adapter. The raw TCS bus profiles use different wiring. See the [interface and harness](../../engineering/SIEDLE.md).

## Prepare the private factory image

The public factory image contains the application and a blank station-configuration sector. Wi-Fi starts disabled. A valid configuration is required before the firmware sets both Noise keys, selects the local operator route and enables the station radio. An unconfigured station can be recovered over USB. ESPHome recovery mode also keeps Wi-Fi disabled on a configured station. Restore a verified personalized factory image over USB with the field harness disconnected. Voice and door controls require an identified codec, a seated handset and healthy supervised inputs. The build-time Noise key is replaced before the radio starts.

On a trusted local machine with Python 3 and PyYAML, create a private YAML file with these four fields. Use an exact unpadded contact name of 1–64 UTF-8 bytes without pipes, commas, semicolons or ASCII control characters. Use a fresh 32-byte random key in base64 for each device. The public release SHA-256 manifest covers the blank factory and OTA images. The personalizer reports a separate digest for the private image.

```yaml
wifi_ssid: "<local SSID>"
wifi_password: "<local WPA password>"
api_encryption_key: "<per-device base64 key>"
voip_target: "<exact local HA softphone route>"
```

```sh
python3 provision.py firmware.factory.bin unit.yaml station-private.factory.bin
```

The command creates a new 4 MiB file with mode 0600. It verifies the partition-table digest, both slot boundaries, S3 chip ID, segment checksums and SHA-256 digests of the bootloader and the complete first application. The unit data ends in a CRC32 to detect corruption. The private file contains the supplied Wi-Fi password and Noise key in readable flash form. Keep it with the unit's private credentials. An authorized first flash writes the personalized merged image at offset 0. For an update of this layout, use the public OTA binary with the unit's Noise key. OTA updates replace one application slot and preserve the separate settings sector. Migrating an older partition layout requires a private factory image and USB. Disconnect the field harness during that operation.

## Build and verification

Run `bash engineering/check-voice.sh /absolute/path/to/output` from the repository. ESPHome 2026.11.2, ESP-IDF 5.5.6 and the locked managed components build the firmware. All ESPHome audio, echo and VoIP component source files come from the checkout. The script runs the controller tests, verifies personalized bytes with the firmware's own C++ decoder, and exports blank factory/OTA binaries and digests. It discards its temporary private test image. Build timestamps and the unused initial Noise key can vary between builds. Published checksums identify one specific build.

## Home Assistant, dashboard and phone

Use the home-assistant ZIP and its INSTALL.md for the pinned integration and browser card. The local VoIP Stack Home Assistant integration comes from `n-IA-hane/esphome-intercom` at revision `270cbb92f223831bb785c3173248b9fb8d32a5b7`. Pair the ESPHome device using the configured per-unit Noise key. Register a local browser phone, use its exact routing name as `voip_target`, and verify that the bridge provides the ESP endpoint and roster. Disable forwarding, groups, trunks and voicemail on this route. The PBX can bridge internally while retaining a SIP dialog identity.

Import [home-assistant/dashboard.yaml](home-assistant/dashboard.yaml) as a dedicated dashboard. Select the local softphone device in the VoIP card editor and adjust entity IDs if HA kept earlier names. On an entrance ring press **Annehmen**, then answer the ringing softphone and grant microphone access. **Haustür öffnen** requests confirmation and permits one pulse in the authorized active session. **Auflegen** mutes both directions and drops control. Use a local HTTPS origin on desktop or in the mobile Companion app. Test foreground, background and locked-phone behavior separately.

The supervised entrance edge is valid for 25 s. A floor call grants no release permission. Firmware checks dialog identity, destination, duplex media formats, running audio and actual codec ID before connecting the hook. Opening also needs successful TX and RX within two seconds. A session expires after 120 s. Lifting the handset directly interrupts relay power. GPIO11 senses the physical interlock and GPIO9 independently enables remote operation. A missing sense cable pulls low at the core.

The native API and OTA use Noise encryption. The ESP voice leg uses local SIP and RTP. Restrict voice traffic on a dedicated local segment to the authorized Home Assistant bridge. HA terminates the browser's secure media session. WAN-independent operation, latency, microphone permissions and audio quality are physical/integration acceptance items. Vendor licenses and origin records are under `vendor/`.

## B0.1 bench profile

Use the firmware pair from the donor_bench ZIP with the B0.1 harness. The regular firmware ZIP targets the dry-contact S0.1 configuration. The same per-unit USB provisioning procedure applies. The two images expose different GPIO assignments for the optional hardware. [Bench wiring and calibration](../../engineering/BENCH.md)
