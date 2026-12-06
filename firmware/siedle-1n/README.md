# Local Siedle voice endpoint

Target: ESP32-S3-MINI-1-N4R2, ES8311 at 0x19, external 3.3 V ±2% supply.
Core and audio reference branches require different wiring. Use the Siedle
assembly and the contact harness documented in engineering/SIEDLE.md.

## Build

Use ESPHome 2026.11.2. Create secrets.yaml next to doorman.yaml with the four
keys wifi_ssid, wifi_password, api_encryption_key (32 random bytes, base64),
and voip_target (the exact local HA browser-phone routing name). Supply a
unique key and credentials for each device. Use engineering/check-voice.sh
for a clean test build. For a personal build, copy dependencies.lock into
.esphome/build/doorman-siedle/dependencies.lock before running esphome compile
doorman.yaml from this directory. The private factory and OTA binaries are in
.esphome/build/doorman-siedle/build. A binary embeds its provisioning secrets.

The 4 MiB target has two 1.75 MiB application slots. The IDF component file
records package revisions and content hashes. CI compiles with temporary keys,
tests the C++ controller and publishes sizes and run-specific digests. The audio
and AEC sources are commit-pinned. The VoIP component in vendor derives from
7722bcf45765ab55e35307846c1b26e2c4ec413e and enforces the station's dialog policy.

## Home Assistant and phone

Install the local VoIP Stack Home Assistant integration from
n-IA-hane/ha-voip-stack at revision 270cbb92f223831bb785c3173248b9fb8d32a5b7.
Pair the ESPHome device using its Noise key. Configure a local browser phone,
select its routing name as voip_target, and verify that the integration provides
the HA peer and roster to the ESP. Use the local HTTPS dashboard with microphone
permission on desktop or inside the mobile companion app. Test the specific
mobile browser in the foreground. Background ringing and locked-phone handling
need separate platform testing.

Entrance and floor calls have independent supervised inputs. Answer entrance
starts an outgoing call up to 25 seconds after a fresh entrance-contact edge.
Answer the browser phone. The firmware checks its generated dialog ID,
destination, running audio stack, codec identity, and contact supervision before
connecting the hook and unmuting either audio direction. Open entrance issues
one 300 ms request per session. A floor call grants no door-release authority.
End call mutes both directions and drops both controls. Sessions expire after
120 seconds. Incoming calls and transfers are rejected by the local component.
A hardware pulse limiter and galvanic isolation must be verified before field use.

The native API and OTA use Noise encryption. The ESP voice leg uses local SIP
and RTP. The selected HA roster entry determines actual signaling transport.
Use a dedicated local segment with bidirectional firewall rules restricting SIP
and RTP to the authorized HA bridge. HA terminates the browser's secure media
session. No external signaling server or audio recording is configured.

The external libraries retain their own licenses. Review Espressif model and
binary terms before distributing a compiled image. CI artifacts contain build
evidence. The source and project-local changes retain their respective licenses.
