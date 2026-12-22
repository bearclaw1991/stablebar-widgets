# StableBar widgets

[Store index](https://raw.githubusercontent.com/bearclaw1991/stablebar-widgets/main/dist/index.json) · [Add to StableBar](stablebar://add-source?name=StableBar%20Widgets&id=bearclaw-widgets&url=https%3A%2F%2Fraw.githubusercontent.com%2Fbearclaw1991%2Fstablebar-widgets%2Fmain%2Fdist%2Findex.json)

Eight packages for [StableBar](https://github.com/stablebox/StableBar) 0.23.0 on macOS.
The Store index is [dist/index.json](dist/index.json). Use the raw HTTPS URL for that file on the main branch in Settings → Store → Sources. Review commands before adding a widget. To try one locally, choose **Open a folder** and select its directory under packages.

Script packages use /usr/bin/python3 from the Apple Command Line Tools. Clipboard History uses macOS JavaScript for Automation. The two command-free widgets use StableBar's built-in providers.

| Package | Operation |
|---|---|
| Live Lyrics | Click for nearby lines. Follows Control Center playback, including Music, Spotify and browsers that publish track and timing data. Pausing hides the widget. Missing metadata shows the title. |
| Now Playing Plus | Artwork and title/artist in the bar. Open for progress, previous, play/pause and next. Artwork and controls depend on the player. |
| Tailscale | Requires the Tailscale app or CLI. Open for backend state, local IP and up to 80 online peers. Online means visible online in the tailnet, even without direct traffic. |
| Network Monitor | Native aggregate download and upload rates on active Wi-Fi and Ethernet interfaces. Open for interface names. |
| Unraid Monitor | Array state, disk status and error counts every minute. Set the HTTPS base URL and an API key with array read access. |
| Docker Monitor | Choose Unraid with Docker read access or Local for the Docker CLI's selected context. Shows running/total and up to 100 containers with non-running entries first. |
| Home Assistant | Set an HTTPS base URL, long-lived access token and comma-separated entity IDs (up to 20). First state appears in the bar. Click a Toggle row to immediately toggle a light, switch or fan. Reads the states endpoint every 30 seconds. |
| Clipboard History | Copies made after startup only. Click a numbered row to restore text to the clipboard. The newest item is first. Pause clears history until resumed or the provider restarts. |

## Privacy and compatibility

Enter credentials under each package in Store and use **Save credentials**. StableBar uses the login Keychain. Use trusted HTTPS endpoints without /graphql or /api suffixes. Requests reject redirects and require a trusted certificate. Keep local settings and tokens out of the repository. Only install packages you trust, since commands run as your account.

Live Lyrics invokes the installed app's own now-playing.pl and library. This is an internal interface and may change. A track's title and artist go to [LRCLIB](https://lrclib.net/docs) when a lookup is needed, including non-music media with qualifying metadata. Duration matching happens locally within four seconds. Results are cached under STABLEBAR_STATE_DIR/live-lyrics (150 files maximum in normal operation, 30-day refresh, one hour for misses). No lyrics or artwork are distributed here.

Clipboard History holds up to ten plain-text items of at most 512 characters for five minutes in process memory. The menu receives lengths and opaque identifiers. The action file contains only an ID or command. Password-manager, pasteboard-marker and pattern filters are best effort. Unmarked secrets can still be captured. Pause before copying sensitive data. Clearing history leaves the system clipboard unchanged.

## Testing and releases

Run from the repository root with Python 3.9+ and jsonschema installed. The schema checkout used for validation is pinned in the workflow.

    python3 -B validate.py /path/to/StableBar
    python3 -B -m unittest discover tests
    /usr/bin/python3 tests/clipboard.py
    /usr/bin/python3 tests/install.py

The last two tests require a Mac. They use a private pasteboard and temporary package inventory. The install test selects a synthetic older version and then switches to the packaged version. It does not contact a hosted source.

Bump the version of every changed package, then run

    /Applications/StableBar.app/Contents/MacOS/StableBar --build-source packages dist --previous dist/index.json

Keep old archives immutable. Commit new archives, index and package edits together after validation. CI checks both official JSON schemas, archive checksums and contents, service fixtures, lyrics logic and clipboard handling.

## Credits

Original package code. The [StableBar package guide](https://github.com/stablebox/StableBar/blob/main/docs/packages.md), [native provider reference](https://github.com/stablebox/StableBar/blob/main/docs/providers.md) and [official package collection](https://github.com/stablebox/stablebar-packages) informed the layouts, media commands and CLI integration. StableBar and its package collection are MIT licensed. See [upstream notices](NOTICE.md). Server integrations follow the [Unraid API schema](https://github.com/unraid/api/blob/main/api/generated-schema.graphql) and [Home Assistant REST API](https://developers.home-assistant.io/docs/api/rest/).
