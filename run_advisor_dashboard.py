#!/usr/bin/env python3
"""
Portfolio Advisor Dashboard Launcher
Starts the enhanced dashboard with dynamic valuation and strategy suggestions
"""

import subprocess
import sys
import os

def main():
    """Run the portfolio advisor dashboard"""
    print("🚀 Starting Portfolio Advisor Dashboard...")
    print("📊 Dashboard features:")
    print("   - Portfolio review (Robinhood integration)")
    print("   - Dynamic valuation zones (calculated daily)")
    print("   - AI-powered strategy suggestions")
    print("   - Fear & Greed Index monitoring")
    print("   - Stock analysis with distinct color-coded zones")
    print("")
    print("📊 Dashboard will be available at: http://localhost:8501")
    print("⏹️  Press Ctrl+C to stop the dashboard")
    print("")
    
    # Run streamlit with enhanced app v2
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "dashboard/enhanced_app_v2.py", "--server.port", "8501"
        ], check=True)
    except KeyboardInterrupt:
        print("\n👋 Dashboard stopped")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
