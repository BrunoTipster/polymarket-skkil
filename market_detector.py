"""
market_detector.py — Detecção de Mercados de Clima
Escaneia Polymarket e filtra oportunidades
"""

import logging
import requests
from datetime import datetime, timezone
from typing import Optional
from config_bot import cfg

logger = logging.getLogger(__name__)

GAMMA_BASE = "https://gamma-api.polymarket.com"

# Palavras-chave para mercados de clima
WEATHER_KEYWORDS = [
    "temperature", "degrees", "celsius", "fahrenheit", "°c", "°f",
    "rain", "snow", "storm", "heat", "cold", "weather"
]


def _is_weather_market(market: dict) -> bool:
    """Verifica se é mercado de clima"""
    question = (market.get("question") or "").lower()
    return any(kw in question for kw in WEATHER_KEYWORDS)


def _days_to_resolution(market: dict) -> float:
    """Calcula dias até resolução"""
    end_date_str = market.get("endDateIso") or market.get("endDate", "")
    if not end_date_str:
        return 999.0
    try:
        end = datetime.fromisoformat(str(end_date_str).replace("Z", "+00:00"))
        delta = (end - datetime.now(timezone.utc)).total_seconds() / 86400
        return max(delta, 0.0)
    except Exception:
        return 999.0


def scan_markets() -> list[dict]:
    """
    Escaneia mercados de clima ativos
    
    Returns:
        Lista de mercados filtrados e processados
    """
    logger.info("🔍 Escaneando mercados de clima...")
    
    try:
        # Busca mercados ativos
        resp = requests.get(
            f"{GAMMA_BASE}/markets",
            params={"limit": 200, "active": "true", "closed": "false"},
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        all_markets = data if isinstance(data, list) else data.get("markets", [])
        
        logger.info(f"  {len(all_markets)} mercados ativos encontrados")
        
        # Filtra mercados de clima
        weather_markets = []
        for market in all_markets:
            if not _is_weather_market(market):
                continue
            
            if not market.get("active", True):
                continue
            
            # Volume mínimo
            volume = float(market.get("volumeNum") or market.get("volume") or 0)
            if volume < cfg.MIN_MARKET_VOLUME_USD:
                continue
            
            # Prazo de resolução
            days_left = _days_to_resolution(market)
            if days_left <= 0 or days_left > 14:
                continue
            
            # Extrai tokens
            token_ids = market.get("clobTokenIds") or []
            if isinstance(token_ids, str):
                import json
                try:
                    token_ids = json.loads(token_ids)
                except Exception:
                    token_ids = []
            
            if len(token_ids) < 2:
                continue
            
            # Preços
            best_bid = float(market.get("bestBid") or 0)
            best_ask = float(market.get("bestAsk") or 1)
            mid = (best_bid + best_ask) / 2 if best_bid > 0 and best_ask < 1 else 0.5
            spread = best_ask - best_bid
            spread_pct = (spread / mid * 100) if mid > 0 else 100.0
            
            # Filtro de spread
            if spread_pct > cfg.MAX_SPREAD_PERCENT:
                continue
            
            weather_markets.append({
                "condition_id": market.get("conditionId") or market.get("id", ""),
                "question": market.get("question", ""),
                "yes_token_id": str(token_ids[0]),
                "no_token_id": str(token_ids[1]),
                "volume": volume,
                "days_to_resolution": round(days_left, 2),
                "yes_price": round(mid, 4),
                "best_bid": round(best_bid, 4),
                "best_ask": round(best_ask, 4),
                "spread_pct": round(spread_pct, 2),
            })
        
        logger.info(f"  ✅ {len(weather_markets)} mercados de clima qualificados")
        return weather_markets
        
    except Exception as e:
        logger.error(f"Erro ao escanear mercados: {e}")
        return []


def scan_temperature_events() -> list[dict]:
    """
    Escaneia eventos de temperatura (negRisk)
    
    Returns:
        Lista de sub-mercados com análise de edge
    """
    logger.info("🔍 Escaneando eventos de temperatura...")
    
    # Cidades e datas conhecidas
    from datetime import timedelta
    cities = ["chicago", "seoul", "new york", "london", "tokyo"]
    now = datetime.now(timezone.utc)
    
    opportunities = []
    
    for city in cities:
        for days_ahead in range(3):
            date = now + timedelta(days=days_ahead)
            months = ["january", "february", "march", "april", "may", "june",
                     "july", "august", "september", "october", "november", "december"]
            month_name = months[date.month - 1]
            slug = f"highest-temperature-in-{city}-on-{month_name}-{date.day}-{date.year}"
            
            try:
                resp = requests.get(
                    f"{GAMMA_BASE}/events",
                    params={"slug": slug},
                    timeout=10,
                )
                resp.raise_for_status()
                data = resp.json()
                
                if not data or not isinstance(data, list):
                    continue
                
                event = data[0]
                markets = event.get("markets", [])
                
                if not markets:
                    continue
                
                logger.info(f"  Evento encontrado: {city.title()} {date.strftime('%Y-%m-%d')}")
                
                # Processa cada sub-mercado
                for market in markets:
                    question = market.get("question", "")
                    
                    # Extrai tokens
                    token_ids = market.get("clobTokenIds") or []
                    if isinstance(token_ids, str):
                        import json
                        try:
                            token_ids = json.loads(token_ids)
                        except Exception:
                            token_ids = []
                    
                    if len(token_ids) < 2:
                        continue
                    
                    # Preço
                    best_bid = float(market.get("bestBid") or 0)
                    best_ask = float(market.get("bestAsk") or 1)
                    mid = (best_bid + best_ask) / 2 if best_bid > 0 else 0.5
                    
                    opportunities.append({
                        "event_id": event.get("id", ""),
                        "condition_id": market.get("conditionId", ""),
                        "question": question,
                        "city": city.title(),
                        "date": date.strftime("%Y-%m-%d"),
                        "yes_token_id": str(token_ids[0]),
                        "no_token_id": str(token_ids[1]),
                        "market_prob_yes": round(mid, 4),
                        "volume": float(event.get("volume") or 0),
                        "days_to_resolution": days_ahead,
                        "neg_risk": True,
                    })
                
            except Exception as e:
                logger.debug(f"Slug {slug}: {e}")
                continue
    
    logger.info(f"  ✅ {len(opportunities)} sub-mercados encontrados")
    return opportunities
