#!/usr/bin/env python3
"""
Redis Installation Script for Windows
This script helps install Redis on Windows for the tuition iBanking project
"""

import subprocess
import sys
import os

def install_redis_windows():
    """Install Redis on Windows using Chocolatey or manual download"""
    print("Installing Redis on Windows...")
    
    # Check if Chocolatey is installed
    try:
        subprocess.run(["choco", "--version"], check=True, capture_output=True)
        print("Chocolatey found. Installing Redis via Chocolatey...")
        
        # Install Redis via Chocolatey
        result = subprocess.run(
            ["choco", "install", "redis-64", "-y"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("Redis installed successfully via Chocolatey!")
            print("To start Redis server, run: redis-server")
            return True
        else:
            print("Failed to install Redis via Chocolatey")
            print("Error:", result.stderr)
            return False
            
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Chocolatey not found. Please install Redis manually:")
        print("")
        print("Option 1: Install Chocolatey first, then run this script again")
        print("   - Visit: https://chocolatey.org/install")
        print("   - Run: Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))")
        print("")
        print("Option 2: Download Redis manually")
        print("   - Visit: https://github.com/microsoftarchive/redis/releases")
        print("   - Download Redis-x64-3.0.504.msi")
        print("   - Install and start Redis service")
        print("")
        print("Option 3: Use Docker (if Docker is installed)")
        print("   - Run: docker run -d -p 6379:6379 redis:alpine")
        return False

def test_redis_connection():
    """Test Redis connection"""
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("Redis connection test successful!")
        return True
    except ImportError:
        print("Redis Python client not installed. Run: pip install redis")
        return False
    except redis.ConnectionError:
        print("Cannot connect to Redis. Make sure Redis server is running.")
        print("   - Start Redis: redis-server")
        print("   - Or start Redis service in Windows Services")
        return False
    except Exception as e:
        print(f"Redis connection test failed: {e}")
        return False

def main():
    print("Redis Setup for Tuition iBanking Project")
    print("=" * 50)
    
    # Test if Redis is already running
    if test_redis_connection():
        print("Redis is already installed and running!")
        return
    
    # Try to install Redis
    if install_redis_windows():
        print("\nTesting Redis connection...")
        if test_redis_connection():
            print("\nRedis setup completed successfully!")
            print("You can now run your FastAPI application with Redis OTP support.")
        else:
            print("\nRedis installed but not running. Please start Redis server.")
    else:
        print("\nRedis installation failed. Please install manually.")

if __name__ == "__main__":
    main()
