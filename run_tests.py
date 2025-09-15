#!/usr/bin/env python3
"""
Test runner for Tuition iBanking API
Run all tests including edge cases, concurrency, and performance tests
"""

import subprocess
import sys
import time
from pathlib import Path

def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    start_time = time.time()
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        end_time = time.time()
        
        print(f"Duration: {end_time - start_time:.2f} seconds")
        print(f"Return code: {result.returncode}")
        
        if result.stdout:
            print("STDOUT:")
            print(result.stdout)
        
        if result.stderr:
            print("STDERR:")
            print(result.stderr)
        
        return result.returncode == 0
    except Exception as e:
        print(f"Error running command: {e}")
        return False

def main():
    """Main test runner"""
    print("Tuition iBanking API Test Suite")
    print("=" * 60)
    
    # Check if tests directory exists
    tests_dir = Path("tests")
    if not tests_dir.exists():
        print("Error: tests directory not found!")
        sys.exit(1)
    
    # Install required test dependencies
    print("\nInstalling test dependencies...")
    install_cmd = "pip install pytest pytest-asyncio aiohttp"
    if not run_command(install_cmd, "Installing test dependencies"):
        print("Warning: Failed to install some dependencies")
    
    # Run different test suites
    test_suites = [
        {
            "file": "tests/test_edge_cases.py",
            "description": "Edge Cases and Boundary Conditions"
        },
        {
            "file": "tests/test_concurrency.py", 
            "description": "Concurrency and Race Conditions"
        },
        {
            "file": "tests/test_performance.py",
            "description": "Performance and Load Testing"
        }
    ]
    
    results = {}
    
    for suite in test_suites:
        if Path(suite["file"]).exists():
            cmd = f"python -m pytest {suite['file']} -v --tb=short"
            success = run_command(cmd, suite["description"])
            results[suite["description"]] = success
        else:
            print(f"Warning: {suite['file']} not found, skipping...")
            results[suite["description"]] = False
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    
    total_tests = len(results)
    passed_tests = sum(1 for success in results.values() if success)
    
    for description, success in results.items():
        status = "PASSED" if success else "FAILED"
        print(f"{description}: {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} test suites passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed!")
        sys.exit(0)
    else:
        print("❌ Some tests failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
