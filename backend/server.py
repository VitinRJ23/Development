from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import httpx
import asyncio
from bs4 import BeautifulSoup
import json
import re
from telegram import Bot
import telegram
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Telegram Bot Setup
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_TOKEN')
bot = Bot(token=TELEGRAM_TOKEN) if TELEGRAM_TOKEN else None

# Global scheduler
scheduler = AsyncIOScheduler()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Models
class GameAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    home_team: str
    away_team: str
    league: str
    match_time: datetime
    bet365_url: str
    home_goals_first_half_avg: float
    away_goals_first_half_avg: float
    head_to_head_first_half_goals: float
    home_form_goals: float
    away_form_goals: float
    probability_score: float
    recommended: bool
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notified: bool = False

class GameAnalysisCreate(BaseModel):
    home_team: str
    away_team: str
    league: str
    match_time: datetime
    bet365_url: str

class TelegramMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    chat_id: str
    message: str
    sent_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "sent"

class BotSettings(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    group_chat_id: str
    monitoring_enabled: bool = True
    min_probability_threshold: float = 0.75
    check_interval_minutes: int = 30
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Scraping and Analysis Functions
class Bet365Scraper:
    def __init__(self):
        self.base_url = "https://www.bet365.bet.br"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'pt-BR,pt;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }

    async def get_football_matches(self):
        """Busca jogos de futebol disponíveis no bet365"""
        try:
            # Para demonstração, vamos usar dados simulados já que bet365 tem proteções anti-bot
            # Em produção, isso seria substituído por scraping real ou API oficial
            sample_matches = [
                {
                    'home_team': 'Flamengo',
                    'away_team': 'Palmeiras',
                    'league': 'Campeonato Brasileiro',
                    'match_time': datetime.now(timezone.utc).replace(hour=20, minute=0),
                    'bet365_url': 'https://www.bet365.bet.br/match/flamengo-vs-palmeiras'
                },
                {
                    'home_team': 'São Paulo',
                    'away_team': 'Santos',
                    'league': 'Campeonato Brasileiro',
                    'match_time': datetime.now(timezone.utc).replace(hour=18, minute=30),
                    'bet365_url': 'https://www.bet365.bet.br/match/sao-paulo-vs-santos'
                },
                {
                    'home_team': 'Internacional',
                    'away_team': 'Grêmio',
                    'league': 'Campeonato Brasileiro',
                    'match_time': datetime.now(timezone.utc).replace(hour=16, minute=0),
                    'bet365_url': 'https://www.bet365.bet.br/match/internacional-vs-gremio'
                },
                {
                    'home_team': 'Corinthians',
                    'away_team': 'Vasco',
                    'league': 'Campeonato Brasileiro',
                    'match_time': datetime.now(timezone.utc).replace(hour=21, minute=30),
                    'bet365_url': 'https://www.bet365.bet.br/match/corinthians-vs-vasco'
                },
                {
                    'home_team': 'Atlético-MG',
                    'away_team': 'Botafogo',
                    'league': 'Campeonato Brasileiro',
                    'match_time': datetime.now(timezone.utc).replace(hour=19, minute=0),
                    'bet365_url': 'https://www.bet365.bet.br/match/atletico-mg-vs-botafogo'
                }
            ]
            
            logger.info(f"Retornando {len(sample_matches)} jogos simulados para demonstração")
            return sample_matches
            
            # Código original de scraping (comentado para demonstração)
            """
            async with httpx.AsyncClient(headers=self.headers, timeout=30.0) as client:
                # URL da seção de futebol do bet365 Brasil
                url = f"{self.base_url}/sport/football"
                response = await client.get(url)
                
                if response.status_code != 200:
                    logger.error(f"Erro ao acessar bet365: {response.status_code}")
                    return []

                soup = BeautifulSoup(response.text, 'html.parser')
                matches = []
                
                # Parse básico - isso precisa ser ajustado baseado na estrutura real do bet365
                match_elements = soup.find_all('div', class_='match') or soup.find_all('div', attrs={'data-match': True})
                
                for match_el in match_elements[:10]:  # Limitar a 10 jogos por consulta
                    try:
                        # Extrair informações básicas do jogo
                        teams = self.extract_teams(match_el)
                        if not teams:
                            continue
                            
                        match_time = self.extract_match_time(match_el)
                        league = self.extract_league(match_el)
                        
                        match_data = {
                            'home_team': teams['home'],
                            'away_team': teams['away'],
                            'league': league or 'Unknown League',
                            'match_time': match_time,
                            'bet365_url': f"{self.base_url}/match/{teams['home']}-vs-{teams['away']}"
                        }
                        matches.append(match_data)
                        
                    except Exception as e:
                        logger.error(f"Erro ao processar jogo individual: {e}")
                        continue
                
                logger.info(f"Encontrados {len(matches)} jogos no bet365")
                return matches
            """
                
        except Exception as e:
            logger.error(f"Erro ao buscar jogos do bet365: {e}")
            return []

    def extract_teams(self, match_element):
        """Extrai os nomes dos times do elemento HTML"""
        try:
            # Tentativas diferentes de encontrar os nomes dos times
            team_selectors = [
                '.team-name',
                '.match-team',
                '[data-team]',
                '.competitor',
                'span[class*="team"]'
            ]
            
            teams = []
            for selector in team_selectors:
                team_elements = match_element.select(selector)
                if len(team_elements) >= 2:
                    teams = [el.get_text(strip=True) for el in team_elements[:2]]
                    break
            
            if len(teams) >= 2:
                return {'home': teams[0], 'away': teams[1]}
            
            # Fallback: buscar por qualquer texto que pareça nome de time
            text = match_element.get_text()
            if ' vs ' in text or ' x ' in text:
                separator = ' vs ' if ' vs ' in text else ' x '
                parts = text.split(separator)
                if len(parts) >= 2:
                    return {'home': parts[0].strip(), 'away': parts[1].strip()}
            
            return None
            
        except Exception as e:
            logger.error(f"Erro ao extrair times: {e}")
            return None

    def extract_match_time(self, match_element):
        """Extrai o horário do jogo"""
        try:
            # Buscar por elementos com tempo
            time_selectors = [
                '.match-time',
                '.kick-off',
                '[data-time]',
                'time',
                '.date-time'
            ]
            
            for selector in time_selectors:
                time_el = match_element.select_one(selector)
                if time_el:
                    time_text = time_el.get_text(strip=True)
                    # Parse do tempo (isso precisa ser ajustado baseado no formato real)
                    if ':' in time_text:
                        return datetime.now(timezone.utc).replace(hour=int(time_text.split(':')[0]), minute=int(time_text.split(':')[1]))
            
            # Fallback: jogo nas próximas 2 horas
            return datetime.now(timezone.utc).replace(hour=datetime.now().hour + 2)
            
        except Exception as e:
            logger.error(f"Erro ao extrair horário: {e}")
            return datetime.now(timezone.utc)

    def extract_league(self, match_element):
        """Extrai o nome da liga"""
        try:
            league_selectors = [
                '.league-name',
                '.competition',
                '[data-competition]',
                '.tournament'
            ]
            
            for selector in league_selectors:
                league_el = match_element.select_one(selector)
                if league_el:
                    return league_el.get_text(strip=True)
            
            return "Liga Desconhecida"
            
        except Exception as e:
            logger.error(f"Erro ao extrair liga: {e}")
            return "Liga Desconhecida"

class FootballAnalyzer:
    def __init__(self):
        # Base de dados simulada para histórico de times
        # Em produção, isso viria de uma API de estatísticas ou banco de dados real
        self.team_stats = {}
        
    async def analyze_match(self, match_data: dict, min_threshold: float = 0.75) -> GameAnalysis:
        """Analisa um jogo e retorna a análise completa"""
        
        home_team = match_data['home_team']
        away_team = match_data['away_team']
        
        # Obter estatísticas dos times
        home_stats = await self.get_team_stats(home_team)
        away_stats = await self.get_team_stats(away_team)
        
        # Calcular métricas
        home_goals_first_half_avg = home_stats.get('first_half_goals_avg', 0.8)
        away_goals_first_half_avg = away_stats.get('first_half_goals_avg', 0.7)
        
        head_to_head = await self.get_head_to_head_stats(home_team, away_team)
        head_to_head_first_half_goals = head_to_head.get('first_half_goals_avg', 0.9)
        
        home_form_goals = home_stats.get('recent_form_goals', 1.2)
        away_form_goals = away_stats.get('recent_form_goals', 1.0)
        
        # Algoritmo de probabilidade para pelo menos 1 gol no 1º tempo
        probability_score = self.calculate_probability(
            home_goals_first_half_avg,
            away_goals_first_half_avg,
            head_to_head_first_half_goals,
            home_form_goals,
            away_form_goals
        )
        
        # Determinar se é recomendado usando threshold configurável
        recommended = probability_score >= min_threshold
        
        analysis = GameAnalysis(
            home_team=home_team,
            away_team=away_team,
            league=match_data['league'],
            match_time=match_data['match_time'],
            bet365_url=match_data['bet365_url'],
            home_goals_first_half_avg=home_goals_first_half_avg,
            away_goals_first_half_avg=away_goals_first_half_avg,
            head_to_head_first_half_goals=head_to_head_first_half_goals,
            home_form_goals=home_form_goals,
            away_form_goals=away_form_goals,
            probability_score=probability_score,
            recommended=recommended
        )
        
        return analysis
    
    def calculate_probability(self, home_avg, away_avg, h2h_avg, home_form, away_form):
        """Calcula a probabilidade de pelo menos 1 gol no 1º tempo"""
        
        # Pesos para cada fator
        weights = {
            'home_avg': 0.25,
            'away_avg': 0.25,
            'head_to_head': 0.30,
            'home_form': 0.10,
            'away_form': 0.10
        }
        
        # Normalizar valores para escala 0-1
        normalized_home = min(home_avg / 2.0, 1.0)
        normalized_away = min(away_avg / 2.0, 1.0)
        normalized_h2h = min(h2h_avg / 2.0, 1.0)
        normalized_home_form = min(home_form / 3.0, 1.0)
        normalized_away_form = min(away_form / 3.0, 1.0)
        
        # Calcular probabilidade ponderada
        probability = (
            normalized_home * weights['home_avg'] +
            normalized_away * weights['away_avg'] +
            normalized_h2h * weights['head_to_head'] +
            normalized_home_form * weights['home_form'] +
            normalized_away_form * weights['away_form']
        )
        
        # Ajustar para probabilidade de pelo menos 1 gol
        # Usar fórmula: P(pelo menos 1) = 1 - P(0 gols)
        # Assumindo distribuição de Poisson
        expected_goals = (home_avg + away_avg) * 0.45  # 45% dos gols no 1º tempo
        prob_no_goals = 2.718 ** (-expected_goals)  # e^(-lambda)
        prob_at_least_one = 1 - prob_no_goals
        
        # Média ponderada entre o cálculo direto e a fórmula de Poisson
        final_probability = (probability * 0.6) + (prob_at_least_one * 0.4)
        
        return min(final_probability, 1.0)
    
    async def get_team_stats(self, team_name: str) -> dict:
        """Busca estatísticas do time (simulado - em produção usar API real)"""
        # Dados simulados baseados em padrões típicos de futebol brasileiro
        import random
        random.seed(hash(team_name))  # Seed consistente para cada time
        
        # Alguns times terão estatísticas melhores para demonstrar análises recomendadas
        high_performance_teams = ['Flamengo', 'Palmeiras', 'Atlético-MG', 'Corinthians']
        
        if team_name in high_performance_teams:
            return {
                'first_half_goals_avg': random.uniform(1.2, 1.8),
                'recent_form_goals': random.uniform(1.5, 2.5),
                'home_advantage': random.uniform(0.2, 0.5),
                'games_played': random.randint(20, 35)
            }
        else:
            return {
                'first_half_goals_avg': random.uniform(0.5, 1.5),
                'recent_form_goals': random.uniform(0.8, 2.2),
                'home_advantage': random.uniform(0.1, 0.4),
                'games_played': random.randint(15, 30)
            }
    
    async def get_head_to_head_stats(self, home_team: str, away_team: str) -> dict:
        """Busca estatísticas de confrontos diretos"""
        import random
        seed_value = hash(f"{home_team}_{away_team}")
        random.seed(seed_value)
        
        # Clássicos terão mais gols no primeiro tempo
        classic_matches = [
            ('Flamengo', 'Palmeiras'), ('São Paulo', 'Santos'), 
            ('Internacional', 'Grêmio'), ('Corinthians', 'Palmeiras'),
            ('Atlético-MG', 'Botafogo')
        ]
        
        is_classic = (home_team, away_team) in classic_matches or (away_team, home_team) in classic_matches
        
        if is_classic:
            return {
                'first_half_goals_avg': random.uniform(1.5, 2.2),
                'matches_played': random.randint(8, 15),
                'home_wins': random.randint(3, 7),
                'draws': random.randint(1, 4),
                'away_wins': random.randint(2, 6)
            }
        else:
            return {
                'first_half_goals_avg': random.uniform(0.7, 1.8),
                'matches_played': random.randint(3, 10),
                'home_wins': random.randint(1, 5),
                'draws': random.randint(0, 3),
                'away_wins': random.randint(1, 4)
            }

# Telegram Functions
async def send_telegram_notification(chat_id: str, analysis: GameAnalysis):
    """Envia notificação formatada para o Telegram"""
    if not bot:
        logger.error("Bot do Telegram não configurado")
        return False
    
    try:
        # Formatar mensagem
        message = f"""
🚨 **OPORTUNIDADE DETECTADA** 🚨

⚽ **{analysis.home_team} vs {analysis.away_team}**
🏆 Liga: {analysis.league}
⏰ Horário: {analysis.match_time.strftime('%H:%M')}

📊 **ANÁLISE - Pelo menos 1 gol no 1º tempo:**
• Probabilidade: **{analysis.probability_score:.1%}**
• Casa (1ºT): {analysis.home_goals_first_half_avg:.2f} gols/jogo
• Fora (1ºT): {analysis.away_goals_first_half_avg:.2f} gols/jogo
• Histórico H2H: {analysis.head_to_head_first_half_goals:.2f} gols/jogo
• Forma casa: {analysis.home_form_goals:.2f}
• Forma fora: {analysis.away_form_goals:.2f}

✅ **RECOMENDAÇÃO: APOSTAR**
🔗 {analysis.bet365_url}

---
🤖 Bot de Análise Bet365
        """
        
        await bot.send_message(
            chat_id=int(chat_id),
            text=message,
            parse_mode='Markdown'
        )
        
        # Salvar no banco
        telegram_msg = TelegramMessage(
            chat_id=chat_id,
            message=message
        )
        
        await db.telegram_messages.insert_one(telegram_msg.dict())
        
        logger.info(f"Notificação enviada para chat {chat_id}")
        return True
        
    except Exception as e:
        logger.error(f"Erro ao enviar notificação Telegram: {e}")
        return False

# Background Tasks
async def monitor_matches():
    """Função principal de monitoramento"""
    logger.info("Iniciando monitoramento de jogos...")
    
    try:
        # Obter configurações do bot
        settings = await db.bot_settings.find_one({})
        if not settings or not settings.get('monitoring_enabled', True):
            logger.info("Monitoramento desabilitado")
            return
        
        chat_id = settings.get('group_chat_id')
        if not chat_id:
            logger.error("Chat ID não configurado")
            return
        
        threshold = settings.get('min_probability_threshold', 0.75)
        
        # Buscar jogos no bet365
        scraper = Bet365Scraper()
        matches = await scraper.get_football_matches()
        
        if not matches:
            logger.info("Nenhum jogo encontrado")
            return
        
        # Analisar cada jogo
        analyzer = FootballAnalyzer()
        for match_data in matches:
            try:
                # Verificar se já analisamos este jogo
                existing = await db.game_analyses.find_one({
                    'home_team': match_data['home_team'],
                    'away_team': match_data['away_team'],
                    'match_time': match_data['match_time']
                })
                
                if existing and existing.get('notified'):
                    continue
                
                # Analisar jogo
                analysis = await analyzer.analyze_match(match_data, threshold)
                
                # Salvar análise
                await db.game_analyses.insert_one(analysis.dict())
                
                # Enviar notificação se recomendado
                if analysis.recommended and analysis.probability_score >= threshold:
                    success = await send_telegram_notification(chat_id, analysis)
                    if success:
                        await db.game_analyses.update_one(
                            {'id': analysis.id},
                            {'$set': {'notified': True}}
                        )
                
                logger.info(f"Jogo analisado: {analysis.home_team} vs {analysis.away_team} - Prob: {analysis.probability_score:.1%}")
                
            except Exception as e:
                logger.error(f"Erro ao analisar jogo: {e}")
                continue
    
    except Exception as e:
        logger.error(f"Erro no monitoramento: {e}")

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Bot de Análise Bet365 - Online"}

@api_router.post("/bot/configure")
async def configure_bot(settings: BotSettings):
    """Configura o bot"""
    settings_dict = settings.dict()
    
    # Verificar se o chat_id é válido testando envio de mensagem
    if bot and settings.group_chat_id:
        try:
            await bot.send_message(
                chat_id=int(settings.group_chat_id),
                text="🤖 Bot configurado com sucesso! Monitoramento ativo."
            )
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Chat ID inválido: {e}")
    
    # Salvar configurações
    await db.bot_settings.replace_one({}, settings_dict, upsert=True)
    
    return {"message": "Bot configurado com sucesso", "settings": settings_dict}

@api_router.get("/bot/settings")
async def get_bot_settings():
    """Obtém configurações atuais do bot"""
    settings = await db.bot_settings.find_one({})
    if not settings:
        return {"message": "Bot não configurado"}
    
    # Remove o _id do MongoDB para evitar problemas de serialização
    if '_id' in settings:
        del settings['_id']
    
    return settings

@api_router.get("/analyses", response_model=List[GameAnalysis])
async def get_analyses(limit: int = 50):
    """Lista análises realizadas"""
    analyses = await db.game_analyses.find().sort('created_at', -1).limit(limit).to_list(limit)
    return [GameAnalysis(**analysis) for analysis in analyses]

@api_router.get("/analyses/recommended")
async def get_recommended_analyses(limit: int = 20):
    """Lista apenas análises recomendadas"""
    analyses = await db.game_analyses.find({'recommended': True}).sort('created_at', -1).limit(limit).to_list(limit)
    return [GameAnalysis(**analysis) for analysis in analyses]

@api_router.post("/manual-check")
async def manual_check():
    """Executa verificação manual"""
    await monitor_matches()
    return {"message": "Verificação manual executada"}

@api_router.get("/telegram/messages")
async def get_telegram_messages(limit: int = 50):
    """Lista mensagens enviadas via Telegram"""
    messages = await db.telegram_messages.find({}, {'_id': 0}).sort('sent_at', -1).limit(limit).to_list(limit)
    return messages

@api_router.delete("/analyses")
async def clear_analyses():
    """Limpa todas as análises (útil para testes)"""
    result = await db.game_analyses.delete_many({})
    return {"message": f"Removidas {result.deleted_count} análises"}

# Scheduler setup
@app.on_event("startup")
async def startup_event():
    """Inicia o scheduler quando a aplicação inicializa"""
    if not scheduler.running:
        scheduler.start()
        
        # Adicionar job de monitoramento
        scheduler.add_job(
            monitor_matches,
            IntervalTrigger(minutes=30),  # Executa a cada 30 minutos
            id='monitor_matches',
            replace_existing=True,
            max_instances=1
        )
        
        logger.info("Scheduler iniciado - Monitoramento a cada 30 minutos")

@app.on_event("shutdown")
async def shutdown_event():
    """Para o scheduler quando a aplicação encerra"""
    if scheduler.running:
        scheduler.shutdown()
    client.close()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)