"""Quick database initialization"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.database import db_manager

print("Creating database tables...")
try:
    db_manager.create_tables()
    print("✅ SUCCESS! Database tables created.")
    print("\nTables created:")
    print("  ✓ trades")
    print("  ✓ positions") 
    print("  ✓ portfolio_snapshots")
    print("  ✓ signals")
    print("  ✓ daily_performance")
    print("\n🎉 You can now use the dashboard!")
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nTry running the main bot first: python main.py")
