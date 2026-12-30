<p align="center">
  <img alt="VZCap" src="https://cdn.discordapp.com/emojis/1586483781131571292.png" width="88">
</p>

<h1 align="center">VZCap Gen</h1>

<p align="center">
  Automated browser QA &amp; verification workflow runner using Pydoll (native CDP) and the VZCap extension.
</p>

<p align="center">
  <a href="https://vzcap.xyz/docs"><img src="https://api.iconify.design/lucide/book-open.svg?color=%238b5cf6" width="14" alt=""> <b>API Reference</b></a> ·
  <a href="https://vzcap.xyz/dashboard"><img src="https://api.iconify.design/lucide/layout-dashboard.svg?color=%238b5cf6" width="14" alt=""> <b>Dashboard</b></a> ·
  <a href="https://vzcap.xyz/#pricing"><img src="https://api.iconify.design/lucide/credit-card.svg?color=%238b5cf6" width="14" alt=""> <b>Pricing</b></a> ·
  <a href="https://discord.gg/6k67Nxs8zk"><img src="https://api.iconify.design/simple-icons/discord.svg?color=%235865F2" width="14" alt=""> <b>Discord</b></a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3b82f6">
  <img alt="Browser" src="https://img.shields.io/badge/browser-Google%20Chrome-8b5cf6">
  <img alt="Engine" src="https://img.shields.io/badge/CDP-Pydoll%20Native-8b5cf6">
  <img alt="Use" src="https://img.shields.io/badge/use-Educational%20%26%20Authorized%20Testing-f59e0b">
</p>

> [!IMPORTANT]
> **Educational and Authorized Testing Only**
>
> VZCap Gen is intended strictly for **educational research, accessibility studies, and authorized QA testing** in permitted staging environments. Do not use this project to violate any third-party terms of service or applicable laws.

## <img src="https://api.iconify.design/lucide/sparkles.svg?color=%238b5cf6" width="18" alt=""> Overview

- <img src="https://api.iconify.design/lucide/bot.svg?color=%238b5cf6" width="15" alt=""> **Bundled VZCap extension**: Syncs your key from `input/vzcap.txt` into `extension/vzcap/key.json` on startup (`$0.30 / 1k` PopularCaptcha).
- <img src="https://api.iconify.design/lucide/globe.svg?color=%238b5cf6" width="15" alt=""> **Isolated Chrome profiles**: Launches a fresh temporary **Google Chrome** profile per run via Pydoll CDP and cleans it up automatically on exit.
- <img src="https://api.iconify.design/lucide/mail-check.svg?color=%238b5cf6" width="15" alt=""> **Email verification flow**: Supports **BulkMail** (Outlook OAuth2 via Microsoft Graph, configurable product ID) and **Random Gmail**, plus automatic reuse of unconsumed mailboxes via `config/reuse.json`.
- <img src="https://api.iconify.design/lucide/shield.svg?color=%238b5cf6" width="15" alt=""> **Configurable networking**: Supports **Direct**, HTTP/SOCKS **Proxy** lists (`input/proxies.txt`), and **Mullvad VPN** CLI rotation.

## <img src="https://api.iconify.design/lucide/package-check.svg?color=%238b5cf6" width="18" alt=""> Requirements

- **OS:** Windows 10 / 11
- **Python:** 3.10+ (`python` in `PATH`)
- **Browser:** Google Chrome
- **Solver Key:** A VZCap key in `input/vzcap.txt` (`vz-live-...`, `vz-key-...`, or `vz-daily-...`) — or leave blank to use the `$0.03` extension trial
- **Mail Key:** A BulkMail API key configured in `config/config.json` or via `06 MAIL` (default product ID `891`)
- **Optional:** `input/proxies.txt` (`user:pass@host:port` or `http://user:pass@host:port`) or Mullvad VPN CLI (`mullvad.exe`)

```bat
pip install -r requirements.txt
```

## <img src="https://api.iconify.design/lucide/folder-tree.svg?color=%238b5cf6" width="18" alt=""> Directory Layout

| Path | Purpose |
| :--- | :--- |
| `main.py` | Entry point, interactive menu, Pydoll runner, mail/proxy/VPN handlers |
| `start.bat` | One-click Windows launcher |
| `config/config.json` | Saved runtime configuration (threads, network, BulkMail ID/key, webhook) |
| `config/reuse.json` | Pool of unconsumed Outlook mailboxes saved automatically on abort or mid-quit |
| `input/vzcap.txt` | VZCap API key synced into `extension/vzcap/key.json` at launch |
| `input/proxies.txt` | Optional HTTP/SOCKS proxy list |
| `extension/vzcap/` | Bundled obfuscated VZCap Chromium extension |
| `extension/proxyauth/` | Helper extension for authenticated proxies |
| `output/` | Saved run logs (`valid.txt`, `locked.txt`, `invalid.txt`) |

## <img src="https://api.iconify.design/lucide/rocket.svg?color=%238b5cf6" width="18" alt=""> Quick Start

> [!TIP]
> **Starter Balance**
>
> Sign up at [vzcap.xyz](https://vzcap.xyz) for a **`$0.20`** starter balance (`vz-key-...`), claim a 24h **`$0.12`–`$1.20`** daily key via `!vzcap` in [Discord](https://discord.gg/6k67Nxs8zk), or run without a key to use the **`$0.03`** extension trial.

1. Install dependencies with `pip install -r requirements.txt`.
2. Add your VZCap API key to `input/vzcap.txt` (single line) and your BulkMail API key to `config/config.json` (or via `06 MAIL` in the menu).
3. *(Optional)* Add proxies to `input/proxies.txt` or configure Mullvad in `01 NETWORK`.
4. Run `start.bat` or `python main.py`.

## <img src="https://api.iconify.design/lucide/sliders-horizontal.svg?color=%238b5cf6" width="18" alt=""> Configuration &amp; CLI

### Interactive Menu (`00 PROFILE`)

| Section | Options |
| :--- | :--- |
| `01 NETWORK` | Direct (1 thread, 90s cooldown), Proxy list (`input/proxies.txt`), or Mullvad VPN |
| `02 THREADS` | `1` to `10` concurrent browser workers |
| `03 DISPLAY` | Visible window or Headless |
| `05 CAPTCHA` | VZCap extension key &amp; enable/disable toggle |
| `06 MAIL` | BulkMail Outlook OAuth2 (Product ID + API key) or Random Gmail |
| `07 WEBHOOK` | Optional Discord webhook URL for notifications |

### CLI Flags

```bat
python main.py --amount 5 --threads 2 --browser chrome
```

| Flag | Description |
| :--- | :--- |
| `--amount`, `-n` | Number of runs (`0` for continuous) |
| `--threads`, `-t` | Concurrent worker threads |
| `--browser`, `-b` | `chrome` |
| `--headless` | Run without visible browser windows |
| `--vzcap-key` | Override VZCap API key |
| `--bulkmail-key` | Override BulkMail API key |
| `--bulkmail-id` | Override BulkMail product ID (default `891`) |
| `--webhook` | Notification webhook URL |
| `--no-captcha` | Disable VZCap extension |
| `--stop-at-nav` | Stop after navigating to the target page |

---

**For educational purposes only.**
