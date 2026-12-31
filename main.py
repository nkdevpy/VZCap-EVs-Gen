import argparse
import asyncio
import atexit
import base64
import contextvars
import email
from email.header import decode_header
import glob
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import imaplib
import json
import os
from pathlib import Path
import random
import re
import shutil
import socket
import ssl
import string
import subprocess
import sys
import tempfile
import threading
import time
from typing import Dict, List, Optional, Tuple, Any, Union
import urllib.parse
import urllib.request
import requests
import uuid
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

import io
import zipfile
from pydoll.browser.chromium import Chrome
from pydoll.browser.options import ChromiumOptions

from curl_cffi import requests as curl_requests
from rich.align import Align
from rich.box import DOUBLE, MINIMAL_HEAVY_HEAD, ROUNDED
from rich.console import Console, Group
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

chromepath = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
discordregisterurl = "https://discord.com/register"
tlsimpersonate = "chrome136"
tlsfallbacks = ("chrome136", "chrome142", "chrome146", "chrome150")
vzcapextgithuburl = ""

def getbrowserpath(browser_name: str = "chrome") -> Optional[str]:
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/usr/bin/google-chrome",
        "/usr/bin/chrome",
    ]
    for p in chrome_paths:
        if p and os.path.exists(p):
            return p
    w = shutil.which("chrome") or shutil.which("google-chrome")
    if w and os.path.exists(w):
        return w
    return None

def cleanuptempprofiles():
    try:
        tempdir = tempfile.gettempdir()
        patterns = [
            os.path.join(tempdir, "tmp_brave_profile_*"),
            os.path.join(tempdir, "tmp_chrome_profile_*"),
            os.path.join(tempdir, "brave_profile_*"),
            os.path.join(tempdir, "ev_prof_*"),
            os.path.join(tempdir, "pydoll_profile_*"),
            os.path.join(tempdir, "tmp_ext_w_*"),
            os.path.join(tempdir, "tmp_profile_*"),
            "./tmp_brave_profile_*",
            "./tmp_chrome_profile_*",
            "./ev_prof_*"
        ]
        for pat in patterns:
            for p in glob.glob(pat):
                try:
                    if os.path.exists(p):
                        shutil.rmtree(p, ignore_errors=True)
                except Exception:
                    pass
    except Exception:
        pass


atexit.register(cleanuptempprofiles)


configfilepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "config.json")
reusefilepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "reuse.json")

def loadsystemconfig() -> dict:
    cfg = {}
    if os.path.exists(configfilepath):
        try:
            with open(configfilepath, 'r', encoding='utf-8') as f:
                cfg = json.load(f)
        except Exception:
            pass
    def norm(d):
        if isinstance(d, dict):
            res = {}
            for k, v in d.items():
                cv = norm(v)
                res[k] = cv
            if "use_proxy" in res:
                res["useproxy"] = res["use_proxy"]
            elif "useproxy" in res:
                res["use_proxy"] = res["useproxy"]
            if "use_vpn" in res:
                res["usevpn"] = res["use_vpn"]
            elif "usevpn" in res:
                res["use_vpn"] = res["usevpn"]
            if "proxy_mode" in res:
                res["proxymode"] = res["proxy_mode"]
            elif "proxymode" in res:
                res["proxy_mode"] = res["proxymode"]
            if "captcha_enabled" in res:
                res["captchaenabled"] = res["captcha_enabled"]
            elif "captchaenabled" in res:
                res["captcha_enabled"] = res["captchaenabled"]
            if "webhook_url" in res:
                res["webhookurl"] = res["webhook_url"]
            elif "webhookurl" in res:
                res["webhook_url"] = res["webhookurl"]
            if "webhook_enabled" in res:
                res["webhookenabled"] = res["webhook_enabled"]
            elif "webhookenabled" in res:
                res["webhook_enabled"] = res["webhookenabled"]
            if "vzcap_key" in res:
                res["vzcapkey"] = res["vzcap_key"]
            elif "vzcapkey" in res:
                res["vzcap_key"] = res["vzcapkey"]
            return res
        elif isinstance(d, list):
            return [norm(x) for x in d]
        return d
    return norm(cfg)

def savesystemconfig(cfg: dict):
    os.makedirs(os.path.dirname(configfilepath), exist_ok=True)
    def synckeys(d):
        if isinstance(d, dict):
            res = {}
            for k, v in d.items():
                res[k] = synckeys(v)
            if "use_proxy" in res:
                res["useproxy"] = res["use_proxy"]
            elif "useproxy" in res:
                res["use_proxy"] = res["useproxy"]
            if "use_vpn" in res:
                res["usevpn"] = res["use_vpn"]
            elif "usevpn" in res:
                res["use_vpn"] = res["usevpn"]
            if "proxy_mode" in res:
                res["proxymode"] = res["proxy_mode"]
            elif "proxymode" in res:
                res["proxy_mode"] = res["proxymode"]
            if "captcha_enabled" in res:
                res["captchaenabled"] = res["captcha_enabled"]
            elif "captchaenabled" in res:
                res["captcha_enabled"] = res["captchaenabled"]
            if "webhook_url" in res:
                res["webhookurl"] = res["webhook_url"]
            elif "webhookurl" in res:
                res["webhook_url"] = res["webhookurl"]
            if "webhook_enabled" in res:
                res["webhookenabled"] = res["webhook_enabled"]
            elif "webhookenabled" in res:
                res["webhook_enabled"] = res["webhookenabled"]
            if "vzcap_key" in res:
                res["vzcapkey"] = res["vzcap_key"]
            elif "vzcapkey" in res:
                res["vzcap_key"] = res["vzcapkey"]
            return res
        elif isinstance(d, list):
            return [synckeys(x) for x in d]
        return d
    clean_dict = synckeys(cfg)
    try:
        with open(configfilepath, 'w', encoding='utf-8') as f:
            json.dump(clean_dict, f, indent=4)
    except Exception:
        pass

def loadvzcapkey() -> str:
    kf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'input', 'vzcap.txt')
    if os.path.exists(kf_path):
        try:
            with open(kf_path, 'r', encoding='utf-8-sig') as kf:
                val = kf.read().lstrip('\ufeff').strip()
                if val:
                    return val
        except Exception:
            pass
    return ''

appconfig = loadsystemconfig()

defaultbulkmailkey = ''
defaultbulkmailproductid = 891
defaultelitemailkey = ''
defaultmailcowkey = ''
defaultmailcowhost = 'https://mail.boltcart.online'
defaultmailcowdomain = 'boltcart.online'
defaultmailcowmainemail = 'mail.boltcart.online'
defaultmailcowtarget = ''
defaultmailcowimapserver = 'mail.boltcart.online'
defaultmailcowimapport = 993
defaultmailcowimappassword = ''
defaultorviondomain = 'orvionx.tech'
activemailservice = 'bulkmail'

bm_cfg = appconfig.get('bulkmail', {})
if isinstance(bm_cfg, dict):
    if bm_cfg.get('api_key'):
        defaultbulkmailkey = str(bm_cfg.get('api_key')).strip()
    if bm_cfg.get('product_id'):
        try:
            defaultbulkmailproductid = int(bm_cfg.get('product_id'))
        except Exception:
            pass

ep_obj = appconfig.get('emailprovider') or appconfig.get('email_provider', {})
if isinstance(ep_obj, dict):
    ep_n = str(ep_obj.get('name', '')).lower()
    ep_k = str(ep_obj.get('clientkey') or ep_obj.get('client_key') or ep_obj.get('apikey') or ep_obj.get('api_key') or '').strip()
    ep_pid = ep_obj.get('product_id')
    if 'randomgmail' in ep_n or 'gmail' in ep_n:
        activemailservice = 'randomgmail'
    else:
        activemailservice = 'bulkmail'
        if ep_k and ep_k.startswith('sk_'):
            defaultbulkmailkey = ep_k
        if ep_pid:
            try:
                defaultbulkmailproductid = int(ep_pid)
            except Exception:
                pass

defaultvzcapkey = loadvzcapkey()

sslctx = ssl.create_default_context()
sslctx.check_hostname = False
sslctx.verify_mode = getattr(ssl, 'CERT_NONE')

def _init_windows_console() -> bool:
    if os.name != "nt":
        return True
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleCP(65001)
        kernel32.SetConsoleOutputCP(65001)
        vt_ok = True
        for handle_id in (-11, -12):
            h = kernel32.GetStdHandle(handle_id)
            if h and h != -1:
                mode = ctypes.c_uint32()
                if kernel32.GetConsoleMode(h, ctypes.byref(mode)):
                    if not kernel32.SetConsoleMode(h, mode.value | 0x0001 | 0x0004):
                        vt_ok = False
                else:
                    vt_ok = False
        for stream in (sys.stdout, sys.stderr):
            if hasattr(stream, "reconfigure"):
                try:
                    stream.reconfigure(encoding="utf-8", errors="replace")
                except Exception:
                    pass
        return vt_ok
    except Exception:
        return False

_win_vt_ok = _init_windows_console()

uitheme = Theme({
    "accent":       "#ca58ba",
    "accent2":      "#ffc973",
    "accent3":      "#742092",
    "muted":        "#737d95",
    "success":      "#ffe3b3",
    "warn":         "#ffc973",
    "error":        "#ff4b72",
    "panel.border": "#542b6a",
    "title":        "bold #ffe3b3",
    "subtitle":     "#ca58ba",
})
_console = Console(theme=uitheme, legacy_windows=(os.name == "nt" and not _win_vt_ok))


def gradienttext(text: str, start: Tuple[int, int, int], end: Tuple[int, int, int], boldflag: bool = False) -> str:
    if not text:
        return ""
    prefix = "\033[1m" if boldflag else ""
    reset = "\033[0m"
    span = max(1, len(text) - 1)
    parts = []
    for index, char in enumerate(text):
        ratio = index / span
        r = round(start[0] + (end[0] - start[0]) * ratio)
        g = round(start[1] + (end[1] - start[1]) * ratio)
        b = round(start[2] + (end[2] - start[2]) * ratio)
        parts.append(f"\033[38;2;{r};{g};{b}m{char}")
    return prefix + "".join(parts) + reset


def sectionlabel(num: str, title: str, hint: str = ""):
    t = Text()
    t.append(f" {num} ", style="black on #ca58ba")
    t.append(f"  {title}", style="bold #ffe3b3")
    if hint:
        t.append(f"  {hint}", style="dim #737d95")
    _console.print(t)


def termistty() -> bool:
    try:
        return bool(sys.stdin.isatty() and sys.stdout.isatty())
    except Exception:
        return False


def readkeywinconsole() -> str:
    try:
        import msvcrt
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            ext = msvcrt.getwch()
            return {"H": "UP", "P": "DOWN", "K": "HOME", "M": "END", "S": "LEFT", "I": "RIGHT"}.get(ext, "UNKNOWN")
        if ch in ("\r", "\n"):
            return "ENTER"
        if ch == "\x1b":
            return "ESC"
        if ch in ("\x08", "\x7f"):
            return "BACK"
        return ch
    except Exception:
        return "ENTER"


