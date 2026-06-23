import ctypes
from ctypes import wintypes
import time
import pyperclip

user32 = ctypes.WinDLL("user32", use_last_error=True)

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
VK_CONTROL = 0x11
VK_V = 0x56


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(wintypes.ULONG)),
    ]


class _INPUTunion(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]


class INPUT(ctypes.Structure):
    _anonymous_ = ("u",)
    _fields_ = [("type", wintypes.DWORD), ("u", _INPUTunion)]


def _send(*inputs: INPUT):
    n = len(inputs)
    arr = (INPUT * n)(*inputs)
    user32.SendInput(n, arr, ctypes.sizeof(INPUT))


def _ki(wVk=0, wScan=0, flags=0) -> INPUT:
    inp = INPUT()
    inp.type = INPUT_KEYBOARD
    inp.ki = KEYBDINPUT(wVk, wScan, flags, 0, None)
    return inp


def send_input_unicode(text: str):
    for ch in text:
        for cp in _to_utf16(ch):
            _send(_ki(0, cp, KEYEVENTF_UNICODE))
            _send(_ki(0, cp, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP))


def _to_utf16(ch: str) -> list[int]:
    code = ord(ch)
    if code <= 0xFFFF:
        return [code]
    code -= 0x10000
    return [0xD800 | (code >> 10), 0xDC00 | (code & 0x3FF)]


def paste_via_clipboard(text: str, keep_in_clipboard: bool = True):
    backup = None
    if not keep_in_clipboard:
        try:
            backup = pyperclip.paste()
        except Exception:
            pass
    pyperclip.copy(text)
    time.sleep(0.02)
    _send(_ki(VK_CONTROL, 0, 0))
    _send(_ki(VK_V, 0, 0))
    _send(_ki(VK_V, 0, KEYEVENTF_KEYUP))
    _send(_ki(VK_CONTROL, 0, KEYEVENTF_KEYUP))
    if backup is not None:
        # On laisse à l'application cible le temps de réellement coller (Ctrl+V
        # est asynchrone) avant de restaurer le presse-papier d'origine, sinon
        # on risque d'écraser le texte avant qu'il ne soit collé.
        time.sleep(0.4)
        try:
            pyperclip.copy(backup)
        except Exception:
            pass


def inject(text: str, method: str = "clipboard", keep_in_clipboard: bool = True) -> dict:
    """Inject text into the focused window.

    Returns a dict {"ok": bool, "method": str, "fallback": bool, "error": str|None}.
    Always tries to leave the text in the clipboard if keep_in_clipboard=True,
    even on full failure, so the user can paste manually.
    """
    if not text:
        return {"ok": True, "method": method, "fallback": False, "error": None}

    primary, secondary = ("unicode", "clipboard") if method == "unicode" else ("clipboard", "unicode")

    try:
        if primary == "unicode":
            send_input_unicode(text)
            if keep_in_clipboard:
                try:
                    pyperclip.copy(text)
                except Exception:
                    pass
        else:
            paste_via_clipboard(text, keep_in_clipboard=keep_in_clipboard)
        return {"ok": True, "method": primary, "fallback": False, "error": None}
    except Exception as e_primary:
        err_primary = str(e_primary)
        # Try the other method
        try:
            if secondary == "unicode":
                send_input_unicode(text)
                if keep_in_clipboard:
                    try:
                        pyperclip.copy(text)
                    except Exception:
                        pass
            else:
                paste_via_clipboard(text, keep_in_clipboard=keep_in_clipboard)
            return {"ok": True, "method": secondary, "fallback": True,
                    "error": f"{primary} échoué : {err_primary}"}
        except Exception as e_secondary:
            # Last resort: at least put the text in the clipboard
            try:
                pyperclip.copy(text)
            except Exception:
                pass
            return {"ok": False, "method": primary, "fallback": True,
                    "error": f"{primary}: {err_primary} ; {secondary}: {e_secondary}"}
