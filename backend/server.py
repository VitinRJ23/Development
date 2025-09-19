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
from datetime import datetime, timezone, date, timedelta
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
class LiveGameAnalysis(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    home_team: str
    away_team: str
    league: str
    current_score_home: int = 0
    current_score_away: int = 0
    current_minute: int
    half: str  # "1st", "2nd", "HT", "FT"
    is_eligible: bool  # 0x0, 1st half, ≤21min
    home_goals_first_half_avg: float
    away_goals_first_half_avg: float
    head_to_head_first_half_goals: float
    home_form_goals: float
    away_form_goals: float
    probability_score: float
    recommended_odd: float
    minimum_odd: float = 1.5
    recommended: bool
    live_data_source: str = "simulation"  # Em produção seria API real
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    notified: bool = False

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
    min_odd_threshold: float = 1.5
    recommended_odd_threshold: float = 1.6
    max_minute_threshold: int = 21  # Máximo de minutos para análise
    check_interval_minutes: int = 5  # Verificação mais frequente para dados ao vivo
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Live Data Functions
class LiveFootballAPI:
    def __init__(self):
        # Em produção, usar APIs como:
        # - FootballAPI.com
        # - API-Sports (RapidAPI)
        # - SportRadar
        # - LiveScore API
        self.base_url = "https://api.football-api.com"  # Exemplo
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        }

    async def get_live_matches(self):
        """Busca jogos AO VIVO que estão 0x0 no 1º tempo ≤21min"""
        try:
            # SIMULAÇÃO de dados ao vivo para demonstração
            # Em produção, conectar com API real de dados ao vivo
            
            import random
            from datetime import datetime
            
            # Simular jogos ao vivo que atendem aos critérios
            live_matches = []
            
            # Lista de jogos fictícios que poderiam estar acontecendo agora
            potential_matches = [
                # Eredivisie (liga com gols)
                ('Ajax', 'Feyenoord', 'Eredivisie'),
                ('PSV', 'AZ Alkmaar', 'Eredivisie'),
                ('Sparta Rotterdam', 'FC Utrecht', 'Eredivisie'),
                
                # Premier League
                ('Brighton', 'Brentford', 'Premier League'),
                ('Fulham', 'Crystal Palace', 'Premier League'),
                ('West Ham', 'Everton', 'Premier League'),
                
                # La Liga
                ('Real Betis', 'Getafe', 'La Liga'),
                ('Villarreal', 'Las Palmas', 'La Liga'),
                
                # Serie A
                ('Udinese', 'Lecce', 'Serie A'),
                ('Torino', 'Verona', 'Serie A'),
                
                # Bundesliga
                ('Union Berlin', 'Hoffenheim', 'Bundesliga'),
                ('Augsburg', 'Mainz', 'Bundesliga'),
                
                # Championship
                ('Leeds United', 'Middlesbrough', 'Championship'),
                ('Sheffield United', 'Burnley', 'Championship'),
                
                # Brasileiro
                ('Criciúma', 'Juventude', 'Campeonato Brasileiro'),
                ('Cuiabá', 'Red Bull Bragantino', 'Campeonato Brasileiro'),
                
                # Ligas menores
                ('Sparta Prague', 'Slavia Prague', 'Czech Liga'),
                ('Club Brugge', 'Anderlecht', 'Belgian Pro League'),
                
                # Sub-20/Sub-23
                ('Real Madrid Castilla', 'Barcelona B', 'Primera RFEF'),
                ('Chelsea U23', 'Arsenal U23', 'Premier League 2'),
            ]
            
            # Simular 5-8 jogos ao vivo que atendem aos critérios
            num_live_games = random.randint(5, 8)
            
            for i in range(num_live_games):
                home, away, league = random.choice(potential_matches)
                
                # Simular tempo de jogo (entre 5 e 21 minutos para ser elegível)
                current_minute = random.randint(5, 21)
                
                # Garantir que está 0x0 (critério obrigatório)
                home_score = 0
                away_score = 0
                
                # Primeiro tempo
                half = "1st"
                
                live_match = {
                    'home_team': home,
                    'away_team': away,
                    'league': league,
                    'current_score_home': home_score,
                    'current_score_away': away_score,
                    'current_minute': current_minute,
                    'half': half,
                    'is_eligible': True,  # 0x0, 1º tempo, ≤21min
                    'match_id': f"live_{i}_{int(datetime.now().timestamp())}",
                    'live_data_source': 'simulation'
                }
                
                live_matches.append(live_match)
                potential_matches.remove((home, away, league))  # Evitar duplicatas
            
            logger.info(f"Encontrados {len(live_matches)} jogos AO VIVO elegíveis (0x0, 1ºT, ≤21min)")
            return live_matches
            
        except Exception as e:
            logger.error(f"Erro ao buscar jogos ao vivo: {e}")
            return []
    
    async def get_specific_match_data(self, home_team: str, away_team: str):
        """Busca dados específicos de um jogo ao vivo"""
        try:
            # Em produção, fazer chamada API específica para o jogo
            # Por agora, simular dados
            return {
                'current_minute': 15,
                'home_score': 0,
                'away_score': 0,
                'half': '1st',
                'is_live': True
            }
        except Exception as e:
            logger.error(f"Erro ao buscar dados do jogo {home_team} vs {away_team}: {e}")
            return None

