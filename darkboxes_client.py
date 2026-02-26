#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║          DARKBOXES INTELLIGENCE SYSTEM                           ║
║          Professional Terminal Client v3.0                       ║
║                                                                  ║
║          For authorized use only.                                ║
║          © 2025 DarkBoxes Intelligence. All rights reserved.    ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝

Contact  : @darkboxesAdmin (Telegram)
Email    : yadiify@gmail.com
Channel  : @darkboxesv1
"""

import os
import sys
import json
import time
import hashlib
import getpass
import textwrap
import re
import platform
from datetime import datetime
from typing import Dict, Optional, Any

# ── Dependency check ──────────────────────────────────────────────
try:
    import requests
except ImportError:
    print("\n[!] Missing dependency: requests")
    print("    Install with:  pip install requests")
    print("    On Termux:     pip install requests")
    sys.exit(1)

# ══════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════

API_BASE_URL = os.getenv("DARKBOXES_API_URL", "https://relay-wzlz.onrender.com")
REQUEST_TIMEOUT = 90
SESSION_FILE    = os.path.expanduser("~/.darkboxes_session.json")
RESULTS_DIR     = os.path.expanduser("~/darkboxes_results")

VERSION         = "3.0"
BUILD_DATE      = "2025"
FULL_NAME       = "DARKBOXES INTELLIGENCE SYSTEM"
SUPPORT_TG      = "@darkboxesAdmin"
SUPPORT_EMAIL   = "yadiify@gmail.com"
CHANNEL         = "@darkboxesv1"

# ── Detect narrow terminal (Termux-friendly) ──────────────────────
try:
    TERM_WIDTH = os.get_terminal_size().columns
except Exception:
    TERM_WIDTH = 60    # safe default for Termux

NARROW = TERM_WIDTH < 72   # use 2-line mode when terminal is narrow

# ══════════════════════════════════════════════════════════════════
# COLORS
# ══════════════════════════════════════════════════════════════════

def _supports_color() -> bool:
    """Check if terminal supports ANSI color codes."""
    if os.getenv("NO_COLOR"):
        return False
    if platform.system() == "Windows":
        return os.getenv("ANSICON") is not None
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

_USE_COLOR = _supports_color()

class C:
    """Color constants — auto-disabled on plain terminals."""
    if _USE_COLOR:
        R   = '\033[0m'      # reset
        B   = '\033[1m'      # bold
        DIM = '\033[2m'
        UL  = '\033[4m'

        BLK = '\033[38;5;240m'   # dark gray
        GRN = '\033[38;5;46m'    # bright green
        CYN = '\033[38;5;51m'    # bright cyan
        YLW = '\033[38;5;226m'   # bright yellow
        RED = '\033[38;5;196m'   # bright red
        WHT = '\033[97m'
        MAG = '\033[38;5;213m'   # magenta/pink
        BLU = '\033[38;5;75m'    # blue

        OK  = '\033[92m'
        INF = '\033[96m'
        WRN = '\033[93m'
        ERR = '\033[91m'
    else:
        R=B=DIM=UL=BLK=GRN=CYN=YLW=RED=WHT=MAG=BLU=OK=INF=WRN=ERR = ''


# ══════════════════════════════════════════════════════════════════
# DISPLAY HELPERS
# ══════════════════════════════════════════════════════════════════

def _line(char: str = '─', width: int = None) -> str:
    w = width or min(TERM_WIDTH, 70)
    return char * w

def _center(text: str, width: int = None) -> str:
    w = width or min(TERM_WIDTH, 70)
    return text.center(w)

def _box_line(text: str, char: str = '║', width: int = None) -> str:
    """Print a text inside a box row, fitting the terminal."""
    w = (width or min(TERM_WIDTH, 70)) - 4
    return f"{char} {text:<{w}} {char}"

def print_banner():
    """Print the DarkBoxes banner — auto-adapts to terminal width."""
    w = min(TERM_WIDTH, 70)
    print()

    if NARROW:
        # Compact 2-line banner for small terminals (Termux)
        print(f"{C.GRN}{C.B}" + "=" * w + C.R)
        print(f"{C.GRN}{C.B}" + _center(" DARKBOXES ", w).replace(" ", "═", 1) + C.R)
        print(f"{C.GRN}" + _center("INTELLIGENCE SYSTEM", w) + C.R)
        print(f"{C.YLW}" + _center(f"Terminal Client v{VERSION}", w) + C.R)
        print(f"{C.GRN}" + "=" * w + C.R)
    else:
        border = "╔" + "═" * (w - 2) + "╗"
        border_b = "╚" + "═" * (w - 2) + "╝"
        row_blank = "║" + " " * (w - 2) + "║"
        print(f"{C.GRN}{C.B}{border}{C.R}")
        print(f"{C.GRN}{row_blank}{C.R}")

        title = " DARKBOXES INTELLIGENCE SYSTEM "
        print(f"{C.GRN}║{C.YLW}{C.B}{title.center(w-2)}{C.R}{C.GRN}║{C.R}")

        sub = f" Professional Terminal Client  v{VERSION} "
        print(f"{C.GRN}║{C.CYN}{sub.center(w-2)}{C.R}{C.GRN}║{C.R}")
        print(f"{C.GRN}║{C.BLK}{' For authorized use only '.center(w-2)}{C.R}{C.GRN}║{C.R}")
        print(f"{C.GRN}{row_blank}{C.R}")
        print(f"{C.GRN}{border_b}{C.R}")

    print(f"{C.BLK}{_line()}{C.R}")
    ts = datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
    status_line = f"  Status: {C.GRN}ONLINE{C.R}   Time: {C.CYN}{ts}{C.R}"
    print(status_line)
    print(f"{C.BLK}{_line()}{C.R}")
    print()


def section(title: str):
    """Print a section heading."""
    w = min(TERM_WIDTH, 70)
    print()
    print(f"{C.CYN}{_line('═', w)}{C.R}")
    print(f"{C.CYN}{C.B}  {title.upper()}{C.R}")
    print(f"{C.CYN}{_line('═', w)}{C.R}")
    print()


def subsection(title: str):
    """Print a sub-heading."""
    print(f"\n{C.BLU}  ─── {title} {'─' * max(1, min(TERM_WIDTH,70) - len(title) - 8)}{C.R}")


def ok(msg: str):
    print(f"  {C.OK}[✓]{C.R} {msg}")

def info(msg: str):
    print(f"  {C.INF}[i]{C.R} {msg}")

def warn(msg: str):
    print(f"  {C.WRN}[!]{C.R} {msg}")

def err(msg: str):
    print(f"  {C.ERR}[✗]{C.R} {msg}")

def field(key: str, value: str):
    """Print a key-value result field."""
    if NARROW:
        # Two lines on narrow terminals
        print(f"  {C.BLK}┌{C.R} {C.B}{key}{C.R}")
        print(f"  {C.BLK}└─{C.R} {C.GRN}{value}{C.R}")
    else:
        pad = max(1, 22 - len(key))
        print(f"  {C.BLK}│{C.R} {C.B}{key}{C.R}{' ' * pad}{C.GRN}{value}{C.R}")

def separator():
    print(f"  {C.BLK}{_line('·', min(TERM_WIDTH-4, 66))}{C.R}")

def prompt(label: str, default: str = "") -> str:
    """Styled input prompt — always on its own line."""
    if NARROW:
        print(f"\n  {C.CYN}▶  {label}{C.R}")
        resp = input(f"  {C.YLW}→  {C.R}").strip()
    else:
        resp = input(f"\n  {C.CYN}▶  {label}: {C.YLW}").strip()
        print(C.R, end="")
    return resp if resp else default

def prompt_password(label: str) -> str:
    """Password prompt (hidden input)."""
    if NARROW:
        print(f"\n  {C.CYN}▶  {label}{C.R}")
    else:
        print(f"\n  {C.CYN}▶  {label}: {C.R}", end="", flush=True)
    try:
        pw = getpass.getpass("")
    except Exception:
        pw = input("  ").strip()
    return pw

def loading(msg: str):
    print(f"  {C.YLW}[⟳]{C.R} {msg}", end="", flush=True)

def clear_loading():
    print(f"\r{' ' * min(TERM_WIDTH, 70)}\r", end="", flush=True)


# ══════════════════════════════════════════════════════════════════
# SESSION MANAGEMENT
# ══════════════════════════════════════════════════════════════════

class Session:
    """Persist login state between runs."""

    def __init__(self):
        self.account_id: str  = ""
        self.api_key: str     = ""
        self.username: str    = ""
        self.credits: int     = 0
        self.plan: str        = "None"
        self._loaded          = False

    def load(self) -> bool:
        try:
            if os.path.exists(SESSION_FILE):
                with open(SESSION_FILE, "r") as f:
                    d = json.load(f)
                self.account_id = d.get("account_id", "")
                self.api_key    = d.get("api_key", "")
                self.username   = d.get("username", "")
                self.credits    = d.get("credits", 0)
                self.plan       = d.get("plan", "None")
                if self.account_id and self.api_key:
                    self._loaded = True
                    return True
        except Exception:
            pass
        return False

    def save(self):
        try:
            os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
            with open(SESSION_FILE, "w") as f:
                json.dump({
                    "account_id": self.account_id,
                    "api_key":    self.api_key,
                    "username":   self.username,
                    "credits":    self.credits,
                    "plan":       self.plan,
                    "saved_at":   datetime.now().isoformat()
                }, f, indent=2)
        except Exception:
            pass

    def clear(self):
        try:
            if os.path.exists(SESSION_FILE):
                os.remove(SESSION_FILE)
        except Exception:
            pass
        self.account_id = ""
        self.api_key    = ""
        self.username   = ""
        self.credits    = 0
        self.plan       = "None"

    @property
    def is_valid(self) -> bool:
        return bool(self.account_id and self.api_key)


session = Session()


# ══════════════════════════════════════════════════════════════════
# API CLIENT
# ══════════════════════════════════════════════════════════════════

class DarkBoxesAPI:
    """HTTP client for the DarkBoxes backend."""

    def __init__(self):
        self._session = requests.Session()
        self._session.headers.update({
            "Content-Type":  "application/json",
            "User-Agent":    f"DarkBoxes-Client/{VERSION} Python/{sys.version.split()[0]}",
            "Accept":        "application/json"
        })

    def _set_auth(self, api_key: str):
        self._session.headers["X-API-Key"] = api_key

    def _request(self, method: str, endpoint: str,
                 data: Dict = None, no_auth: bool = False) -> Dict:
        url = f"{API_BASE_URL}{endpoint}"
        if not no_auth and session.api_key:
            self._set_auth(session.api_key)

        try:
            if method == "GET":
                resp = self._session.get(url, timeout=REQUEST_TIMEOUT)
            else:
                resp = self._session.post(url, json=data or {}, timeout=REQUEST_TIMEOUT)

            if resp.status_code == 200:
                return resp.json()
            elif resp.status_code == 401:
                return {"status": "error", "code": "UNAUTHORIZED",
                        "message": "Invalid or expired credentials. Please log in again."}
            elif resp.status_code == 403:
                return {"status": "error", "code": "FORBIDDEN",
                        "message": "Insufficient credits or account banned."}
            elif resp.status_code == 429:
                return {"status": "error", "code": "RATE_LIMIT",
                        "message": "Too many requests. Please wait a moment."}
            elif resp.status_code == 404:
                return {"status": "error", "code": "NOT_FOUND",
                        "message": "Endpoint not found."}
            elif resp.status_code >= 500:
                try:
                    err_body = resp.json()
                    err_msg = err_body.get("message", f"Server error ({resp.status_code})")
                except Exception:
                    err_msg = f"Server error ({resp.status_code})"
                return {"status": "error", "code": "SERVER_ERROR", "message": err_msg}
            else:
                try:
                    return resp.json()
                except Exception:
                    return {"status": "error", "code": "HTTP_ERROR",
                            "message": f"HTTP {resp.status_code}"}

        except requests.Timeout:
            return {"status": "error", "code": "TIMEOUT",
                    "message": "Request timed out. Server may be busy — try again."}
        except requests.ConnectionError:
            return {"status": "error", "code": "CONNECTION_ERROR",
                    "message": "Cannot reach server. Check your internet connection."}
        except Exception as e:
            return {"status": "error", "code": "CLIENT_ERROR", "message": str(e)}

    # ── Auth endpoints ────────────────────────────────────────────

    def register(self, username: str, password: str) -> Dict:
        return self._request("POST", "/api/v1/auth/register",
                             {"username": username, "password": password}, no_auth=True)

    def login(self, account_id_or_username: str, password: str) -> Dict:
        return self._request("POST", "/api/v1/auth/login",
                             {"account_id": account_id_or_username,
                              "password":   password}, no_auth=True)

    # ── Utility endpoints ─────────────────────────────────────────

    def status(self)  -> Dict: return self._request("GET",  "/api/v1/status")
    def balance(self) -> Dict: return self._request("GET",  "/api/v1/balance")
    def usage(self)   -> Dict: return self._request("GET",  "/api/v1/usage")
    def docs(self)    -> Dict: return self._request("GET",  "/api/v1/docs")

    # ── Search endpoints ──────────────────────────────────────────

    def search(self, search_type: str, query: str) -> Dict:
        endpoint_map = {
            "phone":    "/api/v1/search/phone",
            "family":   "/api/v1/search/family",
            "aadhar":   "/api/v1/search/aadhar",
            "vehicle":  "/api/v1/search/vehicle",
            "upi":      "/api/v1/search/upi",
            "email":    "/api/v1/search/email",
            "telegram": "/api/v1/search/telegram",
            "imei":     "/api/v1/search/imei",
            "gst":      "/api/v1/search/gst",
            "insta":    "/api/v1/search/instagram",
            "instagram":"/api/v1/search/instagram",
            "pak":      "/api/v1/search/pakistan",
            "ip":       "/api/v1/search/ip",
            "ifsc":     "/api/v1/search/ifsc",
            "leak":     "/api/v1/search/leak",
        }
        endpoint = endpoint_map.get(search_type.lower())
        if not endpoint:
            return {"status": "error", "message": f"Unknown search type: {search_type}"}
        return self._request("POST", endpoint, {"query": query})

    def batch_search(self, searches: list) -> Dict:
        return self._request("POST", "/api/v1/search/batch", {"searches": searches})

    def submit_utr(self, utr: str, plan: str) -> Dict:
        return self._request("POST", "/api/v1/payment/utr", {"utr": utr, "plan": plan})


api = DarkBoxesAPI()


# ══════════════════════════════════════════════════════════════════
# RESULT DISPLAY
# ══════════════════════════════════════════════════════════════════

def display_result(result: Dict, search_type: str = "", query: str = ""):
    """Render a search result in a professional styled block."""
    if result.get("status") != "success":
        err(result.get("message", "Unknown error"))
        code = result.get("code", "")
        if code == "UNAUTHORIZED":
            warn("Session expired or invalid. Use option 3 to Log Out, then option 2 to Log In again.")
        elif code in ("FORBIDDEN", "INSUFFICIENT_CREDITS"):
            warn("No credits remaining. Contact @darkboxesAdmin to buy more credits or a plan.")
        return

    data = result.get("data", {})
    raw  = result.get("raw_text") or data.get("raw_text", "")

    subsection(f"RESULT — {search_type.upper()} › {query}")

    # Display parsed fields if available
    parsed = data.get("parsed_data", {}) if isinstance(data, dict) else {}
    if parsed:
        for k, v in parsed.items():
            if k and v:
                field(str(k), str(v))
    elif isinstance(data, dict) and data:
        for k, v in data.items():
            if k not in ("raw_text", "parsed_data", "source", "timestamp", "type",
                         "name", "query") and v:
                if isinstance(v, (str, int, float)):
                    field(str(k).replace("_", " ").title(), str(v))

    # Always show raw text as fallback
    if raw and raw.strip():
        if not parsed:
            subsection("Raw Intelligence")
            lines = raw.strip().split("\n")
            for line in lines:
                line = line.strip()
                if line:
                    print(f"  {C.BLK}│{C.R} {line}")

    source = data.get("source", "DarkBoxes Network") if isinstance(data, dict) else ""
    ts     = data.get("timestamp", "")[:16].replace("T", " ") if isinstance(data, dict) else ""

    print()
    separator()
    if source:
        info(f"Source: {source}")
    if ts:
        info(f"Time  : {ts}")

    # Save result
    _save_result(result, search_type, query)


def _save_result(result: Dict, search_type: str, query: str):
    """Auto-save result to file."""
    try:
        os.makedirs(RESULTS_DIR, exist_ok=True)
        ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe = re.sub(r'[^a-zA-Z0-9_\-]', '_', query)[:20]
        fname = f"{RESULTS_DIR}/{search_type}_{safe}_{ts}.json"
        with open(fname, "w", encoding="utf-8") as f:
            json.dump({
                "search_type": search_type,
                "query": query,
                "timestamp": datetime.now().isoformat(),
                "result": result
            }, f, indent=2, ensure_ascii=False)
        info(f"Saved → {fname}")
    except Exception:
        pass


# ══════════════════════════════════════════════════════════════════
# AUTH FLOWS
# ══════════════════════════════════════════════════════════════════

def flow_register():
    """Register a new account — no Telegram needed."""
    section("CREATE NEW ACCOUNT")
    print(f"  {C.YLW}You do not need a Telegram account to register.{C.R}")
    print(f"  {C.BLK}Credits and plans can be purchased from the Telegram bot{C.R}")
    print(f"  {C.BLK}(@darkboxesAdmin) or directly through the terminal.{C.R}\n")

    while True:
        username = prompt("Choose a username (min 3 chars, no spaces)")
        if len(username) < 3:
            warn("Username must be at least 3 characters.")
            continue
        if " " in username:
            warn("Username cannot contain spaces.")
            continue
        break

    while True:
        password = prompt_password("Choose a password (min 6 chars, hidden)")
        if len(password) < 6:
            warn("Password must be at least 6 characters.")
            continue
        confirm = prompt_password("Confirm password (hidden)")
        if password != confirm:
            warn("Passwords do not match. Try again.")
            continue
        break

    loading("Creating account...")
    result = api.register(username, password)
    clear_loading()

    if result.get("status") == "success":
        acc_id = result.get("account_id", "")
        credits = result.get("credits", 0)
        ok("Account created successfully!")
        print()
        print(f"  {C.GRN}{'─'*50}{C.R}")
        field("Account ID",  acc_id)
        field("Username",    username)
        field("Credits",     str(credits))
        field("Plan",        "None (purchase to activate)")
        print(f"  {C.GRN}{'─'*50}{C.R}")
        print()
        warn("SAVE your Account ID and password — they will not be shown again.")
        warn("If you lose them, contact @darkboxesAdmin or yadiify@gmail.com")
        print()
        info("To log in, use option 2 in the main menu.")
        info("To buy credits/plans, contact the Telegram bot or @darkboxesAdmin.")
    else:
        err(result.get("message", "Registration failed."))


def flow_login() -> bool:
    """Log in with Account ID or username + password."""
    section("LOG IN")

    print(f"  {C.YLW}No Telegram account required.{C.R}")
    print(f"  {C.BLK}Use your Account ID (e.g. DB1A2B3C4D) or username.{C.R}\n")

    identifier = prompt("Account ID or username")
    if not identifier:
        warn("Cancelled.")
        return False

    password = prompt_password("Password (hidden)")
    if not password:
        warn("Cancelled.")
        return False

    loading("Authenticating...")
    result = api.login(identifier, password)
    clear_loading()

    if result.get("status") == "success":
        session.account_id = result.get("account_id", "")
        session.api_key    = result.get("api_key", "")
        session.username   = identifier
        session.credits    = result.get("credits", 0)
        session.plan       = result.get("plan", "None")
        session.save()

        ok("Login successful!")
        print()
        field("Account ID", session.account_id)
        field("Credits",    str(session.credits))
        field("Plan",       session.plan)
        return True
    else:
        err(result.get("message", "Login failed."))
        msg = result.get("message", "").lower()
        if "not found" in msg:
            warn("Account ID or username not found. Check and try again.")
        elif "incorrect" in msg or "password" in msg:
            warn("Wrong password. Contact @darkboxesAdmin if you forgot it.")
        elif "banned" in msg:
            warn("Account is banned. Contact @darkboxesAdmin to appeal.")
        return False


def flow_logout():
    """Log out and clear saved session."""
    if not session.is_valid:
        warn("You are not logged in.")
        return
    session.clear()
    ok("Logged out. Session cleared.")


# ══════════════════════════════════════════════════════════════════
# SEARCH FLOWS
# ══════════════════════════════════════════════════════════════════

SEARCH_CATALOG = [
    # (key, display_name, hint, example)
    ("phone",    "Phone Intelligence",        "10-15 digit mobile number", "9876543210"),
    ("family",   "Family Network",            "12-digit Aadhar number", "123456789012"),
    ("aadhar",   "Aadhar Comprehensive",      "12-digit Aadhar number", "123456789012"),
    ("vehicle",  "Vehicle Intelligence",      "Vehicle number (e.g. UP53CZ3391)", "UP53CZ3391"),
    ("telegram", "Telegram Intelligence",     "@username or phone number", "@username"),
    ("imei",     "Device Intelligence (IMEI)","15-digit IMEI number", "354678901234567"),
    ("gst",      "GST Intelligence",          "GST number (15 chars)", "27AAPFU0939F1ZV"),
    ("insta",    "Instagram Intelligence",    "Instagram username", "username"),
    ("ip",       "IP Intelligence",           "IPv4 or IPv6 address", "1.2.3.4"),
    ("ifsc",     "IFSC Code Lookup",          "11-char IFSC code", "SBIN0001234"),
    ("email",    "Email Intelligence",        "Email address", "user@example.com"),
    ("upi",      "UPI Intelligence",          "UPI ID", "user@upi"),
    ("pak",      "Pakistan DB",               "Name / phone / NIC number", "query"),
    ("leak",     "Advanced OSINT / Leak",     "Any query — name, phone, email, etc.", "query"),
]


def _require_login() -> bool:
    if not session.is_valid:
        warn("You are not logged in. Choose option 2 to log in first.")
        return False
    return True


def flow_single_search(key: str, name: str, hint: str, example: str):
    """Perform a single targeted search."""
    if not _require_login():
        return

    section(f"{name}")
    info(f"Input : {hint}")
    info(f"Example: {example}")

    query = prompt(f"Enter query ({hint})")
    if not query:
        warn("Cancelled.")
        return

    loading(f"Querying {name}...")
    result = api.search(key, query)
    clear_loading()
    display_result(result, key, query)
    # Refresh credits in status bar after each search
    if result.get("status") == "success":
        try:
            _br = api.balance()
            if _br.get("status") == "success":
                _bd = _br.get("data", {})
                session.credits = _bd.get("credits", session.credits)
                session.plan    = _bd.get("plan", session.plan)
                session.save()
        except Exception:
            pass


def flow_batch_search():
    """Submit multiple searches at once."""
    if not _require_login():
        return

    section("BATCH SEARCH")
    info("Enter searches in format:  type:query")
    info("Available types: phone, family, aadhar, vehicle, email, imei, gst, etc.")
    info("Press Enter on an empty line when done.\n")

    searches = []
    while True:
        if NARROW:
            print(f"  {C.CYN}[{len(searches)+1}] type:query{C.R}")
            line = input(f"  {C.YLW}→  {C.R}").strip()
        else:
            line = input(f"  {C.CYN}[{len(searches)+1}]  {C.YLW}").strip()
            print(C.R, end="")

        if not line:
            if searches:
                break
            else:
                warn("Enter at least one search, or Ctrl+C to cancel.")
                continue

        if ":" not in line:
            warn("Format must be  type:query  (e.g. phone:9876543210)")
            continue

        stype, squery = line.split(":", 1)
        stype  = stype.strip().lower()
        squery = squery.strip()

        if not stype or not squery:
            warn("Both type and query are required.")
            continue

        searches.append({"type": stype, "query": squery})
        ok(f"Added: {stype} → {squery}")

    if not searches:
        warn("No searches added.")
        return

    loading(f"Submitting {len(searches)} searches...")
    result = api.batch_search(searches)
    clear_loading()

    if result.get("status") == "success":
        ok(f"Batch search complete — {len(searches)} queries processed.")
        results_data = result.get("data", {}).get("results", [])
        for i, res in enumerate(results_data, 1):
            subsection(f"Result {i} / {len(results_data)}")
            display_result({"status": "success", "data": res},
                           res.get("type", ""), res.get("query", ""))
    else:
        err(result.get("message", "Batch search failed."))


# ══════════════════════════════════════════════════════════════════
# ACCOUNT & UTILITY FLOWS
# ══════════════════════════════════════════════════════════════════

def flow_check_balance():
    """Show credits and plan info."""
    if not _require_login():
        return
    section("ACCOUNT BALANCE")
    loading("Fetching balance...")
    result = api.balance()
    clear_loading()
    if result.get("status") == "success":
        d = result.get("data", {})
        ok("Balance retrieved.")
        print()
        field("Account ID",    session.account_id)
        field("Credits",       str(d.get("credits", session.credits)))
        plan = d.get("plan", session.plan) or "None"
        field("Plan",          plan)
        if plan and plan != "None":
            field("Valid Until",   d.get("valid_until", "—"))
            if d.get("daily_limit", 0) > 0:
                field("Daily Used",    f"{d.get('daily_used',0)} / {d.get('daily_limit',0)}")
        field("Total Searches", str(d.get("total_searches", 0)))
        # Update session
        session.credits = d.get("credits", session.credits)
        session.plan    = d.get("plan", session.plan)
        session.save()
    else:
        err(result.get("message", "Could not fetch balance."))
        warn("Tip: Use option 20 to buy credits if balance is 0.")


def flow_view_usage():
    """Show search usage stats."""
    if not _require_login():
        return
    section("USAGE STATISTICS")
    loading("Fetching usage...")
    result = api.usage()
    clear_loading()
    if result.get("status") == "success":
        d = result.get("data", {})
        ok("Usage retrieved.")
        field("Total Searches",   str(d.get("total_searches", 0)))
        field("Today's Searches", str(d.get("today_searches", 0)))
        field("This Month",       str(d.get("month_searches", 0)))
        field("Last Search",      d.get("last_search", "Never"))
    else:
        err(result.get("message", "Could not fetch usage."))


def flow_check_status():
    """Ping the API and show system status."""
    section("SYSTEM STATUS")
    loading("Pinging server...")
    result = api.status()
    clear_loading()
    if result.get("status") == "success":
        d = result.get("data", {})
        state = f"{C.GRN}OPERATIONAL{C.R}" if d.get("online", True) else f"{C.ERR}DEGRADED{C.R}"
        ok(f"Server is {state}")
        field("Version", d.get("version", VERSION))
        field("Uptime",  d.get("uptime", "—"))
    else:
        # Just show that we can reach the server
        warn("Status endpoint returned an error, but server is reachable.")


def flow_view_docs():
    """Display API endpoint documentation."""
    section("API DOCUMENTATION")
    loading("Loading docs...")
    result = api.docs()
    clear_loading()
    if result:
        field("Service",  result.get("service", "DarkBoxes Intelligence API"))
        field("Version",  result.get("version", VERSION))
        field("Base URL", result.get("base_url", API_BASE_URL))

        endpoints = result.get("endpoints", {})
        if endpoints.get("search"):
            subsection("Search Endpoints")
            for name, ep in endpoints["search"].items():
                print(f"  {C.BLK}│{C.R} {C.B}{ep.get('method','POST')}{C.R}"
                      f"  {ep.get('endpoint','')}")

        if endpoints.get("utility"):
            subsection("Utility Endpoints")
            for name, ep in endpoints["utility"].items():
                print(f"  {C.BLK}│{C.R} {C.B}{ep.get('method','GET')}{C.R}"
                      f"  {ep.get('endpoint','')}")
    else:
        info(f"Docs at: {API_BASE_URL}/api/v1/docs")


def flow_how_to_buy():
    """Show how to purchase credits / plans."""
    section("HOW TO BUY CREDITS / PLANS")
    print(f"""
  {C.YLW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{C.R}

  {C.B}OPTION 1: Via Telegram Bot{C.R}
  {C.BLK}─────────────────────────{C.R}
  1. Open Telegram and find our bot.
  2. Tap {C.CYN}💎 Premium Plans{C.R} in the menu.
  3. Select a plan and pay via UPI.
  4. Enter your UTR / Transaction Number when prompted.
  5. Admin verifies manually — activated within 5–15 min.

  {C.B}OPTION 2: Direct Contact{C.R}
  {C.BLK}────────────────────────{C.R}
  • Telegram : {C.CYN}@darkboxesAdmin{C.R}
  • Email    : {C.CYN}yadiify@gmail.com{C.R}
  • Provide  : Your Account ID ({C.YLW}{session.account_id or 'see option 11'}{C.R})

  {C.B}UPI Details{C.R}
  {C.BLK}──────────────{C.R}
  • UPI ID : {C.GRN}darkboxes@ybl{C.R}

  {C.B}Plans Available{C.R}
  {C.BLK}───────────────{C.R}
  ⚡ Starter Pack      5 searches     ₹100
  🔍 Explorer Pack    15 searches     ₹250
  🚀 Daily 10/30d     10/day·30 days  ₹800
  💎 Daily 20/30d     20/day·30 days  ₹1000
  🌟 Daily 10/60d     10/day·2 months ₹1500
  👑 Daily 20/60d     20/day·2 months ₹1800

  {C.YLW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{C.R}
  """)


def flow_buy_credits():
    """Interactive buy flow: show plans → user picks → pays UPI → submits UTR."""
    if not _require_login():
        return
    section("BUY CREDITS / PLANS")

    PLANS = [
        ("credits_5",  "⚡ Starter Pack",    "5 searches",          "₹100"),
        ("credits_15", "🔍 Explorer Pack",   "15 searches",         "₹250"),
        ("daily10_30", "🚀 Daily 10/30d",    "10/day · 30 days",    "₹800"),
        ("daily20_30", "💎 Daily 20/30d",    "20/day · 30 days",    "₹1000"),
        ("daily10_60", "🌟 Daily 10/60d",    "10/day · 2 months",   "₹1500"),
        ("daily20_60", "👑 Daily 20/60d",    "20/day · 2 months",   "₹1800"),
    ]

    w = min(TERM_WIDTH, 60)
    print(f"  {C.BLK}{'─'*w}{C.R}")
    print(f"  {C.B}Available Plans{C.R}")
    print(f"  {C.BLK}{'─'*w}{C.R}")
    for i, (key, name, desc, price) in enumerate(PLANS, 1):
        if NARROW:
            print(f"  {C.YLW}[{i}]{C.R}")
            print(f"      {name}  {C.BLK}{desc}{C.R}  {C.GRN}{price}{C.R}")
        else:
            print(f"  {C.YLW}[{i}]{C.R}  {name:<22} {C.BLK}{desc:<22}{C.R}  {C.GRN}{price}{C.R}")
    print(f"  {C.YLW}[0]{C.R}  Cancel")
    print(f"  {C.BLK}{'─'*w}{C.R}\n")

    choice_p = prompt("Select plan number")
    if not choice_p or choice_p == "0":
        warn("Cancelled.")
        return

    try:
        idx = int(choice_p) - 1
        if idx < 0 or idx >= len(PLANS):
            raise ValueError
    except ValueError:
        warn("Invalid selection.")
        return

    plan_key, plan_name, plan_desc, plan_price = PLANS[idx]

    print()
    print(f"  {C.B}Payment Instructions{C.R}")
    print(f"  {C.BLK}{'─'*w}{C.R}")
    print(f"  Plan     : {plan_name}  ({plan_desc})")
    print(f"  Amount   : {C.GRN}{plan_price}{C.R}")
    print(f"  UPI ID   : {C.CYN}darkboxes@ybl{C.R}")
    print(f"  {C.BLK}{'─'*w}{C.R}")
    print(f"  {C.YLW}1. Open any UPI app (GPay, PhonePe, Paytm, etc.){C.R}")
    print(f"  {C.YLW}2. Pay {plan_price} to  darkboxes@ybl{C.R}")
    print(f"  {C.YLW}3. Note the 12-digit UTR / Transaction ID{C.R}")
    print(f"  {C.YLW}4. Enter it below — admin will activate within 5–15 min{C.R}")
    print()

    utr = prompt("Enter UTR / Transaction ID (or 0 to cancel)")
    if not utr or utr == "0":
        warn("Cancelled.")
        return
    if len(utr) < 6:
        warn("UTR too short. Please enter the full transaction ID.")
        return

    loading("Submitting payment...")
    result = api.submit_utr(utr, plan_key)
    clear_loading()

    if result.get("status") == "success":
        ok("Payment submitted successfully!")
        print()
        field("Plan",   result.get("plan", plan_name))
        field("UTR",    utr)
        field("Status", "Pending admin approval")
        print()
        info("You will be notified on Telegram once activated (5–15 min).")
        info("If not activated in 30 min, contact @darkboxesAdmin with your UTR.")
    else:
        err(result.get("message", "Submission failed."))
        warn("If payment was made, contact @darkboxesAdmin with your UTR and Account ID.")
        field("Account ID", session.account_id)
        field("UTR",        utr)


def flow_support():
    """Show support contact information."""
    section("SUPPORT & CONTACT")
    print(f"""
  {C.GRN}DARKBOXES INTELLIGENCE SYSTEM{C.R}
  {C.BLK}{FULL_NAME}{C.R}

  {C.B}Contact Us{C.R}
  {C.BLK}──────────{C.R}
  Telegram  : {C.CYN}{SUPPORT_TG}{C.R}
  Email     : {C.CYN}{SUPPORT_EMAIL}{C.R}
  Channel   : {C.CYN}{CHANNEL}{C.R}

  {C.B}Response Times{C.R}
  {C.BLK}──────────────{C.R}
  General   : within 1 hour
  Urgent    : 15–30 minutes
  Payment   : 5–15 minutes

  {C.B}Common Issues{C.R}
  {C.BLK}─────────────{C.R}
  • Forgot password  → Contact {SUPPORT_TG}
  • Payment not done → Share UTR with admin
  • Search failed    → Check credits (opt 20)
  • Account banned   → Email {SUPPORT_EMAIL}

  {C.YLW}Never share your password with anyone.{C.R}
  {C.YLW}Official admin only: {SUPPORT_TG}{C.R}
    """)


def flow_view_saved():
    """List saved result files."""
    section("SAVED RESULTS")
    if not os.path.exists(RESULTS_DIR):
        info("No results saved yet.")
        return
    files = sorted(os.listdir(RESULTS_DIR), reverse=True)
    if not files:
        info("No results saved yet.")
        return
    ok(f"{len(files)} saved result(s) in {RESULTS_DIR}")
    for i, f in enumerate(files[:20], 1):
        print(f"  {C.BLK}{i:>2}.{C.R} {f}")
    if len(files) > 20:
        info(f"... and {len(files)-20} more.")


# ══════════════════════════════════════════════════════════════════
# MAIN MENU
# ══════════════════════════════════════════════════════════════════

def _status_bar() -> str:
    """One-line status for the prompt area."""
    if session.is_valid:
        return (f"  {C.BLK}Account: {C.CYN}{session.account_id}{C.R}"
                f"  {C.BLK}Credits: {C.GRN}{session.credits}{C.R}"
                f"  {C.BLK}Plan: {C.YLW}{session.plan}{C.R}")
    else:
        return f"  {C.WRN}Not logged in{C.R}"


def display_auth_menu():
    """Print authentication-only menu shown when not logged in."""
    w = min(TERM_WIDTH, 70)
    print()
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print(f"{C.CYN}{C.B}  DARKBOXES INTELLIGENCE — WELCOME{C.R}")
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    AUTH_MENU = [
        ("1", "Register New Account  (No Telegram needed)"),
        ("2", "Log In"),
        ("0", "Exit"),
    ]
    for opt, label in AUTH_MENU:
        if NARROW:
            print(f"  {C.YLW}[{opt}]{C.R}")
            print(f"       {label}")
        else:
            col = C.GRN if opt == "0" else C.YLW
            print(f"  {col}[{opt}]{C.R}  {label}")
    print()
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print(f"  {C.YLW}⚠  Not logged in — register or log in to continue{C.R}")
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print()


def display_menu():
    """Print full main menu shown only when logged in."""
    w = min(TERM_WIDTH, 70)
    print()
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print(f"{C.CYN}{C.B}  DARKBOXES — MAIN MENU{C.R}")
    print(f"{C.CYN}{_line('─', w)}{C.R}")

    MENU = [
        ("",  "── SEARCHES ────────────────────────────────"),
        ("1",  "📱 Phone Intelligence"),
        ("2",  "👨‍👩‍👧‍👦 Family Network (Aadhar)"),
        ("3",  "🆔 Aadhar Comprehensive"),
        ("4",  "🚗 Vehicle Intelligence"),
        ("5",  "📲 Telegram Intelligence"),
        ("6",  "📱 Device Intelligence (IMEI)"),
        ("7",  "🏢 GST Intelligence"),
        ("8",  "📸 Instagram Intelligence"),
        ("9",  "🌐 IP Intelligence"),
        ("10", "🏦 IFSC Code Lookup"),
        ("11", "📧 Email Intelligence"),
        ("12", "💳 UPI Intelligence"),
        ("13", "🌏 Pakistan DB"),
        ("14", "🚀 Advanced OSINT / Leak Search"),
        ("15", "📦 Batch Search (multiple queries)"),
        ("",   ""),
        ("",  "── ACCOUNT & INFO ──────────────────────────"),
        ("16", "💰 Check Balance & Plan"),
        ("17", "📊 View Usage Statistics"),
        ("18", "🌐 System Status"),
        ("19", "📖 API Documentation"),
        ("20", "💳 Buy Credits / Plans  (Pay via UPI)"),
        ("21", "🆘 Support & Contact"),
        ("22", "📁 View Saved Results"),
        ("",   ""),
        ("0",  "🔓 Log Out & Exit"),
    ]

    for opt, label in MENU:
        if not opt and not label:
            print()
            continue
        if not opt:
            print(f"  {C.BLK}{label}{C.R}")
            continue
        if NARROW:
            print(f"  {C.YLW}[{opt:>2}]{C.R}")
            print(f"       {label}")
        else:
            col = C.GRN if opt == "0" else (C.YLW if opt != "3" else "\033[91m")
            print(f"  {col}[{opt:>2}]{C.R}  {label}")

    print()
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print(_status_bar())
    print(f"{C.CYN}{_line('─', w)}{C.R}")
    print()


# ══════════════════════════════════════════════════════════════════
# MAIN LOOP
# ══════════════════════════════════════════════════════════════════

def _prompt(label: str = "Enter option number") -> str:
    """Unified input prompt."""
    if NARROW:
        print(f"  {C.CYN}▶  {label}{C.R}")
        return input(f"  {C.YLW}→  {C.R}").strip()
    return input(
        f"  {C.GRN}darkboxes{C.R}{C.BLK}@{C.R}{C.CYN}client{C.R} {C.YLW}»{C.R} "
    ).strip()


def _auth_loop() -> bool:
    """Show register/login menu until session is valid.
    Returns True if logged in, False if user chose to exit."""
    while not session.is_valid:
        try:
            display_auth_menu()
            choice = _prompt()
            print()

            if choice == "0":
                ok("Goodbye. Stay secure.")
                return False

            elif choice == "1":
                flow_register()
                if session.is_valid:
                    ok("✅ Registration complete — you are now logged in!")
                    try:
                        input(f"  {C.BLK}Press Enter to continue...{C.R}")
                    except (KeyboardInterrupt, EOFError):
                        pass

            elif choice == "2":
                if flow_login():
                    try:
                        input(f"  {C.BLK}Press Enter to continue...{C.R}")
                    except (KeyboardInterrupt, EOFError):
                        pass

            else:
                warn(f"Invalid option: '{choice}'. Enter 1, 2, or 0.")

        except KeyboardInterrupt:
            print()
            warn("Press Ctrl+C again to exit, or Enter to continue.")
            try:
                input(f"  {C.BLK}Press Enter to continue...{C.R}")
            except KeyboardInterrupt:
                print()
                ok("Exiting. Stay secure!")
                return False
        except EOFError:
            return False
    return True


def main():
    """Application entry point.

    On start: show auth-only menu (Register / Login / Exit).
    After login: show full search menu without Register/Login options.
    On logout: return to auth menu automatically.
    """
    os.makedirs(RESULTS_DIR, exist_ok=True)
    print_banner()

    # Try restoring saved session silently
    if session.load():
        # Silently refresh credits from server so status bar is accurate
        try:
            _r = api.balance()
            if _r.get("status") == "success":
                _d = _r.get("data", {})
                session.credits = _d.get("credits", session.credits)
                session.plan    = _d.get("plan", session.plan)
                session.save()
        except Exception:
            pass
        ok(f"Session restored  ·  Account: {session.account_id}  ·  Credits: {session.credits}  ·  Plan: {session.plan or 'None'}")
        try:
            input(f"  {C.BLK}Press Enter to continue...{C.R}")
        except (KeyboardInterrupt, EOFError):
            pass
    else:
        info("Welcome! Please register or log in to continue.")

    # Show auth loop if not already logged in
    if not session.is_valid:
        if not _auth_loop():
            return  # user chose exit

    # ── MAIN MENU LOOP (logged in) ────────────────────────────────────
    while True:
        try:
            display_menu()
            choice = _prompt()
            print()

            if choice == "0":
                # Log Out & Exit
                if session.is_valid:
                    flow_logout()
                ok("Goodbye. Stay secure.")
                print()
                break

            # ── Searches 1-14 ────────────────────────────────────
            elif choice in ("1","2","3","4","5","6","7","8","9","10","11","12","13","14"):
                idx_map = {str(i): i-1 for i in range(1, 15)}
                item = SEARCH_CATALOG[idx_map[choice]]
                flow_single_search(*item)

            elif choice == "15":
                flow_batch_search()

            # ── Utility ──────────────────────────────────────────
            elif choice == "16":
                flow_check_balance()
            elif choice == "17":
                flow_view_usage()
            elif choice == "18":
                flow_check_status()
            elif choice == "19":
                flow_view_docs()
            elif choice == "20":
                flow_buy_credits()
            elif choice == "21":
                flow_support()
            elif choice == "22":
                flow_view_saved()
            else:
                warn(f"Invalid option: '{choice}'. Please enter a number from the menu.")
                continue

        except KeyboardInterrupt:
            print()
            warn("Interrupted. Press Ctrl+C again to exit or Enter to continue.")
            try:
                input(f"  {C.BLK}Press Enter to continue...{C.R}")
            except KeyboardInterrupt:
                print()
                ok("Exiting. Stay secure!")
                break
            continue

        except EOFError:
            print()
            ok("EOF detected — exiting.")
            break

        except Exception as e:
            err(f"Unexpected error: {e}")
            info("If this persists, contact yadiify@gmail.com")

        # Pause after every action
        try:
            if NARROW:
                print()
                input(f"  {C.BLK}─── Press Enter to continue ───{C.R}")
            else:
                input(f"\n  {C.BLK}Press Enter to return to menu...{C.R}")
        except (KeyboardInterrupt, EOFError):
            pass


# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n  {C.WRN}[!] Terminated by user.{C.R}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n  {C.ERR}[!] Fatal error: {e}{C.R}")
        print(f"  {C.BLK}Contact yadiify@gmail.com if this persists.{C.R}\n")
        sys.exit(1)
