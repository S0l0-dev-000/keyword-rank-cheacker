import os
import secrets
from typing import List, Optional
from pathlib import Path
from dotenv import load_dotenv

def generate_api_key() -> str:
    """Generate a secure random API key"""
    return f"sk_{secrets.token_urlsafe(32)}"

def load_keys() -> List[str]:
    """Load API keys from environment"""
    load_dotenv()
    keys_str = os.getenv("API_KEYS", "")
    return [key.strip() for key in keys_str.split(",") if key.strip()]

def save_keys(keys: List[str]) -> None:
    """Save API keys to .env file"""
    env_path = Path(".env")
    
    # Load existing .env file if it exists
    env_vars = {}
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    env_vars[key] = value
    
    # Update API_KEYS
    env_vars["API_KEYS"] = ",".join(keys)
    
    # Write back to .env
    with open(env_path, "w") as f:
        for key, value in env_vars.items():
            f.write(f"{key}={value}\n")

def list_keys() -> None:
    """List all API keys"""
    keys = load_keys()
    if not keys:
        print("No API keys found.")
    else:
        print("API Keys:")
        for i, key in enumerate(keys, 1):
            print(f"{i}. {key}")

def add_key(key: Optional[str] = None) -> None:
    """Add a new API key"""
    keys = load_keys()
    
    if key is None:
        key = generate_api_key()
        print(f"Generated new API key: {key}")
    
    if key in keys:
        print("This API key already exists.")
        return
    
    keys.append(key)
    save_keys(keys)
    print("API key added successfully.")

def remove_key(key: str) -> None:
    """Remove an existing API key"""
    keys = load_keys()
    
    if key not in keys:
        print("API key not found.")
        return
    
    keys.remove(key)
    save_keys(keys)
    print("API key removed successfully.")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage API keys for the Keyword Rank Checker API")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List all API keys")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new API key")
    add_parser.add_argument("key", nargs="?", help="API key to add (generates a new one if not provided)")
    
    # Remove command
    remove_parser = subparsers.add_parser("remove", help="Remove an API key")
    remove_parser.add_argument("key", help="API key to remove")
    
    args = parser.parse_args()
    
    if args.command == "list":
        list_keys()
    elif args.command == "add":
        add_key(args.key)
    elif args.command == "remove":
        remove_key(args.key)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