def menubody(title: str, options: list, idx: int, visible: int = 14, width: int = 80) -> tuple:
    total = len(options)
    jump = f"1-{total}" if total <= 9 else "1-9"
    hint = f"↑↓ move · {jump} jump · enter select · esc keep"

    t = Text()
    if title:
        t.append(f"  {title}", style="bold #ca58ba")
        pad = max(1, width - len(title) - 4 - len(hint))
        t.append(" " * pad, style="dim #737d95")
        t.append(hint, style="dim #737d95")
        t.append("\n")

    room = max(24, width - 8)
    if total > visible:
        start = max(0, min(idx - visible // 2, total - visible))
        stop = min(total, start + visible)
    else:
        start, stop = 0, total

    if start > 0:
        t.append(f"    … {start} more above\n", style="dim #737d95")

    for i in range(start, stop):
        value, label = options[i]
        label = label if len(label) <= room else label[:room - 1] + "…"
        if i == idx:
            t.append("  ❯ ", style="bold #ffc973")
            t.append(label, style="bold #ffe3b3")
        else:
            t.append("    ", style="dim #737d95")
            t.append(label, style="dim #737d95")
        t.append("\n")

    if stop < total:
        t.append(f"    … {total - stop} more below\n", style="dim #737d95")

    lines = t.plain.count("\n")
    return t, lines


def selectmenu(title: str, options: list, default: int = 0, console=None) -> str:
    c = console or _console
    if not options:
        return ""
    if not isinstance(default, int) or not (0 <= default < len(options)):
        default = 0

    if not termistty() or (os.name == "nt" and not _win_vt_ok):
        values = [str(v) for v, _ in options]
        try:
            return Prompt.ask(
                f"  [dim]›[/] {title}" if title else "  [dim]›[/] Select option",
                choices=values,
                default=values[default],
                console=c,
                show_choices=False
            )
        except Exception:
            return options[default][0]

    idx = default
    drawn = 0
    width = max(40, (c.width or 80) - 1)
    try:
        while True:
            body, lines = menubody(title, options, idx, width=width)
            if drawn:
                c.file.write(f"\x1b[{drawn}A\x1b[0J")
            c.print(body, end="", no_wrap=True, overflow="crop")
            c.file.flush()
            drawn = lines

            key = readkeywinconsole()
            if key == "UP":
                idx = (idx - 1) % len(options)
            elif key == "DOWN":
                idx = (idx + 1) % len(options)
            elif key == "HOME":
                idx = 0
            elif key == "END":
                idx = len(options) - 1
            elif key == "ENTER":
                break
            elif key == "ESC":
                break
            elif key.isdigit():
                n = int(key)
                if 1 <= n <= len(options):
                    idx = n - 1
                    break
    except KeyboardInterrupt:
        if drawn:
            c.file.write(f"\x1b[{drawn}A\x1b[0J")
            c.file.flush()
        raise

    if drawn:
        c.file.write(f"\x1b[{drawn}A\x1b[0J")
        c.file.flush()
    value, label = options[idx]
    c.print(f"  [bold #ca58ba]❯[/] [bold #ffe3b3]{label}[/]")
    return value


class _Logger:
    pal = {
        'MAIL':    ((125, 180, 245), (150, 140, 240)),
        'CAPTCHA': ((110, 185, 250), (140, 135, 240)),
        'TOKEN':   ((90,  215, 255), (130, 170, 250)),
        'VERIFY':  ((90,  215, 255), (130, 170, 250)),
        'SUCCESS': ((80,  230, 185), (100, 200, 245)),
        'LOCKED':  ((244,  63,  94), (251, 113, 133)),
        'WARN':    ((255, 185,  75), (245, 140,  65)),
        'ERROR':   ((239,  68,  68), (244,  63,  94)),
        'VPN':     ((130, 175, 240), (165, 150, 235)),
        'PROXY':   ((120, 175, 245), (160, 140, 240)),
        'SESSION': ((135, 160, 245), (180, 145, 245)),
        'DONE':    ((80,  230, 185), (100, 200, 245)),
        'BROWSER': ((120, 175, 245), (160, 140, 240)),
        'FORM':    ((120, 175, 245), (160, 140, 240)),
    }

    symbols = {
        'MAIL':    '+',
        'CAPTCHA': '~',
        'TOKEN':   '+',
        'VERIFY':  '+',
        'SUCCESS': '+',
        'LOCKED':  '!',
        'WARN':    '¥',
        'ERROR':   '!',
        'VPN':     '◇',
        'PROXY':   '+',
        'SESSION': '◇',
        'DONE':    '$',
        'BROWSER': '>',
        'FORM':    '>',
    }

    loglock = threading.Lock()

    def ts(self) -> str:
        return datetime.now().strftime('%H:%M:%S')

    def formatmsg(self, tag: str, msg: str) -> str:
        c_white = '\033[38;2;215;220;230m'
        c_warn  = '\033[38;2;230;205;165m'
        c_err   = '\033[38;2;240;160;170m'
        c_green = '\033[38;2;120;235;190m'
        c_reset = '\033[0m'

        if tag == 'WARN':
            return f'{c_warn}{msg}{c_reset}'
        if tag in ('ERROR', 'LOCKED'):
            return f'{c_err}{msg}{c_reset}'
        if tag in ('SUCCESS', 'DONE'):
            return f'{c_green}{msg}{c_reset}'
        return f'{c_white}{msg}{c_reset}'

    def emit(self, tag: str, message: str):
        c1, c2 = self.pal.get(tag, self.pal['SESSION'])
        sym = self.symbols.get(tag, '◇')
        ts_col  = f'\033[38;2;120;130;155m{self.ts()}\033[0m'
        sep     = '\033[38;2;75;85;110m|\033[0m'
        sym_col = gradienttext(f'{sym} >', c1, c2, boldflag=True)
        msg_col = self.formatmsg(tag, message)
        line = f'{ts_col} {sep}  {sym_col}  {msg_col}'
        with self.loglock:
            try:
                print(line)
            except UnicodeEncodeError:
                print(line.encode('ascii', 'ignore').decode('ascii'))

    def info(self, msg: str): self.emit('SESSION', str(msg))
    def success(self, msg: str): self.emit('SUCCESS', str(msg))
    def warn(self, msg: str): self.emit('WARN', str(msg))
    def warning(self, msg: str): self.emit('WARN', str(msg))
    def error(self, msg: str): self.emit('ERROR', str(msg))
    def mail(self, msg: str): self.emit('MAIL', str(msg))
    def captcha(self, msg: str): self.emit('CAPTCHA', str(msg))
    def token(self, msg: str): self.emit('TOKEN', str(msg))
    def tokenstatus(self, msg: str): self.emit('TOKEN', f"Token status: {msg}")
    def verify(self, msg: str): self.emit('VERIFY', str(msg))
    def vpn(self, msg: str): self.emit('VPN', str(msg))
    def proxy(self, msg: str): self.emit('PROXY', str(msg))
    def browser(self, msg: str): self.emit('BROWSER', str(msg))
    def form(self, msg: str): self.emit('FORM', str(msg))
    def status(self, msg: str): self.emit('SESSION', str(msg))
    def done(self, msg: str): self.emit('DONE', str(msg))

log = _Logger()


vzcapartraw = [
    r"  ██╗   ██╗███████╗ ██████╗ █████╗ ██████╗   ",
    r"  ██║   ██║╚══███╔╝██╔════╝██╔══██╗██╔══██╗  ",
    r"  ██║   ██║  ███╔╝ ██║     ███████║██████╔╝  ",
    r"  ╚██╗ ██╔╝ ███╔╝  ██║     ██╔══██║██╔═══╝   ",
    r"   ╚████╔╝ ███████╗╚██████╗██║  ██║██║       ",
    r"    ╚═══╝  ╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝       "
]

def buildvzcapbanner() -> str:
    stops = [(16, 185, 129), (52, 211, 153), (147, 197, 253), (226, 232, 240)]
    def interpolate(t):
        seg = t * (len(stops) - 1)
        idx = min(int(seg), len(stops) - 2)
        sub_t = seg - idx
        c1, c2 = stops[idx], stops[idx + 1]
        return (int(c1[0] + (c2[0] - c1[0]) * sub_t),
                int(c1[1] + (c2[1] - c1[1]) * sub_t),
                int(c1[2] + (c2[2] - c1[2]) * sub_t))

    max_len = max(len(l) for l in vzcapartraw)
    colored_lines = []
    for row in vzcapartraw:
        out = ""
        for col_idx, ch in enumerate(row):
            t = col_idx / max(1, max_len - 1)
            r, g, b = interpolate(t)
            out += f"\033[38;2;{r};{g};{b}m{ch}"
        out += "\033[0m"
        colored_lines.append(out)
    return "\n".join(colored_lines)

def showbanner():
    c = _console
    c.clear()
    c.print("")
    c.print(Align.center(Text.from_ansi(buildvzcapbanner())))
    c.print(Align.center(Text("VZCap Gen", style="bold #10b981")))
    c.print("")


mullvadallcountries = [
    "us", "ca", "gb", "de", "fr", "nl", "se", "no", "dk",
    "fi", "at", "be", "ie", "ch", "au",
]

countrynames = {
    "us": "US", "ca": "CA", "gb": "GB", "au": "AU", "de": "DE",
    "fr": "FR", "nl": "NL", "se": "SE", "no": "NO", "dk": "DK",
    "fi": "FI", "at": "AT", "be": "BE", "ie": "IE", "ch": "CH",
    "jp": "JP", "sg": "SG", "nz": "NZ", "es": "ES", "it": "IT",
}

mullvadusedcountries: List[str] = []
mullvadexe: Optional[str] = None
mullvadasynclock = asyncio.Lock()


def findmullvadcli() -> Optional[str]:
    global mullvadexe
    if mullvadexe and os.path.exists(mullvadexe):
        return mullvadexe
    in_path = shutil.which("mullvad") or shutil.which("mullvad.exe")
    if in_path:
        mullvadexe = in_path
        return in_path
    candidates = [
        r"C:\Program Files\Mullvad VPN\resources\mullvad.exe",
        r"C:\Program Files\Mullvad VPN\mullvad.exe",
        r"C:\Program Files\Mullvad VPN\resources\bin\mullvad.exe",
        r"C:\Program Files\Mullvad VPN\bin\mullvad.exe",
        r"C:\Program Files (x86)\Mullvad VPN\resources\mullvad.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Mullvad VPN\mullvad.exe"),
    ]
    for p in candidates:
        if os.path.exists(p):
            mullvadexe = p
            return p
    return None


def runmullvad(args: List[str], timeout: int = 25) -> Tuple[int, str, str]:
    si = None
    cf = 0
    if os.name == "nt":
        si = getattr(subprocess, 'STARTUPINFO')()
        si.dwFlags |= getattr(subprocess, 'STARTF_USESHOWWINDOW')
        si.wShowWindow = 0
        cf = 0x08000000
    exe = findmullvadcli() or "mullvad"
    try:
        proc = subprocess.run(
            [exe, *args],
            capture_output=True,
            text=True,
            timeout=timeout,
            startupinfo=si,
            creationflags=cf
        )
        return proc.returncode, (proc.stdout or "").strip(), (proc.stderr or "").strip()
    except Exception as e:
        return -1, "", str(e)


def mullvadstatus() -> Tuple[int, str]:
    rc, out, _ = runmullvad(["status"], timeout=15)
    return rc, out


def mullvadisconnected(statustext: str) -> bool:
    if not statustext:
        return False
    lower = statustext.lower()
    return "tunnel status: connected" in lower or lower.strip().startswith("connected")


def getmullvadaccountnumber() -> str:
    try:
        mcfg = appconfig.get("mullvad", {}) if isinstance(appconfig, dict) else {}
        acc = str(mcfg.get("account", "") or "").strip()
        if acc:
            return acc
    except Exception:
        pass
    try:
        _, curacc, _ = mullvadisloggedin()
        return curacc
    except Exception:
        return ""


def mullvadisloggedin() -> Tuple[bool, str, str]:
    rc, out, err = runmullvad(["account", "get"], timeout=15)
    combined = (out + "\n" + err).strip()
    lower = combined.lower()
    if "not logged in" in lower or "no account" in lower or "invalid account" in lower or "revoked" in lower:
        return False, "", ""
    if rc != 0:
        return True, "", ""
    accmatch = re.search(r"Mullvad account:\s*(\d+)", combined, re.IGNORECASE)
    devmatch = re.search(r"Device name:\s*(.+)", combined, re.IGNORECASE)
    acc = accmatch.group(1).strip() if accmatch else ""
    dev = devmatch.group(1).strip() if devmatch else ""
    return bool(acc), acc, dev


def mullvadlistdevices(account: str = "") -> List[Dict[str, str]]:
    args = ["account", "list-devices", "-v"]
    if account:
        args.extend(["-a", account])
    rc, out, _ = runmullvad(args, timeout=20)
    if rc != 0 or not out:
        return []
    devices: List[Dict[str, str]] = []
    cur: Dict[str, str] = {}
    for rawline in out.splitlines():
        line = rawline.strip()
        if not line:
            if cur.get("name") or cur.get("id"):
                devices.append(cur)
                cur = {}
            continue
        if line.lower().startswith("name") and ":" in line:
            cur["name"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("id") and ":" in line:
            cur["id"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("created") and ":" in line:
            cur["created"] = line.split(":", 1)[1].strip()
    if cur.get("name") or cur.get("id"):
        devices.append(cur)
    devices.sort(key=lambda d: d.get("created", "9999-99-99"))
    return devices


def mullvadrevokedevices(account: str = "", count: int = 2, keepname: str = "") -> int:
    devices = mullvadlistdevices(account)
    if not devices:
        return 0
    candidates = [
        d for d in devices
        if not keepname or d.get("name", "").lower() != keepname.lower()
    ]
    if not candidates:
        candidates = devices
    revoked = 0
    for dev in candidates[:max(1, count)]:
        target = dev.get("id") or dev.get("name")
        if not target:
            continue
        args = ["account", "revoke-device"]
        if account:
            args.extend(["-a", account])
        args.append(target)
        rc, _, err = runmullvad(args, timeout=20)
        if rc == 0:
            revoked += 1
            log.vpn(f"Mullvad: Revoked old device '{dev.get('name', target)}' (created {dev.get('created', '?')})")
        else:
            log.warn(f"Mullvad: Failed to revoke '{dev.get('name', target)}': {err}")
    return revoked


def mullvadensureloggedin(account: Optional[str] = None, forcerelogin: bool = False) -> bool:
    targetacc = (account or getmullvadaccountnumber() or "").strip()
    loggedin, curacc, curdev = mullvadisloggedin()
    if loggedin and (not targetacc or curacc == targetacc) and not forcerelogin:
        return True

    if not targetacc:
        log.warn("Mullvad: No account number configured — cannot relogin")
        return False

    if loggedin and forcerelogin:
        runmullvad(["disconnect"], timeout=10)
        runmullvad(["account", "logout"], timeout=10)

    log.warn("Mullvad: Account logged out / kicked — relogging in...")
    rc, out, err = runmullvad(["account", "login", targetacc], timeout=25)
    msg = (out + "\n" + err).lower()
    if rc != 0 or any(k in msg for k in ("too many devices", "maximum", "limit", "failed", "error")):
        log.warn("Mullvad: Device limit full or login rejected — kicking 2 oldest devices...")
        kicked = mullvadrevokedevices(targetacc, count=2, keepname=curdev if curacc == targetacc else "")
        if kicked > 0:
            time.sleep(0.8)
            rc, out, err = runmullvad(["account", "login", targetacc], timeout=25)

    loggedinnow, _, devname = mullvadisloggedin()
    if not loggedinnow:
        log.warn("Mullvad: Still not logged in — kicking 1 more device and retrying...")
        if mullvadrevokedevices(targetacc, count=1, keepname="") > 0:
            time.sleep(0.8)
            runmullvad(["account", "login", targetacc], timeout=25)
            loggedinnow, _, devname = mullvadisloggedin()

    if loggedinnow:
        log.vpn(f"Mullvad: Relogged in cleanly (device: {devname or 'unknown'})")
        return True
    log.error(f"Mullvad: Relogin failed: {err or out}")
    return False


def getpublicip(proxy: Optional[str] = None) -> str:
    urls = [
        "https://api.ipify.org?format=json",
        "https://ipinfo.io/json",
    ]
    p_url = formatproxyurl(proxy) if proxy else None
    proxies_dict = {"http": p_url, "https": p_url} if p_url else None
    for url in urls:
        try:
            session = createtlssession()
            if proxies_dict:
                session.proxies = proxies_dict
            r = session.get(url, timeout=5)
            if r.status_code == 200:
                data = r.json()
                ip = data.get("ip") or data.get("query")
                if ip:
                    return str(ip).strip()
        except Exception:
            pass
    if proxy:
        try:
            parsed = parseproxyline(proxy)
            if parsed and parsed.get("host"):
                return f"{parsed['host']}:{parsed.get('port', 1080)}"
            return str(proxy)
        except Exception:
            return str(proxy)
    return "127.0.0.1"


async def mullvadrotateip(countries: Optional[List[str]] = None) -> bool:
    global mullvadusedcountries
    cli = findmullvadcli()
    if not cli:
        log.warn("Mullvad CLI not found — skipping VPN rotation")
        return False

    async with mullvadasynclock:
        await asyncio.to_thread(mullvadensureloggedin)

        poolcountries = countries or mullvadallcountries
        avoidcount = min(len(mullvadusedcountries), max(1, len(poolcountries) - 1))
        avoidset = set(mullvadusedcountries[-avoidcount:]) if avoidcount else set()
        pool = [c for c in poolcountries if c not in avoidset]
        if not pool:
            pool = poolcountries
            mullvadusedcountries = []

        country = random.choice(pool)
        countryname = countrynames.get(country, country.upper())
        log.vpn(f"Mullvad: Rotating to {countryname}...")

        connected = False
        for attempt in range(2):
            runmullvad(["disconnect"], timeout=10)
            await asyncio.sleep(0.5)
            runmullvad(["relay", "set", "location", country])
            runmullvad(["connect"], timeout=15)

            needsrelogin = False
            for _ in range(75):
                await asyncio.sleep(0.2)
                rc, status = mullvadstatus()
                if mullvadisconnected(status):
                    connected = True
                    break
                stlow = (status or "").lower()
                if any(k in stlow for k in ("not logged in", "invalid", "revoked", "device", "error", "blocked")):
                    needsrelogin = True
                    break

            if connected:
                break

            if attempt == 0:
                reason = "account/device error" if needsrelogin else "tunnel timeout"
                log.warn(f"Mullvad: {reason} for {countryname} — relogging in & retrying...")
                oklogin = await asyncio.to_thread(mullvadensureloggedin, None, True)
                if not oklogin:
                    break

        if not connected:
            log.warn(f"Mullvad: Tunnel timed out for {countryname}")
            return False

        await asyncio.sleep(1.5)
        ip = await asyncio.to_thread(getpublicip)
        log.vpn(f"Mullvad: Connected to {countryname} — {ip}")
        mullvadusedcountries.append(country)
        return True


async def mullvadensureconnected(countries: Optional[List[str]] = None) -> bool:
    cli = findmullvadcli()
    if not cli:
        return False
    loggedin, _, _ = await asyncio.to_thread(mullvadisloggedin)
    _, st = await asyncio.to_thread(mullvadstatus)
    if loggedin and mullvadisconnected(st):
        return True
    return await mullvadrotateip(countries=countries)


mullvadfallbackrelays = [
    "se-mma-wg-socks5-102.relays.mullvad.net",
    "dk-cph-wg-socks5-102.relays.mullvad.net",
    "fi-hel-wg-socks5-201.relays.mullvad.net",
    "se-sto-wg-socks5-201.relays.mullvad.net",
    "us-atl-wg-socks5-401.relays.mullvad.net",
    "us-lax-wg-socks5-401.relays.mullvad.net",
    "us-chi-wg-socks5-401.relays.mullvad.net",
    "us-nyc-wg-socks5-401.relays.mullvad.net",
    "gb-lon-wg-socks5-201.relays.mullvad.net",
    "de-fra-wg-socks5-201.relays.mullvad.net",
    "nl-ams-wg-socks5-201.relays.mullvad.net",
    "fr-par-wg-socks5-201.relays.mullvad.net",
    "ca-tor-wg-socks5-401.relays.mullvad.net",
    "jp-tyo-wg-socks5-401.relays.mullvad.net",
    "au-syd-wg-socks5-401.relays.mullvad.net",
    "sg-sin-wg-socks5-401.relays.mullvad.net",
    "it-mil-wg-socks5-201.relays.mullvad.net",
    "es-mad-wg-socks5-201.relays.mullvad.net",
    "ch-zrh-wg-socks5-201.relays.mullvad.net",
    "at-vie-wg-socks5-201.relays.mullvad.net"
]

ratelimited_proxies: Dict[str, float] = {}
ratelimited_lock = threading.Lock()

def markproxyratelimited(proxy_url: Optional[str]):
    if not proxy_url:
        return
    with ratelimited_lock:
        ratelimited_proxies[str(proxy_url)] = time.time()
        log.warn(f"Proxy marked rate-limited for 600s: {proxy_url}")

def isproxyratelimited(proxy_url: Optional[str]) -> bool:
    if not proxy_url:
        return False
    with ratelimited_lock:
        key = str(proxy_url)
        if key in ratelimited_proxies:
            if time.time() - ratelimited_proxies[key] < 600:
                return True
            else:
                del ratelimited_proxies[key]
        return False

def verifyproxylatency(socksname: str, port: int = 1080, timeout: float = 0.6) -> Tuple[bool, Optional[float]]:
    try:
        starttime = time.time()
        s = socket.socket(getattr(socket, 'AF_INET'), getattr(socket, 'SOCK_STREAM'))
        s.settimeout(timeout)
        s.connect((socksname, int(port)))
        latency = time.time() - starttime
        s.close()
        if latency > timeout:
            return False, latency
        return True, latency
    except Exception:
        return False, None

def getfastmullvadproxies(limit: int = 50, disabled_countries: Optional[List[str]] = None) -> List[dict]:
    try:
        url = 'https://api.mullvad.net/www/relays/all/'
        relays = requests.get(url, timeout=6).json()
        dis_set = set(d.lower() for d in (disabled_countries or ["nz", "az"]))
        wgrelays = [
            r for r in relays
            if r.get('active') and r.get('type') == 'wireguard' and r.get('socks_name')
            and str(r.get('country_code') or '').lower() not in dis_set
        ]
        wgrelays.sort(key=lambda r: r.get('network_port_speed', 0), reverse=True)
        random.shuffle(wgrelays)
        return wgrelays[:limit]
    except Exception:
        fallback = [{"socks_name": host, "socks_port": 1080} for host in mullvadfallbackrelays]
        random.shuffle(fallback)
        return fallback

def getworkingproxies(limit: int = 2, disabled_countries: Optional[List[str]] = None) -> List[str]:
    relays = getfastmullvadproxies(max(30, limit * 3), disabled_countries=disabled_countries)
    random.shuffle(relays)

    working: List[str] = []

    def test(r):
        sname = r.get("socks_name", "")
        port = r.get("socks_port") or 1080
        p_url = f"socks5://{sname}:{port}"
        if isproxyratelimited(p_url):
            return None
        ok, lat = verifyproxylatency(sname, port, timeout=0.6)
        return p_url if ok else None

    from concurrent.futures import as_completed
    with ThreadPoolExecutor(max_workers=20) as ex:
        futures = {ex.submit(test, r): r for r in relays}
        for f in as_completed(futures):
            res = f.result()
            if res and res not in working:
                working.append(res)
                if len(working) >= limit:
                    break

    while len(working) < limit:
        non_ratelimited = [r for r in relays if not isproxyratelimited(f"socks5://{r['socks_name']}:{r.get('socks_port', 1080)}")]
        if not non_ratelimited:
            non_ratelimited = relays
        r = random.choice(non_ratelimited)
        p_url = f"socks5://{r['socks_name']}:{r.get('socks_port', 1080)}"
        if p_url not in working or len(working) >= len(non_ratelimited):
            working.append(p_url)

    return working[:limit]

def fetchmullvadrelays(disabled_countries: Optional[List[str]] = None) -> List[dict]:
    return getfastmullvadproxies(limit=100, disabled_countries=disabled_countries)

mullvadpool: List[str] = []
mullvadpoollock = threading.Lock()
mullvadlastfetch = 0.0

def getmullvadproxyforworker(worker_index: int, total_workers: int = 1, run_idx: int = 0) -> str:
    global mullvadpool, mullvadlastfetch
    with mullvadpoollock:
        now = time.time()
        active = [p for p in mullvadpool if not isproxyratelimited(p)]
        needed = max(total_workers * 2, 8)
        if len(active) < needed or (now - mullvadlastfetch) > 180:
            fresh = getworkingproxies(limit=needed)
            for p in fresh:
                if p not in active:
                    active.append(p)
            mullvadpool = active
            mullvadlastfetch = now

        if not active:
            active = [f"socks5://{host}:1080" for host in mullvadfallbackrelays]
            mullvadpool = active

        slot = (worker_index + run_idx * total_workers) % len(active)
        return active[slot]

def fetchandsavemullvadproxies(
    account: Optional[str] = None,
    disabled_countries: Optional[List[str]] = None,
    quiet: bool = False,
    write_proxies_txt: bool = False
) -> int:
    relays = getfastmullvadproxies(limit=100, disabled_countries=disabled_countries)
    proxy_lines = [f"socks5://{r['socks_name']}:{r.get('socks_port', 1080)}" for r in relays if r.get('socks_name')]
    random.shuffle(proxy_lines)

    m_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "input", "mullvad_proxies.txt")
    os.makedirs(os.path.dirname(m_file), exist_ok=True)
    with open(m_file, "w", encoding="utf-8") as f:
        f.write("\n".join(proxy_lines) + "\n")

    if write_proxies_txt:
        p_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "input", "proxies.txt")
        with open(p_file, "w", encoding="utf-8") as pf:
            pf.write("\n".join(proxy_lines) + "\n")

    if not quiet:
        log.success(f"Fetched {len(proxy_lines)} fast Mullvad SOCKS5 proxies into input/mullvad_proxies.txt")
    return len(proxy_lines)


proxylist: List[str] = []
proxyindex = 0
proxylock = threading.Lock()

def isafhamxproxy(proxy_str: Optional[str]) -> bool:
    if not proxy_str:
        return False
    low = str(proxy_str).strip().lower()
    return "afhamxproxies" in low


def loadproxies() -> List[str]:
    global proxylist, proxyindex
    p_file = None
    if appconfig.get("use_proxy") or appconfig.get("useproxy"):
        cust_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "input", "proxies.txt")
        if os.path.exists(cust_file) and os.path.getsize(cust_file) > 0:
            p_file = cust_file

    if not p_file or not os.path.exists(p_file):
        proxylist = []
        return []

    lines = []
    skipped = 0
    with open(p_file, "r", encoding="utf-8") as f:
        for l in f:
            l = l.strip()
            if l and not l.startswith("#"):
                if isafhamxproxy(l):
                    lines.append(l)
                else:
                    skipped += 1
    if skipped:
        log.warn(f"Ignored {skipped} non-AfhamXProxies line(s) in input/proxies.txt (only afhamxproxies supported)")
    proxylist = lines
    proxyindex = 0
    return proxylist

def formatproxyurl(proxy: Optional[Union[str, Dict[str, str]]]) -> Optional[str]:
    if not proxy:
        return None
    if isinstance(proxy, dict):
        return proxy.get("url") or proxy.get("http")
    parsed = parseproxyline(str(proxy))
    if parsed and parsed.get("url"):
        return parsed["url"]
    p_str = str(proxy).strip()
    if p_str and "://" not in p_str:
        return f"http://{p_str}"
    return p_str


dataimpulse_lock = threading.Lock()
dataimpulse_seq = 0
proxy_session_cooldowns: Dict[str, float] = {}
PROXY_SESSION_COOLDOWN_SECONDS = 360
DATAIMPULSE_MIN_PORT = 10000
DATAIMPULSE_MAX_PORT = 50000

def _build_dataimpulse_proxy(proxy_str: str, parsed: Dict[str, str], port: int) -> str:
    scheme_prefix = f"{parsed['scheme']}://" if "://" in proxy_str else ""
    if parsed.get("user") and parsed.get("password"):
        if "@" in proxy_str:
            return f"{scheme_prefix}{parsed['user']}:{parsed['password']}@{parsed['host']}:{port}"
        return f"{scheme_prefix}{parsed['host']}:{port}:{parsed['user']}:{parsed['password']}"
    return f"{scheme_prefix}{parsed['host']}:{port}"

def _is_proxy_in_session_cooldown(proxy_str: str, now: Optional[float] = None) -> bool:
    t = now if now is not None else time.time()
    last = proxy_session_cooldowns.get(proxy_str)
    if last is None:
        return False
    if (t - last) >= PROXY_SESSION_COOLDOWN_SECONDS:
        proxy_session_cooldowns.pop(proxy_str, None)
        return False
    return True

def _mark_proxy_session_used(proxy_str: str, now: Optional[float] = None):
    if not proxy_str:
        return
    t = now if now is not None else time.time()
    proxy_session_cooldowns[proxy_str] = t
    if len(proxy_session_cooldowns) > 4096:
        cutoff = t - PROXY_SESSION_COOLDOWN_SECONDS
        stale = [k for k, v in proxy_session_cooldowns.items() if v < cutoff]
        for k in stale:
            proxy_session_cooldowns.pop(k, None)

def rotateproxysession(proxy_str: str, rotate_port: bool = False) -> str:
    global dataimpulse_seq
    if not proxy_str:
        return proxy_str
    new_sess = uuid.uuid4().hex[:8]
    if "sessid_" in proxy_str:
        return re.sub(r'sessid_[a-zA-Z0-9]+', f'sessid_{new_sess}', proxy_str)
    low = proxy_str.lower()
    if "dataimpulse" in low:
        parsed = parseproxyline(proxy_str)
        if parsed and parsed.get("port", "").isdigit():
            base_port = int(parsed["port"])
            if base_port < DATAIMPULSE_MIN_PORT or base_port > DATAIMPULSE_MAX_PORT:
                base_port = DATAIMPULSE_MIN_PORT
            span = (DATAIMPULSE_MAX_PORT - DATAIMPULSE_MIN_PORT) + 1
            now = time.time()
            with dataimpulse_lock:
                if rotate_port:
                    for _ in range(span):
                        offset = dataimpulse_seq
                        dataimpulse_seq = (dataimpulse_seq + 1) % span
                        cand_port = DATAIMPULSE_MIN_PORT + ((base_port - DATAIMPULSE_MIN_PORT + offset) % span)
                        cand = _build_dataimpulse_proxy(proxy_str, parsed, cand_port)
                        if not _is_proxy_in_session_cooldown(cand, now) and not isproxyratelimited(cand):
                            _mark_proxy_session_used(cand, now)
                            return cand
                    fallback_port = DATAIMPULSE_MIN_PORT + ((base_port - DATAIMPULSE_MIN_PORT + dataimpulse_seq) % span)
                    dataimpulse_seq = (dataimpulse_seq + 1) % span
                    cand = _build_dataimpulse_proxy(proxy_str, parsed, fallback_port)
                    _mark_proxy_session_used(cand, now)
                    return cand
                _mark_proxy_session_used(proxy_str, now)
                return proxy_str
    if "afhamx" in low or "customer-" in low or "afx_" in low:
        scheme = ""
        raw = proxy_str
        if "://" in raw:
            scheme, raw = raw.split("://", 1)
            scheme = scheme + "://"
        if "@" in raw:
            creds, endpoint = raw.rsplit("@", 1)
            if ":" in creds:
                u, p = creds.split(":", 1)
                u = f"{u}-sessid_{new_sess}-hold10m"
                return f"{scheme}{u}:{p}@{endpoint}"
        else:
            parts = raw.split(":")
            if len(parts) == 4:
                h, prt, u, p = parts
                u = f"{u}-sessid_{new_sess}-hold10m"
                return f"{scheme}{h}:{prt}:{u}:{p}"
    return proxy_str


def getnextproxy() -> Optional[str]:
    global proxyindex
    with proxylock:
        if not proxylist:
            return None
        now = time.time()
        n = len(proxylist)
        for i in range(n):
            idx = (proxyindex + i) % n
            cand = proxylist[idx]
            if not _is_proxy_in_session_cooldown(cand, now) and not isproxyratelimited(cand):
                proxyindex = idx + 1
                return rotateproxysession(cand, rotate_port=(n == 1))
        p = proxylist[proxyindex % n]
        proxyindex += 1
        return rotateproxysession(p, rotate_port=("dataimpulse" in p.lower()))


def parseproxyline(line: str) -> Optional[Dict[str, str]]:
    line = line.strip()
    if not line or line.startswith("#"):
        return None

    scheme = "http"
    if "://" in line:
        scheme, line = line.split("://", 1)

    user = password = ""
    if "@" in line:
        creds, line = line.rsplit("@", 1)
        if ":" in creds:
            user, password = creds.split(":", 1)
        else:
            user = creds
    else:
        parts = line.split(":")
        if len(parts) == 4:
            user, password = parts[2], parts[3]
            line = f"{parts[0]}:{parts[1]}"
        elif len(parts) == 2:
            pass
        else:
            return None

    if ":" not in line:
        return None
    host, port = line.rsplit(":", 1)
    host, port = host.strip(), port.strip()
    if not host or not port.isdigit():
        return None

    if user and password:
        url = f"{scheme}://{user}:{password}@{host}:{port}"
    else:
        url = f"{scheme}://{host}:{port}"

    return {
        "scheme": scheme, "host": host, "port": port,
        "user": user, "password": password,
        "url": url,
        "chrome_arg": f"--proxy-server={scheme}://{host}:{port}",
    }


