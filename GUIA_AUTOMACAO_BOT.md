# 📚 GUIA COMPLETO DE AUTOMAÇÃO DE BOTS

## 🎯 OBJETIVO DESTE GUIA

Este documento serve como **TEMPLATE UNIVERSAL** para criar qualquer bot de trading automatizado.
Use este guia toda vez que precisar automatizar um novo bot.

---

## 📋 ESTRUTURA PADRÃO DE UM BOT AUTOMATIZADO

### 1️⃣ ARQUIVOS ESSENCIAIS (MÍNIMO)

```
bot_project/
├── README.md                    # Documentação do projeto
├── .env.example                 # Template de configuração
├── .env                         # Configuração real (NÃO commitar)
├── requirements.txt             # Dependências Python
├── config_bot.py               # Configuração centralizada
├── authenticator.py            # Autenticação na plataforma
├── data_fetcher.py             # Coleta de dados externos
├── market_scanner.py           # Detecção de oportunidades
├── signal_generator.py         # Geração de sinais de trading
├── order_executor.py           # Execução de ordens
├── risk_manager.py             # Gestão de risco
├── notifier.py                 # Notificações (Telegram/Discord)
├── bot_main.py                 # Loop principal
└── logs/                       # Logs e histórico
    ├── bot.log
    ├── trades.csv
    └── daily_state.json
```

---

## 🔧 COMPONENTES OBRIGATÓRIOS

### ✅ 1. CONFIGURAÇÃO CENTRALIZADA (`config_bot.py`)

**O QUE DEVE TER:**
```python
class BotConfig:
    # ═══ CREDENCIAIS ═══
    API_KEY = os.getenv("API_KEY")
    API_SECRET = os.getenv("API_SECRET")
    PRIVATE_KEY = os.getenv("PRIVATE_KEY")
    
    # ═══ MODO ═══
    PAPER_TRADING = os.getenv("PAPER_TRADING", "true").lower() == "true"
    
    # ═══ RISCO ═══
    ENTRY_AMOUNT = float(os.getenv("ENTRY_AMOUNT", "1.00"))
    DAILY_LOSS_LIMIT = float(os.getenv("DAILY_LOSS_LIMIT", "10.00"))
    MAX_OPEN_POSITIONS = int(os.getenv("MAX_OPEN_POSITIONS", "5"))
    MIN_EDGE_PERCENT = float(os.getenv("MIN_EDGE_PERCENT", "15.0"))
    TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", "15.0"))
    STOP_LOSS_PCT = float(os.getenv("STOP_LOSS_PCT", "8.0"))
    
    # ═══ NOTIFICAÇÕES ═══
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    # ═══ LOOP ═══
    LOOP_INTERVAL_SECONDS = int(os.getenv("LOOP_INTERVAL_SECONDS", "60"))
    
    @classmethod
    def validate(cls) -> list[str]:
        """Valida configurações críticas"""
        errors = []
        if not cls.API_KEY:
            errors.append("API_KEY não configurada")
        return errors
```

**POR QUÊ:**
- Centraliza todas as configurações
- Facilita mudanças sem alterar código
- Permite validação antes de iniciar

---

### ✅ 2. AUTENTICAÇÃO (`authenticator.py`)

**O QUE DEVE TER:**
```python
def build_client():
    """
    Autentica na plataforma e retorna client pronto
    
    Fluxo:
    1. Carrega credenciais do .env
    2. Tenta cache de sessão (se disponível)
    3. Autentica via API
    4. Salva sessão para reuso
    5. Retorna client autenticado
    """
    # Implementação específica da plataforma
    pass
```

**CHECKLIST:**
- [ ] Carrega credenciais do .env
- [ ] Implementa cache de sessão
- [ ] Trata erros de autenticação
- [ ] Retorna client pronto para uso
- [ ] Loga status de autenticação

---

### ✅ 3. COLETA DE DADOS (`data_fetcher.py`)

**O QUE DEVE TER:**
```python
@dataclass
class ExternalData:
    """Dados externos processados"""
    source: str
    timestamp: datetime
    # Campos específicos do tipo de dado
    
def fetch_data(params) -> Optional[ExternalData]:
    """
    Coleta dados de fonte externa
    
    Fontes comuns:
    - APIs meteorológicas (Open-Meteo, OpenWeather)
    - APIs financeiras (CoinGecko, Alpha Vantage)
    - APIs esportivas (The Odds API)
    - Web scraping (quando necessário)
    """
    pass
```