class FootballAnalyzer:
    def __init__(self):
        # Multiplicadores de liga otimizados para análise ao vivo
        self.league_multipliers = {
            # Ligas com mais gols no 1º tempo (dados ao vivo)
            'Eredivisie': 1.30,  # Liga holandesa tem muitos gols cedo
            'Championship': 1.25,  # Segunda divisão inglesa é ofensiva
            'Campeonato Brasileiro': 1.20,  # Brasil costuma ter gols cedo
            'Premier League': 1.15,
            'Bundesliga': 1.10,
            'La Liga': 1.05,
            'Serie A': 1.00,
            'Ligue 1': 1.00,
            
            # Ligas secundárias
            'Segunda División': 0.95,
            'Serie B': 0.90,
            '2. Bundesliga': 1.10,
            'Primera RFEF': 0.85,
            'Premier League 2': 1.25,  # Sub-23 tem mais gols
            'Czech Liga': 1.05,
            'Belgian Pro League': 1.10,
            
            # Ligas sul-americanas
            'Liga Profesional Argentina': 1.10,
            'Primera División Chile': 1.05,
            'Copa Sul-Americana': 1.15,
        }
        
    async def analyze_live_match(self, live_match_data: dict, min_threshold: float = 0.75) -> LiveGameAnalysis:
        """Analisa um jogo AO VIVO baseado nos critérios rigorosos"""
        
        # VALIDAÇÃO OBRIGATÓRIA - CRITÉRIOS INALTERÁVEIS
        if not self.is_match_eligible(live_match_data):
            logger.info(f"Jogo {live_match_data['home_team']} vs {live_match_data['away_team']} NÃO elegível")
            return None
        
        home_team = live_match_data['home_team']
        away_team = live_match_data['away_team']
        league = live_match_data['league']
        current_minute = live_match_data['current_minute']
        
        # Obter estatísticas dos times
        home_stats = await self.get_team_stats(home_team, league)
        away_stats = await self.get_team_stats(away_team, league)
        
        # Calcular métricas principais
        home_goals_first_half_avg = home_stats.get('first_half_goals_avg', 0.8)
        away_goals_first_half_avg = away_stats.get('first_half_goals_avg', 0.7)
        
        head_to_head = await self.get_head_to_head_stats(home_team, away_team)
        head_to_head_first_half_goals = head_to_head.get('first_half_goals_avg', 0.9)
        
        home_form_goals = home_stats.get('recent_form_goals', 1.2)
        away_form_goals = away_stats.get('recent_form_goals', 1.0)
        
        # Algoritmo para análise AO VIVO (considera tempo restante)
        probability_score = self.calculate_live_probability(
            home_goals_first_half_avg,
            away_goals_first_half_avg,
            head_to_head_first_half_goals,
            home_form_goals,
            away_form_goals,
            league,
            current_minute
        )
        
        # Calcular odds recomendadas
        recommended_odd = self.calculate_odd_from_probability(probability_score)
        
        # Critérios rigorosos para jogo ao vivo
        recommended = (
            probability_score >= min_threshold and 
            recommended_odd >= 1.5 and 
            recommended_odd <= 2.5 and
            current_minute <= 21  # Verificação dupla
        )
        
        analysis = LiveGameAnalysis(
            home_team=home_team,
            away_team=away_team,
            league=league,
            current_score_home=live_match_data['current_score_home'],
            current_score_away=live_match_data['current_score_away'],
            current_minute=current_minute,
            half=live_match_data['half'],
            is_eligible=True,
            home_goals_first_half_avg=home_goals_first_half_avg,
            away_goals_first_half_avg=away_goals_first_half_avg,
            head_to_head_first_half_goals=head_to_head_first_half_goals,
            home_form_goals=home_form_goals,
            away_form_goals=away_form_goals,
            probability_score=probability_score,
            recommended_odd=recommended_odd,
            recommended=recommended,
            live_data_source=live_match_data.get('live_data_source', 'api')
        )
        
        logger.info(f"Análise AO VIVO: {home_team} vs {away_team} - {current_minute}min - Prob: {probability_score:.1%}")
        return analysis
    
    def is_match_eligible(self, match_data: dict) -> bool:
        """Verifica se o jogo atende aos critérios INALTERÁVEIS"""
        
        # Critério 1: Placar deve ser 0x0
        if match_data['current_score_home'] != 0 or match_data['current_score_away'] != 0:
            logger.info(f"❌ Jogo eliminado: Placar {match_data['current_score_home']}x{match_data['current_score_away']} (deve ser 0x0)")
            return False
        
        # Critério 2: Deve estar no primeiro tempo
        if match_data['half'] != '1st':
            logger.info(f"❌ Jogo eliminado: Tempo {match_data['half']} (deve ser 1st)")
            return False
        
        # Critério 3: Máximo 21 minutos
        if match_data['current_minute'] > 21:
            logger.info(f"❌ Jogo eliminado: {match_data['current_minute']}min (máximo 21min)")
            return False
        
        logger.info(f"✅ Jogo elegível: {match_data['home_team']} vs {match_data['away_team']} - 0x0 aos {match_data['current_minute']}min")
        return True
    
    def calculate_live_probability(self, home_avg, away_avg, h2h_avg, home_form, away_form, league, current_minute):
        """Algoritmo específico para jogos AO VIVO"""
        
        # Multiplicador da liga
        league_mult = self.league_multipliers.get(league, 1.0)
        
        # Fator tempo restante (mais tempo = maior probabilidade)
        time_remaining = 45 - current_minute  # Tempo restante no 1º tempo
        time_factor = min(time_remaining / 30, 1.2)  # Max boost de 20%
        
        # Média de gols esperados no restante do 1º tempo
        expected_goals_remaining = (
            (home_avg * 0.9) +  # Casa tem leve vantagem
            (away_avg * 0.8) +  # Visitante menos agressivo
            (h2h_avg * 1.1)     # Histórico importante
        ) / 3
        
        # Ajustar pela forma recente
        form_factor = (home_form + away_form) / 4
        form_factor = min(form_factor, 1.3)  # Limitar boost
        
        # Aplicar todos os fatores
        adjusted_goals = expected_goals_remaining * league_mult * time_factor * form_factor
        
        # Converter para probabilidade usando Poisson
        import math
        prob_no_goals = math.exp(-adjusted_goals)
        probability = 1 - prob_no_goals
        
        # Boost para ligas ofensivas em jogos 0x0
        if league in ['Eredivisie', 'Championship', 'Campeonato Brasileiro']:
            probability *= 1.1
        
        # Penalizar se muito tempo já passou
        if current_minute > 18:
            probability *= 0.95
        
        return max(min(probability, 0.90), 0.30)  # Entre 30% e 90%
    
    def calculate_odd_from_probability(self, probability):
        """Calcula odd realista para mercado ao vivo"""
        if probability <= 0.20:
            return 4.0
        
        fair_odd = 1 / probability
        
        # Margem da casa para mercado ao vivo (menor margem)
        recommended_odd = fair_odd * 0.93  # 7% de margem
        
        # Limites realistas para mercado ao vivo
        if recommended_odd < 1.25:
            recommended_odd = 1.25
        elif recommended_odd > 3.0:
            recommended_odd = 3.0
        
        return round(recommended_odd, 2)
    
    async def get_team_stats(self, team_name: str, league: str) -> dict:
        """Estatísticas focadas em 1º tempo"""
        import random
        random.seed(hash(f"{team_name}_{league}"))
        
        # Times ofensivos por liga
        offensive_teams = {
            'Eredivisie': ['Ajax', 'PSV', 'Feyenoord', 'AZ Alkmaar'],
            'Premier League': ['Manchester City', 'Liverpool', 'Arsenal', 'Newcastle'],
            'Championship': ['Leeds United', 'Leicester City', 'Ipswich Town'],
            'Campeonato Brasileiro': ['Flamengo', 'Palmeiras', 'Atlético-MG', 'São Paulo'],
            'Bundesliga': ['Bayern Munich', 'Borussia Dortmund', 'RB Leipzig'],
            'La Liga': ['Real Madrid', 'Barcelona', 'Atlético Madrid'],
            'Serie A': ['Napoli', 'Inter Milan', 'Atalanta']
        }
        
        is_offensive = team_name in offensive_teams.get(league, [])
        
        if is_offensive:
            return {
                'first_half_goals_avg': random.uniform(1.1, 1.6),
                'recent_form_goals': random.uniform(1.5, 2.3),
                'home_advantage': random.uniform(0.2, 0.5),
                'first_half_frequency': random.uniform(0.6, 0.8)  # Frequência de gols no 1ºT
            }
        else:
            return {
                'first_half_goals_avg': random.uniform(0.6, 1.2),
                'recent_form_goals': random.uniform(1.0, 1.8),
                'home_advantage': random.uniform(0.1, 0.3),
                'first_half_frequency': random.uniform(0.4, 0.6)
            }
    
    async def get_head_to_head_stats(self, home_team: str, away_team: str) -> dict:
        """Histórico H2H focado no 1º tempo"""
        import random
        seed_value = hash(f"{home_team}_{away_team}")
        random.seed(seed_value)
        
        return {
            'first_half_goals_avg': random.uniform(0.7, 1.5),
            'matches_played': random.randint(5, 12),
            'first_half_over_05_percentage': random.uniform(0.4, 0.7)
        }

