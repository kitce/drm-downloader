"""Extract Widevine PSSH boxes from a DASH MPD manifest."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Optional
from xml.etree import ElementTree as ET

import requests

WIDEVINE_SYSTEM_ID = "edef8ba9-79d6-4ace-a3c8-27dcd51d21ed"


@dataclass
class MpdInfo:
    pssh_list: List[str]


def fetch_mpd(
    mpd_url: str,
    timeout: float = 20.0,
    headers: Optional[Dict[str, str]] = None,
) -> str:
    resp = requests.get(mpd_url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.text


def _strip_ns(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def extract_widevine_pssh(mpd_text: str) -> List[str]:
    """Return unique base64 Widevine PSSH payloads found in ContentProtection elements."""
    root = ET.fromstring(mpd_text)
    pssh_set: "dict[str, None]" = {}

    for elem in root.iter():
        if _strip_ns(elem.tag) != "ContentProtection":
            continue
        scheme = elem.attrib.get("schemeIdUri", "")
        m = re.search(r"urn:uuid:([0-9a-fA-F-]{36})", scheme)
        if not m or m.group(1).lower() != WIDEVINE_SYSTEM_ID:
            continue
        for child in elem:
            if _strip_ns(child.tag) == "pssh" and child.text:
                pssh_set.setdefault(child.text.strip(), None)

    return list(pssh_set.keys())


def get_widevine_pssh_list(
    mpd_url: str, headers: Optional[Dict[str, str]] = None
) -> List[str]:
    mpd_text = fetch_mpd(mpd_url, headers=headers)
    pssh_list = extract_widevine_pssh(mpd_text)
    return pssh_list
