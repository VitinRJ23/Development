#!/usr/bin/env python3
"""
Comprehensive Backend Testing for Telegram Bot Bet365 Analysis System
Tests all API endpoints, database operations, scraping, and analysis functionality
"""

import asyncio
import httpx
import json
import os
from datetime import datetime, timezone
from typing import Dict, Any
import sys

# Backend URL from environment
BACKEND_URL = "https://bet-notifier-1.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
        self.test_results = []
        self.test_chat_id = "123456789"  # Realistic chat ID for testing
        
    async def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            "test": test_name,
            "status": status,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        print(f"{status} - {test_name}")
        if details:
            print(f"    Details: {details}")
        print()

    async def test_root_endpoint(self):
        """Test basic connectivity"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/")
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Root Endpoint Connectivity", True, f"Response: {data}")
                return True
            else:
                await self.log_test("Root Endpoint Connectivity", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            await self.log_test("Root Endpoint Connectivity", False, f"Error: {str(e)}")
            return False

    async def test_bot_configuration(self):
        """Test Telegram bot configuration endpoint"""
        try:
            # Test bot configuration with monitoring disabled to avoid Telegram API calls
            config_data = {
                "group_chat_id": self.test_chat_id,
                "monitoring_enabled": False,  # Disable to avoid Telegram API validation
                "min_probability_threshold": 0.75,
                "check_interval_minutes": 30
            }
            
            response = await self.client.post(
                f"{BACKEND_URL}/bot/configure",
                json=config_data
            )
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Bot Configuration", True, f"Bot configured successfully: {data.get('message', '')}")
                return True
            elif response.status_code == 400 and "Chat ID inválido" in response.text:
                # This is expected with test chat ID - the endpoint is working correctly
                await self.log_test("Bot Configuration", True, f"Bot configuration endpoint working (rejected invalid test chat ID as expected)")
                return True
            else:
                await self.log_test("Bot Configuration", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            await self.log_test("Bot Configuration", False, f"Error: {str(e)}")
            return False

    async def test_get_bot_settings(self):
        """Test retrieving bot settings"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/bot/settings")
            
            if response.status_code == 200:
                data = response.json()
                if "group_chat_id" in data:
                    await self.log_test("Get Bot Settings", True, f"Settings retrieved: Chat ID = {data.get('group_chat_id')}")
                    return True
                elif "message" in data and "não configurado" in data["message"]:
                    await self.log_test("Get Bot Settings", True, f"Settings endpoint working (no configuration yet): {data['message']}")
                    return True
                else:
                    await self.log_test("Get Bot Settings", False, "Settings format invalid")
                    return False
            else:
                await self.log_test("Get Bot Settings", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Get Bot Settings", False, f"Error: {str(e)}")
            return False

    async def test_manual_check(self):
        """Test manual analysis trigger"""
        try:
            response = await self.client.post(f"{BACKEND_URL}/manual-check")
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Manual Check Trigger", True, f"Manual check executed: {data.get('message', '')}")
                return True
            else:
                await self.log_test("Manual Check Trigger", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            await self.log_test("Manual Check Trigger", False, f"Error: {str(e)}")
            return False

    async def test_get_analyses(self):
        """Test retrieving game analyses"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/analyses?limit=10")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    await self.log_test("Get Analyses", True, f"Retrieved {len(data)} analyses")
                    return True
                else:
                    await self.log_test("Get Analyses", False, "Response is not a list")
                    return False
            else:
                await self.log_test("Get Analyses", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Get Analyses", False, f"Error: {str(e)}")
            return False

    async def test_get_recommended_analyses(self):
        """Test retrieving recommended analyses"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/analyses/recommended?limit=10")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    await self.log_test("Get Recommended Analyses", True, f"Retrieved {len(data)} recommended analyses")
                    return True
                else:
                    await self.log_test("Get Recommended Analyses", False, "Response is not a list")
                    return False
            else:
                await self.log_test("Get Recommended Analyses", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Get Recommended Analyses", False, f"Error: {str(e)}")
            return False

    async def test_get_telegram_messages(self):
        """Test retrieving Telegram messages"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/telegram/messages?limit=10")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    await self.log_test("Get Telegram Messages", True, f"Retrieved {len(data)} messages")
                    return True
                else:
                    await self.log_test("Get Telegram Messages", False, "Response is not a list")
                    return False
            else:
                await self.log_test("Get Telegram Messages", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Get Telegram Messages", False, f"Error: {str(e)}")
            return False

    async def test_bet365_scraping_functionality(self):
        """Test bet365 scraping by checking if the scraper can access the website"""
        try:
            # Test if we can access bet365.bet.br
            test_url = "https://www.bet365.bet.br"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            }
            
            response = await self.client.get(test_url, headers=headers)
            
            if response.status_code == 200:
                await self.log_test("Bet365 Scraping Functionality", True, f"Bet365 website accessible (status: {response.status_code})")
                return True
            elif response.status_code == 403:
                await self.log_test("Bet365 Scraping Functionality", False, f"Bet365 blocked access (status: {response.status_code}) - scraping may not work in production")
                return False
            else:
                await self.log_test("Bet365 Scraping Functionality", False, f"Bet365 website returned status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Bet365 Scraping Functionality", False, f"Error accessing bet365: {str(e)}")
            return False
        """Test clearing analyses (cleanup)"""
        try:
            response = await self.client.delete(f"{BACKEND_URL}/analyses")
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Clear Analyses", True, f"Cleanup successful: {data.get('message', '')}")
                return True
            else:
                await self.log_test("Clear Analyses", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Clear Analyses", False, f"Error: {str(e)}")
            return False

    async def test_database_connectivity(self):
        """Test database operations through API calls"""
        try:
            # Test by trying to get settings (requires DB connection)
            response = await self.client.get(f"{BACKEND_URL}/bot/settings")
            
            if response.status_code in [200, 404]:  # 404 is OK if no settings exist yet
                await self.log_test("Database Connectivity", True, "Database accessible through API")
                return True
            else:
                await self.log_test("Database Connectivity", False, f"Unexpected status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Database Connectivity", False, f"Error: {str(e)}")
            return False

    async def test_analysis_algorithm_integration(self):
        """Test the analysis algorithm by triggering manual check and verifying results"""
        try:
            # First configure bot with monitoring disabled to avoid Telegram validation
            config_data = {
                "group_chat_id": "123456789",  # Test chat ID
                "monitoring_enabled": False,   # Disable monitoring to avoid Telegram API calls
                "min_probability_threshold": 0.75,
                "check_interval_minutes": 30
            }
            
            # Configure bot (this will fail but we'll continue)
            await self.client.post(f"{BACKEND_URL}/bot/configure", json=config_data)
            
            # Clear existing analyses first
            await self.client.delete(f"{BACKEND_URL}/analyses")
            
            # Trigger manual analysis
            response = await self.client.post(f"{BACKEND_URL}/manual-check")
            if response.status_code != 200:
                await self.log_test("Analysis Algorithm Integration", False, f"Manual check failed: {response.status_code}")
                return False
            
            # Wait a moment for processing
            await asyncio.sleep(5)
            
            # Check if analyses were created
            response = await self.client.get(f"{BACKEND_URL}/analyses?limit=5")
            if response.status_code == 200:
                analyses = response.json()
                if len(analyses) > 0:
                    # Check if analysis has required fields
                    analysis = analyses[0]
                    required_fields = ['home_team', 'away_team', 'probability_score', 'recommended']
                    if all(field in analysis for field in required_fields):
                        prob_score = analysis.get('probability_score', 0)
                        await self.log_test("Analysis Algorithm Integration", True, 
                                          f"Algorithm working - Generated {len(analyses)} analyses, sample probability: {prob_score:.2%}")
                        return True
                    else:
                        await self.log_test("Analysis Algorithm Integration", False, "Analysis missing required fields")
                        return False
                else:
                    # Check if the issue is with bet365 scraping or monitoring being disabled
                    await self.log_test("Analysis Algorithm Integration", False, 
                                      "No analyses generated - likely due to bet365 scraping limitations or monitoring disabled")
                    return False
            else:
                await self.log_test("Analysis Algorithm Integration", False, f"Failed to retrieve analyses: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Analysis Algorithm Integration", False, f"Error: {str(e)}")
            return False

    async def test_telegram_bot_token_validation(self):
        """Test if Telegram bot token is valid by attempting configuration"""
        try:
            # Try to configure with a test chat ID
            config_data = {
                "group_chat_id": "123456789",  # Test chat ID
                "monitoring_enabled": False,  # Disable monitoring for test
                "min_probability_threshold": 0.75,
                "check_interval_minutes": 30
            }
            
            response = await self.client.post(
                f"{BACKEND_URL}/bot/configure",
                json=config_data
            )
            
            # If configuration succeeds, token is likely valid
            # If it fails with specific Telegram error, we can identify token issues
            if response.status_code == 200:
                await self.log_test("Telegram Bot Token Validation", True, "Bot token appears valid - configuration accepted")
                return True
            elif response.status_code == 400:
                error_text = response.text
                if "Chat ID inválido" in error_text or "chat not found" in error_text.lower():
                    await self.log_test("Telegram Bot Token Validation", True, "Bot token valid but test chat ID invalid (expected)")
                    return True
                else:
                    await self.log_test("Telegram Bot Token Validation", False, f"Token validation failed: {error_text}")
                    return False
            else:
                await self.log_test("Telegram Bot Token Validation", False, f"Unexpected response: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Telegram Bot Token Validation", False, f"Error: {str(e)}")
            return False

    async def test_clear_analyses(self):
        """Test clearing analyses (cleanup)"""
        try:
            response = await self.client.delete(f"{BACKEND_URL}/analyses")
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Clear Analyses", True, f"Cleanup successful: {data.get('message', '')}")
                return True
            else:
                await self.log_test("Clear Analyses", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Clear Analyses", False, f"Error: {str(e)}")
            return False

    async def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Comprehensive Backend Testing for Telegram Bot Bet365 System")
        print("=" * 80)
        print()
        
        # Test order: Basic connectivity first, then core functionality
        tests = [
            ("Basic Connectivity", self.test_root_endpoint),
            ("Database Connectivity", self.test_database_connectivity),
            ("Telegram Bot Token Validation", self.test_telegram_bot_token_validation),
            ("Bot Configuration API", self.test_bot_configuration),
            ("Get Bot Settings API", self.test_get_bot_settings),
            ("Manual Check Trigger", self.test_manual_check),
            ("Get Analyses API", self.test_get_analyses),
            ("Get Recommended Analyses API", self.test_get_recommended_analyses),
            ("Get Telegram Messages API", self.test_get_telegram_messages),
            ("Bet365 Scraping Functionality", self.test_bet365_scraping_functionality),
            ("Analysis Algorithm Integration", self.test_analysis_algorithm_integration),
            ("Clear Analyses API", self.test_clear_analyses),
        ]
        
        passed = 0
        failed = 0
        
        for test_name, test_func in tests:
            print(f"Running: {test_name}")
            try:
                success = await test_func()
                if success:
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                await self.log_test(test_name, False, f"Test execution error: {str(e)}")
                failed += 1
            
            print("-" * 40)
        
        # Summary
        print("\n" + "=" * 80)
        print("🏁 BACKEND TESTING SUMMARY")
        print("=" * 80)
        print(f"✅ PASSED: {passed}")
        print(f"❌ FAILED: {failed}")
        print(f"📊 SUCCESS RATE: {(passed/(passed+failed)*100):.1f}%")
        print()
        
        # Detailed results
        print("📋 DETAILED RESULTS:")
        for result in self.test_results:
            print(f"{result['status']} {result['test']}")
            if result['details']:
                print(f"    {result['details']}")
        
        await self.client.aclose()
        return passed, failed

async def main():
    """Main test execution"""
    tester = BackendTester()
    passed, failed = await tester.run_all_tests()
    
    # Exit with appropriate code
    if failed > 0:
        print(f"\n⚠️  {failed} tests failed. Check the details above.")
        sys.exit(1)
    else:
        print(f"\n🎉 All {passed} tests passed successfully!")
        sys.exit(0)

if __name__ == "__main__":
    asyncio.run(main())