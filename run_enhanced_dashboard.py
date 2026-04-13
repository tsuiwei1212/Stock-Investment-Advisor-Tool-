#!/usr/bin/env python3
"""
Enhanced Dashboard Runner
Starts the enhanced Streamlit dashboard with stock search and valuation features
"""

import subprocess
import sys
import os

def main():
    """Run the enhanced Streamlit dashboard"""
    print("🚀 Starting Enhanced Trading Bot Dashboard...")
    print("📊 Dashboard features:")
    print("   - Portfolio tracking")
    print("   - Stock search with valuation analysis")
    print("   - Fear & Greed Index monitoring")
    print("   - Price visualization with cheap/expensive zones")
    print("")
    print("📊 Dashboard will be available at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the dashboard")
    print("")
    
    # Run streamlit with enhanced app
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "dashboard/enhanced_app.py", "--server.port", "8501"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
