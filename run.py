#!/usr/bin/env python3
"""
YouTube Script Creator Agent - Quick Start Script

This script checks your environment and runs the agent with helpful output.
"""

import os
import sys


def check_python_version():
    """Ensure Python version is 3.10+."""
    if sys.version_info < (3, 10):
        print("❌ Python 3.10+ required")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}")


def check_dependencies():
    """Check if required packages are installed."""
    required = ["uagents", "httpx"]
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} - not installed")
    
    if missing:
        print("\n📦 Install missing packages:")
        print("   pip install -r requirements.txt")
        sys.exit(1)


def check_environment():
    """Check if API keys are configured."""
    required_vars = {
        "ASI1_API_KEY": "Required for LLM functionality"
    }
    
    optional_vars = {
        "METTA_API_KEY": "Optional for knowledge graph"
    }
    
    print("\n🔑 Environment Variables:")
    
    missing_required = []
    for var, description in required_vars.items():
        if os.getenv(var):
            print(f"✅ {var} - {description}")
        else:
            print(f"❌ {var} - {description}")
            missing_required.append(var)
    
    for var, description in optional_vars.items():
        if os.getenv(var):
            print(f"✅ {var} - {description}")
        else:
            print(f"⚠️  {var} - {description} (not set)")
    
    if missing_required:
        print("\n❌ Missing required environment variables!")
        print("   Create a .env file or export them:")
        for var in missing_required:
            print(f"   export {var}=your_key_here")
        sys.exit(1)


def main():
    """Main entry point."""
    print("=" * 60)
    print("🎬 YouTube Script Creator Agent")
    print("=" * 60)
    print()
    
    print("🔍 Checking environment...")
    check_python_version()
    check_dependencies()
    check_environment()
    
    print("\n✨ All checks passed!")
    print("\n🚀 Starting agent...")
    print("=" * 60)
    print()
    
    # Load environment from .env if it exists
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    
    # Import and run agent
    from agent import agent
    agent.run()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Agent stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
