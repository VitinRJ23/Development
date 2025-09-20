import asyncio
import random
import json
from typing import List, Dict, Optional
from playwright.async_api import async_playwright, Browser, Page
import logging
from datetime import datetime
import re

# Tentar importar playwright_stealth com fallback
try:
    from playwright_stealth import stealth_async
    STEALTH_AVAILABLE = True
except ImportError:
    try:
        from playwright_stealth import StealthConfig
        STEALTH_AVAILABLE = True
    except ImportError:
        STEALTH_AVAILABLE = False
        print("⚠️ playwright_stealth não disponível - usando configuração manual")

logger = logging.getLogger(__name__)

class Bet365Scraper:
    """
    Scraper avançado do Bet365 com proteções anti-bot
    ⚠️ USO POR CONTA E RISCO - Pode violar termos de serviço
    """
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
    
    async def __aenter__(self):
        """Context manager entry"""
        await self.init_browser()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        await self.close()
    
    async def init_browser(self):
        """Inicializa o browser com configurações stealth"""
        try:
            playwright = await async_playwright().start()
            
            # Configurações stealth para bypass anti-bot
            self.browser = await playwright.chromium.launch(
                headless=True,  # True para produção, False para debug
                args=[
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-accelerated-2d-canvas',
                    '--no-first-run',
                    '--no-zygote',
                    '--single-process',
                    '--disable-gpu',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--ignore-certificate-errors',
                    '--ignore-ssl-errors',
                    '--allow-running-insecure-content'
                ]
            )
            
            # Context com user agent aleatório
            context = await self.browser.new_context(
                user_agent=random.choice(self.user_agents),
                viewport={'width': 1920, 'height': 1080},
                locale='pt-BR',
                timezone_id='America/Sao_Paulo'
            )
            
            self.page = await context.new_page()
            
            # Aplicar stealth plugins se disponível
            if STEALTH_AVAILABLE:
                try:
                    await stealth_async(self.page)
                    logger.info("🎭 Stealth plugins aplicados")
                except Exception as e:
                    logger.warning(f"Aviso: Stealth plugins falharam: {e}")
            else:
                logger.info("🎭 Stealth plugins não disponíveis - usando configuração manual")
            
            # Configurações adicionais para parecer humano
            await self.page.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                // Remover propriedades que indicam automação
                delete window.navigator.webdriver;
                
                // Simular plugins
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
            """)
            
            logger.info("🎭 Browser Bet365 inicializado com proteções stealth")
            
        except Exception as e:
            logger.error(f"Erro ao inicializar browser: {e}")
            raise
    
    async def close(self):
        """Fecha o browser"""
        if self.page:
            await self.page.close()
        if self.browser:
            await self.browser.close()
        logger.info("🎭 Browser Bet365 fechado")
    
    async def human_delay(self, min_ms: int = 500, max_ms: int = 2000):
        """Delay humano aleatório"""
        delay = random.uniform(min_ms/1000, max_ms/1000)
        await asyncio.sleep(delay)
    
    async def navigate_to_live_sports(self) -> bool:
        """Navega para a seção de esportes ao vivo"""
        try:
            logger.info("🌐 Navegando para Bet365...")
            
            # Carregar página principal
            await self.page.goto(
                'https://www.bet365.com', 
                wait_until='networkidle',
                timeout=30000
            )
            
            await self.human_delay(1000, 3000)
            
            # Procurar e clicar em "Ao Vivo" ou "Live"
            live_selectors = [
                'text="Ao Vivo"',
                'text="Live"',
                '[data-nav="Live"]',
                'a[href*="live"]',
                '.live-sport-button'
            ]
            
            for selector in live_selectors:
                try:
                    if await self.page.locator(selector).count() > 0:
                        await self.page.click(selector)
                        await self.human_delay(2000, 4000)
                        logger.info("✅ Navegou para seção ao vivo")
                        return True
                except:
                    continue
            
            # Se não encontrou, tentar URL direta
            await self.page.goto(
                'https://www.bet365.com/#/IP/', 
                wait_until='networkidle',
                timeout=30000
            )
            
            await self.human_delay(2000, 4000)
            logger.info("✅ Acessou seção ao vivo via URL direta")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao navegar para esportes ao vivo: {e}")
            return False
    
    async def extract_live_matches(self) -> List[Dict]:
        """Extrai jogos ao vivo da página"""
        matches = []
        
        try:
            # Aguardar carregamento do conteúdo
            await self.page.wait_for_timeout(5000)
            
            # Selectors possíveis para jogos ao vivo
            match_selectors = [
                '.ipo-InPlay_EventBlock',
                '.gl-Market',
                '.event-live',
                '[class*="live"]',
                '[class*="match"]'
            ]
            
            for selector in match_selectors:
                try:
                    elements = await self.page.locator(selector).all()
                    if elements:
                        logger.info(f"🎯 Encontrados {len(elements)} elementos com selector: {selector}")
                        
                        for element in elements:
                            match_data = await self.extract_match_data(element)
                            if match_data:
                                matches.append(match_data)
                        
                        if matches:
                            break
                            
                except Exception as e:
                    logger.debug(f"Selector {selector} falhou: {e}")
                    continue
            
            # Se não encontrou com selectors, tentar extrair de texto
            if not matches:
                matches = await self.extract_from_page_text()
            
            logger.info(f"🎯 Total de {len(matches)} jogos extraídos do Bet365")
            return matches
            
        except Exception as e:
            logger.error(f"Erro ao extrair jogos: {e}")
            return []
    
    async def extract_match_data(self, element) -> Optional[Dict]:
        """Extrai dados de um jogo específico"""
        try:
            # Tentar extrair texto do elemento
            text_content = await element.text_content()
            if not text_content:
                return None
            
            # Regex patterns para diferentes formatos
            patterns = [
                r'(.+?)\s+vs?\s+(.+?)\s+(\d+[:\-]\d+)',  # Team1 vs Team2 Score
                r'(.+?)\s+(\d+)\s*[:\-]\s*(\d+)\s+(.+?)',  # Team1 Score Team2
                r'(\d+[:\-]\d+)\s+(.+?)\s+vs?\s+(.+?)',   # Score Team1 vs Team2
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text_content, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    
                    # Identificar home/away teams e score
                    if len(groups) >= 3:
                        # Extrair informações básicas
                        home_team = groups[0].strip() if groups[0] else "Time Casa"
                        away_team = groups[1].strip() if groups[1] else "Time Fora"
                        
                        # Tentar extrair placar
                        score_text = ""
                        for group in groups:
                            if re.match(r'\d+[:\-]\d+', str(group)):
                                score_text = group
                                break
                        
                        if score_text:
                            score_parts = re.split(r'[:\-]', score_text)
                            home_score = int(score_parts[0]) if score_parts[0].isdigit() else 0
                            away_score = int(score_parts[1]) if len(score_parts) > 1 and score_parts[1].isdigit() else 0
                        else:
                            home_score = away_score = 0
                        
                        return {
                            'home_team': home_team,
                            'away_team': away_team,
                            'league': 'Bet365 Live',
                            'current_score_home': home_score,
                            'current_score_away': away_score,
                            'current_minute': 0,  # Bet365 pode não mostrar minuto exato
                            'half': '1st',  # Assumir 1º tempo por padrão
                            'is_eligible': True,
                            'fixture_id': f"bet365_{hash(text_content)}",
                            'live_data_source': 'bet365-scraper',
                            'country': 'Internacional',
                            'season': '2024/25',
                            'round': 'Ao Vivo'
                        }
            
            return None
            
        except Exception as e:
            logger.debug(f"Erro ao extrair dados do match: {e}")
            return None
    
    async def extract_from_page_text(self) -> List[Dict]:
        """Fallback: extrair jogos do texto completo da página"""
        try:
            page_text = await self.page.content()
            
            # Patterns mais agressivos para capturar jogos
            patterns = [
                r'(\w+(?:\s+\w+)*)\s+(\d+)\s*[:\-]\s*(\d+)\s+(\w+(?:\s+\w+)*)',
                r'(\w+(?:\s+\w+)*)\s+vs?\s+(\w+(?:\s+\w+)*)\s+(\d+[:\-]\d+)',
            ]
            
            matches = []
            for pattern in patterns:
                found_matches = re.findall(pattern, page_text, re.IGNORECASE)
                for match_groups in found_matches[:10]:  # Limitar a 10 por pattern
                    if len(match_groups) >= 3:
                        match_data = {
                            'home_team': match_groups[0].strip(),
                            'away_team': match_groups[-1].strip(),
                            'league': 'Bet365 Live',
                            'current_score_home': 0,
                            'current_score_away': 0,
                            'current_minute': 0,
                            'half': '1st',
                            'is_eligible': True,
                            'fixture_id': f"bet365_text_{hash(''.join(match_groups))}",
                            'live_data_source': 'bet365-scraper',
                            'country': 'Internacional',
                            'season': '2024/25',
                            'round': 'Ao Vivo'
                        }
                        matches.append(match_data)
            
            return matches[:20]  # Máximo 20 jogos
            
        except Exception as e:
            logger.error(f"Erro ao extrair do texto da página: {e}")
            return []
    
    async def get_live_matches(self) -> List[Dict]:
        """Método principal para obter jogos ao vivo"""
        try:
            logger.info("🎯 Iniciando scraping do Bet365...")
            
            # Navegar para seção ao vivo
            if not await self.navigate_to_live_sports():
                logger.error("Falha ao navegar para esportes ao vivo")
                return []
            
            # Extrair jogos
            matches = await self.extract_live_matches()
            
            logger.info(f"🎯 Bet365 Scraper: {len(matches)} jogos extraídos")
            return matches
            
        except Exception as e:
            logger.error(f"Erro no scraping do Bet365: {e}")
            return []

# Função utilitária para teste
async def test_bet365_scraper():
    """Função de teste do scraper"""
    async with Bet365Scraper() as scraper:
        matches = await scraper.get_live_matches()
        print(f"Encontrados {len(matches)} jogos:")
        for match in matches:
            print(f"- {match['home_team']} vs {match['away_team']}")
        return matches

if __name__ == "__main__":
    # Teste do scraper
    asyncio.run(test_bet365_scraper())