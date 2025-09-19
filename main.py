"""
Discord Username Availability Checker
"""

import requests
import concurrent.futures
import threading
from datetime import datetime
from colorama import Fore, Style, init
from config import Config

init(autoreset=True)


class UsernameChecker:
    """Handles Discord username availability checking"""
    
    def __init__(self, config: Config):
        self.config = config
        self.stats = {
            "checked": 0,
            "available": 0,
            "unavailable": 0
        }
        self.stats_lock = threading.Lock()
    
    def log_message(self, level: str, message: str) -> None:
        """Print formatted log message"""
        timestamp = f"{Style.DIM}{Fore.LIGHTBLACK_EX}[{datetime.now().strftime('%H:%M:%S')}]"
        level_colors = {
            "GOOD": Fore.LIGHTGREEN_EX,
            "FAIL": Fore.RED,
            "INFO": Fore.YELLOW,
        }
        color = level_colors.get(level, Fore.WHITE)
        print(f"{timestamp} {color}{level}{Fore.LIGHTBLACK_EX} {message}")
    
    def save_available_username(self, username: str) -> None:
        """Save available username to file"""
        with open(self.config.OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(f"{username}\n")
    
    def update_stats(self, stat_type: str) -> None:
        """Thread-safe stats update"""
        with self.stats_lock:
            self.stats[stat_type] += 1
            self.stats["checked"] = self.stats["available"] + self.stats["unavailable"]
    
    def check_username(self, username: str) -> None:
        """Check if username is available on Discord"""
        try:
            response = requests.post(
                self.config.DISCORD_API_URL,
                json={"username": username},
                proxies=self.config.PROXIES,
                timeout=self.config.REQUEST_TIMEOUT
            )
            
            if response.status_code == 200:
                data = response.json()
                is_taken = data.get("taken", True)
                
                if not is_taken:
                    self.update_stats("available")
                    self.log_message(
                        "GOOD",
                        f"Available: {Fore.WHITE}{username}{Fore.LIGHTBLACK_EX} | "
                        f"Checked: {Fore.WHITE}{self.stats['checked']}{Fore.LIGHTBLACK_EX}, "
                        f"Available: {Fore.WHITE}{self.stats['available']}"
                    )
                    self.save_available_username(username)
                else:
                    self.update_stats("unavailable")
                    self.log_message(
                        "FAIL",
                        f"Taken: {Fore.WHITE}{username}{Fore.LIGHTBLACK_EX} | "
                        f"Checked: {Fore.WHITE}{self.stats['checked']}{Fore.LIGHTBLACK_EX}, "
                        f"Available: {Fore.WHITE}{self.stats['available']}"
                    )
            else:
                self.update_stats("unavailable")
                self.log_message("FAIL", f"API Error for {username}: HTTP {response.status_code}")
                
        except requests.exceptions.Timeout:
            self.update_stats("unavailable")
            self.log_message("FAIL", f"Timeout checking {username}")
        except requests.exceptions.RequestException as e:
            self.update_stats("unavailable")
            self.log_message("FAIL", f"Request error for {username}: {str(e)}")
        except Exception as e:
            self.update_stats("unavailable")
            self.log_message("FAIL", f"Unexpected error for {username}: {str(e)}")
    
    def load_usernames(self, filename: str) -> list:
        """Load usernames from file"""
        try:
            with open(filename, "r", encoding="utf-8") as f:
                usernames = [line.strip() for line in f if line.strip()]
            return usernames
        except Exception as e:
            self.log_message("FAIL", f"Error loading usernames: {e}")
            return []
    
    def run_checker(self, usernames: list) -> None:
        """Run the username checker with threading"""
        self.log_message("INFO", f"Starting check for {len(usernames)} usernames")
        self.log_message("INFO", f"Using {self.config.MAX_THREADS} threads")
        
        if self.config.PROXIES:
            self.log_message("INFO", "Using proxy")
        else:
            self.log_message("INFO", "No proxy configured")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.config.MAX_THREADS) as executor:
            executor.map(self.check_username, usernames)
        
        self.log_message("INFO", f"Check complete! Available: {self.stats['available']}/{self.stats['checked']}")
        self.log_message("INFO", f"Results saved to: {self.config.OUTPUT_FILE}")


def main():
    """Main entry point"""
    config = Config()
    
    input_file = config.get_input_file()
    
    if not config.validate_files(input_file):
        return
    
    checker = UsernameChecker(config)
    usernames = checker.load_usernames(input_file)
    
    if not usernames:
        print("No usernames found in file")
        return
    
    try:
        checker.run_checker(usernames)
    except KeyboardInterrupt:
        print("\nStopped by user")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()