async def _pipe_streams(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    try:
        while True:
            data = await reader.read(65536)
            if not data:
                break
            writer.write(data)
            await writer.drain()
    except Exception:
        pass
    finally:
        try:
            writer.close()
        except Exception:
            pass


async def _start_local_proxy_relay(upstream_host: str, upstream_port: int, username: str, password: str):
    token = base64.b64encode(f"{username}:{password}".encode("utf-8")).decode("ascii")
    auth_header = f"Proxy-Authorization: Basic {token}"

    async def handle_client(client_reader: asyncio.StreamReader, client_writer: asyncio.StreamWriter):
        up_writer = None
        try:
            raw_head = await asyncio.wait_for(client_reader.readuntil(b"\r\n\r\n"), timeout=20)
            head_bytes, rest = raw_head, b""
            sep_idx = raw_head.find(b"\r\n\r\n")
            if sep_idx != -1:
                head_bytes = raw_head[:sep_idx]
                rest = raw_head[sep_idx + 4:]
            lines = head_bytes.decode("latin-1").split("\r\n")
            if not lines:
                return
            req_line = lines[0]
            filtered = [
                ln for ln in lines[1:]
                if ln and not ln.lower().startswith("proxy-authorization:")
                and not ln.lower().startswith("proxy-connection:")
            ]
            filtered.append(auth_header)
            rebuilt = "\r\n".join([req_line] + filtered) + "\r\n\r\n"

            up_reader, up_writer = await asyncio.wait_for(
                asyncio.open_connection(upstream_host, int(upstream_port)), timeout=20
            )
            up_writer.write(rebuilt.encode("latin-1") + rest)
            await up_writer.drain()

            if req_line.upper().startswith("CONNECT "):
                up_head = await asyncio.wait_for(up_reader.readuntil(b"\r\n\r\n"), timeout=25)
                client_writer.write(up_head)
                await client_writer.drain()
                if b" 200 " not in up_head.split(b"\r\n", 1)[0]:
                    return

            await asyncio.gather(
                _pipe_streams(client_reader, up_writer),
                _pipe_streams(up_reader, client_writer),
                return_exceptions=True,
            )
        except Exception:
            pass
        finally:
            for w in (client_writer, up_writer):
                if w is not None:
                    try:
                        w.close()
                    except Exception:
                        pass

    server = await asyncio.start_server(handle_client, "127.0.0.1", 0)
    local_port = server.sockets[0].getsockname()[1]
    return server, local_port


def buildproxyauthextension(proxy: Dict[str, str], target_dir: Optional[Path] = None) -> Optional[str]:
    try:
        ext_dir = Path(target_dir) if target_dir else Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "extension", "proxyauth"))
        ext_dir.mkdir(exist_ok=True, parents=True)

        manifest = {
            "version": "1.0.0",
            "manifest_version": 2,
            "name": "proxyauth",
            "permissions": [
                "proxy", "tabs", "unlimitedStorage", "storage",
                "<all_urls>", "webRequest", "webRequestBlocking",
            ],
            "background": {"scripts": ["background.js"]},
            "minimum_chrome_version": "22.0.0",
        }
        (ext_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

        bg = """
var config = {
  mode: "fixed_servers",
  rules: {
    singleProxy: {
      scheme: "%SCHEME%",
      host: "%HOST%",
      port: parseInt("%PORT%")
    },
    bypassList: ["localhost", "127.0.0.1"]
  }
};
chrome.proxy.settings.set({value: config, scope: "regular"}, function() {});
function callbackFn(details) {
  return {
    authCredentials: {
      username: "%USER%",
      password: "%PASS%"
    }
  };
}
chrome.webRequest.onAuthRequired.addListener(
  callbackFn,
  {urls: ["<all_urls>"]},
  ['blocking']
);
""".replace("%SCHEME%", proxy.get("scheme", "http"))\
   .replace("%HOST%", proxy.get("host", ""))\
   .replace("%PORT%", str(proxy.get("port", "80")))\
   .replace("%USER%", proxy.get("user", "").replace('"', '\\"'))\
   .replace("%PASS%", proxy.get("password", "").replace('"', '\\"'))
        (ext_dir / "background.js").write_text(bg, encoding="utf-8")
        return str(ext_dir.resolve()).replace("\\", "/")
    except Exception:
        return None


def resolvebravebinary() -> str:
    return getbrowserpath("chrome") or chromepath


_cv_fingerprint: contextvars.ContextVar = contextvars.ContextVar('fingerprint', default=None)


def getfingerprint():
    return _cv_fingerprint.get()


def setfingerprint(f):
    _cv_fingerprint.set(f)


def normalizefingerprint(fp) -> Optional[Dict[str, Any]]:
    if fp is None:
        return None
    if isinstance(fp, str):
        fp = fp.strip()
        if not fp:
            return None
        if "mozilla" in fp.lower() or "chrome" in fp.lower():
            return {"user_agent": fp}
        return None
    if not isinstance(fp, dict):
        return None
    out = dict(fp)
    for key in ("user_agent", "userAgent", "ua", "User-Agent", "user-agent"):
        if key in out and out.get("user_agent") is None:
            out["user_agent"] = out.get(key)
    if not out.get("user_agent"):
        nav = out.get("navigator")
        if isinstance(nav, dict) and nav.get("userAgent"):
            out["user_agent"] = nav.get("userAgent")
    if out.get("user_agent") and "mozilla" in str(out.get("user_agent")).lower():
        return out
    return None


def loadfingerprints() -> List[Dict[str, Any]]:
    result: List[Dict[str, Any]] = []
    base_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / "input" / "fingerprints.json",
        base_dir / "input" / "fingerprints.txt",
        Path(r"C:\Users\ADMIN\Desktop\Tools & Stuff\Brahman Token Gen\input\fingerprints.json"),
        Path(r"C:\Users\ADMIN\Desktop\Tools & Stuff\Brahman Token Gen\input\fingerprints.txt"),
    ]
    for c_path in candidates:
        if c_path.exists():
            try:
                if c_path.suffix == ".json":
                    with open(c_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    items = data.get("fingerprints") if isinstance(data, dict) else data
                    if isinstance(items, list):
                        for it in items:
                            nf = normalizefingerprint(it)
                            if nf:
                                result.append(nf)
                else:
                    with open(c_path, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#"):
                                nf = normalizefingerprint(line)
                                if nf:
                                    result.append(nf)
            except Exception:
                pass
    fg_dir = base_dir / "input" / "fingerprints"
    if fg_dir.exists() and fg_dir.is_dir():
        try:
            for p in sorted(fg_dir.glob("*.json")):
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    nf = normalizefingerprint(data)
                    if nf:
                        result.append(nf)
                except Exception:
                    continue
        except Exception:
            pass
    return result


fingerprints: List[Dict[str, Any]] = loadfingerprints()


def reloadfingerprints() -> int:
    global fingerprints
    fingerprints = loadfingerprints()
    return len(fingerprints)


def getcurrentfingerprint() -> Optional[Dict[str, Any]]:
    return getfingerprint()


class utilsdiscord:
    build_url: str = "https://api.sockets.lol/discord/build"

    def init(self, browser_path: Optional[str] = None):
        self.lock = threading.Lock()
        self.build_number = 384887
        self.last_updated = 0.0
        self.browser_name = "Chrome"
        self.browser_major = "131"
        self.browser_full_version = "131.0.0.0"
        self.detectlocalbrowser(browser_path)

    def detectlocalbrowser(self, browser_path: Optional[str] = None):
        target_path = browser_path or resolvebravebinary()
        is_brave = bool(target_path and "brave.exe" in target_path.lower())

        detected_ver = ""
        if target_path and os.path.exists(target_path):
            parent = os.path.dirname(target_path)
            try:
                candidates = []
                for item in os.listdir(parent):
                    if re.match(r"^\d+\.\d+\.\d+\.\d+$", item) and os.path.isdir(os.path.join(parent, item)):
                        candidates.append(item)
                if candidates:
                    candidates.sort(key=lambda s: [int(x) for x in s.split(".")], reverse=True)
                    detected_ver = candidates[0]
            except Exception:
                pass
        if not detected_ver:
            detected_ver = "131.0.0.0"

        major = detected_ver.split(".")[0] if "." in detected_ver else "131"
        if is_brave:
            self.browser_name = "Brave"
        else:
            self.browser_name = "Chrome"
        self.browser_major = major
        self.browser_full_version = f"{major}.0.0.0"

    def refreshnow(self) -> bool:
        ua = self.getbrowseruseragent()
        data = None
        try:
            session = createtlssession()
            res = session.get(self.build_url, headers={"user-agent": ua, "accept": "application/json"}, timeout=6)
            if res.status_code == 200:
                data = res.json()
        except Exception:
            pass

        if not data:
            try:
                req = urllib.request.Request(self.build_url, headers={"User-Agent": ua, "Accept": "application/json"})
                with urllib.request.urlopen(req, timeout=6, context=sslctx) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode())
            except Exception:
                pass

        if isinstance(data, dict):
            b = data.get("build")
            if not b and "clients" in data:
                b = data.get("clients", {}).get("Discord", {}).get("decoded", {}).get("client_build_number")
            if isinstance(b, int) and b > 0:
                with self.lock:
                    self.build_number = b
                    self.last_updated = time.time()
                ts_str = datetime.now().strftime("%H:%M:%S.%f")[:-3]
                log.status(f"Discord build feed refreshed: {self.build_number} at {ts_str}")
                return True

        ts_str = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log.warn(f"Failed to refresh Discord build feed, maintaining previous in-memory build: {self.build_number} at {ts_str}")
        return False

    def getbuildnumber(self) -> int:
        with self.lock:
            return self.build_number

    def gettlsidentifier(self, browser_path: Optional[str] = None) -> str:
        return tlsimpersonate

    def getbrowseruseragent(self) -> str:
        return f"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{self.browser_full_version} Safari/537.36"

    def getsecchua(self) -> str:
        if self.browser_name == "Brave":
            return f'"Not-A.Brand";v="99", "Brave";v="{self.browser_major}", "Chromium";v="{self.browser_major}"'
        return f'"Chromium";v="{self.browser_major}", "Not:A-Brand";v="24", "Google Chrome";v="{self.browser_major}"'

    def getsuperpropertiesraw(self, user_agent: Optional[str] = None) -> dict:
        ua = user_agent or self.getbrowseruseragent()
        return {
            "os": "Windows",
            "browser": "Chrome",
            "device": "",
            "system_locale": "en-US",
            "has_client_mods": False,
            "browser_user_agent": ua,
            "browser_version": self.browser_full_version,
            "os_version": "10",
            "referrer": "",
            "referring_domain": "",
            "referrer_current": "",
            "referring_domain_current": "",
            "release_channel": "stable",
            "client_build_number": self.getbuildnumber(),
            "client_event_source": None
        }

    def getsuperpropertiesb64(self, user_agent: Optional[str] = None) -> str:
        raw = self.getsuperpropertiesraw(user_agent)
        dumped = json.dumps(raw, separators=(",", ":"))
        return base64.b64encode(dumped.encode("utf-8")).decode("utf-8")


setattr(utilsdiscord, "__init__", utilsdiscord.init)
utilsdiscord = utilsdiscord()


def currentuseragent(default: Optional[str] = None) -> str:
    return default or utilsdiscord.getbrowseruseragent()


def pickfingerprint() -> Optional[Dict[str, Any]]:
    return None


def applyfingerprinttobrowserargs(browser_args: list, fingerprint: Optional[Dict[str, Any]] = None) -> list:
    return [a for a in browser_args if not a.startswith("--user-agent=")]


async def applyfingerprinttopage(page, fingerprint: Optional[Dict[str, Any]] = None) -> bool:
    return True


def gettlsclientidentifier(browser_path: str = None) -> str:
    return utilsdiscord.gettlsidentifier(browser_path)


defaultsuperproperties = "eyJvcyI6IldpbmRvd3MiLCJicm93c2VyIjoiQ2hyb21lIiwiZGV2aWNlIjoiIiwic3lzdGVtX2xvY2FsZSI6ImVuLVVTIiwiaGFzX2NsaWVudF9tb2RzIjpmYWxzZSwiYnJvd3Nlcl91c2VyX2FnZW50IjoiTW96aWxsYS81LjAgKFdpbmRvd3MgTlQgMTAuMDsgV2luNjQ7IHg2NCkgQXBwbGVXZWJLaXQvNTM3LjM2IChLSFRNTCwgbGlrZSBHZWNrbykgQ2hyb21lLzEzNC4wLjAuMCBTYWZhcmkvNTM3LjM2IiwiYnJvd3Nlcl92ZXJzaW9uIjoiMTM0LjAuMC4wIiwib3NfdmVyc2lvbiI6IjEwIiwicmVmZXJyZXIiOiIiLCJyZWZlcnJpbmdfZG9tYWluIjoiIiwicmVmZXJyZXJfY3VycmVudCI6IiIsInJlZmVycmluZ19kb21haW5fY3VycmVudCI6IiIsInJlbGVhc2VfY2hhbm5lbCI6InN0YWJsZSIsImNsaWVudF9idWlsZF9udW1iZXIiOjM4NDg4NywiY2xpZW50X2V2ZW50X3NvdXJjZSI6bnVsbH0="

def createtlssession(browser_path: str = None, proxy: Optional[str] = None):
    p_url = formatproxyurl(proxy) if proxy else None
    session = None
    for target in tlsfallbacks:
        try:
            session = curl_requests.Session(impersonate=target)
            break
        except Exception:
            session = None
    if session is None:
        session = curl_requests.Session()
    if p_url:
        session.proxies = {"http": p_url, "https": p_url}
    return session


def getheaders(token: str = None) -> dict:
    ua = utilsdiscord.getbrowseruseragent() if utilsdiscord else "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    sec_ch_ua = utilsdiscord.getsecchua() if utilsdiscord else '"Chromium";v="131", "Not:A-Brand";v="24", "Google Chrome";v="131"'

    super_prop = utilsdiscord.getsuperpropertiesb64(ua) if utilsdiscord else defaultsuperproperties
    headers = {
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.9",
        "origin": "https://discord.com",
        "priority": "u=1, i",
        "referer": "https://discord.com/channels/@me",
        "sec-ch-ua": sec_ch_ua,
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": ua,
        "x-debug-options": "bugReporterEnabled",
        "x-discord-locale": "en-US",
        "x-discord-timezone": "Asia/Kolkata",
        "x-super-properties": super_prop
    }
    if token:
        headers["authorization"] = str(token).strip().strip('"')
    return headers


blacklisteddomains = {"afhamxmailz.store", "sankixsell.store", "allofyouarebeneath.me", "afhamxmailz.shop"}

def getelitemailkey(explicit_key: Optional[str] = None) -> str:
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    return os.environ.get('ELITEMAIL_KEY', defaultelitemailkey).strip()


def getmailcowkey(explicit_key: Optional[str] = None) -> str:
    if explicit_key and explicit_key.strip():
        return explicit_key.strip()
    return os.environ.get('MAILCOW_API_KEY', defaultmailcowkey).strip()


def getmailcowconfig(explicit_key: Optional[str] = None) -> Dict[str, Any]:
    host = os.environ.get('MAILCOW_HOST', defaultmailcowhost).strip().rstrip('/')
    main_email = os.environ.get('MAILCOW_MAIN_EMAIL', defaultmailcowmainemail).strip()
    domain = os.environ.get('MAILCOW_DOMAIN', defaultmailcowdomain).strip()
    target = os.environ.get('MAILCOW_TARGET', defaultmailcowtarget).strip()
    imap_server = os.environ.get('MAILCOW_IMAP_SERVER', defaultmailcowimapserver).strip()
    imap_port = defaultmailcowimapport
    imap_password = os.environ.get('MAILCOW_IMAP_PASSWORD', defaultmailcowimappassword).strip()
    if not target and '@' in main_email:
        target = main_email
    if not domain and main_email:
        if '@' in main_email:
            domain = main_email.split('@', 1)[1].strip()
        else:
            domain = main_email[5:] if main_email.lower().startswith('mail.') else main_email
    if not imap_server and host:
        imap_server = urllib.parse.urlparse(host).hostname or ''
    return {
        'apikey': getmailcowkey(explicit_key),
        'host': host,
        'domain': domain,
        'mainemail': main_email,
        'target': target,
        'imapserver': imap_server,
        'imapport': imap_port,
        'imappassword': imap_password,
    }

class elitemailapi:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = getelitemailkey(api_key)
        self.base_url = 'https://api.elitemailz.in'
        self.session = curl_requests.Session(impersonate="chrome136")
        self.session.verify = False
        self.session.headers.update({
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        })
    init = __init__

    def getdomains(self) -> list:
        try:
            resp = self.session.get(f'{self.base_url}/domains', timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                members = data.get('hydra:member', [])
                active = [m['domain'] for m in members if isinstance(m, dict) and m.get('isActive', True)]
                if active:
                    return active
        except Exception as e:
            log.warn(f'EliteMail getdomains notice: {e}')
        return ['elitemailz.in', 'elitemail.site']

    def createinbox(self, domain: Optional[str] = None) -> Optional[Dict]:
        try:
            domains = self.getdomains()
            chosen_domain = domain if (domain and domain in domains) else (domains[0] if domains else 'elitemailz.in')
            payload = {
                'domain': chosen_domain,
                'label': 'Discord Registration'
            }
            resp = self.session.post(f'{self.base_url}/v1/mailboxes', json=payload, timeout=15)

            if resp.status_code in (400, 402, 403, 422) and any(w in resp.text.lower() for w in ("credit", "limit", "quota", "exhausted", "unauthorized")):
                log.error(f"EliteMail credits exhausted or key unauthorized: {resp.text[:80]}")
                return None

            if resp.status_code in (200, 201):
                data = resp.json()
                addr = data.get('address')
                credits = data.get('creditsRemaining')
                mid = data.get('mailboxId') or data.get('id')
                pwd = data.get('password')
                log.mail(f'EliteMail inbox provisioned: {addr} (Credits: {credits})')

                if credits is not None and int(credits) <= 0:
                    log.warn("EliteMail free credits reached 0.")

                return {
                    'address': addr,
                    'email': addr,
                    'id': data.get('id'),
                    'mailbox_id': mid,
                    'password': pwd,
                    'creditsRemaining': credits
                }
            elif resp.status_code == 429:
                retry_after = 20
                try:
                    retry_after = int(resp.headers.get("retry-after") or 20)
                except Exception:
                    pass
                log.warn(f"EliteMail create inbox rate limited [429]. Sleeping {retry_after}s until cooldown resets...")
                time.sleep(retry_after + 1.0)
                return self.createinbox(domain=domain)
            else:
                log.error(f'EliteMail create inbox failed: HTTP {resp.status_code} - {resp.text}')
        except Exception as e:
            log.error(f'EliteMail create inbox error: {e}')
        return None

    def burnmailbox(self, mailbox_id: str) -> bool:
        if not mailbox_id:
            return False
        try:
            resp = self.session.delete(f'{self.base_url}/accounts/{mailbox_id}', timeout=10)
            return resp.status_code in (200, 204)
        except Exception:
            return False

    def fetchverificationurl(self, email_address: str, timeout: int = 180) -> Optional[str]:
        target_addr = (email_address or '').strip().lower()
        log.mail(f'Polling EliteMail inbox for {target_addr} (timeout {timeout}s)...')
        start_time = time.time()
        seen_msg_ids = set()
        attempt = 0
        while (time.time() - start_time) < timeout:
            attempt += 1
            if attempt % 6 == 0:
                elapsed = int(time.time() - start_time)
                log.mail(f'Checking EliteMail inbox... ({elapsed}s elapsed)')
            try:
                resp = self.session.get(f'{self.base_url}/messages', timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    members = data.get('hydra:member', [])
                    for m in members:
                        msg_id = m.get('id')
                        if not msg_id or msg_id in seen_msg_ids:
                            continue
                        m_resp = self.session.get(f'{self.base_url}/messages/{msg_id}', timeout=10)
                        if m_resp.status_code == 200:
                            detail = m_resp.json()
                            det_to_raw = detail.get('to', [])
                            det_to = []
                            if isinstance(det_to_raw, list):
                                for item in det_to_raw:
                                    if isinstance(item, dict):
                                        det_to.append(str(item.get('address', '')).strip().lower())
                                    elif isinstance(item, str):
                                        det_to.append(item.strip().lower())
                            elif isinstance(det_to_raw, str):
                                det_to.append(det_to_raw.strip().lower())
                            if target_addr and det_to and (target_addr not in det_to):
                                continue
                            seen_msg_ids.add(msg_id)
                            text_parts = []
                            raw_text = detail.get('text') or ''
                            if raw_text:
                                text_parts.append(str(raw_text))
                            raw_html = detail.get('html') or ''
                            if isinstance(raw_html, list):
                                text_parts.extend((str(h) for h in raw_html if h))
                            elif isinstance(raw_html, str):
                                text_parts.append(raw_html)
                            raw_intro = detail.get('intro') or ''
                            if raw_intro:
                                text_parts.append(str(raw_intro))
                            combined = ' '.join(text_parts)
                            url = extractdiscordverifyurl(combined)
                            if url:
                                resolved = resolvediscordclick(url) or url
                                log.success(f'Discord verification link retrieved from EliteMail: {resolved[:65]}...')
                                return resolved
            except Exception as e:
                log.warn(f'EliteMail poll notice: {e}')
            time.sleep(2.5)
        return None

setattr(elitemailapi, '__init__', elitemailapi.init)


class orvionmailapi:
    _inbox_tokens: Dict[str, str] = {}
    _tokens_lock = threading.Lock()

    def __init__(self, domain: Optional[str] = None):
        self.base_url = 'https://orvionx.tech/api'
        self.domain = (domain or defaultorviondomain or 'orvionx.tech').strip()
        self.session = curl_requests.Session(impersonate="chrome136")
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
    init = __init__

    def getdomains(self) -> list:
        try:
            resp = self.session.get(f'{self.base_url}/public-domains', timeout=10)
            if resp.status_code == 200:
                data = resp.json().get('data', [])
                if isinstance(data, list):
                    domains = [d.get('domain') for d in data if isinstance(d, dict) and d.get('isEnabled') and d.get('domain')]
                    if domains:
                        return domains
        except Exception as e:
            log.warn(f'Orvion getdomains notice: {e}')
        return [self.domain] if self.domain else ['orvionx.tech']

    def createinbox(self, domain: Optional[str] = None) -> Optional[Dict]:
        try:
            chosen_domain = (domain or self.domain or 'orvionx.tech').strip()
            prefix = random.choice(string.ascii_lowercase) + ''.join(
                random.choices(string.ascii_lowercase + string.digits, k=11)
            )
            payload = {'username': prefix, 'domain': chosen_domain}
            resp = self.session.post(f'{self.base_url}/temp/create', json=payload, timeout=15)
            if resp.status_code in (200, 201):
                body = resp.json()
                data = body.get('data') if isinstance(body, dict) else None
                if isinstance(data, dict) and data.get('address') and data.get('accessToken'):
                    addr = data['address']
                    tok = data['accessToken']
                    with self._tokens_lock:
                        self._inbox_tokens[addr.lower()] = tok
                    log.mail(f'Orvion inbox provisioned: {addr}')
                    return {
                        'address': addr,
                        'email': addr,
                        'access_token': tok,
                        'id': data.get('id', ''),
                        'mode': 'orvion'
                    }
            log.error(f'Orvion create inbox failed: HTTP {resp.status_code} - {resp.text[:150]}')
        except Exception as e:
            log.error(f'Orvion create inbox error: {e}')
        return None

    def _get_token(self, email_address: str) -> Optional[str]:
        with self._tokens_lock:
            tok = self._inbox_tokens.get(email_address.lower())
        if tok:
            return tok
        try:
            resp = self.session.post(f'{self.base_url}/temp/restore', json={'address': email_address}, timeout=12)
            if resp.status_code == 200:
                data = resp.json().get('data') or {}
                tok = data.get('accessToken')
                if tok:
                    with self._tokens_lock:
                        self._inbox_tokens[email_address.lower()] = tok
                    return tok
        except Exception:
            pass
        return None

    def fetchverificationurl(self, email_address: str, timeout: int = 300, password: Optional[str] = None) -> Optional[str]:
        tok = self._get_token(email_address)
        if not tok:
            log.error(f'Orvion: no accessToken for {email_address}')
            return None
        start_time = time.time()
        log.mail(f'Polling Orvion inbox for {email_address} (timeout {timeout}s)...')
        check_count = 0
        while (time.time() - start_time) < timeout:
            check_count += 1
            try:
                resp = self.session.get(f'{self.base_url}/temp/{tok}/messages', timeout=12)
                if resp.status_code == 200:
                    messages = resp.json().get('data', [])
                    if isinstance(messages, list) and messages:
                        for msg in messages:
                            mid = msg.get('id')
                            if not mid:
                                continue
                            m_resp = self.session.get(f'{self.base_url}/temp/{tok}/messages/{mid}', timeout=12)
                            if m_resp.status_code == 200:
                                m_data = m_resp.json().get('data') or {}
                                content = (m_data.get('bodyText') or '') + '\n' + (m_data.get('bodyHtml') or '')
                                link = extractdiscordverificationurl(content)
                                if link:
                                    log.success(f'Discord verification link retrieved from Orvion: {link[:60]}...')
                                    return link
                if check_count % 5 == 0:
                    elapsed = int(time.time() - start_time)
                    log.mail(f'Checking Orvion inbox... ({elapsed}s elapsed)')
            except Exception as e:
                log.warn(f'Orvion poll notice: {e}')
            time.sleep(2.0)
        log.error(f'Orvion verification email timeout for {email_address}')
        return None

    def deleteinbox(self, email_address: str) -> bool:
        tok = self._get_token(email_address)
        if not tok:
            return False
        try:
            resp = self.session.delete(f'{self.base_url}/temp/{tok}', timeout=10)
            return resp.status_code in (200, 204)
        except Exception:
            return False


class mailcowapi:
    _mailbox_creds: Dict[str, str] = {}
    _creds_lock = threading.Lock()

    def __init__(self, api_key: Optional[str] = None, host: Optional[str] = None, domain: Optional[str] = None):
        cfg = getmailcowconfig(api_key)
        self.api_key = cfg['apikey']
        self.base_url = (host or cfg['host']).strip().rstrip('/')
        self.domain = (domain or cfg['domain']).strip()
        self.main_email = cfg['mainemail']
        self.target = cfg['target']
        self.imap_server = cfg['imapserver'] or (urllib.parse.urlparse(self.base_url).hostname or '')
        self.imap_port = int(cfg['imapport'] or 993)
        self.imap_password = cfg['imappassword']
        self.session = requests.Session()
        self.session.verify = False
        self.session.headers.update({
            'X-API-Key': self.api_key,
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    init = __init__

    def getdomains(self) -> list:
        try:
            resp = self.session.get(f'{self.base_url}/api/v1/get/domain/all', timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list):
                    active = [
                        d.get('domain_name')
                        for d in data
                        if isinstance(d, dict)
                        and d.get('domain_name')
                        and int(d.get('active_int', d.get('active', 1)) or 0) == 1
                    ]
                    if active:
                        return active
        except Exception as e:
            log.warn(f'Mailcow getdomains notice: {e}')
        return [self.domain] if self.domain else []

    def createinbox(self, domain: Optional[str] = None) -> Optional[Dict]:
        try:
            domains = self.getdomains()
            if domain and (not domains or domain in domains):
                chosen_domain = domain
            elif self.domain and (not domains or self.domain in domains):
                chosen_domain = self.domain
            elif domains:
                chosen_domain = domains[0]
            else:
                log.error('Mailcow create inbox failed: no active domain found')
                return None

            local_part = random.choice(string.ascii_lowercase) + ''.join(
                random.choices(string.ascii_lowercase + string.digits, k=13)
            )
            email_addr = f'{local_part}@{chosen_domain}'

            use_alias_mode = bool(self.target and '@' in self.target and self.imap_password)
            if use_alias_mode:
                payload = {
                    'address': email_addr,
                    'goto': self.target,
                    'active': '1'
                }
                resp = self.session.post(f'{self.base_url}/api/v1/add/alias', json=payload, timeout=15)
                if resp.status_code == 200:
                    res_json = resp.json()
                    ok = isinstance(res_json, list) and any(
                        isinstance(item, dict) and item.get('type') == 'success' for item in res_json
                    )
                    if ok:
                        log.mail(f'Mailcow alias provisioned: {email_addr} -> {self.target}')
                        return {
                            'address': email_addr,
                            'email': email_addr,
                            'password': '',
                            'id': email_addr,
                            'mailbox_id': email_addr,
                            'mode': 'alias'
                        }
                log.error(f'Mailcow create alias failed: HTTP {resp.status_code} - {resp.text[:200]}')
                return None

            pwd = 'Mc!' + ''.join(random.choices(string.ascii_letters + string.digits, k=12)) + '9@'
            payload = {
                'local_part': local_part,
                'domain': chosen_domain,
                'name': local_part,
                'quota': '2',
                'password': pwd,
                'password2': pwd,
                'active': '1',
                'force_pw_update': '0',
                'tls_enforce_in': '0',
                'tls_enforce_out': '0'
            }
            resp = self.session.post(f'{self.base_url}/api/v1/add/mailbox', json=payload, timeout=20)
            if resp.status_code == 200:
                res_json = resp.json()
                ok = isinstance(res_json, list) and any(
                    isinstance(item, dict) and item.get('type') == 'success' for item in res_json
                )
                if ok:
                    with self._creds_lock:
                        self._mailbox_creds[email_addr.lower()] = pwd
                    log.mail(f'Mailcow mailbox provisioned: {email_addr}')
                    return {
                        'address': email_addr,
                        'email': email_addr,
                        'password': pwd,
                        'id': email_addr,
                        'mailbox_id': email_addr,
                        'mode': 'mailbox'
                    }
                log.error(f'Mailcow create mailbox failed: {resp.text[:200]}')
            else:
                log.error(f'Mailcow create mailbox failed: HTTP {resp.status_code} - {resp.text[:200]}')
        except Exception as e:
            log.error(f'Mailcow create inbox error: {e}')
        return None

    def burnmailbox(self, mailbox_id: str) -> bool:
        if not mailbox_id:
            return False
        try:
            resp = self.session.post(f'{self.base_url}/api/v1/delete/mailbox', json=[mailbox_id], timeout=30)
            if resp.status_code != 200:
                return False
            res_json = resp.json()
            return isinstance(res_json, list) and any(
                isinstance(item, dict) and item.get('type') == 'success' for item in res_json
            )
        except Exception:
            return False

    @staticmethod
    def _decode_mime_header(val: str) -> str:
        if not val:
            return ''
        parts = []
        for chunk, enc in decode_header(val):
            if isinstance(chunk, bytes):
                parts.append(chunk.decode(enc or 'utf-8', errors='replace'))
            else:
                parts.append(str(chunk))
        return ''.join(parts)

    @staticmethod
    def _extract_email_body(msg_obj) -> str:
        parts = []
        if msg_obj.is_multipart():
            for part in msg_obj.walk():
                ctype = (part.get_content_type() or '').lower()
                if ctype in ('text/plain', 'text/html'):
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        parts.append(payload.decode(charset, errors='replace'))
        else:
            payload = msg_obj.get_payload(decode=True)
            if payload:
                charset = msg_obj.get_content_charset() or 'utf-8'
                parts.append(payload.decode(charset, errors='replace'))
            else:
                parts.append(str(msg_obj.get_payload() or ''))
        return '\n'.join(parts)

    def fetchverificationurl(self, email_address: str, timeout: int = 180, password: Optional[str] = None) -> Optional[str]:
        target_addr = (email_address or '').strip().lower()
        use_alias_mode = bool(self.target and '@' in self.target and self.imap_password)
        if use_alias_mode:
            imap_user = self.target
            imap_pass = self.imap_password
        else:
            imap_user = target_addr
            with self._creds_lock:
                cached_pwd = self._mailbox_creds.get(target_addr, '')
            imap_pass = password or cached_pwd

        if not imap_user or not imap_pass:
            log.warn(f'Mailcow: No IMAP password available for {target_addr}')
            return None

        log.mail(f'Polling Mailcow IMAP ({self.imap_server}:{self.imap_port}) for {target_addr} (timeout {timeout}s)...')
        start_time = time.time()
        seen_uids = set()
        attempt = 0

        while (time.time() - start_time) < timeout:
            attempt += 1
            if attempt % 6 == 0:
                elapsed = int(time.time() - start_time)
                log.mail(f'Checking Mailcow IMAP inbox... ({elapsed}s elapsed)')

            imap_conn = None
            try:
                if self.imap_port == 143:
                    imap_conn = imaplib.IMAP4(self.imap_server, self.imap_port, timeout=15)
                else:
                    imap_conn = imaplib.IMAP4_SSL(self.imap_server, self.imap_port, ssl_context=sslctx, timeout=15)
                imap_conn.login(imap_user, imap_pass)

                for folder in ('INBOX', 'Junk', 'Spam'):
                    typ, _ = imap_conn.select(folder, readonly=True)
                    if typ != 'OK':
                        continue
                    s_typ, s_data = imap_conn.uid('search', None, 'ALL')
                    if s_typ != 'OK' or not s_data or not s_data[0]:
                        continue
                    uids = s_data[0].split()
                    for uid in reversed(uids[-25:]):
                        uid_key = f'{folder}:{uid.decode(errors="ignore")}'
                        if uid_key in seen_uids:
                            continue
                        f_typ, f_data = imap_conn.uid('fetch', uid, '(RFC822)')
                        if f_typ != 'OK' or not f_data:
                            continue
                        raw_bytes = None
                        for item in f_data:
                            if isinstance(item, tuple) and len(item) >= 2:
                                raw_bytes = item[1]
                                break
                        if not raw_bytes:
                            continue
                        msg_obj = email.message_from_bytes(raw_bytes)
                        to_hdr = (self._decode_mime_header(msg_obj.get('To', '')) + ' ' +
                                  self._decode_mime_header(msg_obj.get('Delivered-To', ''))).lower()
                        if use_alias_mode and target_addr and target_addr not in to_hdr:
                            continue
                        seen_uids.add(uid_key)
                        body = self._extract_email_body(msg_obj)
                        url = extractdiscordverifyurl(body)
                        if url:
                            resolved = resolvediscordclick(url) or url
                            log.success(f'Discord verification link retrieved from Mailcow: {resolved[:65]}...')
                            return resolved
            except Exception as e:
                log.warn(f'Mailcow IMAP poll notice: {e}')
            finally:
                if imap_conn is not None:
                    try:
                        imap_conn.logout()
                    except Exception:
                        pass
            time.sleep(3.0)
        return None


setattr(mailcowapi, '__init__', mailcowapi.init)

_reuse_lock = threading.Lock()
_active_unconsumed_mailboxes: Dict[str, Dict] = {}


def getbulkmailapikey(explicit_key: Optional[str] = None) -> str:
    if explicit_key and str(explicit_key).strip():
        return str(explicit_key).strip()
    return os.environ.get("BULKMAIL_KEY", defaultbulkmailkey).strip()


def getbulkmailproductid(explicit_id: Optional[int] = None) -> int:
    if explicit_id is not None:
        try:
            v = int(explicit_id)
            if v > 0:
                return v
        except Exception:
            pass
    return int(defaultbulkmailproductid or 891)


def _read_reuse_list() -> List[Dict]:
    if not os.path.exists(reusefilepath):
        return []
    try:
        with open(reusefilepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_reuse_list(items: List[Dict]):
    os.makedirs(os.path.dirname(reusefilepath), exist_ok=True)
    try:
        with open(reusefilepath, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=4)
    except Exception:
        pass


def popreusemailbox() -> Optional[Dict]:
    with _reuse_lock:
        items = _read_reuse_list()
        if not items:
            return None
        first = items.pop(0)
        _write_reuse_list(items)
        return first if isinstance(first, dict) else None


def pushreusemailbox(mailbox: Optional[Dict]):
    if not isinstance(mailbox, dict):
        return
    addr = (mailbox.get("email") or mailbox.get("address") or "").strip().lower()
    if not addr:
        return
    with _reuse_lock:
        items = _read_reuse_list()
        if any((x.get("email") or x.get("address") or "").strip().lower() == addr for x in items if isinstance(x, dict)):
            return
        items.append(mailbox)
        _write_reuse_list(items)


def trackunconsumedmailbox(mailbox: Optional[Dict]):
    if not isinstance(mailbox, dict):
        return
    addr = (mailbox.get("email") or mailbox.get("address") or "").strip().lower()
    if not addr:
        return
    with _reuse_lock:
        _active_unconsumed_mailboxes[addr] = mailbox


def untrackunconsumedmailbox(mailbox: Optional[Dict]):
    if not isinstance(mailbox, dict):
        return
    addr = (mailbox.get("email") or mailbox.get("address") or "").strip().lower()
    if not addr:
        return
    with _reuse_lock:
        _active_unconsumed_mailboxes.pop(addr, None)


def flushunconsumedmailboxes():
    with _reuse_lock:
        pending = list(_active_unconsumed_mailboxes.values())
        _active_unconsumed_mailboxes.clear()
        if not pending:
            return
        items = _read_reuse_list()
        existing = {(x.get("email") or x.get("address") or "").strip().lower() for x in items if isinstance(x, dict)}
        added = 0
        for mb in pending:
            addr = (mb.get("email") or mb.get("address") or "").strip().lower()
            if addr and addr not in existing:
                items.append(mb)
                existing.add(addr)
                added += 1
        if added > 0:
            _write_reuse_list(items)


atexit.register(flushunconsumedmailboxes)


class BulkMailAPI:
    BASE_URL = "https://bulkmail.shop/api/v2"

    def __init__(self, api_key: str = None, product_id: int = None):
        self.api_key = getbulkmailapikey(api_key)
        self.product_id = getbulkmailproductid(product_id)
        self.session = requests.Session()
        self.session.headers.update({
            "X-API-Key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        self.session.verify = False

    def get_balance(self) -> Optional[float]:
        try:
            r = self.session.get(f"{self.BASE_URL}/balance", timeout=15)
            if r.status_code == 200:
                data = r.json()
                return data.get("balance") or (data.get("data") or {}).get("balance")
        except Exception as e:
            log.warn(f"BulkMail balance error: {e}")
        return None

    def purchase(self, quantity: int = 1) -> Optional[List[Dict]]:
        try:
            payload = {"product_id": int(self.product_id), "quantity": int(quantity)}
            r = self.session.post(f"{self.BASE_URL}/orders", json=payload, timeout=30)
            if r.status_code in (200, 201):
                data = r.json()
                d_obj = data.get("data") if isinstance(data.get("data"), dict) else {}
                stock_items = (
                    d_obj.get("stock_items")
                    or d_obj.get("items")
                    or (data.get("data") if isinstance(data.get("data"), list) else None)
                    or data.get("stock_items")
                    or data.get("items")
                    or []
                )
                if not stock_items:
                    log.error(f"BulkMail empty stock: {data}")
                    return None
                accounts = []
                for item in stock_items:
                    item = str(item).strip()
                    if not item:
                        continue
                    if "|" in item:
                        parts = item.split("|")
                        if len(parts) >= 4:
                            accounts.append({
                                "email": parts[0].strip(),
                                "address": parts[0].strip(),
                                "password": parts[1].strip(),
                                "refresh_token": parts[2].strip(),
                                "client_id": parts[3].strip(),
                                "recovery_email": parts[4].strip() if len(parts) > 4 else "",
                                "provider": "bulkmail",
                            })
                    elif ":" in item:
                        mail_addr, password = item.split(":", 1)
                        accounts.append({
                            "email": mail_addr.strip(),
                            "address": mail_addr.strip(),
                            "password": password.strip(),
                            "refresh_token": "",
                            "client_id": "",
                            "recovery_email": "",
                            "provider": "bulkmail",
                        })
                if accounts:
                    return accounts
            log.error(f"BulkMail order error HTTP {r.status_code}: {r.text[:160]}")
        except Exception as e:
            log.error(f"BulkMail purchase exception: {e}")
        return None

    def createinbox(self) -> Optional[Dict]:
        reused = popreusemailbox()
        if reused:
            addr = reused.get("email") or reused.get("address")
            log.mail(f"Reusing unused BulkMail inbox from config/reuse.json: {addr}")
            return reused
        purchased = self.purchase(1)
        if purchased:
            return purchased[0]
        return None


def get_ms_access_token(refresh_token: str, client_id: str = None) -> Optional[str]:
    try:
        cid = client_id or "9e5f94bc-e8a4-4e73-b8be-63364c29d753"
        rt = (refresh_token or "").strip()
        if rt.endswith("$"):
            rt = rt[:-1]
        scopes = [
            "https://graph.microsoft.com/.default",
            "https://graph.microsoft.com/Mail.Read offline_access",
            "offline_access Mail.Read",
        ]
        for scope in scopes:
            r = requests.post(
                "https://login.microsoftonline.com/common/oauth2/v2.0/token",
                data={
                    "client_id": cid,
                    "refresh_token": rt,
                    "grant_type": "refresh_token",
                    "scope": scope,
                },
                timeout=30,
                verify=False,
            )
            if r.status_code == 200 and r.json().get("access_token"):
                return r.json().get("access_token")
    except Exception:
        pass
    return None


class GraphFetcher:
    def __init__(self, email_addr: str, password: str, refresh_token: str, client_id: str, timeout: int = 180, poll_interval: float = 4.0):
        self.email = email_addr
        self.password = password
        self.refresh_token = refresh_token
        self.client_id = client_id
        self.timeout = timeout
        self.poll_interval = poll_interval

    def _list_messages(self, access_token: str, top: int = 10):
        return requests.get(
            "https://graph.microsoft.com/v1.0/me/messages",
            headers={"Authorization": f"Bearer {access_token}"},
            params={
                "$top": top,
                "$orderby": "receivedDateTime desc",
                "$select": "id,subject,body,from,receivedDateTime",
            },
            timeout=15,
            verify=False,
        )

    def wait_for_link(self) -> Optional[str]:
        if not self.refresh_token or not self.client_id:
            log.warn("GraphFetcher: missing refresh_token or client_id")
            return None
        access_token = get_ms_access_token(self.refresh_token, client_id=self.client_id)
        if not access_token:
            log.warn("GraphFetcher: failed to acquire Microsoft Graph access token")
            return None

        log.mail(f"Polling Outlook OAuth2 inbox via Microsoft Graph: {self.email}")
        end = time.time() + self.timeout
        seen_ids = set()
        while time.time() < end:
            try:
                response = self._list_messages(access_token, top=10)
                if response.status_code == 401:
                    access_token = get_ms_access_token(self.refresh_token, client_id=self.client_id)
                    if not access_token:
                        return None
                    continue
                for em in response.json().get("value", []):
                    em_id = em.get("id", "")
                    if em_id in seen_ids:
                        continue
                    from_addr = (em.get("from", {}).get("emailAddress", {}).get("address", "") or "").lower()
                    if "discord" not in from_addr:
                        seen_ids.add(em_id)
                        continue
                    body_html = (em.get("body", {}) or {}).get("content", "") or ""
                    direct = re.search(r'https://discord\.com/verify\?token=[^"\'\>\s]+', body_html)
                    if direct:
                        seen_ids.add(em_id)
                        log.success("Discord verification link retrieved from Outlook Graph")
                        return direct.group(0).replace("&amp;", "&")
                    for pat in [r'https://click\.discord\.com/ls/click\?[^"\'\>\s]+', r'https://links\.discord\.com[^"\'\>\s]+']:
                        for m in re.finditer(pat, body_html):
                            raw_u = m.group(0).replace("&amp;", "&")
                            try:
                                resp = requests.get(raw_u, allow_redirects=True, timeout=15, verify=False)
                                if "discord.com/verify" in resp.url:
                                    seen_ids.add(em_id)
                                    log.success("Discord verification link retrieved from Outlook Graph")
                                    return resp.url
                                vm = re.search(r'https://discord\.com/verify\?token=[^"\'\>\s]+', resp.text)
                                if vm:
                                    seen_ids.add(em_id)
                                    log.success("Discord verification link retrieved from Outlook Graph")
                                    return vm.group(0)
                            except Exception:
                                pass
                    seen_ids.add(em_id)
            except Exception:
                pass
            time.sleep(self.poll_interval)
        return None


def extractdiscordverifyurl(text: str) -> Optional[str]:
    if not text:
        return None
    cleaned = (
        text.replace("&amp;", "&")
        .replace("&#38;", "&")
        .replace("\\u0026", "&")
        .replace("\\/", "/")
    )
    patterns = [
        r'https://click\.discord\.com/ls/click\?upn=[^\s"\'<>\\)]+',
        r'https://(?:ptb\.|canary\.)?discord\.com/verify[^\s"\'<>\\)]*',
        r'https://(?:ptb\.|canary\.)?discordapp\.com/verify[^\s"\'<>\\)]*',
    ]
    for pat in patterns:
        m = re.search(pat, cleaned, re.IGNORECASE)
        if m:
            url = m.group(0).rstrip(').,;\'"')
            return url
    return None


def resolvediscordclick(url: str, proxy: Optional[str] = None) -> Optional[str]:
    if not url:
        return None
    if "discord.com/verify" in url.lower() or "discordapp.com/verify" in url.lower():
        return url
    if "click.discord.com" not in url.lower():
        return None
    try:
        proxies = None
        if proxy:
            p_url = formatproxyurl(proxy)
            if p_url:
                proxies = {"http": p_url, "https": p_url}
        resp = requests.get(
            url,
            allow_redirects=False,
            timeout=15,
            proxies=proxies,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/136.0.0.0 Safari/537.36"},
        )
        loc = resp.headers.get("Location") or resp.headers.get("location") or ""
        loc_low = loc.lower()
        if loc and ("discord.com/verify" in loc_low or "discordapp.com/verify" in loc_low or "token=" in loc_low):
            return loc
    except Exception:
        pass
    return None


def extractverifyurlfromtext(text: str) -> str:
    url = extractdiscordverifyurl(text)
    if url:
        return resolvediscordclick(url) or url
    return ""


def extractverificationtokenfromurl(url: str) -> str:
    if not url:
        return ""
    m = re.search(r'(?:token=|#token=|\?token=|token%3D|upn=|\/verify\/)([a-zA-Z0-9_\-\.=]{20,})', url)
    if m:
        tok = m.group(1).split('&')[0].split('#')[0]
        if len(tok) > 15:
            return tok
    try:
        parsed = urllib.parse.urlparse(url)
        params = urllib.parse.parse_qs(parsed.query)
        if "token" in params and params["token"]:
            return params["token"][0]
        frag_params = urllib.parse.parse_qs(parsed.fragment)
        if "token" in frag_params and frag_params["token"]:
            return frag_params["token"][0]
    except Exception:
        pass
    return ""


def resolveverificationurl(url: str, proxy: Optional[str] = None) -> str:
    res = resolvediscordclick(url)
    return res or url


def verifyemailviaapi(token: str, verify_url: str, proxy: Optional[str] = None) -> str:
    try:
        p_url = formatproxyurl(proxy) if proxy else None
        session = curl_requests.Session(impersonate="chrome136")
        if p_url:
            session.proxies = {"http": p_url, "https": p_url}
        verify_token = extractverificationtokenfromurl(verify_url)

        if not verify_token:
            location = verify_url
            click_headers = {
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "accept-language": "en-US,en;q=0.9",
                "user-agent": currentuseragent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"),
            }
            for _ in range(4):
                try:
                    r = session.get(location, headers=click_headers, allow_redirects=False, timeout=10)
                    next_loc = r.headers.get("Location", "") or r.headers.get("location", "")
                    verify_token = extractverificationtokenfromurl(next_loc) or extractverificationtokenfromurl(r.text)
                    if verify_token:
                        break
                    if not next_loc:
                        try:
                            r2 = session.get(location, headers=click_headers, allow_redirects=True, timeout=10)
                            verify_token = extractverificationtokenfromurl(r2.url) or extractverificationtokenfromurl(r2.text)
                        except Exception:
                            pass
                        break
                    if next_loc.startswith("/"):
                        location = "https://discord.com" + next_loc
                    else:
                        location = next_loc
                except Exception:
                    break

        if not verify_token:
            return "failed"

        headers = {
            'Authorization': token,
            'Content-Type': 'application/json',
            'User-Agent': currentuseragent('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36'),
            'Accept': '*/*',
            'Origin': 'https://discord.com',
            'Referer': 'https://discord.com/verify'
        }
        response = session.post(
            "https://discord.com/api/v9/auth/verify",
            headers=headers,
            json={"token": verify_token},
            timeout=15
        )
        if response.status_code in [200, 204]:
            try:
                res_data = response.json()
                new_tok = res_data.get("token")
                if new_tok and len(new_tok) > 25:
                    return new_tok
            except Exception:
                pass
            return "verified"
        try:
            res_json = response.json()
            if "captcha" in str(res_json).lower():
                return "captcha"
        except Exception:
            pass
    except Exception:
        pass
    return "failed"


def pollverificationurl(email_address: str, api_key: str, timeout: int = 300, mailbox_password: Optional[str] = None, mailbox_info: Optional[Dict] = None) -> str:
    if isinstance(mailbox_info, dict) and mailbox_info.get("refresh_token") and mailbox_info.get("client_id"):
        fetcher = GraphFetcher(
            email_address,
            mailbox_password or mailbox_info.get("password", ""),
            mailbox_info["refresh_token"],
            mailbox_info["client_id"],
            timeout=timeout,
        )
        return fetcher.wait_for_link() or ""
    target = (email_address or "").lower()
    mc_cfg = getmailcowconfig()
    mc_domain = (mc_cfg.get("domain") or "").lower()
    if activemailservice == "mailcow" or (mc_domain and target.endswith(f"@{mc_domain}")):
        client = mailcowapi(api_key if api_key else None)
        url = client.fetchverificationurl(email_address, timeout, password=mailbox_password)
        return url or ""
    elif activemailservice == "orvion" or target.endswith("@orvionx.tech") or target.endswith(".orvionx.tech"):
        client = orvionmailapi()
        url = client.fetchverificationurl(email_address, timeout)
        return url or ""
    elif activemailservice == "elitemail" or (api_key and api_key.startswith("em_")) or any(d in target for d in ["elitemailz.in", "elitemail.site"]):
        client = elitemailapi(api_key if (api_key and api_key.startswith("em_")) else None)
        url = client.fetchverificationurl(email_address, timeout)
        return url or ""
    return ""


_verified_cache: Dict[str, Tuple[bool, str]] = {}

def checkemailverifiedapi(token: str, proxy: Optional[str] = None):
    cached = _verified_cache.get(token)
    if cached is not None and cached[0] is True:
        return cached
    try:
        session = createtlssession(proxy=proxy)
        headers = getheaders(token)
        try:
            response = session.get('https://discord.com/api/v9/users/@me', headers=headers, timeout=10)
        except Exception:
            response = session.get('https://discord.com/api/v9/users/@me', headers=headers, timeout=10)

        if response.status_code == 200:
            data = response.json()
            verified = data.get('verified', False)
            email = data.get('email', 'N/A')
            if verified:
                _verified_cache[token] = (verified, email)
            return verified, email
        return None, None
    except Exception:
        return None, None


async def checkdiscordemailverified(page, token: str, proxy: Optional[str] = None) -> bool:
    if not token:
        return False
    cached = _verified_cache.get(token)
    if cached is not None and cached[0] is True:
        return True
    try:
        ver, _ = await asyncio.to_thread(checkemailverifiedapi, token, proxy)
    except Exception:
        ver = None
    return ver is True


def checktoken(token: str, proxy: Optional[str] = None) -> str:
    if not token:
        return 'INVALID'
    token = str(token).strip().strip('"')
    try:
        p_url = formatproxyurl(proxy) if proxy else None
        headers = {
            'Authorization': token,
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36',
            'sec-ch-ua': '"Not;A=Brand";v="8", "Chromium";v="136", "Google Chrome";v="136"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
        }
        session = curl_requests.Session(impersonate="chrome136")
        if p_url:
            session.proxies = {"http": p_url, "https": p_url}
        response = session.get(
            'https://discord.com/api/v9/users/@me/library',
            headers=headers,
            timeout=10
        )
        if response.status_code == 200:
            return 'VALID'
        elif response.status_code == 403:
            try:
                data = response.json()
                if isinstance(data, dict) and data.get('code') == 40002:
                    return 'UNVERIFIED_EMAIL'
            except Exception:
                pass
            return 'LOCKED'
        elif response.status_code == 401:
            return 'INVALID'
        elif response.status_code == 429:
            return 'ERROR: RATE_LIMITED'
        else:
            return f'INVALID (HTTP {response.status_code})'
    except Exception as e:
        log.warn(f"Token check error: {e}")
        return 'ERROR'


def fetchdiscordtoken(email: str, password: str, proxy: Optional[str] = None) -> str:
    url = "https://discord.com/api/v9/auth/login"
    ua = currentuseragent()
    sec_ch_ua = utilsdiscord.getsecchua() if utilsdiscord else '"Not;A=Brand";v="8", "Chromium";v="150", "Google Chrome";v="150"'

    headers = {
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.9",
        "content-type": "application/json",
        "origin": "https://discord.com",
        "priority": "u=1, i",
        "referer": "https://discord.com/channels/@me",
        "sec-ch-ua": sec_ch_ua,
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": ua,
        "x-super-properties": utilsdiscord.getsuperpropertiesb64(ua) if utilsdiscord else defaultsuperproperties
    }

    payload = {
        "gift_code_sku_id": None,
        "login": email,
        "login_source": None,
        "password": password,
        "undelete": False,
    }

    session = createtlssession(proxy=proxy)
    try:
        response = session.post(url, headers=headers, json=payload, timeout=25)
        if response.status_code != 200:
            return ""
        response_data = response.json()
        token = response_data.get("token")
        if not token:
            return ""
        return token
    except Exception:
        return ""


def ensurevzcapextension(ext_dir: str) -> bool:
    manifest_path = os.path.join(ext_dir, "manifest.json")
    if os.path.exists(manifest_path):
        return True
    if not vzcapextgithuburl:
        log.warn(f"VZCap extension missing at {ext_dir} and GitHub download URL is not set")
        return False
    try:
        log.captcha(f"VZCap extension missing, downloading from GitHub...")
        resp = requests.get(vzcapextgithuburl, timeout=45)
        if resp.status_code != 200 or not resp.content:
            log.warn(f"VZCap extension download failed (HTTP {resp.status_code})")
            return False
        os.makedirs(ext_dir, exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            names = zf.namelist()
            prefix = ""
            for n in names:
                if n.endswith("manifest.json"):
                    prefix = n[:-len("manifest.json")]
                    break
            for member in names:
                if prefix and not member.startswith(prefix):
                    continue
                rel = member[len(prefix):] if prefix else member
                if not rel or rel.endswith("/"):
                    continue
                target_p = os.path.join(ext_dir, rel.replace("/", os.sep))
                os.makedirs(os.path.dirname(target_p), exist_ok=True)
                with open(target_p, "wb") as out_f:
                    out_f.write(zf.read(member))
        if os.path.exists(manifest_path):
            log.success(f"VZCap extension downloaded to {ext_dir}")
            return True
    except Exception as e:
        log.warn(f"VZCap extension GitHub download error: {e}")
    return os.path.exists(manifest_path)


def setupvzcapextension(base_dir: Optional[str] = None, api_key: Optional[str] = None, enabled: Optional[bool] = None) -> str:
    ext_dir = base_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "extension", "vzcap")
    ensurevzcapextension(ext_dir)
    key_json_path = os.path.join(ext_dir, "key.json")
    target_key = (api_key or loadvzcapkey() or defaultvzcapkey or "").strip()
    is_enabled = appconfig.get("captcha_enabled", True) if enabled is None else enabled
    if os.path.exists(ext_dir):
        existing_key = ""
        if os.path.exists(key_json_path):
            try:
                with open(key_json_path, "r", encoding="utf-8") as kf:
                    kd = json.load(kf)
                    existing_key = str(kd.get("apiKey") or "").strip()
            except Exception:
                existing_key = ""
        if target_key and (not os.path.exists(key_json_path) or not existing_key or existing_key != target_key):
            try:
                with open(key_json_path, "w", encoding="utf-8") as kf:
                    json.dump({"apiKey": target_key}, kf, indent=2)
                log.success(f"VZCap key.json synced from input/vzcap.txt (enabled={bool(is_enabled)})")
            except Exception as e:
                log.warn(f"Notice updating VZCap key.json: {e}")
        elif existing_key and not target_key:
            log.info(f"VZCap key.json active ({existing_key[:12]}...)")

    return ext_dir


usernameprefixes = [
    "super", "hyped", "ultra", "mega", "dark", "epic", "toxic", "shadow", "cyber", "phantom",
    "ghost", "silent", "iron", "alpha", "cosmic", "solar", "lunar", "wild", "savage", "frost",
    "blaze", "storm", "swift", "hyper", "prime", "noble", "vivid", "atomic", "astral", "chrono",
    "crypto", "delta", "echo", "fatal", "furious", "glitch", "golden", "heavy", "hidden", "lethal",
    "lucky", "magic", "mystic", "neon", "ninja", "omega", "pixel", "quantum", "rapid", "rogue",
    "rusty", "sacred", "secret", "sharp", "silver", "sonic", "stealth", "stellar", "turbo", "valiant",
    "viper", "vortex", "wicked", "zero", "apex", "brave", "chill", "crazy", "divine", "elite"
]

usernamesuffixes = [
    "gamer", "fox", "wolf", "tiger", "bear", "eagle", "hawk", "lion", "dragon", "knight",
    "blade", "viper", "ghost", "sniper", "hunter", "shadow", "runner", "pilot", "raider", "reaper",
    "striker", "warrior", "wizard", "demon", "beast", "titan", "scout", "ranger", "ninja", "samurai",
    "soldier", "champion", "legend", "master", "slayer", "viking", "spark", "pulse", "storm", "flash",
    "specter", "falcon", "raven", "cobra", "phantom", "bullet", "bandit", "pirate", "rebel", "nomad",
    "drifter", "seeker", "walker", "fighter", "player", "bot", "droid", "cyborg", "maker", "crafter"
]


firstnames = [
    "Dian", "James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
    "Christopher", "Daniel", "Matthew", "Anthony", "Mark", "Donald", "Steven", "Paul", "Andrew", "Joshua",
    "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
    "Liam", "Noah", "Oliver", "Elijah", "Benjamin", "Lucas", "Henry", "Theodore", "Alexander", "Samuel",
    "Emma", "Olivia", "Charlotte", "Amelia", "Sophia", "Mia", "Isabella", "Ava", "Evelyn", "Luna"
]

lastnames = [
    "Martinez", "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez",
    "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
    "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
    "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
    "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts"
]


def generateusername() -> str:
    prefix = random.choice(usernameprefixes)
    suffix = random.choice(usernamesuffixes)
    digits_len = random.randint(12, 15)
    digits = "".join(random.choices(string.digits, k=digits_len))
    style = random.choice(["superhawk_dot", "superhawk_under", "superhawk_bare", "dot_dot", "dot_under", "under_under"])
    if style == "superhawk_dot":
        username = f"{prefix}{suffix}.{digits}"
    elif style == "superhawk_under":
        username = f"{prefix}{suffix}_{digits}"
    elif style == "superhawk_bare":
        username = f"{prefix}{suffix}{digits}"
    elif style == "dot_dot":
        username = f"{prefix}.{suffix}.{digits}"
    elif style == "dot_under":
        username = f"{prefix}.{suffix}_{digits}"
    else:
        username = f"{prefix}_{suffix}_{digits}"

    if len(username) > 32:
        username = username[:32]
    return username


def generatedisplayname() -> str:
    return f"{random.choice(firstnames)} {random.choice(lastnames)}"


def cleanextraoutputfiles(output_dir: str):
    allowed = {"valid.txt", "locked.txt", "invalid.txt"}
    if os.path.exists(output_dir):
        for fname in os.listdir(output_dir):
            if fname.endswith(".txt") and fname not in allowed:
                try:
                    os.remove(os.path.join(output_dir, fname))
                except Exception:
                    pass


webhookurl = None
webhookenabled = False

webhookconfig = {
    "valid": {
        "color": 0x00FF00,
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRw62z8rm-hktNSXCbhOLMnK-JT2THPTqs-_kHaAVNjrA&s=10",
        "title": "VALID ACCOUNT"
    },
    "locked": {
        "color": 0xFFFF00,
        "image": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR4FGviJBNPx34SnOeC-wkmxISpo5rOgNdZbmqz6ggQeQ&s=10",
        "title": "LOCKED ACCOUNT"
    },
    "invalid": {
        "color": 0xFF0000,
        "image": "https://png.pngtree.com/png-clipart/20230105/original/pngtree-wrong-icon-png-image_8873319.png",
        "title": "INVALID ACCOUNT"
    }
}

def masktoken(token: str, visible: int = 10, masked: int = 8) -> str:
    value = str(token or "").strip()
    if not value or value == "NO_TOKEN":
        return "None"
    shown = min(visible, max(4, len(value) // 2))
    return value[:shown] + ("*" * masked)

def sendwebhook(email: str, password: str, token: str, status: str, emailstatus: str = "Unverified", accountnumber: int = 0):
    global webhookenabled, webhookurl
    target_url = webhookurl or appconfig.get("webhook_url")
    is_enabled = webhookenabled or appconfig.get("webhook_enabled")
    if not is_enabled or not target_url:
        return

    try:
        statuslower = str(status or "invalid").lower()
        if "lock" in statuslower:
            cfg = webhookconfig["locked"]
        elif "valid" in statuslower:
            cfg = webhookconfig["valid"]
        else:
            cfg = webhookconfig["invalid"]

        maskedtoken = masktoken(token)

        embed = {
            "title": f"#{accountnumber} - {cfg['title']}" if accountnumber else cfg['title'],
            "color": cfg["color"],
            "fields": [
                {"name": "Email", "value": f"`{email}`", "inline": False},
                {"name": "Password", "value": f"`{password}`", "inline": False},
                {"name": "Token", "value": f"`{maskedtoken}`", "inline": False},
                {"name": "Email Status", "value": f"`{emailstatus}`", "inline": True},
                {"name": "Time", "value": f"<t:{int(time.time())}:T>", "inline": True}
            ],
            "thumbnail": {"url": cfg["image"], "height": 100, "width": 100},
            "footer": {"text": "Discord Account Generator", "icon_url": "https://www.gstatic.com/images/branding/product/1x/discord_512dp.png"},
            "timestamp": datetime.now().isoformat()
        }

        payload = {
            "embeds": [embed],
            "username": "Account Generator Bot",
            "avatar_url": "https://www.gstatic.com/images/branding/product/1x/discord_512dp.png"
        }

        response = requests.post(target_url, json=payload, timeout=10)
        if response.status_code not in [200, 204]:
            log.warn(f"Webhook send notice: status {response.status_code}")
        else:
            log.success("Dispatched account details to Discord Webhook ✓")
    except Exception as e:
        log.warn(f"Notice sending Discord webhook: {e}")

accountstats = {'valid': 0, 'invalid': 0, 'locked': 0}
accountstatslock = threading.Lock()

def getaccountstats():
    with accountstatslock:
        stats = accountstats.copy()
    total = stats['valid'] + stats['invalid'] + stats['locked']
    if total > 0:
        stats['valid_percent'] = f"{(stats['valid'] / total * 100):.1f}%"
        stats['total'] = total
    else:
        stats['valid_percent'] = "0.0%"
        stats['total'] = 0
    return stats

def saveaccounttofile(email: str, password: str, token: str, status: str, verified: bool = False, accountnumber: int = 0):
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)
    cleanextraoutputfiles(output_dir)
    stat = str(status or "").upper()
    if verified and stat == "UNVERIFIED_EMAIL":
        stat = "VALID"
    try:
        if stat == "VALID":
            target = os.path.join(output_dir, "valid.txt")
            log.success("Saved VALID EV account to output/valid.txt")
        elif "LOCK" in stat:
            target = os.path.join(output_dir, "locked.txt")
            log.warn("Saved LOCKED account to output/locked.txt")
        else:
            target = os.path.join(output_dir, "invalid.txt")
            log.error(f"Saved INVALID account to output/invalid.txt ({stat})")

        with open(target, "a", encoding="utf-8") as f:
            f.write(f"{email}:{password}:{token}\n")

        with accountstatslock:
            if stat == "VALID":
                accountstats['valid'] += 1
            elif "LOCK" in stat:
                accountstats['locked'] += 1
            else:
                accountstats['invalid'] += 1

            total = accountstats['valid'] + accountstats['invalid'] + accountstats['locked']
            validpercent = (accountstats['valid'] / total * 100) if total > 0 else 0

        statsmsg = f"Valid: {accountstats['valid']} | Invalid: {accountstats['invalid']} | Locked: {accountstats['locked']} | Valid %: {validpercent:.1f}%"
        log.success(statsmsg)

        email_status = "Verified" if verified else "Unverified"
        sendwebhook(email, password, token, stat, emailstatus=email_status, accountnumber=accountnumber)
    except Exception as e:
        log.error(f"Failed to save account record: {e}")

async def safewaitandtype(page, selector: str, value: str, label: str, timeout: float = 15.0, loose: bool = False) -> bool:
    def match(cur) -> bool:
        cur = str(cur or "").strip()
        val = str(value or "").strip()
        if cur == val:
            return True
        return bool(loose and cur.lower() == val.lower())

    for attempt in range(3):
        try:
            el = await page.wait_for(selector, timeout=int(timeout))
            if not el and loose:
                el = await page.query_selector(selector)

            cur = await page.evaluate(f"(() => {{ const el = document.querySelector('{selector}'); return el ? (el.value || '') : ''; }})()")
            if cur is not None and match(cur):
                log.info(f"{label} already matched ({len(value)} chars)")
                return True

            if el:
                try:
                    await el.click()
                except Exception:
                    await page.evaluate(f"(() => {{ const el = document.querySelector('{selector}'); if (el) el.focus(); }})()")
                await asyncio.sleep(random.uniform(0.04, 0.08))

                for ch in value:
                    await page.send("Input.dispatchKeyEvent", {"type": "char", "text": ch})
                    await asyncio.sleep(random.uniform(0.018, 0.038))
                await asyncio.sleep(random.uniform(0.04, 0.08))

                cur = await page.evaluate(f"(() => {{ const el = document.querySelector('{selector}'); return el ? (el.value || '') : ''; }})()")
                if cur is not None and match(cur):
                    log.info(f"{label} typed via fast CDP ({len(value)} chars)")
                    return True

                try:
                    escapedval = json.dumps(value)
                    await page.evaluate(f"(() => {{\n                        const el = document.querySelector('{selector}');\n                        if (el) {{\n                            const nativesetter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, \"value\").set;\n                            nativesetter.call(el, {escapedval});\n                            el.dispatchEvent(new Event(\"input\", {{ bubbles: true }}));\n                            el.dispatchEvent(new Event(\"change\", {{ bubbles: true }}));\n                        }}\n                    }})()")
                    await asyncio.sleep(0.02)
                except Exception:
                    pass

                cur = await page.evaluate(f"(() => {{ const el = document.querySelector('{selector}'); return el ? (el.value || '') : ''; }})()")
                if cur is not None and match(cur):
                    log.info(f"{label} typed via React setter ({len(value)} chars)")
                    return True

        except asyncio.TimeoutError:
            log.warn(f"{label} wait timeout (attempt {attempt+1}/3) for {selector}")
        except Exception as e:
            log.warn(f"{label} input failed (attempt {attempt+1}/3): {e}")

        await asyncio.sleep(0.04)

    log.error(f"{label} input FAILED after retries (value never stuck): {selector}")
    return False


async def filldateofbirth(page) -> bool:
    async def presskey(keycode: int, keyname: str, hold: float = 0.012, after: float = 0.018):
        await page.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", "windowsVirtualKeyCode": keycode, "key": keyname, "code": keyname})
        await asyncio.sleep(hold)
        await page.send("Input.dispatchKeyEvent", {"type": "keyUp", "windowsVirtualKeyCode": keycode, "key": keyname, "code": keyname})
        await asyncio.sleep(after)

    async def clickmouse(x: float, y: float):
        await page.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        await asyncio.sleep(0.02)
        await page.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
        await asyncio.sleep(0.02)
        await page.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})

    async def selectdobfield(label_list: List[str], pick_val: str, fallback_scrolls: int) -> bool:
        sel = ", ".join([f'[aria-label*="{lb}"]' for lb in label_list])
        await page.wait_for(sel, timeout=8.0)
        coords = await page.evaluate(f"(() => {{\n            const el = document.querySelector({json.dumps(sel)});\n            if (!el) return null;\n            const box = el.closest('[class*=\"control\"]') || el.closest('[role=\"combobox\"]')?.parentElement || el.parentElement?.parentElement || el;\n            box.scrollIntoView({{ block: 'center', behavior: 'instant' }});\n            const r = box.getBoundingClientRect();\n            if (r.width < 4 || r.height < 4) {{\n                const r2 = el.getBoundingClientRect();\n                return {{ x: r2.left + r2.width / 2, y: r2.top + r2.height / 2 }};\n            }}\n            return {{ x: r.left + r.width / 2, y: r.top + r.height / 2 }};\n        }})()")
        if not isinstance(coords, dict) or "x" not in coords:
            return False
        await clickmouse(float(coords["x"]), float(coords["y"]))
        await asyncio.sleep(0.14)
        clicked = await page.evaluate(f"(() => {{\n            const opts = Array.from(document.querySelectorAll('[role=\"option\"], [role=\"listbox\"] [class*=\"option\"]'));\n            const tgt = {json.dumps(str(pick_val).lower())};\n            const hit = opts.find(o => (o.innerText || o.textContent || '').trim().toLowerCase() === tgt)\n                || opts.find(o => (o.innerText || o.textContent || '').trim().toLowerCase().startsWith(tgt));\n            if (hit) {{\n                hit.scrollIntoView({{ block: 'nearest' }});\n                hit.click();\n                return true;\n            }}\n            return false;\n        }})()")
        if clicked:
            await asyncio.sleep(0.08)
            return True
        for ch in str(pick_val):
            await page.send("Input.dispatchKeyEvent", {"type": "char", "text": ch})
            await asyncio.sleep(0.02)
        await asyncio.sleep(0.08)
        clicked2 = await page.evaluate(f"(() => {{\n            const opts = Array.from(document.querySelectorAll('[role=\"option\"]'));\n            const tgt = {json.dumps(str(pick_val).lower())};\n            const hit = opts.find(o => (o.innerText || o.textContent || '').trim().toLowerCase().startsWith(tgt));\n            if (hit) {{ hit.click(); return true; }}\n            return false;\n        }})()")
        if clicked2:
            await asyncio.sleep(0.08)
            return True
        for _ in range(fallback_scrolls):
            await presskey(40, "ArrowDown", hold=0.010, after=0.016)
        await presskey(13, "Enter", hold=0.015, after=0.05)
        return True

    try:
        months = ["January", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
        chosen_month = random.choice(months)
        chosen_day = str(random.randint(1, 28))
        chosen_year = str(random.randint(1988, 2003))

        if not await selectdobfield(["Month", "Mês"], chosen_month, random.randint(1, 11)):
            return False
        await asyncio.sleep(0.08)
        if not await selectdobfield(["Day", "Dia"], chosen_day, random.randint(1, 26)):
            return False
        await asyncio.sleep(0.08)
        if not await selectdobfield(["Year", "Ano"], chosen_year, random.randint(18, 30)):
            return False

        auditdob = await page.evaluate("(() => {\n            const m = document.querySelector('[aria-label*=\"Month\"], [aria-label*=\"Mês\"]');\n            const d = document.querySelector('[aria-label*=\"Day\"], [aria-label*=\"Dia\"]');\n            const y = document.querySelector('[aria-label*=\"Year\"], [aria-label*=\"Ano\"]');\n            const getVal = (el) => {\n                if (!el) return '';\n                const wrap = el.closest('[class*=\"select\"]') || el.parentElement?.parentElement || el;\n                return (wrap.innerText || el.value || '').trim();\n            };\n            const err = document.querySelector('div[class*=\"errorMessage\"], span[class*=\"errorMessage\"], div[class*=\"error-\"]');\n            return {\n                month: getVal(m),\n                day: getVal(d),\n                year: getVal(y),\n                haserr: !!(err && (err.innerText || err.textContent || '').toLowerCase().includes('valid date'))\n            };\n        })()")

        audityear = auditdob.get("year", "") or chosen_year
        if auditdob.get("haserr"):
            log.warn("Invalid DOB detected, retrying day/year...")
            await selectdobfield(["Day", "Dia"], "15", 14)
            await selectdobfield(["Year", "Ano"], "1996", 24)

        log.success(f"Date of Birth selected ({chosen_month} {chosen_day}, {chosen_year})")
        return True
    except Exception as e:
        log.warn(f"DOB selection notice: {e}")
        return False


async def fillregistrationform(page, email: str, displayname: str, username: str, password: str) -> bool:
    log.form("Entering registration credentials via fast CDP...")

    if not await safewaitandtype(page, 'input[name="email"]', email, "Email", timeout=15.0, loose=True):
        return False
    await asyncio.sleep(random.uniform(0.06, 0.12))
    if not await safewaitandtype(page, 'input[name="global_name"]', displayname, "Display name", timeout=15.0, loose=False):
        return False
    await asyncio.sleep(random.uniform(0.06, 0.12))
    if not await safewaitandtype(page, 'input[name="username"]', username, "Username", timeout=15.0, loose=True):
        return False
    await asyncio.sleep(random.uniform(0.06, 0.12))

    pwok = await safewaitandtype(page, 'input[aria-label="Password"]', password, "Password", timeout=15.0)
    if not pwok:
        pwok = await safewaitandtype(page, 'input[name="password"]', password, "Password", timeout=8.0)
    if not pwok:
        return False

    await asyncio.sleep(random.uniform(0.07, 0.14))

    try:
        auditdata = await page.evaluate("(() => {\n            const e = document.querySelector('input[name=\"email\"]');\n            const g = document.querySelector('input[name=\"global_name\"]');\n            const u = document.querySelector('input[name=\"username\"]');\n            const p = document.querySelector('input[aria-label=\"Password\"]') || document.querySelector('input[name=\"password\"]');\n            return {\n                email: e ? (e.value || '') : '',\n                global_name: g ? (g.value || '') : '',\n                username: u ? (u.value || '') : '',\n                password: p ? (p.value || '') : ''\n            };\n        })()")
        if not isinstance(auditdata, dict):
            auditdata = {}
        eok = auditdata.get("email", "").strip().lower() == email.strip().lower()
        gok = auditdata.get("global_name", "").strip() == displayname.strip()
        uok = auditdata.get("username", "").strip().lower() == username.strip().lower()
        pok = auditdata.get("password", "").strip() == password.strip()
        if not (eok and gok and uok and pok):
            log.error(f"Form audit failed (e={eok}, g={gok}, u={uok}, p={pok}), aborting submit")
            return False
        log.success("Form filled and verified successfully")
    except Exception as e:
        log.warn(f"Form audit warning (non-fatal): {e}")

    dobok = await filldateofbirth(page)
    if not dobok:
        dobok = await filldateofbirth(page)

    try:
        cbs = await page.query_selector_all('input[type="checkbox"]')
        cnt = 0
        for cb in cbs:
            try:
                ischecked = await cb.run_js("function() { return !!this.checked; }")
                if not ischecked:
                    await cb.click()
                    cnt += 1
            except Exception:
                pass
        if cnt > 0:
            log.success(f"Clicked {cnt} checkbox(es) via fast CDP")
    except Exception:
        pass

    clicked = False
    try:
        submit = await asyncio.wait_for(page.query_selector('button[type="submit"]'), timeout=2.0)
        if submit:
            await submit.click()
            clicked = True
            log.info("Clicked button[type=submit] via native CDP")
    except Exception:
        pass

    if not clicked:
        try:
            clicked = await page.evaluate("(() => {\n            const btn = document.querySelector('button[type=\"submit\"]') ||\n                        Array.from(document.querySelectorAll('button')).find(b =>\n                            /continue|create|submit|register/i.test(b.textContent || '')\n                        );\n            if (btn) {\n                btn.click();\n                return true;\n            }\n            return false;\n        })()")
            if clicked:
                log.info("Clicked submit button via DOM fallback")
        except Exception:
            pass

    if not clicked:
        try:
            await page.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", "windowsVirtualKeyCode": 13, "key": "Enter", "code": "Enter"})
            await page.send("Input.dispatchKeyEvent", {"type": "keyUp", "windowsVirtualKeyCode": 13, "key": "Enter", "code": "Enter"})
            clicked = True
            log.info("Pressed Enter to submit via native CDP")
        except Exception:
            pass

    if not clicked:
        log.error("Failed to click submit button!")
        return False
    log.success("Form submitted!")
    return True


async def waitforaccountcreation(page, timeout: int = 180, proxy: Optional[str] = None, w_prefix: str = "") -> bool:
    start_time = time.time()
    last_url = ""
    i = 0
    captcha_seen_count = 0
    last_captcha_seen = False
    while (time.time() - start_time) < timeout:
        await asyncio.sleep(1.5)
        i += 1
        try:
            current_url = await page.evaluate("window.location.href")
            current_url = str(current_url or "")
            if current_url and current_url != last_url:
                log.info(f"{w_prefix}URL updated: {current_url}")
                last_url = current_url

            if not current_url:
                continue

            skip = ['discord.com/register', 'discord.com/login', 'chrome://', 'brave://', 'edge://']
            if 'discord.com' in current_url and not any(s in current_url for s in skip):
                log.success(f"{w_prefix}Account created! Redirected to: {current_url}")
                return True

            tok_present = await page.evaluate("\n                (() => {\n                    try {\n                        const t = localStorage.getItem('token');\n                        if (t && t.length > 25) return true;\n                    } catch(e) {}\n                    return false;\n                })()\n            ")
            if tok_present:
                log.success(f"{w_prefix}Account created! Discord session token detected.")
                return True

            body_txt = await page.evaluate("(document.body ? document.body.innerText.slice(0, 2000) : '').toLowerCase()")

            if any(k in body_txt for k in ["rate limit", "too fast", "registering too fast", "you are being rate limited"]):
                log.warn(f"{w_prefix}Rate limit detected on registration page!")
                if proxy:
                    markproxyratelimited(proxy)
                return False

            if any(k in body_txt for k in ["check your email", "sent a verification link", "verification link sent", "we've sent a link", "verify your email"]):
                has_active_captcha = await page.evaluate("(() => {\n                    const iframes = Array.from(document.querySelectorAll('iframe'));\n                    return iframes.some(f => (f.src || '').includes('hcaptcha') || (f.src || '').includes('cloudflare'));\n                })()")
                if not has_active_captcha:
                    log.success(f"{w_prefix}Registration completed! Discord waiting for email verification.")
                    return True

            is_captcha_active = await page.evaluate("(() => {\n                const iframes = Array.from(document.querySelectorAll('iframe'));\n                const hasFr = iframes.some(f => (f.src || '').includes('hcaptcha') || (f.src || '').includes('cloudflare'));\n                const hasBox = !!document.querySelector('[class*=\"h-captcha\"], [id*=\"hcaptcha\"], [data-sitekey]');\n                const txt = (document.body ? document.body.innerText : '').toLowerCase();\n                return hasFr || hasBox || txt.includes(\"verify you are human\") || txt.includes(\"challenge\");\n            })()")

            if is_captcha_active:
                if not last_captcha_seen:
                    captcha_seen_count += 1
                    last_captcha_seen = True
                    log.captcha(f"{w_prefix}Registration challenge #{captcha_seen_count} active — VZCap solving...")
                    if captcha_seen_count >= 5:
                        log.warn(f"{w_prefix}Captcha loop threshold reached ({captcha_seen_count} challenges). Discord rejecting session.")
                        return False
                elif i % 6 == 0:
                    log.captcha(f"{w_prefix}Registration challenge #{captcha_seen_count} in progress...")
            else:
                last_captcha_seen = False

            if i % 8 == 0:
                err_text = await page.evaluate("\n                    (() => {\n                        const err = document.querySelector('[class*=\"errorMessage_\"]') || document.querySelector('[role=\"alert\"]');\n                        return err ? (err.textContent || '').trim() : '';\n                    })()\n                ")
                if err_text:
                    err_lower = err_text.lower()
                    if "rate limit" in err_lower or "too fast" in err_lower:
                        log.warn(f"{w_prefix}Rate limit detected in error text: {err_text}")
                        if proxy:
                            markproxyratelimited(proxy)
                        return False
                    log.warn(f"{w_prefix}Discord form notice: {err_text}")
        except Exception:
            pass
    log.error(f"{w_prefix}Timeout (180s) waiting for account creation redirect")
    return False

async def waitfordiscordtoken(page, timeout: int = 60, email: str = "", password: str = "", proxy: Optional[str] = None) -> str:
    log.token("Extracting token from browser context...")
    start_time = time.time()
    while (time.time() - start_time) < timeout:
        try:
            token = await page.evaluate("\n                (() => {\n                    // 1. Try direct Webpack chunk extraction (dynamic chunk ID)\n                    try {\n                        const chunks = window.webpackChunkdiscord_app;\n                        if (chunks) {\n                            const chunkId = \"extract_\" + Math.random().toString(36).substring(2, 15);\n                            let store;\n                            chunks.push([[chunkId], {}, (e) => { store = Object.values(e.c); }]);\n                            if (store) {\n                                const mod = store.find(m => m?.exports?.default?.getToken !== undefined);\n                                if (mod && mod.exports?.default?.getToken) {\n                                    const auth = mod.exports.default.getToken();\n                                    if (auth) return String(auth).replace(/^\"|\"$/g, '');\n                                }\n                            }\n                        }\n                    } catch(e) {}\n\n                    // 2. Try direct localStorage search (fuzzy match)\n                    try {\n                        for (let i = 0; i < window.localStorage.length; i++) {\n                            const key = window.localStorage.key(i);\n                            if (key && key.toLowerCase().includes('token')) {\n                                const val = window.localStorage.getItem(key);\n                                if (val && val.length > 30) {\n                                    return String(val).replace(/^\"|\"$/g, '');\n                                }\n                            }\n                        }\n                    } catch(e) {}\n\n                    // 3. Try standard iframe localstorage fallback\n                    try {\n                        const node = document.createElement('iframe');\n                        document.body.appendChild(node);\n                        const auth = node.contentWindow.localStorage.token || node.contentWindow.localStorage.getItem('token');\n                        document.body.removeChild(node);\n                        if (auth) return String(auth).replace(/^\"|\"$/g, '');\n                    } catch(e) {}\n\n                    try {\n                        const t = localStorage.getItem('token');\n                        if (t) return String(t).replace(/^\"|\"$/g, '');\n                    } catch(e) {}\n                    return \"\";\n                })()\n            ")
            if token and len(token) > 25:
                try:
                    in_page_raw = await page.evaluate(f"(() => {{\n                        return fetch('/api/v9/users/@me', {{\n                            headers: {{ 'Authorization': {json.dumps(token)}, 'Content-Type': 'application/json' }}\n                        }}).then(async r => {{\n                            if (r.status !== 200) return JSON.stringify({{ s: r.status }});\n                            const d = await r.json();\n                            return JSON.stringify({{ s: 200, v: !!d.verified }});\n                        }}).catch(() => JSON.stringify({{ s: 0 }}));\n                    }})()")
                    in_page = None
                    if isinstance(in_page_raw, str) and in_page_raw.strip().startswith("{"):
                        try:
                            in_page = json.loads(in_page_raw)
                        except Exception:
                            in_page = None
                except Exception:
                    in_page = None
                if isinstance(in_page, dict) and in_page.get("s") == 200:
                    state = "VALID" if in_page.get("v") else "UNVERIFIED_EMAIL"
                    log.success(f"Discord Token captured: {token[:20]}...{token[-6:]} ({state})")
                    return token
                status = checktoken(token, proxy=proxy)
                if status in ["VALID", "UNVERIFIED_EMAIL"] or (status != "INVALID" and not str(status).startswith("INVALID")):
                    log.success(f"Discord Token captured: {token[:20]}...{token[-6:]} ({status})")
                    return token
        except Exception:
            pass
        await asyncio.sleep(1.0)

    if email and password:
        log.token("Browser token poll timed out. Attempting API fallback login...")
        api_tok = await asyncio.to_thread(fetchdiscordtoken, email, password, proxy)
        if api_tok:
            log.success(f"Discord Token captured via API fallback: {api_tok[:20]}...{api_tok[-6:]}")
            return api_tok

    return ""


class Options:
    args = None
    def init(self, arglist):
        self.args = arglist
    def setargument(self, arg):
        self.args.append(arg)
setattr(Options, '__init__', Options.init)
setattr(Options, 'set_argument', Options.setargument)

class pydollelementadapter:
    def init(self, el):
        self.el = el

    async def click(self):
        return await self.el.click()

    async def runjs(self, fn_str: str):
        res = await self.el.execute_script(fn_str, return_by_value=True)
        if isinstance(res, dict):
            return res.get("result", {}).get("result", {}).get("value") or res.get("result", {}).get("value")
        return res

setattr(pydollelementadapter, "__init__", pydollelementadapter.init)
setattr(pydollelementadapter, "run_js", pydollelementadapter.runjs)


class pydollpageadapter:
    def init(self, tab):
        self.tab = tab

    async def get(self, url: str, timeout: float = 30.0):
        return await self.tab.go_to(url, timeout=int(timeout))

    async def navigate(self, url: str, timeout: float = 30.0):
        return await self.tab.go_to(url, timeout=int(timeout))

    async def reload(self):
        return await self.tab.refresh()

    async def waitfor(self, selector: str, timeout: float = 15.0):
        el = await self.tab.query(selector, timeout=max(1, int(timeout)), raise_exc=False)
        return pydollelementadapter(el) if el else None

    async def queryselector(self, selector: str):
        el = await self.tab.query(selector, timeout=0, raise_exc=False)
        return pydollelementadapter(el) if el else None

    async def queryselectorall(self, selector: str) -> List[Any]:
        els = await self.tab.query(selector, timeout=0, find_all=True, raise_exc=False)
        if not els:
            return []
        return [pydollelementadapter(e) for e in els]

    async def evaluate(self, script: str):
        s = (script or "").strip()
        if s.startswith(("() =>", "async () =>")):
            s = f"({s})()"
        res = await self.tab.execute_script(s, return_by_value=True, await_promise=True)
        if isinstance(res, dict):
            inner = res.get("result", {})
            if isinstance(inner, dict) and "result" in inner:
                return inner["result"].get("value")
            if isinstance(inner, dict) and "value" in inner:
                return inner.get("value")
        return res

    async def send(self, method: str, params: Optional[dict] = None):
        cmd = {"method": method, "params": params or {}}
        res = await self.tab.execute_command(cmd)
        if isinstance(res, dict) and "result" in res:
            return res["result"]
        return res

    async def close(self):
        return await self.tab.close()

    @property
    def currenturl(self) -> str:
        return ""

setattr(pydollpageadapter, "__init__", pydollpageadapter.init)
setattr(pydollpageadapter, "wait_for", pydollpageadapter.waitfor)
setattr(pydollpageadapter, "query_selector", pydollpageadapter.queryselector)
setattr(pydollpageadapter, "query_selector_all", pydollpageadapter.queryselectorall)
setattr(pydollpageadapter, "current_url", pydollpageadapter.currenturl)


async def runsingleaccount(
    bulkmail_key: str,
    vzcap_dir: str,
    headless: bool = False,
    stop_at_nav: bool = False,
    proxy: Optional[str] = None,
    worker_index: int = 0,
    total_workers: int = 1,
    elitemail_key: str = "",
    mailcow_key: str = "",
    watchmullvadvpn: bool = False,
    mullvadcountries: Optional[List[str]] = None,
    ismullvadproxy: bool = False,
    bulkmail_product_id: Optional[int] = None,
) -> bool:
    w_prefix = f"[W{worker_index+1}] " if worker_index > 0 else ""
    await asyncio.to_thread(utilsdiscord.refreshnow)
    own_ip = await asyncio.to_thread(getpublicip, proxy)
    log.status(f"{w_prefix}Operating on IP: {own_ip}")

    ctx_fingerprint = None
    setfingerprint(None)

    browser_bin = resolvebravebinary()
    if not os.path.exists(browser_bin):
        log.error(f"{w_prefix}Configured browser executable could not be located: {browser_bin}")
        return False

    def generaterandomgmail() -> str:
        first = "".join(ch for ch in random.choice(firstnames).lower() if ch.isalnum())
        last = "".join(ch for ch in random.choice(lastnames).lower() if ch.isalnum())
        num = str(random.randint(10, 9999))
        style = random.choice(["dot", "concat", "initial", "year"])
        if style == "dot":
            return f"{first}.{last}{num}@gmail.com"
        if style == "initial":
            return f"{first[0]}{last}{num}@gmail.com"
        if style == "year":
            yr = str(random.randint(1992, 2006))
            sep = random.choice(["", "."])
            return f"{first}{sep}{last}{yr}@gmail.com"
        return f"{first}{last}{num}@gmail.com"

    email_addr = ""
    mailbox_info = None
    mailbox_consumed = False
    use_api_mailbox = activemailservice in ("elitemail", "mailcow", "orvion")
    if not stop_at_nav:
        if activemailservice == "randomgmail":
            email_addr = generaterandomgmail()
            log.success(f"{w_prefix}Random Gmail generated: {email_addr}")
        elif use_api_mailbox:
            if activemailservice == "mailcow":
                p_name = "Mailcow"
                p_key = mailcow_key or getmailcowkey()
                mail_client = mailcowapi(p_key)
            elif activemailservice == "orvion":
                p_name = "Orvion"
                mail_client = orvionmailapi()
            else:
                p_name = "EliteMail"
                p_key = elitemail_key or getelitemailkey()
                mail_client = elitemailapi(p_key)
            log.mail(f"{w_prefix}Requesting clean mailbox from {p_name}...")
            mailbox_info = mail_client.createinbox()
            if mailbox_info:
                email_addr = mailbox_info.get("address", "") or mailbox_info.get("email", "")
            if not email_addr:
                log.error(f"{w_prefix}Failed to provision {p_name} mailbox (API error)")
                return False
            pwd_disp = f" (Password: {mailbox_info.get('password')})" if (mailbox_info and mailbox_info.get("password")) else ""
            log.success(f"{w_prefix}{p_name} inbox ready: {email_addr}{pwd_disp}")
        else:
            bm_pid = getbulkmailproductid(bulkmail_product_id)
            log.mail(f"{w_prefix}Requesting Outlook OAuth2 inbox from BulkMail (ID: {bm_pid})...")
            bm_client = BulkMailAPI(bulkmail_key, bm_pid)
            mailbox_info = bm_client.createinbox()
            if mailbox_info:
                email_addr = mailbox_info.get("email", "") or mailbox_info.get("address", "")
            if not email_addr:
                log.error(f"{w_prefix}Failed to provision BulkMail inbox (check balance/stock)")
                return False
            trackunconsumedmailbox(mailbox_info)
            log.success(f"{w_prefix}BulkMail Outlook inbox ready: {email_addr}")

    display_name = generatedisplayname()
    username = generateusername()
    if activemailservice == "elitemail" and mailbox_info and mailbox_info.get("password"):
        password = str(mailbox_info["password"]).strip()
    elif mailbox_info and mailbox_info.get("password") and len(str(mailbox_info["password"]).strip()) >= 8:
        password = str(mailbox_info["password"]).strip()
    elif mailbox_info and mailbox_info.get("password"):
        password = str(mailbox_info["password"]).strip() + "!A1"
    else:
        password = "".join(random.choices(string.ascii_letters + string.digits, k=14)) + "!A1"

    log.browser(f"{w_prefix}Target: {email_addr or '[Pending/Test]'} | User: {username} | Browser: {os.path.basename(browser_bin)}")
    if proxy:
        log.proxy(f"{w_prefix}Proxy Attached: {proxy}")

    appconfig["browser"] = "chrome"
    profile_dir = tempfile.mkdtemp(prefix=f"tmp_chrome_profile_{worker_index}_")

    default_dir = os.path.join(profile_dir, "Default")
    os.makedirs(default_dir, exist_ok=True)
    prefs_file = os.path.join(default_dir, "Preferences")
    clean_prefs = {
        "profile": {
            "exit_type": "Normal",
            "exited_cleanly": True,
            "password_manager_enabled": False,
        },
        "browser": {
            "has_seen_welcome_page": True,
            "check_default_browser": False
        },
        "credentials_enable_service": False,
        "protocol_handler": {
            "excluded_schemes": {
                "discord": True
            }
        }
    }
    try:
        with open(prefs_file, "w", encoding="utf-8") as pf:
            json.dump(clean_prefs, pf, indent=2)
    except Exception:
        pass

    ext_clean = str(Path(vzcap_dir).resolve()).replace("\\", "/")

    if total_workers > 1:
        win_w = 520
        win_h = 680
        screen_cols = 4
        col_idx = worker_index % screen_cols
        row_idx = worker_index // screen_cols
        win_x = col_idx * 340
        win_y = row_idx * 160
    else:
        win_x = 0
        win_y = 0
        win_w = 1920
        win_h = 1080

    browser_args = [
        f"--user-data-dir={Path(profile_dir).resolve()}",
        f"--window-size={win_w},{win_h}",
        f"--window-position={win_x},{win_y}",
    ]

    solver_enabled = appconfig.get("captcha_enabled", True)
    ext_list = []
    if solver_enabled and ext_clean and os.path.exists(ext_clean):
        ext_list.append(ext_clean)

    local_proxy_server = None
    if proxy:
        parsed_p = parseproxyline(proxy) if isinstance(proxy, str) else proxy
        if parsed_p:
            if parsed_p.get("user") and parsed_p.get("scheme", "http").lower() in ("http", "https"):
                try:
                    local_proxy_server, local_port = await _start_local_proxy_relay(
                        parsed_p["host"], int(parsed_p["port"]), parsed_p["user"], parsed_p.get("password", "")
                    )
                    browser_args.append(f"--proxy-server=http://127.0.0.1:{local_port}")
                except Exception:
                    proxy_cli = parsed_p.get("chrome_arg") or f"--proxy-server={parsed_p.get('scheme', 'http')}://{parsed_p['host']}:{parsed_p['port']}"
                    browser_args.append(proxy_cli)
            else:
                proxy_cli = parsed_p.get("chrome_arg") or f"--proxy-server={parsed_p.get('scheme', 'http')}://{parsed_p['host']}:{parsed_p['port']}"
                browser_args.append(proxy_cli)

    if ext_list:
        browser_args.append("--enable-unsafe-extension-debugging")

    browser_args = applyfingerprinttobrowserargs(browser_args, None)

    log.browser(f"{w_prefix}Launching browser via pydoll ({os.path.basename(browser_bin)})...")
    try:
        opts = ChromiumOptions()
        opts.binary_location = browser_bin
        opts.headless = bool(headless)
        opts.webrtc_leak_protection = bool(proxy)
        opts.password_manager_enabled = False
        opts.block_notifications = True
        for arg in browser_args:
            try:
                if arg not in opts.arguments:
                    opts.add_argument(arg)
            except Exception:
                pass
        browser = Chrome(options=opts)
        raw_tab = await asyncio.wait_for(browser.start(), timeout=90)
        for ext_path in ext_list:
            try:
                await browser._connection_handler.execute_command({
                    "method": "Extensions.loadUnpacked",
                    "params": {"path": ext_path}
                })
            except Exception as ext_err:
                log.warn(f"{w_prefix}Extension attach notice ({ext_path}): {ext_err}")
    except asyncio.TimeoutError:
        log.error(f"{w_prefix}Browser launch timed out after 90s (stale lock?) — will retry next cycle")
        return False
    except Exception as e:
        log.error(f"{w_prefix}Failed to start browser: {e}")
        return False

    vpnkicked = False
    watchdogtask = None
    maintask = asyncio.current_task()
    shouldwatchvpn = bool(
        not stop_at_nav and findmullvadcli() is not None and (
            watchmullvadvpn
            or ismullvadproxy
            or (not proxy and mullvadisconnected(mullvadstatus()[1]))
        )
    )

    async def mullvadwatchdog():
        nonlocal vpnkicked
        badstreak = 0
        while not stoprequested:
            await asyncio.sleep(3.0)
            if stoprequested:
                return
            try:
                _, st = await asyncio.to_thread(mullvadstatus)
            except Exception:
                continue
            stlow = (st or "").lower()
            if mullvadisconnected(st):
                badstreak = 0
                continue

            if "connecting" in stlow or "reconnecting" in stlow:
                badstreak += 1
                if badstreak < 4:
                    continue

            kickedinstatus = any(k in stlow for k in ("not logged in", "revoked", "invalid", "device"))
            if kickedinstatus:
                badstreak = 2
            elif "disconnected" in stlow or "error" in stlow or "blocked" in stlow:
                try:
                    loggedin, _, _ = await asyncio.to_thread(mullvadisloggedin)
                except Exception:
                    loggedin = True
                if not loggedin:
                    badstreak = 2
                else:
                    badstreak += 1
            else:
                badstreak = 0

            if badstreak >= 2:
                vpnkicked = True
                log.warn(f"{w_prefix}Mullvad kicked/disconnected while genning — closing browser to avoid captcha loop...")
                try:
                    browser.stop()
                except Exception:
                    pass
                if maintask and not maintask.done():
                    maintask.cancel()
                return

    if shouldwatchvpn:
        watchdogtask = asyncio.create_task(mullvadwatchdog())

    try:
        page = pydollpageadapter(raw_tab)
        if not headless:
            try:
                win_info = await page.send("Browser.getWindowForTarget")
                wid = win_info.get("windowId") if isinstance(win_info, dict) else None
                if wid:
                    await page.send("Browser.setWindowBounds", {
                        "windowId": wid,
                        "bounds": {
                            "left": win_x,
                            "top": win_y,
                            "width": win_w,
                            "height": win_h,
                            "windowState": "normal"
                        }
                    })
            except Exception as we:
                log.warn(f"{w_prefix}Window bounds notice: {we}")

        await applyfingerprinttopage(page, ctx_fingerprint)
        try:
            await page.send("Network.enable")
            await page.send("Network.setCacheDisabled", {"cacheDisabled": True})
        except Exception:
            pass
        log.browser(f"{w_prefix}Navigating to {discordregisterurl}...")
        try:
            await page.navigate(discordregisterurl, timeout=30.0)
            try:
                await page.send("Page.bringToFront")
                await page.evaluate("() => { window.focus(); if (document.body) document.body.focus(); }")
            except Exception:
                pass
        except Exception as e:
            log.warn(f"{w_prefix}Navigation notice: {e}")

        max_attempts = 3
        attempt_timeout = 40.0
        loaded = False

        for attempt in range(1, max_attempts + 1):
            start_load = time.monotonic()
            while (time.monotonic() - start_load) < attempt_timeout:
                try:
                    has_email = await page.evaluate("!!document.querySelector('input[name=\"email\"], form')")
                    if has_email:
                        loaded = True
                        break
                except Exception:
                    pass
                await asyncio.sleep(0.5)

            if loaded:
                break

            if attempt < max_attempts:
                log.warn(f"{w_prefix}Discord page did not load in {int(attempt_timeout)}s (reload {attempt}/2). Reloading...")
                try:
                    await page.reload()
                except Exception:
                    try:
                        await page.navigate(discordregisterurl, timeout=30.0)
                    except Exception as e:
                        log.warn(f"{w_prefix}Reload notice: {e}")
                await asyncio.sleep(1.0)

        if not loaded:
            log.error(f"{w_prefix}Discord registration page did not load after {int(attempt_timeout * max_attempts)}s (2 reloads). Closing browser.")
            try:
                await browser.stop()
            except Exception:
                pass
            return False

        log.success(f"{w_prefix}First navigation step reached successfully: https://discord.com/register")

        if stop_at_nav:
            log.status(f"{w_prefix}Default run mode: Reached first navigation step. Stopping here.")
            return True

        if use_api_mailbox:
            if activemailservice == "mailcow":
                mail_key = mailcow_key or getmailcowkey()
            else:
                mail_key = elitemail_key or getelitemailkey()
        else:
            mail_key = bulkmail_key
        mb_pwd = mailbox_info.get("password") if isinstance(mailbox_info, dict) else None
        verify_task = None
        if activemailservice != "randomgmail":
            verify_task = asyncio.create_task(asyncio.to_thread(pollverificationurl, email_addr, mail_key, 180, mb_pwd, mailbox_info))

        filled = await fillregistrationform(page, email_addr, display_name, username, password)
        if not filled:
            log.error(f"{w_prefix}Form filling failed. Aborting account.")
            return False

        created = await waitforaccountcreation(page, timeout=180, proxy=proxy, w_prefix=w_prefix)
        if not created:
            log.error(f"{w_prefix}Registration flow aborted.")
            try:
                await browser.stop()
            except Exception:
                pass
            return False
        mailbox_consumed = True
        if mailbox_info and activemailservice == "bulkmail":
            untrackunconsumedmailbox(mailbox_info)
        try:
            await page.send("Network.setCacheDisabled", {"cacheDisabled": False})
        except Exception:
            pass
        token = await waitfordiscordtoken(page, timeout=30, email=email_addr, password=password, proxy=proxy)

        log.status(f"{w_prefix}Session established. Dwelling on Discord channels/@me...")
        try:
            await page.evaluate("(() => {\n                try {\n                    window.scrollBy({ top: 120, behavior: 'smooth' });\n                } catch(e) {}\n            })()")
        except Exception:
            pass
        dwell_seconds = 5.0
        log.info(f"{w_prefix}Dwelling on channels/@me naturally for {dwell_seconds:.1f}s before verification...")
        await asyncio.sleep(dwell_seconds)

        if activemailservice == "randomgmail":
            provider_name = "Random Gmail"
        elif activemailservice == "mailcow":
            provider_name = "Mailcow"
        elif activemailservice == "orvion":
            provider_name = "Orvion"
        elif activemailservice == "elitemail":
            provider_name = "EliteMail"
        else:
            provider_name = "BulkMail"

        verified = False
        v_page = None
        if activemailservice == "randomgmail":
            log.info(f"{w_prefix}Random Gmail mode: skipping email verification")
            verify_url = ""
        else:
            log.mail(f"{w_prefix}Waiting for {provider_name} verification email...")
            verify_url = await verify_task

        if activemailservice == "randomgmail":
            pass
        elif not verify_url:
            log.error(f"{w_prefix}Failed to receive verification email within timeout")
        else:
            log.success(f"{w_prefix}Got verification URL: {verify_url[:65]}...")
            log.verify(f"{w_prefix}Opening verification URL in dedicated browser tab...")
            v_page = None
            try:
                raw_v_tab = await browser.new_tab("about:blank")
                v_page = pydollpageadapter(raw_v_tab)
                await v_page.navigate(verify_url)
            except Exception as e:
                log.warn(f"{w_prefix}Notice opening verification tab: {e}")

            await asyncio.sleep(1.0)

            v_start = time.time()
            max_v_wait = 180
            c_tick = 0
            while (time.time() - v_start) < max_v_wait:
                await asyncio.sleep(1.0)
                c_tick += 1

                candidate_pages = []
                if v_page:
                    candidate_pages.append(v_page)
                for p in getattr(browser, 'pages', []):
                    if p and p != page and p not in candidate_pages:
                        candidate_pages.append(p)

                for cp in candidate_pages:
                    try:
                        pt = await asyncio.wait_for(cp.evaluate('document.body ? document.body.innerText : ""'), timeout=1.5)
                        pt_low = str(pt or "").lower()
                        v_keywords = [
                            "email verified",
                            "email confirmed",
                            "already verified",
                            "verified!",
                            "continue to discord",
                            "open discord",
                            "you're all set",
                            "your email has been verified",
                            "email has been verified",
                            "successfully verified"
                        ]
                        if any(k in pt_low for k in v_keywords):
                            log.success(f"{w_prefix}Verification confirmed on page: {email_addr}")
                            verified = True
                            break

                        cur_v_url = await asyncio.wait_for(cp.evaluate("window.location.href"), timeout=1.0)
                        cur_v_url_s = str(cur_v_url or "").lower()
                        if "channels/@me" in cur_v_url_s or "discord.com/app" in cur_v_url_s or "/channels/" in cur_v_url_s:
                            log.success(f"{w_prefix}Verification redirected to Discord app: {email_addr}")
                            verified = True
                            break

                        has_cap = await asyncio.wait_for(cp.evaluate("(() => {\n                            const iframes = Array.from(document.querySelectorAll('iframe'));\n                            const hasFr = iframes.some(f => (f.src || '').includes('hcaptcha') || (f.src || '').includes('cloudflare'));\n                            const hasBox = !!document.querySelector('[class*=\"h-captcha\"], [id*=\"hcaptcha\"], [data-sitekey]');\n                            const text = (document.body ? document.body.innerText : \"\").toLowerCase();\n                            return hasFr || hasBox || text.includes(\"verify you are human\") || text.includes(\"challenge\");\n                        })()"), timeout=1.5)

                        if has_cap and c_tick % 5 == 1:
                            log.captcha(f"{w_prefix}Verification captcha in progress... VZCap solving")
                        elif not has_cap:
                            try:
                                v_btn = await cp.find_text("Verify Email", tag="button", timeout=0.5)
                                if not v_btn:
                                    v_btn = await cp.find_text("Verify", tag="button", timeout=0.5)
                                if v_btn:
                                    try:
                                        await v_btn.human_click()
                                    except Exception:
                                        await v_btn.click()
                                else:
                                    await asyncio.wait_for(cp.evaluate("(() => {\n                                    const btns = Array.from(document.querySelectorAll('button, a[role=\"button\"]'));\n                                    for (const b of btns) {\n                                        const txt = (b.textContent || '').trim().toLowerCase();\n                                        if (txt === 'verify email' || txt === 'verify' || txt === 'confirm email') {\n                                            b.click();\n                                            break;\n                                        }\n                                    }\n                                })()"), timeout=1.0)
                            except Exception:
                                pass
                    except Exception:
                        pass

                if verified:
                    break

                if not token or len(token) < 25:
                    try:
                        t_cand = await page.evaluate("(() => { try { return localStorage.getItem('token') || ''; } catch(e) { return ''; } })()")
                        if (not t_cand or len(str(t_cand)) < 25) and v_page:
                            t_cand = await v_page.evaluate("(() => { try { return localStorage.getItem('token') || ''; } catch(e) { return ''; } })()")
                        if t_cand:
                            clean_cand = str(t_cand).replace('"', '').strip()
                            if len(clean_cand) > 25:
                                token = clean_cand
                    except Exception:
                        pass

                if token and c_tick % 2 == 0:
                    try:
                        if await asyncio.wait_for(checkdiscordemailverified(page, token, proxy=proxy), timeout=8.0):
                            log.success(f"{w_prefix}Discord Account Email Verified: {email_addr}")
                            verified = True
                            break
                    except Exception:
                        pass

            if not verified:
                log.warn(f"{w_prefix}Email verification wait finished (status pending check)")

        if not token or len(token) < 25:
            token = await waitfordiscordtoken(page, timeout=15, email=email_addr, password=password, proxy=proxy)

        final_status = "INVALID"
        if token and len(token) > 25:
            final_status = checktoken(token, proxy=proxy)
            if verified:
                final_status = "VALID"
            log.tokenstatus(f"{w_prefix}{final_status}")

        saveaccounttofile(email_addr, password, token or "NO_TOKEN", final_status, verified=verified, accountnumber=createdcount + 1)

        await asyncio.sleep(2.0)
        return True

    except asyncio.CancelledError:
        if vpnkicked:
            log.warn(f"{w_prefix}Browser closed due to Mullvad kick/disconnect — relogging in & reconnecting for fresh cycle...")
            if browser:
                try:
                    await browser.stop()
                except Exception:
                    pass
            await mullvadrotateip(countries=mullvadcountries)
            return False
        raise

    except Exception as e:
        log.error(f"{w_prefix}Unexpected error during account cycle: {e}")
        return False

    finally:
        if not mailbox_consumed and mailbox_info and activemailservice == "bulkmail":
            untrackunconsumedmailbox(mailbox_info)
            pushreusemailbox(mailbox_info)
            log.info(f"{w_prefix}Saved unused Outlook mailbox to config/reuse.json: {email_addr}")
        if local_proxy_server is not None:
            try:
                local_proxy_server.close()
                await local_proxy_server.wait_closed()
            except Exception:
                pass
        if watchdogtask and not watchdogtask.done():
            watchdogtask.cancel()
            try:
                await watchdogtask
            except (Exception, asyncio.CancelledError):
                pass
        if email_addr and use_api_mailbox:
            pass
        if browser:
            try:
                await browser.stop()
            except Exception:
                pass
        await asyncio.sleep(0.3)
        if os.path.exists(profile_dir):
            for _ in range(10):
                try:
                    shutil.rmtree(profile_dir, ignore_errors=True)
                    if not os.path.exists(profile_dir):
                        break
                except Exception:
                    pass
                await asyncio.sleep(0.15)

def promptmailservice(console=None):
    c = console or _console
    global activemailservice, defaultbulkmailkey, defaultbulkmailproductid
    cur_bm_key = getbulkmailapikey()
    cur_bm_id = getbulkmailproductid()
    bm_tag = f"ID: {cur_bm_id} · {cur_bm_key[:12]}..." if cur_bm_key else f"ID: {cur_bm_id}"
    active_tag = "Random Gmail" if activemailservice == "randomgmail" else f"BulkMail Outlook (ID: {cur_bm_id})"
    c.print(f"  [dim]Active Mail Provider:[/] [bold #10b981]{active_tag}[/]")

    def_idx = 1 if activemailservice == "randomgmail" else 0
    mail_choice = selectmenu(
        "  [dim]Choose Mail Provider:[/]",
        [
            ("1", f"BulkMail Outlook  [{bm_tag}]"),
            ("2", "Random Gmail      [Unverified random @gmail.com]"),
        ],
        default=def_idx,
        console=c
    )

    if mail_choice == "2":
        activemailservice = "randomgmail"
        appconfig["emailprovider"] = {"name": "randomgmail"}
        savesystemconfig(appconfig)
        c.print("  [#10b981]✓[/] Using Random Gmail (random @gmail.com, no verification).")
    else:
        activemailservice = "bulkmail"
        in_id = Prompt.ask(f"  [dim]›[/] BulkMail Product ID (Enter for {cur_bm_id})", default=str(cur_bm_id), console=c).strip()
        try:
            if in_id and int(in_id) > 0:
                cur_bm_id = int(in_id)
                defaultbulkmailproductid = cur_bm_id
        except ValueError:
            pass
        in_k = Prompt.ask("  [dim]›[/] BulkMail API key (sk_live_...)", default=cur_bm_key, console=c).strip()
        if in_k:
            cur_bm_key = in_k
            defaultbulkmailkey = in_k

        appconfig["bulkmail"] = {"api_key": cur_bm_key, "product_id": cur_bm_id}
        appconfig["emailprovider"] = {"name": "bulkmail", "clientkey": cur_bm_key, "product_id": cur_bm_id}
        savesystemconfig(appconfig)
        c.print(f"  [#10b981]✓[/] Using BulkMail Outlook (Product ID: {cur_bm_id}).")


def runinteractivesettings():
    c = _console
    c.print()
    sectionlabel("01", "NETWORK", "ip rotation & proxy engine")
    mullvad_cfg = appconfig.get("mullvad", {})
    if mullvad_cfg.get("use_vpn") or mullvad_cfg.get("enabled") or appconfig.get("vpn"):
        cur_def = 0
    elif appconfig.get("use_proxy"):
        cur_def = 1
    else:
        cur_def = 2

    net_choice = selectmenu(
        "",
        [
            ("1", "Mullvad VPN    auto-rotate country per run"),
            ("2", "AfhamXProxies  custom input/proxies.txt"),
            ("3", "Direct         no proxy / no VPN"),
        ],
        default=cur_def,
        console=c,
    )

    if "mullvad" not in appconfig:
        appconfig["mullvad"] = {}

    if net_choice == "1":
        appconfig["vpn"] = True
        appconfig["use_proxy"] = False
        appconfig["useproxy"] = False
        appconfig["mullvad"]["enabled"] = True
        appconfig["mullvad"]["use_vpn"] = True
        appconfig["mullvad"]["usevpn"] = True
        appconfig["mullvad"]["use_proxy"] = False
        appconfig["mullvad"]["useproxy"] = False
        cur_m_acc = str(appconfig["mullvad"].get("account") or "").strip()
        in_m_acc = Prompt.ask("  [dim]›[/] Mullvad account number (Enter to keep)", default=cur_m_acc, console=c).strip()
        if in_m_acc:
            appconfig["mullvad"]["account"] = in_m_acc
        c.print("  [#10b981]✓[/] Enabled Mullvad VPN IP rotation.")
    elif net_choice == "2":
        appconfig["vpn"] = False
        appconfig["mullvad"]["enabled"] = False
        appconfig["mullvad"]["use_vpn"] = False
        appconfig["mullvad"]["usevpn"] = False
        appconfig["mullvad"]["use_proxy"] = False
        appconfig["mullvad"]["useproxy"] = False
        appconfig["use_proxy"] = True
        appconfig["useproxy"] = True
        c.print("  [#10b981]✓[/] Enabled AfhamXProxies from input/proxies.txt")
    else:
        appconfig["vpn"] = False
        appconfig["mullvad"]["enabled"] = False
        appconfig["mullvad"]["use_vpn"] = False
        appconfig["mullvad"]["usevpn"] = False
        appconfig["mullvad"]["use_proxy"] = False
        appconfig["mullvad"]["useproxy"] = False
        appconfig["use_proxy"] = False
        appconfig["useproxy"] = False
        c.print("  [#10b981]✓[/] Direct Connection selected (no proxy / no VPN).")

    c.print()
    sectionlabel("02", "THREADS", "parallel browser workers")
    is_direct_mode = not appconfig.get("use_proxy") and not (appconfig.get("mullvad", {}).get("use_vpn") or appconfig.get("mullvad", {}).get("enabled") or appconfig.get("vpn"))
    if is_direct_mode:
        appconfig["threads"] = 1
        c.print("  [#10b981]✓[/] Direct mode locks threads to 1 (with 90s cooldown between accounts).")
    else:
        saved_threads = max(1, min(int(appconfig.get("threads", 1) or 1), 10))
        thread_pick = int(selectmenu(
            "",
            [(str(i), f"{i} thread{'s' if i > 1 else ''}" + ("   ← current" if i == saved_threads else "")) for i in range(1, 11)],
            default=saved_threads - 1,
            console=c,
        ))
        appconfig["threads"] = thread_pick

    appconfig["browser"] = "chrome"

    c.print()
    sectionlabel("03", "DISPLAY", "browser window mode")
    saved_h = 1 if appconfig.get("headless", False) else 0
    h_choice = selectmenu(
        "",
        [
            ("1", "Visible Window (Recommended)"),
            ("2", "Headless (Background mode)"),
        ],
        default=saved_h,
        console=c,
    )
    appconfig["headless"] = (h_choice == "2")

    c.print()
    sectionlabel("05", "CAPTCHA", "VZCap extension")
    solver_enabled = appconfig.get("captcha_enabled", True)
    cur_cap_key = appconfig.get("vzcap_key", defaultvzcapkey)
    status_str = "[bold #00e676]Enabled[/]" if solver_enabled else "[bold #ff4b72]Disabled[/]"
    c.print(f"  [dim]Active Solver:[/] [bold #10b981]VZCap Extension[/] ({status_str}) [dim]({cur_cap_key[:12]}...)[/]")
    toggle_text = "Disable Captcha Solver" if solver_enabled else "Enable Captcha Solver"
    change_cap = selectmenu(
        "",
        [
            ("1", f"Keep Current Key ({cur_cap_key[:12]}...)"),
            ("2", toggle_text),
            ("3", "Change VZCap API Key"),
        ],
        default=0,
        console=c,
    )
    if change_cap == "2":
        appconfig["captcha_enabled"] = not solver_enabled
        new_state = "Enabled" if appconfig["captcha_enabled"] else "Disabled"
        setupvzcapextension(api_key=appconfig.get("vzcap_key", defaultvzcapkey), enabled=appconfig["captcha_enabled"])
        c.print(f"  [#10b981]✓[/] Captcha Solver {new_state}.")
    elif change_cap == "3":
        cap_in = Prompt.ask("  [dim]›[/] VZCap API key", console=c).strip()
        if cap_in:
            appconfig["vzcap_key"] = cap_in
            setupvzcapextension(api_key=cap_in, enabled=appconfig.get("captcha_enabled", True))

    c.print()
    sectionlabel("06", "MAIL", "Email Provider & API Keys")
    promptmailservice(c)

    c.print()
    sectionlabel("07", "WEBHOOK", "discord notifications & embeds")
    cur_wh = appconfig.get("webhook_url", "")
    wh_display = (cur_wh[:30] + "...") if len(cur_wh) > 33 else (cur_wh or "Disabled")
    c.print(f"  [dim]Active Webhook:[/] [bold #ca58ba]{wh_display}[/]")
    wh_in = Prompt.ask(
        "  [dim]›[/] Discord Webhook URL (optional, press Enter to keep)",
        default=cur_wh,
        console=c,
        show_default=bool(cur_wh)
    ).strip()
    if wh_in:
        appconfig["webhook_url"] = wh_in
        appconfig["webhook_enabled"] = True
        c.print("  [#ca58ba]✓[/] Webhook logging enabled.")
    elif cur_wh:
        appconfig["webhook_url"] = cur_wh
        appconfig["webhook_enabled"] = True
        c.print(f"  [#ca58ba]✓[/] Kept current webhook.")
    else:
        appconfig["webhook_url"] = ""
        appconfig["webhook_enabled"] = False
        c.print("  [dim]•[/] Webhook logging disabled.")

    savesystemconfig(appconfig)
    log.success("✓ Settings saved to config/config.json")


def parsecliargs():
    parser = argparse.ArgumentParser(
        description="VZCap Discord EV Generator with Pydoll & Direct API Verification",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--webhook",
        type=str,
        default="",
        help="Optional Discord Webhook URL for account logging."
    )
    parser.add_argument(
        "--full", "-f",
        action="store_true",
        default=True,
        help="Run full registration and verification pipeline (default: True)."
    )
    parser.add_argument(
        "--stop-at-nav",
        action="store_true",
        default=False,
        help="Stop after initializing browser and reaching 1st navigation step."
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode."
    )
    parser.add_argument(
        "--amount", "-n",
        type=int,
        default=int(appconfig.get("amount", 1) or 1),
        help="Number of accounts to generate (default from config or 1)."
    )
    parser.add_argument(
        "--threads", "-t",
        type=int,
        default=int(appconfig.get("threads", 1) or 1),
        help="Concurrency thread count (default: 1)."
    )
    parser.add_argument(
        "--vzcap-key",
        dest="vzcap_key",
        type=str,
        default="",
        help="Optional VZCap API key to update in extension key.json."
    )
    parser.add_argument(
        "--bulkmail-key",
        dest="bulkmail_key",
        type=str,
        default="",
        help="BulkMail API key (sk_live_...)."
    )
    parser.add_argument(
        "--bulkmail-id",
        dest="bulkmail_id",
        type=int,
        default=None,
        help="BulkMail product ID (default 891)."
    )
    parser.add_argument(
        "--elitemail-key",
        dest="elitemail_key",
        type=str,
        default="",
        help="EliteMail API key (defaults to config or built-in key)."
    )
    parser.add_argument(
        "--mailcow-key",
        dest="mailcow_key",
        type=str,
        default="",
        help="Mailcow API key (defaults to config or built-in key)."
    )
    parser.add_argument(
        "--no-captcha", "--disable-captcha",
        dest="disable_captcha",
        action="store_true",
        default=False,
        help="Disable VZCap solver extension."
    )
    parser.add_argument(
        "--browser", "-b",
        type=str,
        default="chrome",
        choices=["chrome", ""],
        help="Browser executable to target (chrome)."
    )
    return parser.parse_args()


createdcount = 0
statslock = threading.Lock()
stoprequested = False


async def main():
    global createdcount, stoprequested
    args = parsecliargs()
    appconfig["browser"] = "chrome"
    if args.disable_captcha:
        appconfig["captcha_enabled"] = False
        appconfig["captchaenabled"] = False
    if args.webhook:
        appconfig["webhook_url"] = args.webhook
        appconfig["webhookurl"] = args.webhook
        appconfig["webhook_enabled"] = True
        appconfig["webhookenabled"] = True
    elif appconfig.get("webhook_url") or appconfig.get("webhookurl"):
        appconfig["webhook_enabled"] = True
        appconfig["webhookenabled"] = True

    showbanner()

    solver_on = appconfig.get("captcha_enabled", True)
    if solver_on:
        log.info("Solver Mode: VZCap (hCaptcha auto-solve)")
        log.info("Validating Solver & Network Engine...")
        log.captcha("Initializing generation session...")
        log.success("✓ Session engine ready (VZCap)")
    else:
        log.info("Solver Mode: Disabled (Manual / No Captcha Solver)")
        log.info("Validating Network Engine...")
        log.captcha("Initializing generation session...")
        log.success("✓ Session engine ready (Solver Disabled)")
    cleanextraoutputfiles(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"))
    cleanuptempprofiles()
    if (appconfig.get("webhook_enabled") or appconfig.get("webhookenabled")) and (appconfig.get("webhook_url") or appconfig.get("webhookurl")):
        wh_val = appconfig.get("webhook_url") or appconfig.get("webhookurl")
        log.success(f"Discord Webhook logging enabled ✓ ({wh_val[:35]}...)")
    else:
        log.info("Discord Webhook logging disabled")
    _console.print()

    bulkmail_key = getbulkmailapikey(getattr(args, "bulkmail_key", None))
    bulkmail_id = getbulkmailproductid(getattr(args, "bulkmail_id", None))
    elitemail_key = getelitemailkey(getattr(args, "elitemail_key", None))
    mailcow_key = getmailcowkey(getattr(args, "mailcow_key", None))
    if activemailservice == "randomgmail":
        log.mail("Random Gmail mode active (random @gmail.com, verification skipped)")
    else:
        reuse_cnt = len(_read_reuse_list())
        log.mail(f"BulkMail Outlook active (ID: {bulkmail_id}, reuse pool: {reuse_cnt})")

    vzcap_dir = setupvzcapextension(api_key=getattr(args, "vzcap_key", "") or appconfig.get("vzcap_key", defaultvzcapkey), enabled=solver_on)
    if solver_on:
        log.captcha(f"VZCap extension configured at: {vzcap_dir}")
    else:
        log.captcha("VZCap extension is DISABLED")
    _console.print()

    if args.headless or args.stop_at_nav or "--amount" in sys.argv or "-n" in sys.argv:
        headless_mode = bool(args.headless or appconfig.get("headless", False))
        count_input = args.amount
        thread_input = args.threads
    else:
        while True:
            m_cfg = appconfig.get("mullvad", {})
            if appconfig.get("use_proxy") or appconfig.get("useproxy"):
                c_mode = "AfhamXProxies"
            elif m_cfg.get("use_vpn") or m_cfg.get("enabled") or appconfig.get("vpn"):
                c_mode = "Mullvad VPN"
            else:
                c_mode = "Direct"

            c_br = appconfig.get("browser", "chrome").capitalize()
            if c_br.lower() == "edge":
                c_br = "Chrome"
            c_th = appconfig.get("threads", 1)
            c_wm = "Headless" if appconfig.get("headless") else "Visible"
            cap_summary = "VZCap" if appconfig.get("captcha_enabled", True) else "No Solver"
            wh_active = bool((appconfig.get("webhook_enabled") or appconfig.get("webhookenabled")) and (appconfig.get("webhook_url") or appconfig.get("webhookurl")))
            wh_summary = "Webhook ✓" if wh_active else "No Webhook"
            mail_summary = "Random Gmail" if activemailservice == "randomgmail" else f"BulkMail (ID {bulkmail_id})"
            summary_str = f"{c_mode} · {c_th} thread(s) · {c_br} · {c_wm} · {mail_summary} · {cap_summary} · {wh_summary}"

            sectionlabel("00", "PROFILE", "startup configuration")
            start_opt = selectmenu(
                "",
                [
                    ("1", f"Start Generation          [{summary_str}]"),
                    ("2", "Configure All Settings    [network · threads · browser · display · mail · keys · webhook]"),
                ],
                default=0,
                console=_console,
            )
            if start_opt == "2":
                runinteractivesettings()
                bulkmail_key = getbulkmailapikey(getattr(args, "bulkmail_key", None))
                bulkmail_id = getbulkmailproductid(getattr(args, "bulkmail_id", None))
                elitemail_key = getelitemailkey(getattr(args, "elitemail_key", None))
                mailcow_key = getmailcowkey(getattr(args, "mailcow_key", None))
                solver_on = appconfig.get("captcha_enabled", True)
                vzcap_dir = setupvzcapextension(api_key=appconfig.get("vzcap_key", defaultvzcapkey), enabled=solver_on)
                _console.print()
                continue
            break

        ans = Prompt.ask(
            "  [#ca58ba]◈[/] [bold #ffe3b3]Accounts To Generate[/] [dim](0 = ∞, S = Settings)[/]",
            default=str(appconfig.get("amount", 1) or 1),
            console=_console,
            show_default=True,
        ).strip()

        if ans.upper() == "S":
            runinteractivesettings()
            bulkmail_key = getbulkmailapikey(getattr(args, "bulkmail_key", None))
            bulkmail_id = getbulkmailproductid(getattr(args, "bulkmail_id", None))
            elitemail_key = getelitemailkey(getattr(args, "elitemail_key", None))
            mailcow_key = getmailcowkey(getattr(args, "mailcow_key", None))
            solver_on = appconfig.get("captcha_enabled", True)
            vzcap_dir = setupvzcapextension(api_key=appconfig.get("vzcap_key", defaultvzcapkey), enabled=solver_on)
            _console.print()
            ans2 = Prompt.ask(
                "  [#ca58ba]◈[/] [bold #ffe3b3]Accounts To Generate[/] [dim](0 = ∞)[/]",
                default="1",
                console=_console,
                show_default=True,
            ).strip()
            try:
                count_input = int(ans2)
            except ValueError:
                count_input = 1
        else:
            try:
                count_input = int(ans)
            except ValueError:
                count_input = 1

        headless_mode = bool(appconfig.get("headless", False))
        thread_input = max(1, min(10, int(appconfig.get("threads", 1) or 1)))

    appconfig["amount"] = count_input
    appconfig["threads"] = thread_input
    savesystemconfig(appconfig)

    proxies = loadproxies()
    m_cfg = appconfig.get("mullvad", {})
    use_proxy_mode = bool(appconfig.get("use_proxy") and proxies)
    use_vpn_mode = bool((m_cfg.get("use_vpn") or m_cfg.get("enabled") or appconfig.get("vpn")) and not use_proxy_mode)
    is_direct_run = not use_proxy_mode and not use_vpn_mode
    if is_direct_run and thread_input != 1:
        thread_input = 1
        appconfig["threads"] = 1
        savesystemconfig(appconfig)
        log.warn("Direct mode is limited to 1 thread — clamping threads to 1")
    disabled_c = set(c.lower() for c in (m_cfg.get("disabledcountries") or []))
    vpn_countries = [c for c in mullvadallcountries if c.lower() not in disabled_c] or list(mullvadallcountries)
    if use_proxy_mode:
        log.proxy(f"Loaded {len(proxies)} AfhamXProxy entry with dynamic thread session rotation ✓")
    elif use_vpn_mode:
        log.vpn(f"Mullvad VPN rotation active across {len(vpn_countries)} countries ✓")
    elif appconfig.get("use_proxy"):
        log.warn("Proxy mode enabled but no valid afhamxproxies found in input/proxies.txt — running Direct")

    total_target = count_input
    target_display = f"{total_target}" if total_target > 0 else "∞ (Continuous)"
    log.info(f"Target Accounts: {target_display} | Active Threads: {thread_input}")
    _console.print()

    stop_at_nav = args.stop_at_nav

    async def workerloop(w_idx: int):
        global createdcount, stoprequested
        if w_idx > 0:
            await asyncio.sleep(w_idx * 1.0)

        run_idx = 0
        while not stoprequested:
            with statslock:
                if total_target > 0 and createdcount >= total_target:
                    break

            thread_proxy = None
            if use_proxy_mode and proxylist:
                n_proxies = len(proxylist)
                now_ts = time.time()
                chosen_raw = None
                for off in range(n_proxies):
                    cand_raw = proxylist[(w_idx + run_idx * thread_input + off) % n_proxies]
                    if not _is_proxy_in_session_cooldown(cand_raw, now_ts) and not isproxyratelimited(cand_raw):
                        chosen_raw = cand_raw
                        break
                if chosen_raw is None:
                    chosen_raw = proxylist[(w_idx + run_idx * thread_input) % n_proxies]
                thread_proxy = rotateproxysession(chosen_raw, rotate_port=False)
            run_idx += 1

            worker_ext_dir = vzcap_dir
            if thread_input > 1:
                extras_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "extras")
                worker_ext_dir = os.path.join(extras_dir, f"vzcap_worker_{w_idx}")
                try:
                    shutil.copytree(vzcap_dir, worker_ext_dir, dirs_exist_ok=True)
                except Exception:
                    worker_ext_dir = vzcap_dir

            if use_vpn_mode and not stop_at_nav:
                await mullvadrotateip(countries=vpn_countries)

            ok = await runsingleaccount(
                bulkmail_key=bulkmail_key,
                bulkmail_product_id=bulkmail_id,
                vzcap_dir=worker_ext_dir,
                headless=headless_mode,
                stop_at_nav=stop_at_nav,
                proxy=thread_proxy,
                worker_index=w_idx,
                total_workers=thread_input,
                elitemail_key=elitemail_key,
                mailcow_key=mailcow_key,
                watchmullvadvpn=use_vpn_mode,
                mullvadcountries=vpn_countries if use_vpn_mode else None,
                ismullvadproxy=False
            )

            if stop_at_nav:
                break

            if ok:
                with statslock:
                    createdcount += 1
                    if total_target > 0 and createdcount >= total_target:
                        break

            if not stoprequested:
                if is_direct_run and (total_target == 0 or total_target > 1):
                    log.info("Direct mode cooldown: waiting 90s before next account...")
                    await asyncio.sleep(90.0)
                else:
                    await asyncio.sleep(2.0)

    if thread_input == 1:
        await workerloop(0)
    else:
        worker_tasks = [asyncio.create_task(workerloop(i)) for i in range(thread_input)]
        try:
            await asyncio.gather(*worker_tasks)
        except (asyncio.CancelledError, KeyboardInterrupt):
            stoprequested = True

    target_str = f" / {total_target}" if total_target > 0 else ""
    log.done(f"Generation finished: {createdcount} created{target_str}")
    stats = getaccountstats()
    if stats['total'] > 0:
        c_cyan = '\033[38;2;100;200;255m'
        c_green = '\033[38;2;120;235;190m'
        c_red = '\033[38;2;240;160;170m'
        c_orange = '\033[38;2;230;205;165m'
        c_reset = '\033[0m'
        finalstats = f"{c_cyan}FINAL STATS{c_reset} | {c_green}Valid: {stats['valid']}{c_reset} | {c_red}Invalid: {stats['invalid']}{c_reset} | {c_orange}Locked: {stats['locked']}{c_reset} | {c_green}Valid %: {stats['valid_percent']}{c_reset}"
        print(f"\n{finalstats}\n")
    cleanuptempprofiles()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        flushunconsumedmailboxes()
        stats = getaccountstats()
        if stats['total'] > 0:
            c_cyan = '\033[38;2;100;200;255m'
            c_green = '\033[38;2;120;235;190m'
            c_red = '\033[38;2;240;160;170m'
            c_orange = '\033[38;2;230;205;165m'
            c_reset = '\033[0m'
            finalstats = f"{c_cyan}FINAL STATS{c_reset} | {c_green}Valid: {stats['valid']}{c_reset} | {c_red}Invalid: {stats['invalid']}{c_reset} | {c_orange}Locked: {stats['locked']}{c_reset} | {c_green}Valid %: {stats['valid_percent']}{c_reset}"
            print(f"\n{finalstats}\n")
        log.warn("Stopped by user.")
