#!/usr/bin/env python3
"""
Database Initialization Script
Creates all necessary database tables
"""

import logging
from database.database import db_manager
from database.models import Base

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def initialize_database():
    """Initialize the database with all tables"""
    try:
        logger.info("Creating database tables...")
        db_manager.create_tables()
        logger.info("✅ Database tables created successfully!")
        logger.info("Tables created:")
        logger.info("  - trades")
        logger.info("  - positions")
        logger.info("  - portfolio_snapshots")
        logger.info("  - signals")
        logger.info("  - daily_performance")
        logger.info("")
        logger.info("You can now run the trading bot and dashboard.")
        return True
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("DATABASE INITIALIZATION")
    print("=" * 60)
    print("")
    
    success = initialize_database()
    
    print("")
    if success:
        print("✅ Database initialization complete!")
        print("")
        print("Next steps:")
        print("1. Run the bot: python main.py")
        print("2. Open dashboard: python run_enhanced_dashboard.py")
    else:
        print("❌ Database initialization failed. Check the error above.")
    print("=" * 60)
