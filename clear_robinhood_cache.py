"""
Clear Robinhood Login Cache
Run this script when you change Robinhood credentials to force a fresh login
"""

import os
import pathlib

def clear_robinhood_cache():
    """Clear cached Robinhood login session"""
    
    # Robinhood stores session in user's home directory
    home = os.path.expanduser('~')
    
    # Common cache locations
    cache_locations = [
        os.path.join(home, '.tokens', 'robinhood.pickle'),
        os.path.join(home, '.robinhood', 'robinhood.pickle'),
        'robinhood.pickle',  # Current directory
    ]
    
    cleared = False
    
    for cache_path in cache_locations:
        if os.path.exists(cache_path):
            try:
                os.remove(cache_path)
                print(f"✅ Cleared cache: {cache_path}")
                cleared = True
            except Exception as e:
                print(f"⚠️ Could not clear {cache_path}: {e}")
    
    if not cleared:
        print("ℹ️ No Robinhood cache files found. This is normal if you haven't logged in yet.")
    else:
        print("\n✅ Robinhood cache cleared successfully!")
        print("Next time you run the dashboard, it will use the new credentials from .env file")

if __name__ == "__main__":
    print("🔄 Clearing Robinhood login cache...\n")
    clear_robinhood_cache()
