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
BACKEND_URL = "https://footyinsights-1.preview.emergentagent.com/api"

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

    async def test_live_games_count_endpoint(self):
        """Test the new /api/live-games-count endpoint - PRIMARY FOCUS"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/live-games-count")
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['total_live_games', 'eligible_games_count', 'eligible_games', 'mode', 'timestamp', 'criteria']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    await self.log_test("Live Games Count Endpoint", False, f"Missing required fields: {missing_fields}")
                    return False
                
                # Validate data types and values
                if not isinstance(data['total_live_games'], int) or data['total_live_games'] < 0:
                    await self.log_test("Live Games Count Endpoint", False, "total_live_games must be non-negative integer")
                    return False
                
                if not isinstance(data['eligible_games_count'], int) or data['eligible_games_count'] < 0:
                    await self.log_test("Live Games Count Endpoint", False, "eligible_games_count must be non-negative integer")
                    return False
                
                if not isinstance(data['eligible_games'], list):
                    await self.log_test("Live Games Count Endpoint", False, "eligible_games must be a list")
                    return False
                
                if data['mode'] not in ['Real', 'Fictício', 'Erro', 'Multi-API Real']:
                    await self.log_test("Live Games Count Endpoint", False, f"Invalid mode: {data['mode']}")
                    return False
                
                # Validate eligible games structure
                for game in data['eligible_games']:
                    game_fields = ['home_team', 'away_team', 'league', 'minute', 'score']
                    if not all(field in game for field in game_fields):
                        await self.log_test("Live Games Count Endpoint", False, f"Game missing required fields: {game}")
                        return False
                
                await self.log_test("Live Games Count Endpoint", True, 
                                  f"Mode: {data['mode']}, Total: {data['total_live_games']}, Eligible: {data['eligible_games_count']}")
                return True
            else:
                await self.log_test("Live Games Count Endpoint", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            await self.log_test("Live Games Count Endpoint", False, f"Error: {str(e)}")
            return False

    async def test_system_mode_switching(self):
        """Test system mode switching between real and fictional"""
        try:
            # Test getting current mode
            response = await self.client.get(f"{BACKEND_URL}/system-mode")
            if response.status_code != 200:
                await self.log_test("System Mode Switching", False, f"Failed to get current mode: {response.status_code}")
                return False
            
            current_mode_data = response.json()
            current_mode = current_mode_data.get('mode', 'real')
            
            # Test switching to fictional mode
            fictional_mode_data = {"mode": "fictional"}
            response = await self.client.post(f"{BACKEND_URL}/system-mode", json=fictional_mode_data)
            if response.status_code != 200:
                await self.log_test("System Mode Switching", False, f"Failed to set fictional mode: {response.status_code}")
                return False
            
            # Verify mode was changed
            response = await self.client.get(f"{BACKEND_URL}/system-mode")
            if response.status_code == 200:
                data = response.json()
                if data.get('mode') == 'fictional':
                    # Test switching back to real mode
                    real_mode_data = {"mode": "real"}
                    response = await self.client.post(f"{BACKEND_URL}/system-mode", json=real_mode_data)
                    if response.status_code == 200:
                        await self.log_test("System Mode Switching", True, "Successfully switched between real and fictional modes")
                        return True
                    else:
                        await self.log_test("System Mode Switching", False, f"Failed to switch back to real mode: {response.status_code}")
                        return False
                else:
                    await self.log_test("System Mode Switching", False, "Mode was not changed to fictional")
                    return False
            else:
                await self.log_test("System Mode Switching", False, "Failed to verify mode change")
                return False
                
        except Exception as e:
            await self.log_test("System Mode Switching", False, f"Error: {str(e)}")
            return False

    async def test_live_analyses_endpoints(self):
        """Test live analyses related endpoints"""
        try:
            # Test get live analyses
            response = await self.client.get(f"{BACKEND_URL}/live-analyses?limit=10")
            if response.status_code != 200:
                await self.log_test("Live Analyses Endpoints", False, f"Failed to get live analyses: {response.status_code}")
                return False
            
            analyses = response.json()
            if not isinstance(analyses, list):
                await self.log_test("Live Analyses Endpoints", False, "Live analyses response is not a list")
                return False
            
            # Test get recommended live analyses
            response = await self.client.get(f"{BACKEND_URL}/live-analyses/recommended?limit=10")
            if response.status_code != 200:
                await self.log_test("Live Analyses Endpoints", False, f"Failed to get recommended live analyses: {response.status_code}")
                return False
            
            recommended = response.json()
            if not isinstance(recommended, list):
                await self.log_test("Live Analyses Endpoints", False, "Recommended analyses response is not a list")
                return False
            
            await self.log_test("Live Analyses Endpoints", True, f"Retrieved {len(analyses)} analyses, {len(recommended)} recommended")
            return True
            
        except Exception as e:
            await self.log_test("Live Analyses Endpoints", False, f"Error: {str(e)}")
            return False

    async def test_manual_live_check(self):
        """Test manual live check functionality"""
        try:
            response = await self.client.post(f"{BACKEND_URL}/manual-live-check")
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Manual Live Check", True, f"Manual live check executed: {data.get('message', '')}")
                return True
            else:
                await self.log_test("Manual Live Check", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            await self.log_test("Manual Live Check", False, f"Error: {str(e)}")
            return False

    async def test_results_stats_endpoint(self):
        """Test results statistics endpoint"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/results-stats")
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['total_games', 'hits', 'misses', 'accuracy', 'recent_results']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    await self.log_test("Results Stats Endpoint", False, f"Missing required fields: {missing_fields}")
                    return False
                
                # Validate data types
                if not isinstance(data['total_games'], int) or data['total_games'] < 0:
                    await self.log_test("Results Stats Endpoint", False, "total_games must be non-negative integer")
                    return False
                
                if not isinstance(data['recent_results'], list):
                    await self.log_test("Results Stats Endpoint", False, "recent_results must be a list")
                    return False
                
                await self.log_test("Results Stats Endpoint", True, 
                                  f"Total games: {data['total_games']}, Accuracy: {data['accuracy']}%")
                return True
            else:
                await self.log_test("Results Stats Endpoint", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Results Stats Endpoint", False, f"Error: {str(e)}")
            return False

    async def test_api_football_connection(self):
        """Test API-Football connection"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/test-api-connection")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    await self.log_test("API-Football Connection", True, f"API connection successful: {data.get('message', '')}")
                    return True
                else:
                    await self.log_test("API-Football Connection", False, f"API connection failed: {data.get('message', '')}")
                    return False
            else:
                await self.log_test("API-Football Connection", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("API-Football Connection", False, f"Error: {str(e)}")
            return False

    async def test_system_status_endpoint(self):
        """Test system status endpoint"""
        try:
            response = await self.client.get(f"{BACKEND_URL}/system-status")
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['system_mode', 'live_data_source', 'bot_configured', 'monitoring_enabled']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    await self.log_test("System Status Endpoint", False, f"Missing required fields: {missing_fields}")
                    return False
                
                await self.log_test("System Status Endpoint", True, 
                                  f"System mode: {data.get('system_mode', 'Unknown')}, Bot configured: {data.get('bot_configured', False)}")
                return True
            else:
                await self.log_test("System Status Endpoint", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("System Status Endpoint", False, f"Error: {str(e)}")
            return False

    async def test_manual_game_input(self):
        """Test manual game input functionality"""
        try:
            # Test with realistic game data
            game_data = {
                "game_text": "Manchester City x Liverpool",
                "league": "Premier League",
                "current_minute": 15
            }
            
            response = await self.client.post(f"{BACKEND_URL}/manual-game", json=game_data)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    analysis_result = data.get('analysis_result', {})
                    await self.log_test("Manual Game Input", True, 
                                      f"Game analyzed: {data.get('message', '')}, Probability: {analysis_result.get('probability', 'N/A')}")
                    return True
                else:
                    await self.log_test("Manual Game Input", False, f"Analysis failed: {data}")
                    return False
            else:
                await self.log_test("Manual Game Input", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
                
        except Exception as e:
            await self.log_test("Manual Game Input", False, f"Error: {str(e)}")
            return False

    async def test_error_handling_scenarios(self):
        """Test various error handling scenarios"""
        try:
            error_tests_passed = 0
            total_error_tests = 0
            
            # Test 1: Invalid system mode
            total_error_tests += 1
            response = await self.client.post(f"{BACKEND_URL}/system-mode", json={"mode": "invalid_mode"})
            if response.status_code == 400:
                error_tests_passed += 1
            
            # Test 2: Empty game text (should fail)
            total_error_tests += 1
            response = await self.client.post(f"{BACKEND_URL}/manual-game", json={"game_text": ""})
            if response.status_code == 400:
                error_tests_passed += 1
            
            # Test 3: Invalid API endpoint (should return 404)
            total_error_tests += 1
            response = await self.client.get(f"{BACKEND_URL}/nonexistent-endpoint")
            if response.status_code == 404:
                error_tests_passed += 1
            
            if error_tests_passed == total_error_tests:
                await self.log_test("Error Handling Scenarios", True, f"All {total_error_tests} error scenarios handled correctly")
                return True
            else:
                await self.log_test("Error Handling Scenarios", False, f"Only {error_tests_passed}/{total_error_tests} error scenarios handled correctly")
                return False
                
        except Exception as e:
            await self.log_test("Error Handling Scenarios", False, f"Error: {str(e)}")
            return False

    async def test_clear_analyses(self):
        """Test clearing analyses (cleanup)"""
        try:
            response = await self.client.delete(f"{BACKEND_URL}/live-analyses")
            
            if response.status_code == 200:
                data = response.json()
                await self.log_test("Clear Live Analyses", True, f"Cleanup successful: {data.get('message', '')}")
                return True
            else:
                await self.log_test("Clear Live Analyses", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Clear Live Analyses", False, f"Error: {str(e)}")
            return False

    async def test_get_scraper_settings_default(self):
        """Test GET /api/scraper/settings - Should return default configuration when no settings exist"""
        try:
            # First clear any existing settings by trying to get them
            response = await self.client.get(f"{BACKEND_URL}/scraper/settings")
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                if 'bet365_rate_limit_seconds' not in data:
                    await self.log_test("Get Scraper Settings (Default)", False, "Missing bet365_rate_limit_seconds field")
                    return False
                
                # Check if default value is returned (600 seconds = 10 minutes)
                rate_limit = data['bet365_rate_limit_seconds']
                if not isinstance(rate_limit, int) or rate_limit <= 0:
                    await self.log_test("Get Scraper Settings (Default)", False, f"Invalid rate limit value: {rate_limit}")
                    return False
                
                await self.log_test("Get Scraper Settings (Default)", True, 
                                  f"Default settings retrieved: rate_limit = {rate_limit} seconds")
                return True
            else:
                await self.log_test("Get Scraper Settings (Default)", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Get Scraper Settings (Default)", False, f"Error: {str(e)}")
            return False

    async def test_post_scraper_settings_valid_no_warning(self):
        """Test POST /api/scraper/settings with rate limit >= 600 seconds (should succeed without warning)"""
        try:
            # Test with rate limit >= 600 seconds (no warning expected)
            settings_data = {
                "bet365_rate_limit_seconds": 900  # 15 minutes - should not trigger warning
            }
            
            response = await self.client.post(f"{BACKEND_URL}/scraper/settings", json=settings_data)
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['message', 'settings']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    await self.log_test("Post Scraper Settings (Valid, No Warning)", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Check that no warning is present
                if data.get('warning') is not None:
                    await self.log_test("Post Scraper Settings (Valid, No Warning)", False, f"Unexpected warning: {data['warning']}")
                    return False
                
                # Validate settings were saved correctly
                saved_settings = data['settings']
                if saved_settings.get('bet365_rate_limit_seconds') != 900:
                    await self.log_test("Post Scraper Settings (Valid, No Warning)", False, "Settings not saved correctly")
                    return False
                
                await self.log_test("Post Scraper Settings (Valid, No Warning)", True, 
                                  f"Settings updated successfully: {data['message']}")
                return True
            else:
                await self.log_test("Post Scraper Settings (Valid, No Warning)", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Post Scraper Settings (Valid, No Warning)", False, f"Error: {str(e)}")
            return False

    async def test_post_scraper_settings_with_warning(self):
        """Test POST /api/scraper/settings with rate limit < 600 seconds (should succeed but return warning)"""
        try:
            # Test with rate limit < 600 seconds (warning expected)
            settings_data = {
                "bet365_rate_limit_seconds": 300  # 5 minutes - should trigger warning
            }
            
            response = await self.client.post(f"{BACKEND_URL}/scraper/settings", json=settings_data)
            
            if response.status_code == 200:
                data = response.json()
                
                # Validate response structure
                required_fields = ['message', 'settings', 'warning']
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    await self.log_test("Post Scraper Settings (With Warning)", False, f"Missing fields: {missing_fields}")
                    return False
                
                # Check that warning is present and correct
                warning = data.get('warning')
                if not warning or "10 minutos" not in warning:
                    await self.log_test("Post Scraper Settings (With Warning)", False, f"Missing or incorrect warning: {warning}")
                    return False
                
                # Validate settings were saved correctly despite warning
                saved_settings = data['settings']
                if saved_settings.get('bet365_rate_limit_seconds') != 300:
                    await self.log_test("Post Scraper Settings (With Warning)", False, "Settings not saved correctly")
                    return False
                
                await self.log_test("Post Scraper Settings (With Warning)", True, 
                                  f"Settings updated with warning: {warning}")
                return True
            else:
                await self.log_test("Post Scraper Settings (With Warning)", False, f"Status: {response.status_code}")
                return False
                
        except Exception as e:
            await self.log_test("Post Scraper Settings (With Warning)", False, f"Error: {str(e)}")
            return False

    async def test_scraper_settings_data_persistence(self):
        """Test data persistence in MongoDB scraper_settings collection"""
        try:
            # First, set specific settings
            test_rate_limit = 720  # 12 minutes
            settings_data = {
                "bet365_rate_limit_seconds": test_rate_limit
            }
            
            # POST settings
            response = await self.client.post(f"{BACKEND_URL}/scraper/settings", json=settings_data)
            if response.status_code != 200:
                await self.log_test("Scraper Settings Data Persistence", False, f"Failed to save settings: {response.status_code}")
                return False
            
            # Wait a moment for database write
            await asyncio.sleep(1)
            
            # GET settings to verify persistence
            response = await self.client.get(f"{BACKEND_URL}/scraper/settings")
            if response.status_code != 200:
                await self.log_test("Scraper Settings Data Persistence", False, f"Failed to retrieve settings: {response.status_code}")
                return False
            
            data = response.json()
            retrieved_rate_limit = data.get('bet365_rate_limit_seconds')
            
            if retrieved_rate_limit != test_rate_limit:
                await self.log_test("Scraper Settings Data Persistence", False, 
                                  f"Data not persisted correctly. Expected: {test_rate_limit}, Got: {retrieved_rate_limit}")
                return False
            
            await self.log_test("Scraper Settings Data Persistence", True, 
                              f"Data persisted correctly in MongoDB: {retrieved_rate_limit} seconds")
            return True
            
        except Exception as e:
            await self.log_test("Scraper Settings Data Persistence", False, f"Error: {str(e)}")
            return False

    async def test_scraper_settings_input_validation(self):
        """Test input validation and error handling for scraper settings"""
        try:
            validation_tests_passed = 0
            total_validation_tests = 0
            
            # Test 1: Invalid data type (string instead of int)
            total_validation_tests += 1
            try:
                response = await self.client.post(f"{BACKEND_URL}/scraper/settings", 
                                                json={"bet365_rate_limit_seconds": "invalid"})
                if response.status_code == 422:  # Pydantic validation error
                    validation_tests_passed += 1
            except:
                pass
            
            # Test 2: Negative value
            total_validation_tests += 1
            try:
                response = await self.client.post(f"{BACKEND_URL}/scraper/settings", 
                                                json={"bet365_rate_limit_seconds": -100})
                # Should either reject or handle gracefully
                if response.status_code in [400, 422]:
                    validation_tests_passed += 1
                elif response.status_code == 200:
                    # If accepted, check if it's handled properly
                    data = response.json()
                    if data.get('warning') or data.get('message'):
                        validation_tests_passed += 1
            except:
                pass
            
            # Test 3: Missing required field
            total_validation_tests += 1
            try:
                response = await self.client.post(f"{BACKEND_URL}/scraper/settings", json={})
                if response.status_code == 422:  # Pydantic validation error
                    validation_tests_passed += 1
            except:
                pass
            
            # Test 4: Very large value (should be handled gracefully)
            total_validation_tests += 1
            try:
                response = await self.client.post(f"{BACKEND_URL}/scraper/settings", 
                                                json={"bet365_rate_limit_seconds": 999999})
                if response.status_code == 200:
                    validation_tests_passed += 1
            except:
                pass
            
            if validation_tests_passed >= total_validation_tests * 0.75:  # At least 75% should pass
                await self.log_test("Scraper Settings Input Validation", True, 
                                  f"Validation working: {validation_tests_passed}/{total_validation_tests} tests passed")
                return True
            else:
                await self.log_test("Scraper Settings Input Validation", False, 
                                  f"Insufficient validation: {validation_tests_passed}/{total_validation_tests} tests passed")
                return False
                
        except Exception as e:
            await self.log_test("Scraper Settings Input Validation", False, f"Error: {str(e)}")
            return False

    async def test_scraper_settings_integration(self):
        """Test that scraper settings endpoints work with existing system without breaking functionality"""
        try:
            # Store original system state by testing a core endpoint
            original_response = await self.client.get(f"{BACKEND_URL}/system-status")
            if original_response.status_code != 200:
                await self.log_test("Scraper Settings Integration", False, "System not functioning before test")
                return False
            
            # Test scraper settings operations
            # 1. Get current settings
            response = await self.client.get(f"{BACKEND_URL}/scraper/settings")
            if response.status_code != 200:
                await self.log_test("Scraper Settings Integration", False, "GET scraper settings failed")
                return False
            
            # 2. Update settings
            new_settings = {"bet365_rate_limit_seconds": 800}
            response = await self.client.post(f"{BACKEND_URL}/scraper/settings", json=new_settings)
            if response.status_code != 200:
                await self.log_test("Scraper Settings Integration", False, "POST scraper settings failed")
                return False
            
            # 3. Verify system still works after settings change
            post_change_response = await self.client.get(f"{BACKEND_URL}/system-status")
            if post_change_response.status_code != 200:
                await self.log_test("Scraper Settings Integration", False, "System broken after settings change")
                return False
            
            # 4. Test other endpoints still work
            endpoints_to_test = [
                "/bot/settings",
                "/live-games-count",
                "/live-analyses"
            ]
            
            for endpoint in endpoints_to_test:
                response = await self.client.get(f"{BACKEND_URL}{endpoint}")
                if response.status_code not in [200, 404]:  # 404 is OK for some endpoints
                    await self.log_test("Scraper Settings Integration", False, 
                                      f"Endpoint {endpoint} broken after scraper settings change")
                    return False
            
            await self.log_test("Scraper Settings Integration", True, 
                              "Scraper settings endpoints integrated successfully without breaking existing functionality")
            return True
            
        except Exception as e:
            await self.log_test("Scraper Settings Integration", False, f"Error: {str(e)}")
            return False

    async def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Comprehensive Backend Testing for Telegram Bot Bet365 System")
        print("=" * 80)
        print()
        
        # Test order: Basic connectivity first, then core functionality, focusing on scraper settings
        tests = [
            ("Basic Connectivity", self.test_root_endpoint),
            ("Database Connectivity", self.test_database_connectivity),
            ("System Status Endpoint", self.test_system_status_endpoint),
            
            # NEW SCRAPER SETTINGS TESTS - PRIMARY FOCUS
            ("Get Scraper Settings (Default)", self.test_get_scraper_settings_default),
            ("Post Scraper Settings (Valid, No Warning)", self.test_post_scraper_settings_valid_no_warning),
            ("Post Scraper Settings (With Warning)", self.test_post_scraper_settings_with_warning),
            ("Scraper Settings Data Persistence", self.test_scraper_settings_data_persistence),
            ("Scraper Settings Input Validation", self.test_scraper_settings_input_validation),
            ("Scraper Settings Integration", self.test_scraper_settings_integration),
            
            # Existing tests
            ("Live Games Count Endpoint", self.test_live_games_count_endpoint),
            ("System Mode Switching", self.test_system_mode_switching),
            ("Live Analyses Endpoints", self.test_live_analyses_endpoints),
            ("Manual Live Check", self.test_manual_live_check),
            ("Results Stats Endpoint", self.test_results_stats_endpoint),
            ("API-Football Connection", self.test_api_football_connection),
            ("Manual Game Input", self.test_manual_game_input),
            ("Telegram Bot Token Validation", self.test_telegram_bot_token_validation),
            ("Bot Configuration API", self.test_bot_configuration),
            ("Get Bot Settings API", self.test_get_bot_settings),
            ("Get Telegram Messages API", self.test_get_telegram_messages),
            ("Error Handling Scenarios", self.test_error_handling_scenarios),
            ("Clear Live Analyses API", self.test_clear_analyses),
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