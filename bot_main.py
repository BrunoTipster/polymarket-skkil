"""
bot_main.py — Loop Principal do Bot
Sistema automatizado de trading Polymarket
"""

import sys
import time
import signal
import logging
import argparse
from datetime import datetime, timezone

from config_bot import cfg
from authenticator import build_client
from market_detector import scan_markets, scan_temperature_events
from weather_api import get_forecast, extract_city_from_question
from edge_calculator import calculate_edge, SignalType
from order_executor import OrderExecutor
from risk_control import RiskControl
import telegram_alerts as tg

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(cfg.LOGS_DIR / "bot.log", encoding="utf-8"),
    ],
)

logging.getLogger("urllib3").setLevel(logging.WARNING)
logging.getLogger("web3").setLevel(logging.WARNING)

logger = logging.getLogger("bot_main")

# Estado global
_running = True
_signals_executed_today = set()


def _shutdown_handler(sig, frame):
    """Graceful shutdown"""
    global _running
    logger.info("🔴 Shutdown recebido...")
    _running = False


signal.signal(signal.SIGINT, _shutdown_handler)
signal.signal(signal.SIGTERM, _shutdown_handler)


def main_loop(args):
    """Loop principal do bot"""
    global _running, _signals_executed_today
    
    cfg.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # Validação
    errors = cfg.validate()
    if errors and not args.scan_only:
        for err in errors:
            logger.error(f"  ❌ {err}")
        logger.error("Configure o .env corretamente")
        sys.exit(1)
    
    cfg.print_summary()
    
    # Autenticação
    logger.info("🔐 Autenticando...")
    try:
        clob = build_client()
        logger.info("✅ Autenticado!")
    except Exception as e:
        logger.error(f"❌ Falha na autenticação: {e}")
        tg.error_alert(f"Falha na autenticação: {e}")
        if not args.scan_only:
            sys.exit(1)
        clob = None
    
    if args.test_auth:
        logger.info("✅ Teste de autenticação OK")
        return
    
    # Inicialização
    risk = RiskControl()
    executor = OrderExecutor(clob) if (not cfg.PAPER_TRADING and clob) else None
    
    tg.bot_started()
    logger.info(f"🚀 Bot iniciado! Modo: {'PAPER' if cfg.PAPER_TRADING else 'LIVE'}")
    
    if args.scan_only:
        _run_scan_only()
        return
    
    # Loop principal
    last_report_date = ""
    
    while _running:
        try:
            now = datetime.now(timezone.utc)
            today = now.strftime("%Y-%m-%d")
            
            # Reset diário
            if today != last_report_date:
                last_report_date = today
                _signals_executed_today.clear()
                risk.check_new_day()
                logger.info(f"📅 Novo dia: {today}")
                tg.daily_report(risk.get_summary())
            
            # Gera sinais
            signals = _generate_signals()
            
            if not signals:
                logger.info("Nenhum sinal neste ciclo")
            else:
                # Processa sinais
                for signal in signals:
                    if not _running:
                        break
                    
                    condition_id = signal.condition_id
                    
                    # Evita duplicatas
                    if condition_id in _signals_executed_today:
                        continue
                    
                    # Notifica sinal
                    tg.signal_detected(signal)
                    
                    # Verifica risco
                    can_trade, reason = risk.can_trade()
                    if not can_trade:
                        logger.warning(f"Trade bloqueado: {reason}")
                        tg.risk_blocked(reason)
                        break
                    
                    valid_order, order_reason = risk.validate_order(cfg.ENTRY_AMOUNT_USD)
                    if not valid_order:
                        logger.warning(f"Ordem inválida: {order_reason}")
                        continue
                    
                    # Executa
                    if cfg.PAPER_TRADING:
                        logger.info(f"[PAPER] Simulando trade: {signal.city} {signal.signal.value}")
                        risk.record_trade_entry(cfg.ENTRY_AMOUNT_USD)
                        _signals_executed_today.add(condition_id)
                        tg.order_executed(
                            signal=signal,
                            trade_id=f"PAPER-{condition_id[:8]}",
                            side=signal.signal.value,
                            amount=cfg.ENTRY_AMOUNT_USD,
                            price=signal.market_prob_yes,
                        )
                    else:
                        result = executor.execute(signal)
                        if result:
                            risk.record_trade_entry(cfg.ENTRY_AMOUNT_USD)
                            _signals_executed_today.add(condition_id)
                            tg.order_executed(
                                signal=signal,
                                trade_id=result["trade_id"],
                                side=result["side"],
                                amount=float(result["amount_usd"]),
                                price=float(result.get("fill_price", 0) or 0),
                            )
                            logger.info(f"[LIVE] ✅ Trade {result['trade_id']} executado")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Erro no ciclo: {e}", exc_info=True)
            tg.error_alert(f"Erro: {e}")
            time.sleep(30)
        
        # Aguarda próximo ciclo
        logger.info(f"💤 Próximo ciclo em {cfg.LOOP_INTERVAL_SECONDS}s...")
        for _ in range(cfg.LOOP_INTERVAL_SECONDS):
            if not _running:
                break
            time.sleep(1)
    
    # Shutdown
    logger.info("Bot encerrado")
    tg.bot_stopped("Shutdown normal")


