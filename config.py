import os


def load_proxy_settings(filename: str = "proxy.txt") -> dict:
    """Load proxy from file or return None if not found"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            proxy_url = f.read().strip()
            if proxy_url:
                return {
                    "http": proxy_url,
                    "https": proxy_url
                }
    except FileNotFoundError:
        print(f"No proxy file found ({filename}). Running without proxy.")

    return


class Config:
    """Configuration settings"""
    
    # Threading settings
    MAX_THREADS = 100
    
    # API endpoint
    DISCORD_API_URL = "https://discord.com/api/v9/unique-username/username-attempt-unauthed"
    
    # File settings
    INPUT_FILE = "usernames.txt"
    OUTPUT_FILE = "available_usernames.txt"
    
    # Proxy settings (loaded from file)
    PROXIES = load_proxy_settings()
    
    # Request timeout in seconds
    REQUEST_TIMEOUT = 10
    
    @classmethod
    def get_input_file(cls):
        """Get input file from user or use default"""
        user_input = input(f"Username file (default: {cls.INPUT_FILE}): ").strip()
        return user_input if user_input else cls.INPUT_FILE
    
    @classmethod
    def validate_files(cls, input_file: str) -> bool:
        """Check if required files exist"""
        if not os.path.exists(input_file):
            print(f"Error: Input file '{input_file}' not found")
            
            return False
        
        return True