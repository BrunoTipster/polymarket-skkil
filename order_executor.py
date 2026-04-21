"""
order_executor.py — Execução de Ordens
Market Orders (FOK) para execução garantida
"""

import csv
import logging
from datetime import datetime, timezone
from typing import Optional
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import MarketOrderArgs, OrderType
from edge_calculator import TradingSignal, SignalType
from config_bot import cfg

logger = logging.getLogger(__name__)


class OrderExecutor:
    """Executor de ordens reais (Market Orders FOK)"""
    
    FIELDNAMES = [
        "trade_id", "timestamp", "market", "condition_id", "city",
        "side", "amount_usd", "shares", "entry_price", "fill_price",
        "order_id", "tx_hash", "status", "edge_pct", "confidence"
    ]
    
    def __init__(self, clob: ClobClient):
        self.clob = clob
        self._trade_counter = 0
        cfg.LOGS_DIR.mkdir(parents=True, exist_ok=True)
        self._init_csv()
    
    def _init_csv(self):
        """Inicializa arquivo CSV de trades"""
        if not cfg.TRADES_FILE.exists():
            with open(cfg.TRADES_FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
                writer.writeheader()
    
    def _next_id(self) -> str:
        """Gera ID único para trade"""
        self._trade_counter += 1
        ts = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        return f"LIVE-{ts}-{self._trade_counter:04d}"
    
    def execute(self, signal: TradingSignal) -> Optional[dict]:
        """
        Executa ordem a mercado (FOK)
        
        Args:
            signal: Sinal de trading
        
        Returns:
            Dict com resultado ou None se falhar
        """
        if cfg.PAPER_TRADING:
            raise RuntimeError("OrderExecutor chamado em modo PAPER!")
        
        # Determina token e side
        if signal.signal == SignalType.BUY_YES:
            token_id = signal.yes_token_id
            side_label = "YES"
        elif signal.signal == SignalType.BUY_NO:
            token_id = signal.no_token_id
            side_label = "NO"
        else:
            return None
        
        if not token_id:
            logger.error(f"Token ID não encontrado para {side_label}")
            return None
        
        trade_id = self._next_id()
        amount = cfg.ENTRY_AMOUNT_USD
        
        # Verifica saldo
        balance = self._get_balance()
        if balance < amount:
            logger.error(f"Saldo insuficiente: ${balance:.2f} < ${amount:.2f}")
            return None
        
        # Executa FOK BUY
        logger.info(f"[LIVE] 🚀 ABRINDO {side_label} ${amount:.2f} | {signal.market_question[:50]}")
        
        resp = self._execute_fok_buy(token_id, amount)
        
        if resp is None:
            logger.error(f"[LIVE] FOK BUY falhou")
            self._log_trade({
                "trade_id": trade_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "market": signal.market_question[:80],
                "condition_id": signal.condition_id,
                "city": signal.city,
                "side": side_label,
                "amount_usd": f"{amount:.4f}",
                "shares": "", "entry_price": "", "fill_price": "",
                "order_id": "", "tx_hash": "",
                "status": "FAILED",
                "edge_pct": f"{signal.edge_yes:.2f}",
                "confidence": f"{signal.confidence:.1f}",
            })
            return None
        
        # Processa resposta
        taking = resp.get("takingAmount", "0") or "0"
        order_id = resp.get("orderID", "")
        tx_list = resp.get("transactionsHashes", [])
        tx_hash = tx_list[0] if tx_list else ""
        fill_price = amount / float(taking) if float(taking) > 0 else 0
        
        result = {
            "trade_id": trade_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "market": signal.market_question[:80],
            "condition_id": signal.condition_id,
            "city": signal.city,
            "side": side_label,
            "amount_usd": f"{amount:.4f}",
            "shares": taking,
            "entry_price": f"{signal.market_prob_yes:.4f}",
            "fill_price": f"{fill_price:.4f}",
            "order_id": order_id,
            "tx_hash": tx_hash,
            "status": "FILLED",
            "edge_pct": f"{signal.edge_yes:.2f}",
            "confidence": f"{signal.confidence:.1f}",
        }
        
        self._log_trade(result)
        logger.info(f"[LIVE] ✅ POSIÇÃO ABERTA! {trade_id} | {taking} shares @ {fill_price:.3f}")
        return result
    
    def _execute_fok_buy(self, token_id: str, amount: float) -> Optional[dict]:
        """Executa Market Order FOK"""
        MAX_RETRIES = 3
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                logger.info(f"[FOK] tentativa {attempt}/{MAX_RETRIES}")
                market_args = MarketOrderArgs(
                    token_id=token_id,
                    amount=amount,
                    side="BUY",
                    order_type=OrderType.FOK,
                )
                signed = self.clob.create_market_order(market_args)
                resp = self.clob.post_order(signed, orderType=OrderType.FOK)
                
                if resp and resp.get("success") and resp.get("status") == "matched":
                    return resp
                
                logger.warning(f"[FOK] sem fill: {resp}")
                
            except Exception as e:
                logger.error(f"[FOK] erro tentativa {attempt}: {e}")
                if "425" in str(e):
                    import time
                    time.sleep(30 * attempt)
        
        return None
    
    def _get_balance(self) -> float:
        """Obtém saldo USDC"""
        try:
            from py_clob_client.clob_types import BalanceAllowanceParams, AssetType
            res = self.clob.get_balance_allowance(
                params=BalanceAllowanceParams(asset_type=AssetType.COLLATERAL)
            )
            data = res if isinstance(res, dict) else res.__dict__
            raw = int(data.get("balance", 0))
            return round(raw / 1_000_000, 6)
        except Exception as e:
            logger.error(f"Erro ao obter saldo: {e}")
            return 0.0
    
    def _log_trade(self, row: dict):
        """Registra trade no CSV"""
        with open(cfg.TRADES_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=self.FIELDNAMES)
            writer.writerow(row)