**CHECKLIST:**
- [ ] Implementa retry com backoff
- [ ] Cache de dados (evita chamadas duplicadas)
- [ ] Timeout configurável
- [ ] Tratamento de erros robusto
- [ ] Logging de todas as chamadas

---

### ✅ 4. DETECÇÃO DE MERCADOS (`market_scanner.py`)

**O QUE DEVE TER:**
```python
def scan_markets() -> list[dict]:
    """
    Escaneia e filtra mercados relevantes
    
    Filtros comuns:
    - Palavras-chave no título
    - Volume mínimo
    - Liquidez mínima
    - Prazo de resolução
    - Spread máximo
    """
    pass

def _is_relevant_market(market: dict) -> bool:
    """Verifica se mercado é relevante"""
    pass

def _extract_market_data(market: dict) -> dict:
    """Extrai dados padronizados do mercado"""
    pass
```

**CHECKLIST:**
- [ ] Filtra por palavras-chave
- [ ] Valida volume/liquidez
- [ ] Extrai tokens/IDs necessários
- [ ] Calcula spread
- [ ] Ordena por relevância

---

### ✅ 5. GERAÇÃO DE SINAIS (`signal_generator.py`)

**O QUE DEVE TER:**
```python
class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    SKIP = "SKIP"

@dataclass
class TradingSignal:
    signal: SignalType
    market_id: str
    entry_price: float
    edge_percent: float
    confidence: float
    reasoning: str

def generate_signal(market: dict, external_data) -> TradingSignal:
    """
    Gera sinal de trading
    
    Lógica:
    1. Calcula probabilidade real (dados externos)
    2. Compara com probabilidade do mercado
    3. Calcula edge = real - mercado
    4. Se edge > threshold → gera sinal
    """
    pass
```

**CHECKLIST:**
- [ ] Calcula edge corretamente
- [ ] Valida edge mínimo
- [ ] Calcula confiança do sinal
- [ ] Gera reasoning explicativo
- [ ] Retorna SKIP se não qualificar

---

### ✅ 6. EXECUÇÃO DE ORDENS (`order_executor.py`)

**O QUE DEVE TER:**
```python
class OrderExecutor:
    def execute(self, signal: TradingSignal) -> Optional[dict]:
        """
        Executa ordem na plataforma
        
        Fluxo:
        1. Valida saldo
        2. Cria ordem (Market ou Limit)
        3. Envia para plataforma
        4. Aguarda confirmação
        5. Registra em CSV
        6. Retorna resultado
        """
        pass
    
    def _execute_market_order(self, params) -> dict:
        """Executa ordem a mercado (FOK)"""
        pass
    
    def _log_trade(self, trade_data: dict):
        """Registra trade em CSV"""
        pass
```

**CHECKLIST:**
- [ ] Valida saldo antes de executar
- [ ] Implementa retry com backoff
- [ ] Registra todas as ordens (sucesso e falha)
- [ ] Retorna dados padronizados
- [ ] Trata erros específicos da plataforma

---

### ✅ 7. GESTÃO DE RISCO (`risk_manager.py`)

**O QUE DEVE TER:**
```python
class RiskManager:
    def can_trade(self) -> tuple[bool, str]:
        """
        Verifica se pode abrir nova posição
        
        Validações:
        - Limite de perda diária
        - Máximo de posições abertas
        - Cooldown após perda
        - Bloqueio manual
        """
        pass
    
    def validate_order(self, amount: float) -> tuple[bool, str]:
        """Valida parâmetros da ordem"""
        pass
    
    def record_trade_entry(self, amount: float):
        """Registra abertura de posição"""
        pass
    
    def record_trade_result(self, pnl: float):
        """Registra resultado (P&L)"""
        pass
```

**CHECKLIST:**
- [ ] Estado persistido em JSON
- [ ] Reset automático diário
- [ ] Limite de perda diária
- [ ] Máximo de posições
- [ ] Cooldown configurável
- [ ] Bloqueio manual

---

### ✅ 8. NOTIFICAÇÕES (`notifier.py`)

**O QUE DEVE TER:**
```python
def bot_started():
    """Alerta de bot iniciado"""
    pass

def signal_detected(signal):
    """Alerta de sinal detectado"""
    pass

def order_executed(trade_data):
    """Alerta de ordem executada"""
    pass

def risk_blocked(reason):
    """Alerta de bloqueio por risco"""
    pass

def daily_report(summary):
    """Relatório diário"""
    pass

def error_alert(error_msg):
    """Alerta de erro crítico"""
    pass
```

**CHECKLIST:**
- [ ] Telegram configurado
- [ ] Mensagens formatadas (HTML/Markdown)
- [ ] Timestamp em todas as mensagens
- [ ] Tratamento de erros de envio
- [ ] Rate limiting (evita spam)

