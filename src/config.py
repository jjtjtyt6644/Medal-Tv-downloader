import json
import os
import requests

# Fetch user ID from username
def fetch_user_id(username, cookies):
    url = f"https://medal.tv/api/users?username={username}"
    try:
        # Added a timeout so the script doesn't hang forever
        response = requests.get(url, cookies=cookies, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data and isinstance(data, list) and len(data) > 0:
                return data[0].get('userId')
        
        print(f"Failed to fetch user ID for: {username}. Status: {response.status_code}")
    except Exception as e:
        print(f"Error fetching user ID: {e}")
    return None

# Load configuration from JSON file
def load_config():
    config_file = 'config.json'
    try:
        with open(config_file, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"The configuration file '{config_file}' does not exist.")
        print("Setup: https://github.com/Dave-Swagten/Medal.tv-Bulk-Downloader")
        exit(1)
    except json.JSONDecodeError:
        print("Error: config.json is not valid JSON format.")
        exit(1)

# Load cache file
def load_cache(file_path):
    if file_path:
        if not os.path.exists(file_path):
            print(f"Cache file not found: {file_path}. Creating a new one.")
            with open(file_path, 'w') as f: pass 
            return set()
        
        try:
            with open(file_path, 'r') as file:
                # Returns a set for much faster lookups during download
                return set(file.read().splitlines())
        except Exception as e:
            print(f"Error reading cache: {e}")
    return set()

# Parse cookies from the configuration
def parse_cookies(cookies_list):
    # Using a dictionary comprehension for cleaner code
    return {cookie['name']: cookie['value'] for cookie in cookies_list if 'name' in cookie}

def parse_config():
    config = load_config()
    username = config.get('username')
    cookies = parse_cookies(config.get('cookies', []))
    user_id = fetch_user_id(username, cookies)
    
    # Default values to prevent KeyErrors
    cache_file = config.get('cacheFile', '')
    download_folder = config.get('downloadFolder', 'downloads')
    title_format = config.get('titleFormat', '{date}_{title}')
    max_clips = config.get('maxClips', -1) # Default to -1 to trigger input
    sort_direction = config.get('sortDirection', '')

    if not user_id:
        print(f"Could not fetch user ID for: {username}.")
        exit(1)

    print(f"Fetched User ID: {user_id} for username: {username}")

    # Sorting logic
    while sort_direction not in ['ASC', 'DESC']:
        print("\nChoose sorting order:")
        print("1. Descending (newest first)")
        print("2. Ascending (oldest first)")
        choice = input("Enter 1 or 2: ").strip()
        
        if choice == '1':
            sort_direction = 'DESC'
        elif choice == '2':
            sort_direction = 'ASC'
        else:
            print("Invalid choice.")

    # Number of clips logic
    while max_clips < 0:
        try:
            val = input("Enter number of clips to download (0 for all): ")
            max_clips = int(val)
            if max_clips < 0:
                print("Please enter a non-negative number.")
        except ValueError:
            print("Invalid input. Please enter a number.")
    
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)

    # Return exactly the same keys your original script expects
    return {
        "COOKIES": cookies,
        "CONTENT_IDS": load_cache(cache_file),
        "USER_ID": user_id,
        "USERNAME": username,
        "CACHE_FILE": cache_file,
        "MAX_CLIPS": max_clips,
        "SORT_DIRECTION": sort_direction,
        "DOWNLOAD_FOLDER": download_folder,
        "TITLE_FORMAT": title_format
    }

# Main Global Variable
CONFIG = parse_config()