"""
config_bot.py — Configuração Centralizada do Bot
Versão otimizada e simplificada
"""

import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR.parent / ".env")


class BotConfig:
    """Configuração centralizada do bot"""
    
    # ═══ REDE ═══
    HOST = "https://clob.polymarket.com"
    GAMMA_HOST = "https://gamma-api.polymarket.com"
    CHAIN_ID = int(os.getenv("CHAIN_ID", "137"))
    
    # ═══ CARTEIRA ═══
    PRIVATE_KEY = os.getenv("PRIVATE_KEY", "")
    WALLET_TYPE = os.getenv("WALLET_TYPE", "EOA").upper()
    FUNDER_ADDRESS = os.getenv("FUNDER_ADDRESS", "")
    
    # ═══ CREDENCIAIS L2 (auto-geradas) ═══
    POLY_API_KEY = os.getenv("POLY_API_KEY", "")
    POLY_API_SECRET = os.getenv("POLY_API_SECRET", "")
    POLY_API_PASSPHRASE = os.getenv("POLY_API_PASSPHRASE", "")
    
    # ═══ TELEGRAM ═══
    TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
    
    # ═══ MODO ═══
    PAPER_TRADING = os.getenv("PAPER_TRADING", "true").lower() == "true"
    
    # ═══ RISCO ═══
    ENTRY_AMOUNT_USD = float(os.getenv("ENTRY_AMOUNT_USD", "1.00"))
    DAILY_LOSS_LIMIT_USD = float(os.getenv("DAILY_LOSS_LIMIT_USD", "10.00"))
    MAX_OPEN_POSITIONS = int(os.getenv("MAX_OPEN_POSITIONS", "5"))
    MIN_EDGE_PERCENT = float(os.getenv("MIN_EDGE_PERCENT", "15.0"))
    MAX_SPREAD_PERCENT = float(os.getenv("MAX_SPREAD_PERCENT", "10.0"))
    MIN_MARKET_VOLUME_USD = float(os.getenv("MIN_MARKET_VOLUME_USD", "2000.0"))
    COOLDOWN_AFTER_LOSS_MINUTES = int(os.getenv("COOLDOWN_AFTER_LOSS_MINUTES", "30"))
    TAKE_PROFIT_PCT = float(os.getenv("TAKE_PROFIT_PCT", "15.0"))
    STOP_LOSS_PCT = float(os.getenv("STOP_LOSS_PCT", "8.0"))
    
    # ═══ LOOP ═══
    LOOP_INTERVAL_SECONDS = int(os.getenv("LOOP_INTERVAL_SECONDS", "60"))
    MARKET_SCAN_INTERVAL_MINUTES = int(os.getenv("MARKET_SCAN_INTERVAL_MINUTES", "5"))
    
    # ═══ PATHS ═══
    LOGS_DIR = BASE_DIR.parent / "logs"
    TRADES_FILE = LOGS_DIR / "trades.csv"
    PAPER_TRADES_FILE = LOGS_DIR / "paper_trades.csv"
    DAILY_STATE_FILE = LOGS_DIR / "daily_state.json"
    CREDENTIALS_FILE = BASE_DIR.parent / ".poly_creds.json"
    
    @classmethod
    def validate(cls) -> list[str]:
        """Valida configurações críticas"""
        errors = []
        
        if not cls.PRIVATE_KEY or cls.PRIVATE_KEY == "0xSUA_CHAVE_PRIVADA_AQUI":
            errors.append("PRIVATE_KEY não configurada")
        
        if cls.ENTRY_AMOUNT_USD < 1.0:
            errors.append("ENTRY_AMOUNT_USD deve ser >= 1.00")
        
        if cls.WALLET_TYPE not in ("EOA", "POLY_PROXY", "GNOSIS"):
            errors.append(f"WALLET_TYPE inválido: {cls.WALLET_TYPE}")
        
        return errors
    
    @classmethod
    def print_summary(cls):
        """Imprime resumo das configurações"""
        mode = "🟡 PAPER" if cls.PAPER_TRADING else "🔴 LIVE"
        print(f"""
╔═══════════════════════════════════════╗
║     POLYMARKET BOT - SKILL IA         ║
╠═══════════════════════════════════════╣
║ Modo:          {mode:<26}║
║ Carteira:      {cls.WALLET_TYPE:<26}║
║ Entrada:       ${cls.ENTRY_AMOUNT_USD:<25.2f}║
║ Limite Diário: ${cls.DAILY_LOSS_LIMIT_USD:<25.2f}║
║ Edge Mínimo:   {cls.MIN_EDGE_PERCENT:<25.1f}%║
║ Max Posições:  {cls.MAX_OPEN_POSITIONS:<26}║
╚═══════════════════════════════════════╝
""")


# Singleton
cfg = BotConfig()