---

### ✅ 9. LOOP PRINCIPAL (`bot_main.py`)

**O QUE DEVE TER:**
```python
def main_loop():
    """
    Loop principal do bot
    
    Fluxo:
    1. Autentica
    2. Inicializa componentes
    3. Loop infinito:
       a. Verifica novo dia (reset)
       b. Escaneia mercados
       c. Coleta dados externos
       d. Gera sinais
       e. Valida risco
       f. Executa ordens
       g. Aguarda próximo ciclo
    4. Graceful shutdown
    """
    pass

def _shutdown_handler(sig, frame):
    """Handler para SIGINT/SIGTERM"""
    pass
```

**CHECKLIST:**
- [ ] Graceful shutdown (CTRL+C)
- [ ] Reset diário automático
- [ ] Tratamento de exceções no loop
- [ ] Logging de todos os eventos
- [ ] Argumentos CLI (--paper, --live, --scan-only)

---

## 🔌 APIS COMUNS POR TIPO DE BOT

### 📊 BOTS DE PREVISÃO DE MERCADO

**Polymarket / Prediction Markets:**
- **Gamma API**: `https://gamma-api.polymarket.com`
  - `/markets` - Lista mercados
  - `/events` - Lista eventos
- **CLOB API**: `https://clob.polymarket.com`
  - Order book, execução de ordens
- **Data API**: `https://data-api.polymarket.com`
  - Posições, histórico

**Dados Externos:**
- **Open-Meteo**: `https://api.open-meteo.com/v1/forecast`
  - Previsões meteorológicas (grátis)
- **Weather Underground**: `https://api.weather.com`
  - Dados oficiais de temperatura
- **OpenWeatherMap**: `https://api.openweathermap.org`
  - Clima atual e previsão

---

### 💰 BOTS DE CRIPTO

**Exchanges:**
- **Binance**: `https://api.binance.com`
- **Coinbase**: `https://api.coinbase.com`
- **Kraken**: `https://api.kraken.com`

**Dados de Mercado:**
- **CoinGecko**: `https://api.coingecko.com/api/v3`
- **CoinMarketCap**: `https://pro-api.coinmarketcap.com`

**On-Chain:**
- **Etherscan**: `https://api.etherscan.io/api`
- **Polygonscan**: `https://api.polygonscan.com/api`

---

### ⚽ BOTS DE APOSTAS ESPORTIVAS

**Odds:**
- **The Odds API**: `https://api.the-odds-api.com`
- **API-Football**: `https://api-football-v1.p.rapidapi.com`

**Estatísticas:**
- **SportsData.io**: `https://api.sportsdata.io`
- **ESPN API**: (não oficial)

---

### 📈 BOTS DE AÇÕES/FOREX

**Dados de Mercado:**
- **Alpha Vantage**: `https://www.alphavantage.co/query`
- **Yahoo Finance**: `https://query1.finance.yahoo.com`
- **IEX Cloud**: `https://cloud.iexapis.com`

**Execução:**
- **Alpaca**: `https://api.alpaca.markets`
- **Interactive Brokers**: API própria

---

## 🎨 TEMPLATE DE .env

```bash
# ═══════════════════════════════════════════════════════════════
# CONFIGURAÇÃO DO BOT - [NOME DO BOT]
# ═══════════════════════════════════════════════════════════════

# ═══ CREDENCIAIS DA PLATAFORMA ═══
API_KEY=
API_SECRET=
PRIVATE_KEY=

# ═══ MODO ═══
PAPER_TRADING=true

# ═══ RISCO ═══
ENTRY_AMOUNT=1.00
DAILY_LOSS_LIMIT=10.00
MAX_OPEN_POSITIONS=5
MIN_EDGE_PERCENT=15.0
TAKE_PROFIT_PCT=15.0
STOP_LOSS_PCT=8.0
COOLDOWN_AFTER_LOSS_MINUTES=30

# ═══ NOTIFICAÇÕES ═══
TELEGRAM_TOKEN=
TELEGRAM_CHAT_ID=

# ═══ LOOP ═══
LOOP_INTERVAL_SECONDS=60
SCAN_INTERVAL_MINUTES=5

# ═══ APIS EXTERNAS ═══
OPENWEATHER_API_KEY=
COINGECKO_API_KEY=
# Adicione outras APIs conforme necessário
```

---

## 📝 CHECKLIST COMPLETO DE AUTOMAÇÃO

