"""
risk_control.py — Gestão de Risco
Controla limites e valida operações
"""

import json
import logging
from datetime import datetime, timezone, timedelta
from pathlib import Path
from config_bot import cfg

logger = logging.getLogger(__name__)


class RiskControl:
    """Controlador de risco com estado persistido"""
    
    def __init__(self):
        cfg.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self.state_file = cfg.DAILY_STATE_FILE
        self.state = self._load_state()
    
    def _load_state(self) -> dict:
        """Carrega estado do dia"""
        try:
            if self.state_file.exists():
                with open(self.state_file, "r") as f:
                    data = json.load(f)
                today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
                if data.get("date") == today:
                    logger.info(f"Estado carregado: P&L=${data.get('pnl_usd', 0):.2f}")
                    return data
        except Exception as e:
            logger.warning(f"Erro ao carregar estado: {e}")
        
        return self._fresh_state()
    
    def _fresh_state(self) -> dict:
        """Cria novo estado do dia"""
        return {
            "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "pnl_usd": 0.0,
            "trades_count": 0,
            "wins": 0,
            "losses": 0,
            "last_loss_time": None,
            "open_positions": 0,
            "blocked": False,
            "block_reason": "",
        }
    
    def _save_state(self):
        """Salva estado"""
        try:
            with open(self.state_file, "w") as f:
                json.dump(self.state, f, indent=2)
        except Exception as e:
            logger.error(f"Erro ao salvar estado: {e}")
    
    def check_new_day(self):
        """Verifica e reseta se novo dia"""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if self.state.get("date") != today:
            logger.info(f"♻️ Novo dia: {today}")
            self.state = self._fresh_state()
            self._save_state()
    
    def can_trade(self) -> tuple[bool, str]:
        """
        Verifica se pode abrir nova posição
        
        Returns:
            (pode_operar, motivo)
        """
        self.check_new_day()
        
        # Bloqueio manual
        if self.state.get("blocked"):
            return False, f"🔒 {self.state.get('block_reason', 'Bloqueado')}"
        
        # Limite de perda diária
        pnl = self.state.get("pnl_usd", 0)
        if pnl <= -cfg.DAILY_LOSS_LIMIT_USD:
            reason = f"Limite de perda atingido: ${pnl:.2f}"
            self.block(reason)
            return False, f"🛑 {reason}"
        
        # Máximo de posições
        open_pos = self.state.get("open_positions", 0)
        if open_pos >= cfg.MAX_OPEN_POSITIONS:
            return False, f"⚠️ Máximo de posições: {open_pos}/{cfg.MAX_OPEN_POSITIONS}"
        
        # Cooldown após perda
        last_loss = self.state.get("last_loss_time")
        if last_loss:
            try:
                last_loss_dt = datetime.fromisoformat(last_loss)
                cooldown_end = last_loss_dt + timedelta(minutes=cfg.COOLDOWN_AFTER_LOSS_MINUTES)
                now = datetime.now(timezone.utc)
                if now < cooldown_end:
                    remaining = int((cooldown_end - now).total_seconds() / 60)
                    return False, f"⏳ Cooldown: {remaining}min restantes"
            except Exception:
                pass
        
        return True, "✅ OK"
    
    def validate_order(self, amount_usd: float) -> tuple[bool, str]:
        """Valida parâmetros da ordem"""
        if amount_usd < 1.0:
            return False, f"❌ Valor mínimo: $1.00 (recebido: ${amount_usd:.2f})"
        
        if amount_usd > cfg.DAILY_LOSS_LIMIT_USD:
            return False, f"❌ Valor maior que limite diário"
        
        return True, "✅ OK"
    
    def record_trade_entry(self, amount_usd: float):
        """Registra abertura de posição"""
        self.state["trades_count"] += 1
        self.state["open_positions"] += 1
        self._save_state()
    
    def record_trade_result(self, pnl_usd: float):
        """Registra resultado de trade"""
        self.state["pnl_usd"] = round(self.state["pnl_usd"] + pnl_usd, 4)
        self.state["open_positions"] = max(0, self.state["open_positions"] - 1)
        
        if pnl_usd < 0:
            self.state["losses"] += 1
            self.state["last_loss_time"] = datetime.now(timezone.utc).isoformat()
        else:
            self.state["wins"] += 1
        
        self._save_state()
    
    def block(self, reason: str):
        """Bloqueia novas entradas"""
        self.state["blocked"] = True
        self.state["block_reason"] = reason
        self._save_state()
        logger.warning(f"🔒 BLOQUEADO: {reason}")
    
    def get_summary(self) -> str:
        """Resumo do estado atual"""
        wins = self.state.get("wins", 0)
        losses = self.state.get("losses", 0)
        total = wins + losses
        winrate = (wins / total * 100) if total > 0 else 0
        pnl = self.state.get("pnl_usd", 0)
        trades = self.state.get("trades_count", 0)
        open_pos = self.state.get("open_positions", 0)
        
        return (
            f"📅 {self.state['date']} | "
            f"P&L: ${pnl:+.2f} | "
            f"Trades: {trades} | "
            f"W/L: {wins}/{losses} ({winrate:.0f}%) | "
            f"Abertas: {open_pos}"
        )
