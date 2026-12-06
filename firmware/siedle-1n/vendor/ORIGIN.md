The local VoIP endpoint derives from n-IA-hane/esphome-voip-stack commit
7722bcf45765ab55e35307846c1b26e2c4ec413e. The upstream license and notices
are adjacent. This door station reserves call origination for the entrance
controller, rejects incoming calls and transfers, and binds line access to a
specific outgoing dialog. The network policy must permit SIP and RTP only
between the station and its local Home Assistant bridge in both directions.

The two MIT-licensed ESPHome components esp_audio_stack and esp_aec originate from n-IA-hane/esphome-audio-stack at 3787f502d19cfd181df92fee2a920857ef71abcf. The microphone uses the ESPHome 2026.11 native AudioCapture publishing API. License and notices are under licenses/.
