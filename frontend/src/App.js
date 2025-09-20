import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const BotDashboard = () => {
  const [settings, setSettings] = useState({
    group_chat_id: '',
    monitoring_enabled: true,
    min_probability_threshold: 0.75,
    min_odd_threshold: 1.5,
    recommended_odd_threshold: 1.6,
    check_interval_minutes: 2
  });
  
  const [analyses, setAnalyses] = useState([]);
  const [recommendedAnalyses, setRecommendedAnalyses] = useState([]);
  const [telegramMessages, setTelegramMessages] = useState([]);
  const [resultsStats, setResultsStats] = useState({});
  const [systemMode, setSystemMode] = useState('real');
  const [manualGame, setManualGame] = useState('');
  const [manualLeague, setManualLeague] = useState('Liga Manual');
  const [lastAnalysisResult, setLastAnalysisResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState('');
  const [botConfigured, setBotConfigured] = useState(false);
  const [liveGamesCount, setLiveGamesCount] = useState({
    total_live_games: 0,
    eligible_games_count: 0,
    eligible_games: [],
    mode: 'Real',
    timestamp: null
  });
  const [scraperSettings, setScraperSettings] = useState({
    bet365_rate_limit_seconds: 600
  });
  const [showRateLimitWarning, setShowRateLimitWarning] = useState(false);

  useEffect(() => {
    loadBotSettings();
    loadAnalyses();
    loadRecommendedAnalyses();
    loadTelegramMessages();
    loadResultsStats();
    loadSystemMode();
    loadLiveGamesCount();
    loadScraperSettings();
    
    const interval = setInterval(() => {
      loadAnalyses();
      loadRecommendedAnalyses();
      loadTelegramMessages();
      loadResultsStats();
      loadLiveGamesCount(); // Atualizar contador automaticamente
    }, 300000);
    
    // Intervalo mais frequente para contador de jogos ao vivo (30 segundos)
    const liveInterval = setInterval(() => {
      loadLiveGamesCount();
    }, 30000);
    
    return () => {
      clearInterval(interval);
      clearInterval(liveInterval);
    };
  }, []);

  const loadBotSettings = async () => {
    try {
      const response = await axios.get(`${API}/bot/settings`);
      if (response.data.message !== "Bot não configurado") {
        setSettings(response.data);
        setBotConfigured(true);
      }
    } catch (error) {
      console.error('Erro ao carregar configurações:', error);
    }
  };

  const loadAnalyses = async () => {
    try {
      const response = await axios.get(`${API}/live-analyses?limit=20`);
      setAnalyses(response.data);
    } catch (error) {
      console.error('Erro ao carregar análises:', error);
    }
  };

  const loadRecommendedAnalyses = async () => {
    try {
      const response = await axios.get(`${API}/live-analyses/recommended?limit=10`);
      setRecommendedAnalyses(response.data);
    } catch (error) {
      console.error('Erro ao carregar análises recomendadas:', error);
    }
  };

  const loadTelegramMessages = async () => {
    try {
      const response = await axios.get(`${API}/telegram/messages?limit=10`);
      setTelegramMessages(response.data);
    } catch (error) {
      console.error('Erro ao carregar mensagens:', error);
    }
  };

  const loadResultsStats = async () => {
    try {
      const response = await axios.get(`${API}/results-stats`);
      setResultsStats(response.data);
    } catch (error) {
      console.error('Erro ao carregar estatísticas:', error);
    }
  };

  const loadLiveGamesCount = async () => {
    try {
      const response = await axios.get(`${API}/live-games-count`);
      setLiveGamesCount(response.data);
    } catch (error) {
      console.error('Erro ao carregar contador de jogos ao vivo:', error);
      setLiveGamesCount({
        total_live_games: 0,
        eligible_games_count: 0,
        eligible_games: [],
        mode: 'Erro',
        timestamp: null
      });
    }
  };

  const loadSystemMode = async () => {
    try {
      const response = await axios.get(`${API}/system-mode`);
      setSystemMode(response.data.mode);
    } catch (error) {
      console.error('Erro ao carregar modo do sistema:', error);
    }
  };

  const loadScraperSettings = async () => {
    try {
      const response = await axios.get(`${API}/scraper/settings`);
      setScraperSettings(response.data);
    } catch (error) {
      console.error('Erro ao carregar configurações do scraper:', error);
    }
  };

  const configureBot = async () => {
    setLoading(true);
    try {
      await axios.post(`${API}/bot/configure`, settings);
      setStatus('Bot configurado com sucesso!');
      setBotConfigured(true);
      setTimeout(() => setStatus(''), 3000);
    } catch (error) {
      setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const runManualCheck = async () => {
    setLoading(true);
    try {
      await axios.post(`${API}/manual-live-check`);
      setStatus('Verificação manual de jogos AO VIVO executada!');
      setTimeout(() => {
        loadAnalyses();
        loadRecommendedAnalyses();
        loadTelegramMessages();
        setStatus('');
      }, 2000);
    } catch (error) {
      setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const testTelegramNotification = async () => {
    setLoading(true);
    try {
      await axios.post(`${API}/test-telegram-notification`);
      setStatus('📱 Notificação de teste enviada para o Telegram!');
      setTimeout(() => {
        loadTelegramMessages();
        setStatus('');
      }, 3000);
    } catch (error) {
      setStatus(`Erro no teste: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const addManualGame = async () => {
    if (!manualGame.trim()) {
      setStatus('Digite um jogo no formato "Time A x Time B"');
      setTimeout(() => setStatus(''), 3000);
      return;
    }

    setLoading(true);
    try {
      const response = await axios.post(`${API}/manual-game`, {
        game_text: manualGame,
        league: manualLeague,
        current_minute: 15
      });
      
      // Armazenar resultado da análise
      setLastAnalysisResult(response.data);
      
      setStatus(`✅ ${response.data.message}`);
      setManualGame('');
      
      setTimeout(() => {
        loadAnalyses();
        loadRecommendedAnalyses();
        loadTelegramMessages();
        setStatus('');
      }, 2000);
    } catch (error) {
      setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const toggleSystemMode = async () => {
    const newMode = systemMode === 'real' ? 'fictional' : 'real';
    setLoading(true);
    try {
      await axios.post(`${API}/system-mode`, { mode: newMode });
      setSystemMode(newMode);
      setStatus(`Sistema alterado para modo ${newMode.toUpperCase()}`);
      setTimeout(() => {
        loadAnalyses();
        loadRecommendedAnalyses();
        setStatus('');
      }, 2000);
    } catch (error) {
      setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const clearAnalyses = async () => {
    if (window.confirm('Tem certeza que deseja limpar todas as análises e mensagens do frontend?')) {
      try {
        console.log('Iniciando limpeza das análises...');
        
        // Limpar análises do backend
        const response = await axios.delete(`${API}/live-analyses`);
        console.log('Resposta do backend:', response.data);
        
        // Limpar dados do frontend (state local)
        setAnalyses([]);
        setRecommendedAnalyses([]);
        setTelegramMessages([]);
        setLastAnalysisResult(null);
        
        console.log('Estados limpos no frontend');
        
        setStatus('✅ Análises e mensagens removidas do frontend!');
        setTimeout(() => setStatus(''), 3000);
      } catch (error) {
        console.error('Erro na limpeza:', error);
        setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
        setTimeout(() => setStatus(''), 5000);
      }
    }
  };

  const updateScraperSettings = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/scraper/settings`, scraperSettings);
      setStatus('⚙️ Configurações do scraper atualizadas!');
      
      if (response.data.warning) {
        setStatus(`⚠️ ${response.data.warning}`);
      }
      
      setTimeout(() => setStatus(''), 4000);
    } catch (error) {
      setStatus(`Erro: ${error.response?.data?.detail || error.message}`);
      setTimeout(() => setStatus(''), 5000);
    }
    setLoading(false);
  };

  const handleRateLimitChange = (value) => {
    const numValue = parseInt(value);
    setScraperSettings({...scraperSettings, bet365_rate_limit_seconds: numValue});
    setShowRateLimitWarning(numValue < 600);
  };

  const formatDateTime = (dateString) => {
    return new Date(dateString).toLocaleString('pt-BR');
  };

  const formatProbability = (prob) => {
    return (prob * 100).toFixed(1) + '%';
  };

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Header */}
      <div className="bg-green-600 text-white p-6 shadow-lg">
        <div className="max-w-7xl mx-auto">
          <h1 className="text-3xl font-bold flex items-center">
            <span className="mr-3">⚽</span>
            Bot Rogerin.Tips Peladeiro - Bet365
          </h1>
          <p className="mt-2 text-green-100">
            Monitoramento inteligente - Mais de 0.5 Gols no 1º Tempo (Todas as Ligas)
          </p>
        </div>
      </div>

      <div className="max-w-7xl mx-auto p-6">
        
        {/* Status Message */}
        {status && (
          <div className={`mb-6 p-4 rounded-lg ${
            status.includes('Erro') ? 'bg-red-100 text-red-700 border border-red-300' : 
            'bg-green-100 text-green-700 border border-green-300'
          }`}>
            {status}
          </div>
        )}

        {/* Configuration Section */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
            <span className="mr-2">⚙️</span>
            Configuração do Bot
          </h2>
          
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Chat ID do Grupo Telegram
              </label>
              <input
                type="text"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                placeholder="Ex: -1001234567890"
                value={settings.group_chat_id}
                onChange={(e) => setSettings({...settings, group_chat_id: e.target.value})}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Probabilidade Mínima (%)
              </label>
              <input
                type="number"
                min="50"
                max="95"
                step="5"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                value={settings.min_probability_threshold * 100}
                onChange={(e) => setSettings({...settings, min_probability_threshold: parseFloat(e.target.value) / 100})}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Odd Mínima
              </label>
              <input
                type="number"
                min="1.1"
                max="3.0"
                step="0.1"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                value={settings.min_odd_threshold}
                onChange={(e) => setSettings({...settings, min_odd_threshold: parseFloat(e.target.value)})}
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Intervalo de Verificação (minutos)
              </label>
              <select
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                value={settings.check_interval_minutes}
                onChange={(e) => setSettings({...settings, check_interval_minutes: parseInt(e.target.value)})}
              >
                <option value={2}>2 minutos (Recomendado para AO VIVO)</option>
                <option value={5}>5 minutos</option>
                <option value={10}>10 minutos</option>
                <option value={15}>15 minutos</option>
              </select>
            </div>
          </div>
          
          <div className="flex gap-4 mt-6">
            <button
              onClick={configureBot}
              disabled={loading || !settings.group_chat_id}
              className="bg-green-600 text-white px-6 py-2 rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Configurando...' : 'Salvar Configuração'}
            </button>
            
            {botConfigured && (
              <>
                <button
                  onClick={runManualCheck}
                  disabled={loading}
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed mr-3"
                >
                  {loading ? 'Verificando...' : 'Verificação Manual'}
                </button>
                
                <button
                  onClick={testTelegramNotification}
                  disabled={loading}
                  className="bg-purple-600 text-white px-6 py-2 rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Enviando...' : '📱 Teste Telegram'}
                </button>
              </>
            )}
          </div>
        </div>

        {/* Scraper Configuration Section */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
            <span className="mr-2">🔧</span>
            Configurações do Scraper
          </h2>
          
          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Rate Limit do Bet365 (segundos)
              </label>
              <input
                type="number"
                min="60"
                max="3600"
                step="60"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                placeholder="600"
                value={scraperSettings.bet365_rate_limit_seconds}
                onChange={(e) => handleRateLimitChange(e.target.value)}
              />
              <p className="text-xs text-gray-500 mt-1">
                Intervalo entre requisições ao Bet365 (recomendado: 600s = 10 minutos)
              </p>
              
              {showRateLimitWarning && (
                <div className="mt-2 p-3 bg-yellow-100 border border-yellow-300 rounded-lg">
                  <div className="flex items-center">
                    <span className="text-yellow-600 mr-2">⚠️</span>
                    <p className="text-sm text-yellow-800">
                      <strong>Atenção:</strong> Não é recomendado definir valores abaixo de 10 minutos (600 segundos). 
                      Isso pode resultar em bloqueio do IP ou violação dos termos de serviço do Bet365.
                    </p>
                  </div>
                </div>
              )}
            </div>
            
            <div className="flex items-end">
              <button
                onClick={updateScraperSettings}
                disabled={loading}
                className="bg-orange-600 text-white px-6 py-2 rounded-lg hover:bg-orange-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Salvando...' : 'Salvar Configurações'}
              </button>
            </div>
          </div>
        </div>

        {/* System Mode and Manual Input Section */}
        <div className="grid md:grid-cols-2 gap-6 mb-8">
          {/* System Mode Toggle */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
              <span className="mr-2">{systemMode === 'real' ? '🔴' : '🎭'}</span>
              Modo do Sistema
            </h2>
            
            <div className="flex items-center justify-between">
              <div>
                <p className="text-lg font-semibold">
                  {systemMode === 'real' ? 'MODO REAL' : 'MODO FICTÍCIO'}
                </p>
                <p className="text-sm text-gray-600">
                  {systemMode === 'real' ? 'Dados da API-Football' : 'Dados simulados para teste'}
                </p>
              </div>
              
              <button
                onClick={toggleSystemMode}
                disabled={loading}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  systemMode === 'real' 
                    ? 'bg-green-100 text-green-800 hover:bg-green-200' 
                    : 'bg-orange-100 text-orange-800 hover:bg-orange-200'
                } disabled:opacity-50`}
              >
                {loading ? 'Alterando...' : 'Alternar Modo'}
              </button>
            </div>
          </div>

          {/* Manual Game Input */}
          <div className="bg-white rounded-lg shadow-lg p-6">
            <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
              <span className="mr-2">⚽</span>
              Adicionar Jogo Manual
            </h2>
            
            <div className="space-y-4">
              <div>
                <input
                  type="text"
                  placeholder="Ex: Manchester City x Liverpool"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  value={manualGame}
                  onChange={(e) => setManualGame(e.target.value)}
                />
                <p className="text-xs text-gray-500 mt-1">
                  Formato: "Time A x Time B" ou "Time A vs Time B"
                </p>
              </div>
              
              <div>
                <input
                  type="text"
                  placeholder="Liga (opcional)"
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  value={manualLeague}
                  onChange={(e) => setManualLeague(e.target.value)}
                />
              </div>
              
              <button
                onClick={addManualGame}
                disabled={loading || !manualGame.trim()}
                className="w-full bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Adicionando...' : 'Adicionar Jogo'}
              </button>
            </div>
          </div>
        </div>

        {/* Manual Analysis Result */}
        {lastAnalysisResult && (
          <div className="bg-white rounded-lg shadow-lg p-6 mb-8 border-l-4 border-blue-500">
            <h2 className="text-xl font-bold text-gray-800 mb-4 flex items-center">
              <span className="mr-2">🎯</span>
              Resultado da Análise Manual
            </h2>
            
            <div className="grid md:grid-cols-2 gap-6">
              {/* Game Info */}
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-800 mb-2">Informações do Jogo</h3>
                <div className="space-y-2 text-sm">
                  <p><span className="font-medium">Jogo:</span> {lastAnalysisResult.game_info.home_team} x {lastAnalysisResult.game_info.away_team}</p>
                  <p><span className="font-medium">Liga:</span> {lastAnalysisResult.game_info.league}</p>
                  <p><span className="font-medium">Tempo:</span> {lastAnalysisResult.game_info.current_minute}min (1º Tempo)</p>
                </div>
              </div>
              
              {/* Analysis Result */}
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="font-semibold text-gray-800 mb-2">Análise do Algoritmo</h3>
                <div className="space-y-2 text-sm">
                  <p><span className="font-medium">Probabilidade:</span> {lastAnalysisResult.analysis_result.probability}</p>
                  <p><span className="font-medium">Odd Recomendada:</span> {lastAnalysisResult.analysis_result.recommended_odd.toFixed(2)}</p>
                </div>
              </div>
            </div>
            
            {/* API Verification Result */}
            {lastAnalysisResult.api_verification && (
              <div className="mt-4">
                <div className={`p-3 rounded-lg border ${
                  lastAnalysisResult.api_verification.found 
                    ? 'bg-green-50 border-green-200' 
                    : lastAnalysisResult.api_verification.status === 'skipped'
                    ? 'bg-blue-50 border-blue-200'
                    : 'bg-yellow-50 border-yellow-200'
                }`}>
                  <h4 className="font-semibold text-sm mb-1">Verificação na API:</h4>
                  <p className="text-sm">{lastAnalysisResult.api_verification.reason}</p>
                  {lastAnalysisResult.api_verification.game_details && (
                    <div className="mt-2 text-xs text-gray-600">
                      <p>Status: {lastAnalysisResult.api_verification.game_details.status} | 
                         Placar: {lastAnalysisResult.api_verification.game_details.score} | 
                         {lastAnalysisResult.api_verification.game_details.minute}min</p>
                    </div>
                  )}
                </div>
              </div>
            )}
            
            {/* Recommendation Status */}
            <div className="mt-6 text-center">
              <div className={`inline-flex items-center px-6 py-3 rounded-lg text-lg font-bold ${
                lastAnalysisResult.analysis_result.recommended
                  ? 'bg-green-100 text-green-800 border border-green-300'
                  : 'bg-red-100 text-red-800 border border-red-300'
              }`}>
                {lastAnalysisResult.analysis_result.recommendation_status}
              </div>
              
              <p className="mt-2 text-sm text-gray-600">
                <span className="font-medium">Motivo:</span> {lastAnalysisResult.analysis_result.recommendation_reason}
              </p>
              
              {lastAnalysisResult.notification_info && (
                <p className="mt-2 text-sm text-gray-500">
                  <span className="font-medium">Telegram:</span> {lastAnalysisResult.notification_info.message}
                </p>
              )}
            </div>
            
            {/* Close Button */}
            <div className="mt-4 text-center">
              <button
                onClick={() => setLastAnalysisResult(null)}
                className="text-gray-500 hover:text-gray-700 text-sm"
              >
                Fechar resultado
              </button>
            </div>
          </div>
        )}

        {/* Results Statistics */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
            <span className="mr-2">📊</span>
            Estatísticas de Resultados
          </h2>
          
          <div className="grid md:grid-cols-4 gap-6">
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <div className="text-3xl font-bold text-blue-600">{resultsStats.total_games || 0}</div>
              <div className="text-sm text-gray-600">Total de Jogos</div>
            </div>
            
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <div className="text-3xl font-bold text-green-600">{resultsStats.hits || 0}</div>
              <div className="text-sm text-gray-600">Acertos ✅</div>
            </div>
            
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <div className="text-3xl font-bold text-red-600">{resultsStats.misses || 0}</div>
              <div className="text-sm text-gray-600">Erros ❌</div>
            </div>
            
            <div className="text-center p-4 bg-purple-50 rounded-lg">
              <div className="text-3xl font-bold text-purple-600">{resultsStats.accuracy || 0}%</div>
              <div className="text-sm text-gray-600">Precisão</div>
            </div>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid md:grid-cols-5 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-blue-100 rounded-lg">
                <span className="text-2xl">📊</span>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Análises</p>
                <p className="text-2xl font-bold text-gray-900">{analyses.length}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-green-100 rounded-lg">
                <span className="text-2xl">✅</span>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Recomendadas</p>
                <p className="text-2xl font-bold text-green-600">{recommendedAnalyses.length}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-purple-100 rounded-lg">
                <span className="text-2xl">💬</span>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Notificações</p>
                <p className="text-2xl font-bold text-purple-600">{telegramMessages.length}</p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-orange-100 rounded-lg">
                <span className="text-2xl">⚽</span>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Jogos Elegíveis</p>
                <p className="text-2xl font-bold text-orange-600">{liveGamesCount.eligible_games_count}</p>
                <p className="text-xs text-gray-500">
                  {liveGamesCount.total_live_games} total · {liveGamesCount.mode}
                </p>
              </div>
            </div>
          </div>
          
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center">
              <div className="p-2 bg-yellow-100 rounded-lg">
                <span className="text-2xl">{botConfigured ? '🟢' : '🔴'}</span>
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Status</p>
                <p className="text-sm font-bold text-gray-900">
                  {botConfigured ? 'Ativo' : 'Configurar'}
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Live Games Section */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-800 flex items-center">
              <span className="mr-2">🔴</span>
              Jogos Elegíveis Ao Vivo ({liveGamesCount.mode})
            </h2>
            <div className="flex items-center space-x-4">
              <div className="text-sm text-gray-500">
                Atualizado: {liveGamesCount.timestamp ? 
                  new Date(liveGamesCount.timestamp).toLocaleTimeString('pt-BR') : 
                  'Carregando...'
                }
              </div>
              <button
                onClick={loadLiveGamesCount}
                className="bg-blue-500 text-white px-3 py-1 rounded-lg hover:bg-blue-600 text-sm"
              >
                🔄 Atualizar
              </button>
            </div>
          </div>
          
          {/* API Sources Info */}
          {liveGamesCount.api_sources && Object.keys(liveGamesCount.api_sources).length > 0 && (
            <div className="mb-4 p-3 bg-gray-50 rounded-lg">
              <h3 className="text-sm font-medium text-gray-700 mb-2">📊 Fontes de Dados:</h3>
              <div className="flex flex-wrap gap-2">
                {Object.entries(liveGamesCount.api_sources).map(([source, count]) => (
                  <span key={source} className="inline-flex items-center px-2 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
                    {source}: {count} jogos
                  </span>
                ))}
              </div>
            </div>
          )}
          
          {liveGamesCount.eligible_games.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <span className="text-4xl mb-4 block">⚽</span>
              <p>Nenhum jogo elegível encontrado no momento.</p>
              <p className="text-sm mt-2">
                Critérios: {liveGamesCount.criteria || '0x0, 1º Tempo, ≤21 minutos'}
              </p>
              <p className="text-xs mt-1 text-gray-400">
                Total de jogos ao vivo: {liveGamesCount.total_live_games}
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Jogo</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Liga</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Placar</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Tempo</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Fonte</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {liveGamesCount.eligible_games.map((game, index) => (
                    <tr key={index} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="font-medium text-gray-900">
                          {game.home_team} vs {game.away_team}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {game.league}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
                          {game.score}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                          {game.minute}min (1ºT)
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-purple-100 text-purple-800">
                          {game.source || 'N/A'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-orange-100 text-orange-800">
                          🔴 Ao Vivo
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Recommended Analyses */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-800 flex items-center">
              <span className="mr-2">⭐</span>
              Análises Recomendadas ({systemMode === 'real' ? 'REAL' : 'FICTÍCIO'})
            </h2>
            <button
              onClick={clearAnalyses}
              className="bg-red-500 text-white px-4 py-2 rounded-lg hover:bg-red-600 text-sm"
            >
              Limpar Análises
            </button>
          </div>
          
          {recommendedAnalyses.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <span className="text-4xl mb-4 block">🔍</span>
              <p>Nenhuma análise recomendada encontrada.</p>
              <p className="text-sm mt-2">O bot está monitorando jogos automaticamente.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Jogo</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Liga</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Probabilidade</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Odd</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Horário</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {recommendedAnalyses.map((analysis) => (
                    <tr key={analysis.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="font-medium text-gray-900">
                          {analysis.home_team} vs {analysis.away_team}
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {analysis.league}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
                          {formatProbability(analysis.probability_score)}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                          {analysis.recommended_odd?.toFixed(2) || 'N/A'}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {analysis.current_minute}min (1ºT)
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${
                          analysis.notified ? 'bg-blue-100 text-blue-800' : 'bg-yellow-100 text-yellow-800'
                        }`}>
                          {analysis.notified ? 'Notificado' : 'Pendente'}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Recent Telegram Messages */}
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center">
            <span className="mr-2">💬</span>
            Mensagens Recentes
          </h2>
          
          {telegramMessages.length === 0 ? (
            <div className="text-center py-8 text-gray-500">
              <span className="text-4xl mb-4 block">📱</span>
              <p>Nenhuma mensagem enviada ainda.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {telegramMessages.slice(0, 5).map((message) => (
                <div key={message.id} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <span className="text-sm text-gray-500">Chat: {message.chat_id}</span>
                    <span className="text-sm text-gray-500">{formatDateTime(message.sent_at)}</span>
                  </div>
                  <div className="text-sm text-gray-700 whitespace-pre-line bg-gray-50 p-3 rounded">
                    {message.message}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BotDashboard />
    </div>
  );
}

export default App;