### ANTES DE COMEÇAR
- [ ] Definir tipo de bot (previsão, cripto, esportes, etc.)
- [ ] Identificar plataforma de trading
- [ ] Listar APIs de dados necessárias
- [ ] Criar conta nas plataformas
- [ ] Obter API keys

### ESTRUTURA DO PROJETO
- [ ] Criar pasta do projeto
- [ ] Criar estrutura de arquivos
- [ ] Inicializar git
- [ ] Criar .gitignore (incluir .env, logs/, __pycache__)
- [ ] Criar README.md

### CONFIGURAÇÃO
- [ ] Criar .env.example
- [ ] Criar config_bot.py
- [ ] Implementar validação de config
- [ ] Testar carregamento de variáveis

### AUTENTICAÇÃO
- [ ] Implementar authenticator.py
- [ ] Testar autenticação
- [ ] Implementar cache de sessão
- [ ] Adicionar tratamento de erros

### COLETA DE DADOS
- [ ] Implementar data_fetcher.py
- [ ] Testar APIs externas
- [ ] Implementar cache
- [ ] Adicionar retry logic

### DETECÇÃO DE MERCADOS
- [ ] Implementar market_scanner.py
- [ ] Definir filtros relevantes
- [ ] Testar detecção
- [ ] Validar dados extraídos

### GERAÇÃO DE SINAIS
- [ ] Implementar signal_generator.py
- [ ] Definir lógica de edge
- [ ] Testar cálculos
- [ ] Validar sinais gerados

### EXECUÇÃO
- [ ] Implementar order_executor.py
- [ ] Testar em modo paper
- [ ] Implementar logging de trades
- [ ] Validar execução

### GESTÃO DE RISCO
- [ ] Implementar risk_manager.py
- [ ] Testar limites
- [ ] Implementar persistência de estado
- [ ] Validar reset diário

### NOTIFICAÇÕES
- [ ] Implementar notifier.py
- [ ] Configurar Telegram
- [ ] Testar todas as mensagens
- [ ] Validar formatação

### LOOP PRINCIPAL
- [ ] Implementar bot_main.py
- [ ] Adicionar argumentos CLI
- [ ] Implementar graceful shutdown
- [ ] Testar ciclo completo

### TESTES
- [ ] Testar modo --scan-only
- [ ] Testar modo --paper
- [ ] Validar logs
- [ ] Verificar CSV de trades
- [ ] Testar reset diário
- [ ] Testar limites de risco

### DOCUMENTAÇÃO
- [ ] Completar README.md
- [ ] Documentar todas as funções
- [ ] Criar guia de instalação
- [ ] Adicionar exemplos de uso

### DEPLOY
- [ ] Testar em ambiente de produção
- [ ] Configurar monitoramento
- [ ] Configurar backup de logs
- [ ] Documentar procedimentos de emergência

---

## 🚀 COMANDOS PADRÃO

```bash
# Instalação
pip install -r requirements.txt

# Configuração
cp .env.example .env
# Editar .env com suas credenciais

# Testes
python bot_main.py --test-auth        # Testa autenticação
python bot_main.py --scan-only        # Apenas scan
python bot_main.py --paper            # Modo simulação

# Produção
python bot_main.py --live             # CUIDADO: trading real!

# Monitoramento
tail -f logs/bot.log                  # Acompanha logs
```

---

## 📊 ESTRUTURA DE LOGS

### bot.log
```
2026-04-21 10:30:00 [INFO] bot_main — 🚀 Bot iniciado! Modo: PAPER
2026-04-21 10:30:05 [INFO] market_scanner — 🔍 Escaneando mercados...
2026-04-21 10:30:10 [INFO] signal_generator — 📊 SINAL: BUY YES | Edge: +17.6%
2026-04-21 10:30:15 [INFO] order_executor — ✅ Trade PAPER-001 executado
```

### trades.csv
```csv
trade_id,timestamp,market,side,amount_usd,entry_price,status,edge_pct,pnl_usd
PAPER-001,2026-04-21T10:30:15Z,Seoul 14°C,YES,1.00,0.08,OPEN,17.6,
```

### daily_state.json
```json
{
  "date": "2026-04-21",
  "pnl_usd": 0.0,
  "trades_count": 1,
  "wins": 0,
  "losses": 0,
  "open_positions": 1,
  "blocked": false
}
```

---

## ⚠️ BOAS PRÁTICAS

### SEGURANÇA
✅ **FAZER:**
- Usar .env para credenciais
- Adicionar .env ao .gitignore
- Usar carteira dedicada para o bot
- Começar com valores pequenos
- Testar SEMPRE em paper primeiro

