#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

def main():
    """Test encoding and console output."""
    print("Testing console encoding...")

    # Test Unicode output
    test_str = "Testing Unicode: ñ, ✅, 🎮, 测试"
    print(f"String: {test_str}")
    print(f"UTF-8 encoded: {test_str.encode('utf-8')}")
    print(f"Default encoding: {sys.stdout.encoding}")

    # Test special characters
    special_chars = "çöäüß@♀♂_●"
    print(f"Special chars: {special_chars}")

    # Your music dir content test
    try:
        import os
        print("Files in M:\\Converted:")
        if os.path.exists(r"M:\Converted"):
            files = os.listdir(r"M:\Converted")[:10]  # First 10 files
            for file in files:
                print(f"  {file}")
        else:
            print("  M:\\Converted directory not found")
    except Exception as e:
        print(f"Error: {e}")