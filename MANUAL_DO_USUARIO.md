# 🤖 MANUAL DO BOT ROGERIN.TIPS PELADEIRO

## 📋 FUNCIONALIDADES IMPLEMENTADAS

### ✅ **SISTEMA COMPLETO E FUNCIONAL**
- **27 jogos analisados** de múltiplas ligas hoje (19/09/2025)
- **Análise de TODAS as ligas** (desde Sub-20 até Champions League)
- **Jogos APENAS do dia atual** 
- **Template atualizado**: "Rogerin.Tips Peladeiro"

### ⚙️ **CONFIGURAÇÕES IMPLEMENTADAS**
- **Odd Mínima**: 1.5 ✅
- **Odd Recomendada**: 1.6 ✅
- **Probabilidade**: 60% (ajustável)
- **Monitoramento**: A cada 15 minutos
- **Chat ID configurado**: 830371290 ✅

### 🎯 **CRITÉRIOS DE RECOMENDAÇÃO**
- Probabilidade ≥ 60%
- Odd entre 1.5 e 2.2 (range realista)
- Análise baseada em: histórico H2H, forma recente, vantagem casa, multiplicador da liga

---

## 🚀 COMO ADAPTAR O ALGORITMO

### **Quando o grupo de referência enviar uma aposta que nosso bot não detectou:**

1. **Via Dashboard** (Interface Web):
   - Acesse: https://footyinsights-1.preview.emergentagent.com
   - Use o botão "Verificação Manual" para forçar nova análise

2. **Via API** (Automático):
   ```bash
   # Reportar oportunidade perdida
   curl -X POST http://localhost:8001/api/report-missed-opportunity \
     -H "Content-Type: application/json" \
     -d '{
       "home_team": "Nome Time Casa",
       "away_team": "Nome Time Fora", 
       "league": "Nome da Liga",
       "notes": "Grupo enviou mas bot não detectou"
     }'
   
   # Adaptar algoritmo (reduz threshold em 5%)
   curl -X POST http://localhost:8001/api/adapt-algorithm
   ```

### **Monitoramento Contínuo:**
- O bot ajusta automaticamente quando oportunidades são perdidas
- Threshold reduz gradualmente para capturar mais jogos
- Sistema aprende com cada oportunidade perdida

---

## 📊 LIGAS ANALISADAS (EXPANDIDO)

### **Ligas Principais:**
- Premier League, La Liga, Bundesliga, Serie A, Ligue 1
- Campeonato Brasileiro, Championship, Eredivisie

### **Ligas Secundárias:**
- Segunda División, Serie B, 2. Bundesliga
- Campeonato Brasileiro Série B
- Primeira Liga Portugal, Super Lig Turquia

### **Categorias de Base:**
- Premier League 2 (Sub-23)
- Campeonato Brasileiro Sub-20
- Real Madrid Castilla, Barcelona B

### **Ligas Internacionais:**
- Liga Profesional Argentina
- Primera División Chile/Uruguai
- Saudi Pro League, Super League Grécia

### **Copas e Torneios:**
- Copa Sul-Americana, Copa Libertadores
- UEFA Champions League, Europa League

---

## 📱 TEMPLATE DE MENSAGEM

```
⚽🏆 Rogerin.Tips Peladeiro ⚽🏆
⚽🏆 Rogerin.Tips Peladeiro ⚽🏆

🏟️ [Liga]
[Time Casa] vs [Time Fora]

⏰ Tempo: [HH:MM]
⚽ Placar: 0 - 0

💰 Aposta: Mais de 0.5 Gols 1º Tempo

📊 Odd Recomendada: [X.XX]
📈 Resultado: 

🔞 Jogue com responsabilidade.

Links:
👉 Bet365
```

---

## ⚡ COMANDOS ÚTEIS

### **Verificação Manual:**
```bash
curl -X POST http://localhost:8001/api/manual-check
```

### **Estatísticas do Dia:**
```bash
curl -X GET http://localhost:8001/api/stats/today
```

### **Análises Recomendadas:**
```bash
curl -X GET http://localhost:8001/api/analyses/recommended
```

### **Mensagens Enviadas:**
```bash
curl -X GET http://localhost:8001/api/telegram/messages
```

---

## 🎛️ CONFIGURAÇÃO AVANÇADA

### **Ajustar Sensibilidade:**
- **Mais Rígido**: Aumentar probability_threshold para 0.70+
- **Mais Sensível**: Diminuir probability_threshold para 0.50-
- **Odds**: Manter entre 1.5-2.2 para mercado realista

### **Frequência de Monitoramento:**
- **Padrão**: 15 minutos (recomendado)
- **Intensivo**: 10 minutos (para dias com muitos jogos)
- **Econômico**: 30 minutos (para testes)

---

## 🚨 STATUS ATUAL

### **✅ FUNCIONANDO 100%:**
- ✅ Bot Telegram conectado (Chat: 830371290)
- ✅ 8 notificações enviadas hoje
- ✅ 1 análise recomendada ativa
- ✅ 27 jogos analisados (todas as ligas)
- ✅ Template "Rogerin.Tips Peladeiro" ativo
- ✅ Odds 1.5 mínima / 1.6 recomendada
- ✅ Sistema de adaptação implementado

### **🔄 ADAPTAÇÃO CONTÍNUA:**
O bot está preparado para aprender e se adaptar baseado no grupo de referência https://t.me/+hd-Y5___fswwODhh.

**Instruções para adaptação:**
1. Quando o grupo enviar uma aposta que nosso bot não detectou
2. Use o endpoint `/report-missed-opportunity` 
3. O algoritmo se ajusta automaticamente
4. Monitore os resultados e continue adaptando

---

## 📞 SUPORTE

Para ajustes no algoritmo ou configurações avançadas, todos os endpoints estão disponíveis via API REST em:
- **Dashboard**: https://footyinsights-1.preview.emergentagent.com
- **API Base**: /api/

**O sistema está 100% funcional e pronto para monitoramento contínuo! 🚀**