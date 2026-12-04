"""CLI entry point: fetch Widevine keys from an MPD and delegate download to dash-mpd-cli."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

from .mpd import get_widevine_pssh_list
from .widevine import get_content_keys


def _parse_header(value: str) -> tuple[str, str]:
    if ":" not in value:
        raise argparse.ArgumentTypeError(f"invalid header {value!r}, expected 'Name: Value'")
    name, _, val = value.partition(":")
    return name.strip(), val.strip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="drm-downloader",
        description="Download Widevine-DRM-protected DASH content via dash-mpd-cli",
    )
    parser.add_argument("mpd_url", help="URL of the DASH MPD manifest")
    parser.add_argument(
        "--license-url", required=True, help="Widevine license server URL"
    )
    parser.add_argument(
        "--device",
        required=True,
        type=Path,
        help="Path to a Widevine device provision (.wvd) file",
    )
    parser.add_argument(
        "--pssh",
        action="append",
        default=None,
        help="Base64 Widevine PSSH to use instead of auto-detecting it from the MPD "
        "(can be given multiple times)",
    )
    parser.add_argument(
        "--license-header",
        action="append",
        default=[],
        type=_parse_header,
        metavar="NAME: VALUE",
        help="Extra HTTP header sent with the license request (repeatable)",
    )
    parser.add_argument(
        "--mpd-header",
        action="append",
        default=[],
        type=_parse_header,
        metavar="NAME: VALUE",
        help="Extra HTTP header sent with the MPD request (repeatable)",
    )
    parser.add_argument(
        "--dash-mpd-cli-path",
        default="dash-mpd-cli",
        help="Path to the dash-mpd-cli executable (default: look up on PATH)",
    )
    return parser


def main(argv: List[str] | None = None) -> int:
    parser = build_parser()
    args, passthrough = parser.parse_known_args(argv)

    mpd_headers: Dict[str, str] = dict(args.mpd_header)
    pssh_list = args.pssh or get_widevine_pssh_list(args.mpd_url, mpd_headers or None)
    if not pssh_list:
        print("error: no Widevine PSSH found in MPD; pass --pssh explicitly", file=sys.stderr)
        return 1

    headers: Dict[str, str] = dict(args.license_header)

    try:
        content_keys = get_content_keys(
            pssh_list, args.license_url, args.device, headers or None
        )
    except Exception as exc:  # surfaced as a clean CLI error, not a traceback
        print(f"error: failed to obtain decryption keys: {exc}", file=sys.stderr)
        return 1

    dash_mpd_cli = shutil.which(args.dash_mpd_cli_path) or args.dash_mpd_cli_path

    cmd = [dash_mpd_cli, args.mpd_url]
    for ck in content_keys:
        cmd += ["--key", f"{ck.kid}:{ck.key}"]
    if not any(arg == "--quality" or arg.startswith("--quality=") for arg in passthrough):
        cmd += ["--quality", "best"]
    cmd += passthrough

    print(f"+ {' '.join(cmd)}", file=sys.stderr)
    result = subprocess.run(cmd)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
