#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    DARKBOXES INTELLIGENCE CLIENT                             ║
║                      Kali Linux Professional Interface                       ║
║                          [CLASSIFIED - AUTHORIZED USE ONLY]                  ║
╚══════════════════════════════════════════════════════════════════════════════╝

Professional Kali-style terminal client for DarkBoxes Intelligence API
Version: 2.0.0 | Build: TACTICAL-2025
"""

import os
import sys
import json
import time
import requests
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass

# ================== TERMINAL COLORS ==================

class Colors:
    """Kali Linux color scheme"""
    # Standard colors
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    UNDERLINE = '\033[4m'
    
    # Kali theme colors
    KALI_GREEN = '\033[38;5;40m'
    KALI_BLUE = '\033[38;5;39m'
    NEON_GREEN = '\033[38;5;46m'
    NEON_CYAN = '\033[38;5;51m'
    NEON_YELLOW = '\033[38;5;226m'
    NEON_RED = '\033[38;5;196m'
    DARK_GRAY = '\033[38;5;240m'
    WHITE = '\033[97m'
    
    # Status colors
    SUCCESS = '\033[92m'
    INFO = '\033[96m'
    WARNING = '\033[93m'
    ERROR = '\033[91m'

# ================== CONFIGURATION ==================

@dataclass
class ClientConfig:
    """Client configuration"""
    API_BASE_URL: str = os.getenv("DARKBOXES_API_URL", "https://relay-wzlz.onrender.com")
    API_KEY: str = os.getenv("DARKBOXES_API_KEY", "")
    TIMEOUT: int = 60
    OUTPUT_DIR: str = "./darkboxes_results"
    LOG_FILE: str = "./darkboxes_client.log"

config = ClientConfig()

# ================== LOGGER ==================

class Logger:
    """Professional logging with Kali aesthetic"""
    
    @staticmethod
    def print_banner():
        """Display main banner"""
        banner = f"""{Colors.NEON_GREEN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║  ██████╗  █████╗ ██████╗ ██╗  ██╗██████╗  ██████╗ ██╗  ██╗███████╗███████╗ ║
║  ██╔══██╗██╔══██╗██╔══██╗██║ ██╔╝██╔══██╗██╔═══██╗╚██╗██╔╝██╔════╝██╔════╝ ║
║  ██║  ██║███████║██████╔╝█████╔╝ ██████╔╝██║   ██║ ╚███╔╝ █████╗  ███████╗ ║
║  ██║  ██║██╔══██║██╔══██╗██╔═██╗ ██╔══██╗██║   ██║ ██╔██╗ ██╔══╝  ╚════██║ ║
║  ██████╔╝██║  ██║██║  ██║██║  ██╗██████╔╝╚██████╔╝██╔╝ ██╗███████╗███████║ ║
║  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝ ║
║                                                                              ║
║                      INTELLIGENCE CLIENT v2.0 - TACTICAL                     ║
║                      [CLASSIFIED - AUTHORIZED USE ONLY]                      ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}
{Colors.DARK_GRAY}┌──────────────────────────────────────────────────────────────────────────────┐
│ System Status: {Colors.NEON_GREEN}OPERATIONAL{Colors.DARK_GRAY}         API: {Colors.NEON_CYAN}{config.API_BASE_URL[:40]}{Colors.DARK_GRAY} │
│ Timestamp: {Colors.NEON_CYAN}{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}{Colors.DARK_GRAY}      Security Level: {Colors.NEON_RED}MAXIMUM{Colors.DARK_GRAY}         │
└──────────────────────────────────────────────────────────────────────────────┘{Colors.RESET}
"""
        print(banner)
    
    @staticmethod
    def success(msg: str):
        """Success message"""
        print(f"{Colors.NEON_GREEN}[✓]{Colors.RESET} {msg}")
    
    @staticmethod
    def info(msg: str):
        """Info message"""
        print(f"{Colors.NEON_CYAN}[i]{Colors.RESET} {msg}")
    
    @staticmethod
    def warning(msg: str):
        """Warning message"""
        print(f"{Colors.NEON_YELLOW}[!]{Colors.RESET} {msg}")
    
    @staticmethod
    def error(msg: str):
        """Error message"""
        print(f"{Colors.NEON_RED}[✗]{Colors.RESET} {msg}")
    
    @staticmethod
    def section(title: str):
        """Section header"""
        print(f"\n{Colors.KALI_GREEN}{'═' * 80}")
        print(f"║ {title.upper()}")
        print(f"{'═' * 80}{Colors.RESET}\n")
    
    @staticmethod
    def subsection(title: str):
        """Subsection header"""
        print(f"\n{Colors.NEON_CYAN}┌─ {title} {'─' * (75 - len(title))}{Colors.RESET}")
    
    @staticmethod
    def result(key: str, value: str):
        """Result line"""
        print(f"{Colors.DARK_GRAY}│{Colors.RESET} {Colors.BOLD}{key}:{Colors.RESET} {value}")
    
    @staticmethod
    def separator():
        """Separator line"""
        print(f"{Colors.DARK_GRAY}{'─' * 80}{Colors.RESET}")
    
    @staticmethod
    def loading(msg: str):
        """Loading animation"""
        print(f"{Colors.NEON_YELLOW}[⟳]{Colors.RESET} {msg}", end='', flush=True)
    
    @staticmethod
    def clear_line():
        """Clear current line"""
        print('\r' + ' ' * 100 + '\r', end='', flush=True)

# ================== API CLIENT ==================

class DarkBoxesAPI:
    """DarkBoxes Intelligence API Client"""
    
    def __init__(self, api_key: str = None, base_url: str = None):
        self.api_key = api_key or config.API_KEY
        self.base_url = base_url or config.API_BASE_URL
        self.session = requests.Session()
        self.session.headers.update({
            'X-API-Key': self.api_key,
            'Content-Type': 'application/json',
            'User-Agent': 'DarkBoxes-Client/2.0'
        })
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None) -> Dict:
        """Make API request with error handling"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            Logger.loading(f"Connecting to intelligence network...")
            
            if method == "GET":
                response = self.session.get(url, timeout=config.TIMEOUT)
            elif method == "POST":
                response = self.session.post(url, json=data, timeout=config.TIMEOUT)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            Logger.clear_line()
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 401:
                return {"status": "error", "message": "Invalid API key", "code": "UNAUTHORIZED"}
            elif response.status_code == 403:
                return {"status": "error", "message": "Insufficient credits", "code": "INSUFFICIENT_CREDITS"}
            elif response.status_code == 429:
                return {"status": "error", "message": "Rate limit exceeded", "code": "RATE_LIMIT"}
            else:
                return {"status": "error", "message": f"HTTP {response.status_code}", "code": "HTTP_ERROR"}
                
        except requests.Timeout:
            Logger.clear_line()
            return {"status": "error", "message": "Request timeout", "code": "TIMEOUT"}
        except requests.ConnectionError:
            Logger.clear_line()
            return {"status": "error", "message": "Connection failed", "code": "CONNECTION_ERROR"}
        except Exception as e:
            Logger.clear_line()
            return {"status": "error", "message": str(e), "code": "UNKNOWN_ERROR"}
    
    # ========== SEARCH ENDPOINTS ==========
    
    def search_phone(self, phone: str) -> Dict:
        """Search phone number"""
        return self._make_request("POST", "/api/v1/search/phone", {"query": phone})
    
    def search_family(self, query: str) -> Dict:
        """Search family information"""
        return self._make_request("POST", "/api/v1/search/family", {"query": query})
    
    def search_aadhar(self, aadhar: str) -> Dict:
        """Search Aadhar number"""
        return self._make_request("POST", "/api/v1/search/aadhar", {"query": aadhar})
    
    def search_vehicle(self, vehicle: str) -> Dict:
        """Search vehicle registration"""
        return self._make_request("POST", "/api/v1/search/vehicle", {"query": vehicle})
    
    def search_upi(self, upi: str) -> Dict:
        """Search UPI ID"""
        return self._make_request("POST", "/api/v1/search/upi", {"query": upi})
    
    def search_email(self, email: str) -> Dict:
        """Search email address"""
        return self._make_request("POST", "/api/v1/search/email", {"query": email})
    
    def search_telegram(self, username: str) -> Dict:
        """Search Telegram username"""
        return self._make_request("POST", "/api/v1/search/telegram", {"query": username})
    
    def search_imei(self, imei: str) -> Dict:
        """Search IMEI number"""
        return self._make_request("POST", "/api/v1/search/imei", {"query": imei})
    
    def search_gst(self, gst: str) -> Dict:
        """Search GST number"""
        return self._make_request("POST", "/api/v1/search/gst", {"query": gst})
    
    def search_instagram(self, username: str) -> Dict:
        """Search Instagram username"""
        return self._make_request("POST", "/api/v1/search/instagram", {"query": username})
    
    def search_pakistan(self, query: str) -> Dict:
        """Search Pakistan database"""
        return self._make_request("POST", "/api/v1/search/pakistan", {"query": query})
    
    def search_ip(self, ip: str) -> Dict:
        """Search IP address"""
        return self._make_request("POST", "/api/v1/search/ip", {"query": ip})
    
    def search_ifsc(self, ifsc: str) -> Dict:
        """Search IFSC code"""
        return self._make_request("POST", "/api/v1/search/ifsc", {"query": ifsc})
    
    def search_leak(self, query: str) -> Dict:
        """Advanced OSINT search"""
        return self._make_request("POST", "/api/v1/search/leak", {"query": query})
    
    def batch_search(self, searches: List[Dict]) -> Dict:
        """Batch search multiple queries"""
        return self._make_request("POST", "/api/v1/search/batch", {"searches": searches})
    
    # ========== UTILITY ENDPOINTS ==========
    
    def get_status(self) -> Dict:
        """Get API status"""
        return self._make_request("GET", "/api/v1/status")
    
    def get_balance(self) -> Dict:
        """Get account balance"""
        return self._make_request("GET", "/api/v1/balance")
    
    def get_usage(self) -> Dict:
        """Get usage statistics"""
        return self._make_request("GET", "/api/v1/usage")
    
    def get_docs(self) -> Dict:
        """Get API documentation"""
        return self._make_request("GET", "/api/v1/docs")

