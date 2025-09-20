#!/usr/bin/env python3
"""
Simplified Backend Testing focusing on core functionality
"""

import asyncio
import httpx
import json
from datetime import datetime

BACKEND_URL = "https://footyinsights-1.preview.emergentagent.com/api"

async def test_core_functionality():
    """Test core backend functionality"""
    client = httpx.AsyncClient(timeout=30.0)
    
    print("🚀 Testing Core Backend Functionality")
    print("=" * 50)
    
    # Test 1: Basic connectivity
    try:
        response = await client.get(f"{BACKEND_URL}/")
        if response.status_code == 200:
            print("✅ Backend server is running")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Backend connectivity failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Backend connectivity error: {e}")
    
    print()
    
    # Test 2: Manual check endpoint
    try:
        response = await client.post(f"{BACKEND_URL}/manual-check")
        if response.status_code == 200:
            print("✅ Manual check endpoint working")
            print(f"   Response: {response.json()}")
        else:
            print(f"❌ Manual check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Manual check error: {e}")
    
    print()
    
    # Test 3: Analyses endpoint
    try:
        response = await client.get(f"{BACKEND_URL}/analyses?limit=5")
        if response.status_code == 200:
            analyses = response.json()
            print(f"✅ Analyses endpoint working - {len(analyses)} analyses found")
        else:
            print(f"❌ Analyses endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Analyses endpoint error: {e}")
    
    print()
    
    # Test 4: Recommended analyses endpoint
    try:
        response = await client.get(f"{BACKEND_URL}/analyses/recommended?limit=5")
        if response.status_code == 200:
            analyses = response.json()
            print(f"✅ Recommended analyses endpoint working - {len(analyses)} recommended analyses")
        else:
            print(f"❌ Recommended analyses endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Recommended analyses endpoint error: {e}")
    
    print()
    
    # Test 5: Telegram messages endpoint
    try:
        response = await client.get(f"{BACKEND_URL}/telegram/messages?limit=5")
        if response.status_code == 200:
            messages = response.json()
            print(f"✅ Telegram messages endpoint working - {len(messages)} messages found")
        else:
            print(f"❌ Telegram messages endpoint failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Telegram messages endpoint error: {e}")
    
    print()
    
    # Test 6: Clear analyses (cleanup)
    try:
        response = await client.delete(f"{BACKEND_URL}/analyses")
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Clear analyses endpoint working")
            print(f"   {result.get('message', 'Cleanup completed')}")
        else:
            print(f"❌ Clear analyses failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Clear analyses error: {e}")
    
    await client.aclose()
    
    print("\n" + "=" * 50)
    print("🏁 Core functionality testing completed")

if __name__ == "__main__":
    asyncio.run(test_core_functionality())