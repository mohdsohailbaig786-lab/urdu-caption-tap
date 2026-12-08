# Urdu Caption Tap

Release: v1.1.0

[Open the app](https://mohdsohailbaig786-lab.github.io/urdu-caption-tap/) · [Usage and render integration](docs/)

The running version is shown at the bottom of the app. The source of truth is `version.js`; bump it when shipping shell changes so the service worker refreshes its cache.

## Karaoke ASS

Export directly from the app or run `python3 tools/render-adapter/uct_to_timeline.py captions.uct.json --ass > captions.ass`. The separate burn workflow compares the browser and adapter output and checks both scripts for moving highlights in rendered frames.

MP3 and M4A use the native audio element when possible, then try Web Audio when native decoding or the initial seek fails. The fallback uses the AudioContext playback clock; this was checked with a mocked context, not on a Redmi 8. The Tap screen Options contain the signed offset in milliseconds: positive values move new marks earlier.