# Telegram Functions
async def send_telegram_notification(chat_id: str, analysis: LiveGameAnalysis):
    """Envia notificação para jogo AO VIVO"""
    if not bot:
        logger.error("Bot do Telegram não configurado")
        return False
    
    try:
        # Template para jogo AO VIVO
        message = f"""⚽🏆 Rogerin.Tips Peladeiro ⚽🏆
⚽🏆 Rogerin.Tips Peladeiro ⚽🏆

🏟️ {analysis.league} (AO VIVO)
{analysis.home_team} vs {analysis.away_team}

⏰ Tempo: {analysis.current_minute}' (1º Tempo)
⚽ Placar: {analysis.current_score_home} - {analysis.current_score_away}

💰 Aposta: *Mais de 0.5 Gols 1º Tempo*

📊 Odd Recomendada: {analysis.recommended_odd:.2f}
📈 Resultado: AGUARDANDO...

🔞 Jogue com responsabilidade.

Links:
👉 Bet365"""
        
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
        
        logger.info(f"Notificação AO VIVO enviada: {analysis.home_team} vs {analysis.away_team} - {analysis.current_minute}min")
        return True
        
    except Exception as e:
        logger.error(f"Erro ao enviar notificação Telegram: {e}")
        return False

# Background Tasks - REFORMULADO PARA AO VIVO
async def monitor_live_matches():
    """Monitora jogos AO VIVO que atendem aos critérios"""
    logger.info("🔴 Iniciando monitoramento AO VIVO...")
    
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
        max_minute = settings.get('max_minute_threshold', 21)
        
        # Buscar jogos AO VIVO elegíveis
        api = LiveFootballAPI()
        live_matches = await api.get_live_matches()
        
        if not live_matches:
            logger.info("Nenhum jogo AO VIVO elegível encontrado")
            return
        
        # Analisar cada jogo ao vivo
        analyzer = FootballAnalyzer()
        notifications_sent = 0
        
        for live_match in live_matches:
            try:
                # Verificar se já analisamos este jogo neste minuto
                existing = await db.live_game_analyses.find_one({
                    'home_team': live_match['home_team'],
                    'away_team': live_match['away_team'],
                    'current_minute': live_match['current_minute'],
                    'created_at': {'$gte': datetime.now(timezone.utc) - timedelta(minutes=2)}
                })
                
                if existing and existing.get('notified'):
                    continue
                
                # Analisar jogo ao vivo
                analysis = await analyzer.analyze_live_match(live_match, threshold)
                
                if not analysis:  # Jogo não elegível
                    continue
                
                # Salvar análise
                await db.live_game_analyses.insert_one(analysis.dict())
                
                # Enviar notificação se recomendado
                if analysis.recommended and analysis.current_minute <= max_minute:
                    success = await send_telegram_notification(chat_id, analysis)
                    if success:
                        await db.live_game_analyses.update_one(
                            {'id': analysis.id},
                            {'$set': {'notified': True}}
                        )
                        notifications_sent += 1
                
                logger.info(f"🔴 LIVE: {analysis.home_team} vs {analysis.away_team} - {analysis.current_minute}min - Prob: {analysis.probability_score:.1%}")
                
            except Exception as e:
                logger.error(f"Erro ao analisar jogo ao vivo: {e}")
                continue
        
        logger.info(f"🔴 Monitoramento AO VIVO concluído. {notifications_sent} notificações de {len(live_matches)} jogos")
    
    except Exception as e:
        logger.error(f"Erro no monitoramento ao vivo: {e}")