def _generate_signals() -> list:
    """Gera sinais de trading"""
    signals = []
    
    # Tenta eventos de temperatura primeiro (negRisk)
    try:
        events = scan_temperature_events()
        for opp in events:
            city = opp.get("city", "")
            forecast = get_forecast(city)
            if not forecast:
                continue
            
            # Cria sinal a partir da oportunidade
            from edge_calculator import TradingSignal, SignalType
            
            edge_pct = opp.get("edge_pct", 0)
            if abs(edge_pct) < cfg.MIN_EDGE_PERCENT:
                continue
            
            signal_type = SignalType.BUY_YES if edge_pct > 0 else SignalType.BUY_NO
            
            signal = TradingSignal(
                signal=signal_type,
                market_question=opp.get("question", ""),
                condition_id=opp.get("condition_id", ""),
                city=city,
                real_prob_yes=opp.get("real_prob_yes", 0.5),
                market_prob_yes=opp.get("market_prob_yes", 0.5),
                edge_yes=edge_pct,
                edge_no=-edge_pct,
                yes_token_id=opp.get("yes_token_id", ""),
                no_token_id=opp.get("no_token_id", ""),
                confidence=opp.get("confidence", 0),
                reasoning=f"Evento negRisk: {opp.get('range_desc', '')}",
                forecast=forecast,
            )
            signals.append(signal)
    except Exception as e:
        logger.error(f"Erro ao processar eventos: {e}")
    
    # Fallback: mercados individuais
    if not signals:
        try:
            markets = scan_markets()
            for market in markets:
                question = market.get("question", "")
                city = extract_city_from_question(question)
                if not city:
                    continue
                
                forecast = get_forecast(city)
                if not forecast:
                    continue
                
                signal = calculate_edge(market, forecast)
                if signal.signal != SignalType.SKIP:
                    signals.append(signal)
        except Exception as e:
            logger.error(f"Erro ao processar mercados: {e}")
    
    # Ordena por edge
    signals.sort(key=lambda s: abs(s.edge_yes), reverse=True)
    
    if signals:
        logger.info(f"✅ {len(signals)} sinais gerados")
    
    return signals


def _run_scan_only():
    """Modo scan-only: apenas exibe mercados"""
    logger.info("📡 Modo SCAN ONLY")
    
    while _running:
        signals = _generate_signals()
        
        if signals:
            logger.info(f"\n📊 {len(signals)} sinais:")
            for s in signals:
                logger.info(f"  {s.signal.value} | {s.formatted_summary()}")
                logger.info(f"  {s.market_question[:80]}")
                logger.info(f"  {s.reasoning}\n")
        
        logger.info(f"💤 Próximo scan em {cfg.MARKET_SCAN_INTERVAL_MINUTES}min...")
        for _ in range(cfg.MARKET_SCAN_INTERVAL_MINUTES * 60):
            if not _running:
                break
            time.sleep(1)


def parse_args():
    """Parse argumentos CLI"""
    parser = argparse.ArgumentParser(description="Polymarket Bot - Skill IA")
    parser.add_argument("--paper", action="store_true", help="Força modo paper trading")
    parser.add_argument("--live", action="store_true", help="Força live trading")
    parser.add_argument("--scan-only", action="store_true", help="Apenas scan, sem executar")
    parser.add_argument("--test-auth", action="store_true", help="Testa autenticação e sai")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    
    # Sobrescreve modo se especificado
    if args.paper:
        import os
        os.environ["PAPER_TRADING"] = "true"
        cfg.PAPER_TRADING = True
        logger.info("⚙️ Modo PAPER forçado")
    elif args.live:
        import os
        os.environ["PAPER_TRADING"] = "false"
        cfg.PAPER_TRADING = False
        logger.warning("🔴 LIVE TRADING ativado")
    
    main_loop(args)