# ================== UTILS ==================

class Utils:
    """Utility functions"""
    
    @staticmethod
    def save_result(data: Dict, filename: str):
        """Save result to file"""
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        filepath = os.path.join(config.OUTPUT_DIR, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        Logger.success(f"Result saved: {filepath}")
    
    @staticmethod
    def format_timestamp() -> str:
        """Get formatted timestamp"""
        return datetime.now().strftime('%Y%m%d_%H%M%S')
    
    @staticmethod
    def display_result(result: Dict):
        """Display search result"""
        if result.get("status") == "error":
            Logger.error(f"Error: {result.get('message', 'Unknown error')}")
            Logger.error(f"Code: {result.get('code', 'N/A')}")
            return
        
        if "data" not in result:
            Logger.warning("No data in response")
            return
        
        data = result["data"]
        
        # Display basic info
        Logger.subsection("Search Result")
        
        if isinstance(data, dict):
            # Handle different result types
            if "query" in data:
                Logger.result("Query", data.get("query", "N/A"))
            if "type" in data:
                Logger.result("Type", data.get("type", "N/A"))
            if "name" in data:
                Logger.result("Service", data.get("name", "N/A"))
            if "source" in data:
                Logger.result("Source", data.get("source", "N/A"))
            if "timestamp" in data:
                Logger.result("Timestamp", data.get("timestamp", "N/A"))
            
            Logger.separator()
            
            # Display parsed data if available
            if "parsed_data" in data and data["parsed_data"]:
                Logger.info("Parsed Information:")
                for key, value in data["parsed_data"].items():
                    Logger.result(key, str(value))
            
            # Display raw text if available
            elif "raw_text" in data and data["raw_text"]:
                Logger.info("Raw Data:")
                print(f"{Colors.DARK_GRAY}{data['raw_text'][:500]}{Colors.RESET}")
                if len(data["raw_text"]) > 500:
                    Logger.info(f"... ({len(data['raw_text']) - 500} more characters)")
            
            # Display files if leak search
            elif "files" in data and data["files"]:
                Logger.result("Files Found", str(data.get("files_count", 0)))
                for i, file_data in enumerate(data["files"][:3], 1):
                    Logger.info(f"File {i}:")
                    Logger.result("  Type", file_data.get("type", "N/A"))
                    Logger.result("  Size", f"{file_data.get('size', 0)} bytes")
        
        else:
            # Handle list or string results
            print(f"{Colors.WHITE}{data}{Colors.RESET}")

# ================== MAIN CLIENT ==================

class DarkBoxesClient:
    """Main client application"""
    
    def __init__(self):
        self.api = None
        self.authenticated = False
    
    def display_menu(self):
        """Display main menu"""
        menu = f"""
{Colors.KALI_GREEN}┌─────────────────────────────────────────────────────────────────────────────┐
│                         INTELLIGENCE OPERATIONS MENU                        │
├─────────────────────────────────────────────────────────────────────────────┤{Colors.RESET}
{Colors.NEON_CYAN}│  [1]  Phone Search            │  [2]  Family Search                          │
│  [3]  Aadhar Search           │  [4]  Vehicle Search                         │
│  [5]  UPI Search              │  [6]  Email Search                           │
│  [7]  Telegram Search         │  [8]  IMEI Search                            │
│  [9]  GST Search              │  [10] Instagram Search                       │
│  [11] Pakistan DB             │  [12] IP Address Search                      │
│  [13] IFSC Code               │  [14] Advanced OSINT (Leak)                  │
│  [15] Batch Search            │                                              │
│  ───────────────────────────────────────────────────────────────────────────│
│  [20] Check Balance           │  [21] View Usage Stats                       │
│  [22] API Status              │  [23] API Documentation                      │
│  ───────────────────────────────────────────────────────────────────────────│
│  [0]  Exit System             │                                              │{Colors.RESET}
{Colors.KALI_GREEN}└─────────────────────────────────────────────────────────────────────────────┘{Colors.RESET}
"""
        print(menu)
    
    def authenticate(self):
        """Authenticate with API key"""
        Logger.section("Authentication Required")
        
        if not config.API_KEY:
            Logger.info("Enter your DarkBoxes API key")
            api_key = input(f"{Colors.NEON_CYAN}[>]{Colors.RESET} API Key: ").strip()
            
            if not api_key:
                Logger.error("API key cannot be empty")
                return False
            
            config.API_KEY = api_key
        
        self.api = DarkBoxesAPI(config.API_KEY)
        
        # Test connection
        Logger.loading("Verifying credentials...")
        result = self.api.get_status()
        Logger.clear_line()
        
        if result.get("status") == "success":
            Logger.success("Authentication successful!")
            self.authenticated = True
            return True
        else:
            Logger.error(f"Authentication failed: {result.get('message', 'Unknown error')}")
            return False
    
    def perform_search(self, search_type: str, prompt: str):
        """Perform a search"""
        Logger.section(f"{search_type} Intelligence Gathering")
        
        query = input(f"{Colors.NEON_CYAN}[>]{Colors.RESET} {prompt}: ").strip()
        
        if not query:
            Logger.warning("Query cannot be empty")
            return
        
        # Map search type to API method
        search_methods = {
            "phone": self.api.search_phone,
            "family": self.api.search_family,
            "aadhar": self.api.search_aadhar,
            "vehicle": self.api.search_vehicle,
            "upi": self.api.search_upi,
            "email": self.api.search_email,
            "telegram": self.api.search_telegram,
            "imei": self.api.search_imei,
            "gst": self.api.search_gst,
            "instagram": self.api.search_instagram,
            "pakistan": self.api.search_pakistan,
            "ip": self.api.search_ip,
            "ifsc": self.api.search_ifsc,
            "leak": self.api.search_leak
        }
        
        search_method = search_methods.get(search_type)
        if not search_method:
            Logger.error(f"Unknown search type: {search_type}")
            return
        
        # Perform search
        Logger.info(f"Initiating {search_type} search for: {query}")
        result = search_method(query)
        
        # Display result
        Utils.display_result(result)
        
        # Save result
        if result.get("status") == "success":
            filename = f"{search_type}_{query.replace(' ', '_')}_{Utils.format_timestamp()}.json"
            Utils.save_result(result, filename)
    
    def batch_search_interactive(self):
        """Interactive batch search"""
        Logger.section("Batch Search Module")
        
        Logger.info("Enter multiple searches (one per line)")
        Logger.info("Format: <type>:<query>")
        Logger.info("Example: phone:9876543210")
        Logger.info("Types: phone, email, vehicle, aadhar, etc.")
        Logger.info("Press Enter twice when done\n")
        
        searches = []
        while True:
            line = input(f"{Colors.NEON_CYAN}[{len(searches)+1}]{Colors.RESET} ").strip()
            
            if not line:
                if searches:
                    break
                else:
                    continue
            
            if ':' not in line:
                Logger.warning("Invalid format. Use: type:query")
                continue
            
            search_type, query = line.split(':', 1)
            searches.append({"type": search_type.strip(), "query": query.strip()})
        
        if not searches:
            Logger.warning("No searches provided")
            return
        
        Logger.info(f"Submitting {len(searches)} searches...")
        result = self.api.batch_search(searches)
        
        if result.get("status") == "success":
            Logger.success("Batch search completed!")
            
            if "data" in result and "results" in result["data"]:
                for i, search_result in enumerate(result["data"]["results"], 1):
                    Logger.subsection(f"Result {i}")
                    Utils.display_result({"status": "success", "data": search_result})
            
            # Save results
            filename = f"batch_search_{Utils.format_timestamp()}.json"
            Utils.save_result(result, filename)
        else:
            Logger.error(f"Batch search failed: {result.get('message', 'Unknown error')}")
    
    def check_balance(self):
        """Check account balance"""
        Logger.section("Account Balance")
        
        result = self.api.get_balance()
        
        if result.get("status") == "success" and "data" in result:
            data = result["data"]
            Logger.result("Credits Remaining", str(data.get("credits", "N/A")))
            Logger.result("Plan", data.get("plan", "N/A"))
            Logger.result("Valid Until", data.get("valid_until", "N/A"))
        else:
            Logger.error(f"Failed to get balance: {result.get('message', 'Unknown error')}")
    
    def view_usage(self):
        """View usage statistics"""
        Logger.section("Usage Statistics")
        
        result = self.api.get_usage()
        
        if result.get("status") == "success" and "data" in result:
            data = result["data"]
            Logger.result("Total Searches", str(data.get("total_searches", 0)))
            Logger.result("Today's Searches", str(data.get("today_searches", 0)))
            Logger.result("This Month", str(data.get("month_searches", 0)))
            Logger.result("Last Search", data.get("last_search", "Never"))
        else:
            Logger.error(f"Failed to get usage: {result.get('message', 'Unknown error')}")
    
    def check_status(self):
        """Check API status"""
        Logger.section("API System Status")
        
        result = self.api.get_status()
        
        if result.get("status") == "success" and "data" in result:
            data = result["data"]
            Logger.result("System Status", "🟢 OPERATIONAL" if data.get("online") else "🔴 OFFLINE")
            Logger.result("Version", data.get("version", "N/A"))
            Logger.result("Uptime", data.get("uptime", "N/A"))
        else:
            Logger.error(f"Failed to get status: {result.get('message', 'Unknown error')}")
    
    def view_docs(self):
        """View API documentation"""
        Logger.section("API Documentation")
        
        result = self.api.get_docs()
        
        if result:
            Logger.result("Service", result.get("service", "N/A"))
            Logger.result("Version", result.get("version", "N/A"))
            Logger.result("Base URL", result.get("base_url", "N/A"))
            
            if "endpoints" in result:
                Logger.subsection("Available Endpoints")
                
                if "search" in result["endpoints"]:
                    Logger.info("Search Endpoints:")
                    for name, info in result["endpoints"]["search"].items():
                        Logger.result(f"  {name}", f"{info.get('method')} {info.get('endpoint')}")
                
                if "utility" in result["endpoints"]:
                    Logger.info("\nUtility Endpoints:")
                    for name, info in result["endpoints"]["utility"].items():
                        Logger.result(f"  {name}", f"{info.get('method')} {info.get('endpoint')}")
        else:
            Logger.error("Failed to get documentation")
    
    def run(self):
        """Main run loop"""
        Logger.print_banner()
        
        # Authenticate
        if not self.authenticate():
            Logger.error("Authentication required. Exiting...")
            return
        
        while True:
            try:
                self.display_menu()
                
                choice = input(f"\n{Colors.KALI_GREEN}darkboxes@kali${Colors.RESET} ").strip()
                
                if choice == "0":
                    Logger.warning("Terminating secure connection...")
                    break
                
                # Search operations
                elif choice == "1":
                    self.perform_search("phone", "Enter phone number")
                elif choice == "2":
                    self.perform_search("family", "Enter family search query")
                elif choice == "3":
                    self.perform_search("aadhar", "Enter Aadhar number")
                elif choice == "4":
                    self.perform_search("vehicle", "Enter vehicle number")
                elif choice == "5":
                    self.perform_search("upi", "Enter UPI ID")
                elif choice == "6":
                    self.perform_search("email", "Enter email address")
                elif choice == "7":
                    self.perform_search("telegram", "Enter Telegram username")
                elif choice == "8":
                    self.perform_search("imei", "Enter IMEI number")
                elif choice == "9":
                    self.perform_search("gst", "Enter GST number")
                elif choice == "10":
                    self.perform_search("instagram", "Enter Instagram username")
                elif choice == "11":
                    self.perform_search("pakistan", "Enter Pakistan DB query")
                elif choice == "12":
                    self.perform_search("ip", "Enter IP address")
                elif choice == "13":
                    self.perform_search("ifsc", "Enter IFSC code")
                elif choice == "14":
                    self.perform_search("leak", "Enter advanced OSINT query")
                elif choice == "15":
                    self.batch_search_interactive()
                
                # Utility operations
                elif choice == "20":
                    self.check_balance()
                elif choice == "21":
                    self.view_usage()
                elif choice == "22":
                    self.check_status()
                elif choice == "23":
                    self.view_docs()
                
                else:
                    Logger.warning("Invalid option selected")
                
                input(f"\n{Colors.DARK_GRAY}Press Enter to continue...{Colors.RESET}")
                
            except KeyboardInterrupt:
                Logger.warning("\nOperation cancelled by user")
                continue
            except Exception as e:
                Logger.error(f"Error: {str(e)}")
                continue
        
        Logger.success("Session terminated. Stay secure!")

# ================== MAIN ==================

def main():
    """Main entry point"""
    try:
        client = DarkBoxesClient()
        client.run()
    except KeyboardInterrupt:
        print(f"\n{Colors.NEON_RED}[!] System terminated{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.NEON_RED}[!] Fatal error: {e}{Colors.RESET}")
        sys.exit(1)

if __name__ == "__main__":
    main()