# API Routes - ATUALIZADAS PARA AO VIVO
@api_router.get("/")
async def root():
    return {"message": "Bot Rogerin.Tips Peladeiro - Monitoramento AO VIVO"}

@api_router.post("/bot/configure")
async def configure_bot(settings: BotSettings):
    """Configura o bot para monitoramento ao vivo"""
    settings_dict = settings.dict()
    
    # Verificar se o chat_id é válido
    if bot and settings.group_chat_id:
        try:
            await bot.send_message(
                chat_id=int(settings.group_chat_id),
                text="🤖 Bot configurado para monitoramento AO VIVO!\n🔴 Analisando jogos 0x0 no 1º tempo (≤21min)"
            )
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Chat ID inválido: {e}")
    
    # Salvar configurações
    await db.bot_settings.replace_one({}, settings_dict, upsert=True)
    
    return {"message": "Bot configurado para monitoramento AO VIVO", "settings": settings_dict}

@api_router.get("/bot/settings")
async def get_bot_settings():
    """Obtém configurações atuais do bot"""
    settings = await db.bot_settings.find_one({})
    if not settings:
        return {"message": "Bot não configurado"}
    
    if '_id' in settings:
        del settings['_id']
    
    return settings

@api_router.get("/live-analyses", response_model=List[LiveGameAnalysis])
async def get_live_analyses(limit: int = 50):
    """Lista análises AO VIVO do dia atual"""
    today = date.today()
    analyses = await db.live_game_analyses.find({
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    }).sort('created_at', -1).limit(limit).to_list(limit)
    return [LiveGameAnalysis(**analysis) for analysis in analyses]