❌ **NÃO FAZER:**
- Commitar credenciais no git
- Usar carteira principal
- Pular testes em paper
- Ignorar limites de risco

### CÓDIGO
✅ **FAZER:**
- Documentar todas as funções
- Usar type hints
- Implementar logging completo
- Tratar todos os erros
- Usar dataclasses para dados estruturados

❌ **NÃO FAZER:**
- Deixar código sem documentação
- Ignorar exceções
- Usar variáveis globais excessivamente
- Hardcodar valores

### OPERAÇÃO
✅ **FAZER:**
- Monitorar logs regularmente
- Revisar trades diariamente
- Ajustar parâmetros baseado em dados
- Manter backup de logs
- Documentar mudanças

❌ **NÃO FAZER:**
- Deixar bot rodando sem supervisão inicial
- Ignorar alertas de erro
- Mudar parâmetros sem testar
- Deletar logs antigos

---

## 🎯 MÉTRICAS DE SUCESSO

### TÉCNICAS
- Taxa de uptime > 99%
- Tempo de resposta < 5s
- Taxa de erro < 1%
- Cobertura de logs 100%

### FINANCEIRAS
- Winrate > 55%
- ROI médio > 10%
- Drawdown máximo < 20%
- Sharpe ratio > 1.0

### OPERACIONAIS
- Tempo de detecção < 1min
- Tempo de execução < 10s
- Alertas respondidos < 5min

---

## 📚 RECURSOS ADICIONAIS

### DOCUMENTAÇÃO
- [Polymarket API Docs](https://docs.polymarket.com)
- [Open-Meteo API](https://open-meteo.com/en/docs)
- [Telegram Bot API](https://core.telegram.org/bots/api)

### FERRAMENTAS
- **Postman**: Testar APIs
- **ngrok**: Webhooks locais
- **PM2**: Process manager para produção
- **Grafana**: Dashboards de monitoramento

### COMUNIDADES
- Discord de trading bots
- Reddit r/algotrading
- GitHub Discussions

---

## 🔄 FLUXO COMPLETO DE AUTOMAÇÃO

```
1. PLANEJAMENTO
   ├─ Definir objetivo do bot
   ├─ Escolher plataforma
   ├─ Identificar APIs necessárias
   └─ Definir estratégia de trading

2. SETUP
   ├─ Criar estrutura de arquivos
   ├─ Configurar .env
   ├─ Instalar dependências
   └─ Configurar git

3. DESENVOLVIMENTO
   ├─ Implementar autenticação
   ├─ Implementar coleta de dados
   ├─ Implementar detecção de mercados
   ├─ Implementar geração de sinais
   ├─ Implementar execução
   ├─ Implementar gestão de risco
   ├─ Implementar notificações
   └─ Implementar loop principal

4. TESTES
   ├─ Testar autenticação
   ├─ Testar coleta de dados
   ├─ Testar detecção
   ├─ Testar sinais
   ├─ Testar execução (paper)
   ├─ Testar limites de risco
   └─ Testar ciclo completo

5. DEPLOY
   ├─ Configurar servidor/VPS
   ├─ Configurar monitoramento
   ├─ Iniciar em modo paper
   ├─ Validar por 7 dias
   └─ Migrar para live (se aprovado)

6. MANUTENÇÃO
   ├─ Monitorar diariamente
   ├─ Revisar logs semanalmente
   ├─ Ajustar parâmetros mensalmente
   └─ Atualizar dependências trimestralmente
```

---

## 📦 TEMPLATE DE requirements.txt

```txt
# Cliente da plataforma
py-clob-client>=0.18.0          # Para Polymarket
# binance>=1.0.0                # Para Binance
# ccxt>=4.0.0                   # Para múltiplas exchanges

# Configuração
python-dotenv>=1.0.0

# HTTP
requests>=2.31.0

# Blockchain (se necessário)
web3>=6.0.0

# Cálculos
scipy>=1.10.0
numpy>=1.24.0

# Data/Time
python-dateutil>=2.8.0

# Logging (opcional)
colorlog>=6.7.0

# Monitoramento (opcional)
prometheus-client>=0.17.0
```

---

## 🎓 CONCLUSÃO

Este guia fornece a estrutura completa para automatizar qualquer bot de trading.

**LEMBRE-SE:**
1. Sempre teste em paper primeiro
2. Comece com valores pequenos
3. Monitore constantemente
4. Documente tudo
5. Aprenda com os erros

**BOA SORTE! 🚀**

---

*Última atualização: Abril 2026*
*Versão: 1.0.0*
