# DRM Downloader

Python CLI that reads a DASH MPD, obtains Widevine content keys from a license server using a supplied device provision, then delegates the download to `dash-mpd-cli`.

Use only with content and Widevine credentials you own or are explicitly authorized to access. This project does not provide Widevine device provisions or license-server access. Laws and service terms may prohibit DRM circumvention or downloading.

## Requirements

- Python 3.9 or newer
- `dash-mpd-cli` installed and available on `PATH`, or its path supplied with `--dash-mpd-cli-path`
- A valid Widevine device provision (`.wvd`) authorized for the target license server
- A license-server URL and any required request headers
- A decryption application supported by `dash-mpd-cli`, such as `mp4decrypt` or `shaka-packager`

Install `dash-mpd-cli` and its dependencies using its official installation instructions. For example, on macOS with Homebrew:

```sh
brew install dash-mpd-cli
```

## Install

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -e .
```

The installed command is `drm-downloader`.

## Usage

```sh
drm-downloader <mpd-url> \
  [--mpd-header 'Name: Value'] \
  --license-url <widevine-license-url> \
  [--license-header 'Name: Value'] \
  [--pssh <base64-pssh>] \
  [dash-mpd-cli options] \
  --device <path-to-device.wvd> \
  [--output <path>]
```

| Argument | Required | Description |
| --- | --- | --- |
| `<mpd-url>` | Yes | DASH manifest URL. |
| `--mpd-header 'Name: Value'` | No | Add an HTTP header to the wrapper's MPD request. Repeatable; not sent to media requests. |
| `--license-url URL` | Yes | Widevine license-server URL. |
| `--license-header 'Name: Value'` | No | Add a license-request header. Repeatable. |
| `--pssh BASE64` | No | Supply a Widevine PSSH instead of reading it from the MPD. Repeatable. |
| `--device PATH` | Yes | Path to an authorized Widevine device provision (`.wvd`). |
| `--dash-mpd-cli-path PATH` | No | Path to the `dash-mpd-cli` executable. Defaults to `dash-mpd-cli` on `PATH`. |
| `--output PATH` (`-o PATH`) | No | Set output file; passed through to `dash-mpd-cli`. |
| `--quality VALUE` | No | Set quality to `best`, `intermediate`, or `worst`. Defaults to `best`. |
| Other `dash-mpd-cli` options | No | Passed through unchanged. Use its `-H 'Name: Value'` option for media-request headers. |

Example:

```sh
MPD_URL='https://example.com/manifest.mpd'
LICENSE_URL='https://license.example.com/widevine'
DEVICE_WVD="$PWD/device.wvd"

.venv/bin/drm-downloader "$MPD_URL" \
  --mpd-header 'Referer: https://example.com/watch' \
  --mpd-header 'User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36' \
  --license-url "$LICENSE_URL" \
  --license-header 'Authorization: Bearer YOUR_TOKEN' \
  --device "$DEVICE_WVD" \
  --output output.mp4
```

The wrapper reads PSSH data from the MPD unless `--pssh` is supplied. It passes the MPD URL and generated `--key <KID>:<KEY>` arguments to `dash-mpd-cli` automatically.

Run `drm-downloader --help` for all wrapper options. Run `dash-mpd-cli --help` for download options.

## Sensitive data

Content keys are passed as command-line arguments and included in a command line printed to stderr. Process listings, terminal output, and captured logs may expose them. Keep logs private and avoid running this tool on shared systems.

## Disclaimer

This software is provided "as is," without warranties of any kind. To the extent permitted by law, the authors and maintainers accept no liability for its use. You are responsible for ensuring that your use complies with applicable laws and service terms, and that you have authorization to access and download the content. Use this software only if you understand its operation and potential consequences.

Redistributing copyrighted content without permission from the rights holder is strongly discouraged and may violate applicable copyright laws or service terms.