@api_router.get("/live-analyses/recommended")
async def get_recommended_live_analyses(limit: int = 20):
    """Lista apenas análises AO VIVO recomendadas"""
    today = date.today()
    analyses = await db.live_game_analyses.find({
        'recommended': True,
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    }).sort('created_at', -1).limit(limit).to_list(limit)
    return [LiveGameAnalysis(**analysis) for analysis in analyses]

@api_router.post("/manual-live-check")
async def manual_live_check():
    """Executa verificação manual de jogos AO VIVO"""
    await monitor_live_matches()
    return {"message": "Verificação manual de jogos AO VIVO executada"}

@api_router.get("/telegram/messages")
async def get_telegram_messages(limit: int = 50):
    """Lista mensagens enviadas hoje"""
    today = date.today()
    messages = await db.telegram_messages.find({
        'sent_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    }, {'_id': 0}).sort('sent_at', -1).limit(limit).to_list(limit)
    return messages

@api_router.delete("/live-analyses")
async def clear_live_analyses():
    """Limpa análises AO VIVO do dia atual"""
    today = date.today()
    result = await db.live_game_analyses.delete_many({
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    })
    return {"message": f"Removidas {result.deleted_count} análises AO VIVO do dia"}

@api_router.post("/validate-match")
async def validate_specific_match(match_data: dict):
    """Valida um jogo específico baseado nos critérios"""
    try:
        analyzer = FootballAnalyzer()
        
        # Verificar elegibilidade
        is_eligible = analyzer.is_match_eligible(match_data)
        
        result = {
            "home_team": match_data.get('home_team'),
            "away_team": match_data.get('away_team'),
            "current_score": f"{match_data.get('current_score_home', 0)}x{match_data.get('current_score_away', 0)}",
            "current_minute": match_data.get('current_minute'),
            "half": match_data.get('half'),
            "is_eligible": is_eligible,
            "criteria_check": {
                "score_0x0": match_data.get('current_score_home', 0) == 0 and match_data.get('current_score_away', 0) == 0,
                "first_half": match_data.get('half') == '1st',
                "within_21_minutes": match_data.get('current_minute', 0) <= 21
            }
        }
        
        if is_eligible:
            # Fazer análise completa se elegível
            analysis = await analyzer.analyze_live_match(match_data)
            if analysis:
                result["analysis"] = {
                    "probability": f"{analysis.probability_score:.1%}",
                    "recommended_odd": analysis.recommended_odd,
                    "recommended": analysis.recommended
                }
        
        return result
        
    except Exception as e:
        logger.error(f"Erro ao validar jogo: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/stats/live-today")
async def get_live_today_stats():
    """Estatísticas AO VIVO do dia atual"""
    today = date.today()
    
    total_analyses = await db.live_game_analyses.count_documents({
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    })
    
    recommended_analyses = await db.live_game_analyses.count_documents({
        'recommended': True,
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    })
    
    notifications_sent = await db.telegram_messages.count_documents({
        'sent_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    })
    
    eligible_games = await db.live_game_analyses.count_documents({
        'is_eligible': True,
        'created_at': {
            '$gte': datetime.combine(today, datetime.min.time()),
            '$lt': datetime.combine(today + timedelta(days=1), datetime.min.time())
        }
    })
    
    return {
        "date": today.strftime('%d/%m/%Y'),
        "total_live_analyses": total_analyses,
        "eligible_games": eligible_games,
        "recommended_analyses": recommended_analyses,
        "notifications_sent": notifications_sent,
        "monitoring_type": "AO VIVO - 0x0, 1ºT, ≤21min"
    }

# Scheduler setup - OTIMIZADO PARA AO VIVO
@app.on_event("startup")
async def startup_event():
    """Inicia o scheduler para monitoramento AO VIVO"""
    if not scheduler.running:
        scheduler.start()
        
        # Monitoramento AO VIVO mais frequente (a cada 2 minutos)
        scheduler.add_job(
            monitor_live_matches,
            IntervalTrigger(minutes=2),
            id='monitor_live_matches',
            replace_existing=True,
            max_instances=1
        )
        
        logger.info("🔴 Scheduler AO VIVO iniciado - Monitoramento a cada 2 minutos")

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