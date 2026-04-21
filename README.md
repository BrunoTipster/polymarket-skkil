# 🤖 SKILL IA - BOT POLYMARKET AUTOMATIZADO

## 📋 VISÃO GERAL

Sistema automatizado de trading na Polymarket focado em mercados de clima.
Detecta oportunidades com edge positivo e executa trades automaticamente.

## 🎯 FUNCIONALIDADES

✅ **Detecção Automática de Oportunidades**
- Escaneia mercados de temperatura (Celsius e Fahrenheit)
- Suporta mercados negRisk (múltiplos outcomes)
- Calcula edge real vs mercado usando dados meteorológicos

✅ **Execução Inteligente**
- Market Orders (FOK) para execução garantida
- Take Profit e Stop Loss automáticos
- Gestão de risco integrada

✅ **Fontes de Dados**
- Open-Meteo (previsões meteorológicas)
- Weather Underground (dados oficiais)
- Polymarket Gamma API (mercados)

✅ **Segurança**
- Modo Paper Trading para testes
- Limites de perda diária
- Cooldown após perdas
- Máximo de posições abertas

## 📁 ARQUIVOS ESSENCIAIS

```
skill_ia/
├── README.md                    # Este arquivo
├── config_bot.py               # Configuração centralizada
├── authenticator.py            # Autenticação Polymarket
├── weather_api.py              # Coleta de dados meteorológicos
├── market_detector.py          # Detecção de mercados
├── edge_calculator.py          # Cálculo de vantagem
├── order_executor.py           # Execução de ordens
├── risk_control.py             # Gestão de risco
├── telegram_alerts.py          # Notificações
├── bot_main.py                 # Loop principal
└── requirements_minimal.txt    # Dependências mínimas
```

## 🚀 INSTALAÇÃO RÁPIDA

### 1. Instalar Dependências
```bash
pip install -r requirements_minimal.txt
```

### 2. Configurar .env
```bash
# Copie .env.example e preencha:
PRIVATE_KEY=0xSUA_CHAVE_PRIVADA
WALLET_TYPE=EOA
PAPER_TRADING=true
ENTRY_AMOUNT_USD=1.00
TELEGRAM_TOKEN=seu_token
TELEGRAM_CHAT_ID=seu_chat_id
```

### 3. Executar
```bash
# Modo Paper (simulação)
python bot_main.py --paper

# Modo Live (CUIDADO!)
python bot_main.py --live

# Apenas scan (sem executar)
python bot_main.py --scan-only
```

## ⚙️ CONFIGURAÇÕES PRINCIPAIS

### Risco
- `ENTRY_AMOUNT_USD`: Valor por trade (padrão: $1.00)
- `DAILY_LOSS_LIMIT_USD`: Limite de perda diária (padrão: $10.00)
- `MAX_OPEN_POSITIONS`: Máximo de posições simultâneas (padrão: 5)
- `MIN_EDGE_PERCENT`: Edge mínimo para operar (padrão: 15%)

### Execução
- `TAKE_PROFIT_PCT`: Fecha posição com lucro (padrão: 15%)
- `STOP_LOSS_PCT`: Fecha posição com perda (padrão: 8%)
- `COOLDOWN_AFTER_LOSS_MINUTES`: Pausa após perda (padrão: 30min)

### Loop
- `LOOP_INTERVAL_SECONDS`: Intervalo entre ciclos (padrão: 60s)
- `MARKET_SCAN_INTERVAL_MINUTES`: Intervalo de scan (padrão: 5min)

## 🎯 COMO FUNCIONA

### 1. DETECÇÃO
```
Scan de Mercados → Filtros → Mercados de Clima
                              ↓
                    Extrai Cidade + Threshold
                              ↓
                    Busca Previsão Meteorológica
```

### 2. ANÁLISE
```
Previsão Real → Probabilidade Real
Preço Mercado → Probabilidade Mercado
                      ↓
            Edge = Real - Mercado
                      ↓
            Edge > 15% ? → SINAL
```

### 3. EXECUÇÃO
```
Sinal → Valida Risco → Executa FOK → Monitora
                                        ↓
                              Take Profit / Stop Loss
```

## 📊 EXEMPLO DE OPERAÇÃO

```
Mercado: "Will Seoul temperature be 14°C on April 22?"
Preço Mercado: $0.08 (8%)
Previsão Real: 25% (Open-Meteo)
Edge: +17% → BUY YES

Entrada: $1.00 @ $0.08
Take Profit: $0.092 (+15%)
Stop Loss: $0.074 (-8%)
```

## 🔍 MONITORAMENTO

### Logs
- `logs/bot.log`: Log completo do bot
- `logs/trades.csv`: Histórico de trades reais
- `logs/paper_trades.csv`: Histórico de simulações
- `logs/daily_state.json`: Estado diário (P&L, posições)

### Telegram
Recebe alertas em tempo real:
- 🤖 Bot iniciado/parado
- 📊 Sinais detectados
- ✅ Ordens executadas
- 🎯 Take Profit / 🛑 Stop Loss
- 📅 Relatório diário

## ⚠️ AVISOS IMPORTANTES

### Paper Trading
- **SEMPRE teste primeiro em modo paper**
- Simula execução sem gastar dinheiro real
- Usa preços reais do mercado

### Live Trading
- **RISCO REAL de perda de capital**
- Comece com valores pequenos ($1-5)
- Configure limites de perda adequados
- Monitore constantemente

### Segurança
- **NUNCA compartilhe sua PRIVATE_KEY**
- Use carteira dedicada para o bot
- Mantenha saldo limitado na carteira
- Revise logs regularmente

## 🛠️ TROUBLESHOOTING

### Bot não detecta mercados
- Verifique conexão com Gamma API
- Confirme que há mercados de clima ativos
- Ajuste `MIN_MARKET_VOLUME_USD` se necessário

### Sem dados meteorológicos
- Open-Meteo pode estar offline
- Verifique coordenadas da cidade em `weather_api.py`
- Adicione API key do OpenWeatherMap como backup

### Ordens não executam
- Verifique saldo USDC na carteira
- Confirme que `PAPER_TRADING=false` para live
- Revise logs para erros de autenticação

### Edge calculado incorretamente
- Confirme que cidade foi detectada corretamente
- Verifique se previsão é para data correta
- Ajuste `MIN_EDGE_PERCENT` se muito restritivo

## 📈 OTIMIZAÇÕES FUTURAS

- [ ] Suporte a mais tipos de mercados climáticos
- [ ] Machine Learning para ajuste de probabilidades
- [ ] Backtesting com dados históricos
- [ ] Dashboard web para monitoramento
- [ ] Integração com mais fontes meteorológicas
- [ ] Suporte a múltiplas carteiras

## 📞 SUPORTE

Para dúvidas ou problemas:
1. Revise este README
2. Consulte logs em `logs/bot.log`
3. Verifique configurações no `.env`
4. Teste em modo `--scan-only` primeiro

## 📄 LICENÇA

Uso pessoal. Trading envolve risco de perda de capital.
Use por sua conta e risco.

---

**Versão**: 1.0.0  
**Última Atualização**: Abril 2026  
**Status**: ✅ Produção (testado em paper trading)
