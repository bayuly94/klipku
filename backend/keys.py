"""API key disimpan di Keychain (macOS) / Credential Manager (Windows) via keyring,
dengan fallback file terproteksi di folder data jika keyring sistem tidak tersedia."""
import json
import os

import keyring

from config import DATA

SERVICE = "Klipku"
FALLBACK_FILE = DATA / ".keys.json"


def _fallback_get(provider: str):
    if not FALLBACK_FILE.is_file():
        return None
    try:
        with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get(provider)
    except Exception:  # noqa: BLE001
        return None


def _fallback_set(provider: str, key: str):
    data = {}
    if FALLBACK_FILE.is_file():
        try:
            with open(FALLBACK_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:  # noqa: BLE001
            data = {}
    if key:
        data[provider] = key
    else:
        data.pop(provider, None)
    DATA.mkdir(parents=True, exist_ok=True)
    with open(FALLBACK_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)
    try:
        os.chmod(FALLBACK_FILE, 0o600)
    except Exception:  # noqa: BLE001
        pass


def get(provider: str):
    try:
        val = keyring.get_password(SERVICE, provider)
        if val:
            return val
    except Exception:  # noqa: BLE001
        pass
    return _fallback_get(provider)


def set_(provider: str, key: str):
    key = (key or "").strip()
    keyring_ok = False
    try:
        if key:
            keyring.set_password(SERVICE, provider, key)
            keyring_ok = True
        else:
            try:
                keyring.delete_password(SERVICE, provider)
            except Exception:  # noqa: BLE001
                pass
            _fallback_set(provider, "")
            return
    except Exception:  # noqa: BLE001
        keyring_ok = False

    if not keyring_ok:
        _fallback_set(provider, key)


def status(providers) -> dict:
    return {p: bool(get(p)) for p in providers}
