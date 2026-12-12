#!/usr/bin/env python3
"""
Startup script for the Grievance Management System
"""

import os
import sys

def check_requirements():
    """Check if all required packages are installed"""
    try:
        import flask
        import werkzeug
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def main():
    """Main startup function"""
    print("🚀 Starting Grievance Management System")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Import and run the app
    try:
        from app import app, init_db
        
        # Initialize database
        print("📊 Initializing database...")
        init_db()
        print("✅ Database initialized successfully")
        
        print("\n🌐 Starting web server...")
        print("📍 Application will be available at: http://localhost:5000")
        print("\n👥 Demo Accounts:")
        print("   Admin: admin / admin123")
        print("   Officer: water_officer / officer123")
        print("   User: Register a new account")
        print("\n🛑 Press Ctrl+C to stop the server")
        print("=" * 50)
        
        # Run the Flask app
        app.run(debug=True, host='0.0.0.0', port=5000)
        
    except Exception as e:
        print(f"❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()