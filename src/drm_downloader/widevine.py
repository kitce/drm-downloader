"""Acquire Widevine content keys from a license server using pywidevine."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import requests
from pywidevine.cdm import Cdm
from pywidevine.device import Device
from pywidevine.pssh import PSSH


@dataclass
class ContentKey:
    kid: str  # 32-char hex
    key: str  # 32-char hex


def get_content_keys(
    pssh_list: List[str],
    license_url: str,
    device_path: Path,
    headers: Optional[Dict[str, str]] = None,
) -> List[ContentKey]:
    """Request a license for each PSSH and return the de-duplicated content keys."""
    device = Device.load(str(device_path))
    cdm = Cdm.from_device(device)

    keys_by_kid: Dict[str, str] = {}

    for pssh_b64 in pssh_list:
        session_id = cdm.open()
        try:
            pssh = PSSH(pssh_b64)
            challenge = cdm.get_license_challenge(session_id, pssh)

            resp = requests.post(license_url, data=challenge, headers=headers, timeout=30.0)
            resp.raise_for_status()

            cdm.parse_license(session_id, resp.content)

            for key in cdm.get_keys(session_id):
                if key.type != "CONTENT":
                    continue
                keys_by_kid[key.kid.hex] = key.key.hex()
        finally:
            cdm.close(session_id)

    if not keys_by_kid:
        raise RuntimeError("No content keys were returned by the license server")

    return [ContentKey(kid=kid, key=key) for kid, key in keys_by_kid.items()]
