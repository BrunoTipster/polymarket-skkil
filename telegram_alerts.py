"""
telegram_alerts.py — Notificações via Telegram
Alertas formatados em tempo real
"""

import logging
import requests
from datetime import datetime, timezone
from config_bot import cfg

logger = logging.getLogger(__name__)

ENDPOINT = f"https://api.telegram.org/bot{cfg.TELEGRAM_TOKEN}/sendMessage"
MODE = "🟡 PAPER" if cfg.PAPER_TRADING else "🔴 LIVE"


def _send(text: str) -> bool:
    """Envia mensagem para Telegram"""
    if not cfg.TELEGRAM_TOKEN or not cfg.TELEGRAM_CHAT_ID:
        logger.warning("Telegram não configurado")
        return False
    
    try:
        resp = requests.post(
            ENDPOINT,
            json={"chat_id": cfg.TELEGRAM_CHAT_ID, "text": text, "parse_mode": "HTML"},
            timeout=10,
        )
        resp.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Erro Telegram: {e}")
        return False


def _ts() -> str:
    """Timestamp formatado"""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def bot_started():
    """Alerta de bot iniciado"""
    _send(
        f"<b>🤖 BOT INICIADO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📊 Modo: <b>{MODE}</b>\n"
        f"💵 Entrada: <b>${cfg.ENTRY_AMOUNT_USD:.2f}</b>\n"
        f"🛑 Limite: <b>${cfg.DAILY_LOSS_LIMIT_USD:.2f}</b>\n"
        f"📈 Edge mín: <b>{cfg.MIN_EDGE_PERCENT:.0f}%</b>\n"
        f"📍 Max pos: <b>{cfg.MAX_OPEN_POSITIONS}</b>\n\n"
        f"🕐 {_ts()}"
    )


def bot_stopped(reason: str = "Manual"):
    """Alerta de bot parado"""
    _send(
        f"<b>🔴 BOT PARADO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📌 Motivo: {reason}\n\n"
        f"🕐 {_ts()}"
    )


def signal_detected(signal):
    """Alerta de sinal detectado"""
    arrow = "🟢 YES" if signal.signal.value == "BUY_YES" else "🔴 NO"
    _send(
        f"<b>📊 {MODE} — SINAL</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🏙️ {signal.city}\n"
        f"❓ {signal.market_question[:100]}\n\n"
        f"📡 Decisão: <b>{arrow}</b>\n"
        f"📉 Mercado: <b>{signal.market_prob_yes:.0%}</b>\n"
        f"🌤 Real: <b>{signal.real_prob_yes:.0%}</b>\n"
        f"⚡ Edge: <b>{signal.edge_yes:+.1f}%</b>\n"
        f"🎯 Conf: <b>{signal.confidence:.0f}%</b>\n\n"
        f"📝 {signal.reasoning[:150]}\n\n"
        f"🕐 {_ts()}"
    )


def order_executed(signal, trade_id: str, side: str, amount: float, price: float):
    """Alerta de ordem executada"""
    _send(
        f"<b>✅ {MODE} — EXECUTADO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"🆔 <code>{trade_id}</code>\n"
        f"🏙️ {signal.city}\n"
        f"❓ {signal.market_question[:70]}\n\n"
        f"📌 Lado: <b>{side}</b>\n"
        f"💵 Valor: <b>${amount:.2f}</b>\n"
        f"💲 Preço: <b>{price:.4f}</b>\n"
        f"⚡ Edge: <b>{signal.edge_yes:+.1f}%</b>\n\n"
        f"🕐 {_ts()}"
    )


def risk_blocked(reason: str):
    """Alerta de bloqueio por risco"""
    _send(
        f"<b>🛑 {MODE} — BLOQUEADO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"⚠️ {reason}\n\n"
        f"🕐 {_ts()}"
    )


def daily_report(summary: str):
    """Relatório diário"""
    _send(
        f"<b>📅 {MODE} — RELATÓRIO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"{summary}\n\n"
        f"🕐 {_ts()}"
    )


def error_alert(msg: str):
    """Alerta de erro"""
    _send(
        f"<b>❌ {MODE} — ERRO</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"⚠️ {msg[:300]}\n\n"
        f"🕐 {_ts()}"
    )
