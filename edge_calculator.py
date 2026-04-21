"""
edge_calculator.py — Cálculo de Edge (Vantagem)
Compara probabilidade real vs mercado
"""

import logging
from dataclasses import dataclass
from enum import Enum
from typing import Optional
from weather_api import WeatherForecast, extract_temp_threshold, extract_celsius_exact
from config_bot import cfg

logger = logging.getLogger(__name__)


class SignalType(Enum):
    BUY_YES = "BUY_YES"
    BUY_NO = "BUY_NO"
    SKIP = "SKIP"


@dataclass
class TradingSignal:
    """Sinal de trading com edge calculado"""
    signal: SignalType
    market_question: str
    condition_id: str
    city: str
    
    # Probabilidades
    real_prob_yes: float
    market_prob_yes: float
    edge_yes: float  # em %
    edge_no: float   # em %
    
    # Tokens
    yes_token_id: str
    no_token_id: str
    
    # Metadados
    confidence: float  # 0-100
    reasoning: str
    forecast: Optional[WeatherForecast]
    
    def formatted_summary(self) -> str:
        """Resumo formatado do sinal"""
        arrow = "🟢 YES" if self.signal == SignalType.BUY_YES else "🔴 NO"
        return (
            f"{arrow} | Edge: {self.edge_yes:+.1f}% | "
            f"Real: {self.real_prob_yes:.0%} | Mercado: {self.market_prob_yes:.0%} | "
            f"Conf: {self.confidence:.0f}%"
        )


def calculate_edge(market: dict, forecast: Optional[WeatherForecast]) -> TradingSignal:
    """
    Calcula edge para um mercado de clima
    
    Args:
        market: Dados do mercado
        forecast: Previsão meteorológica
    
    Returns:
        TradingSignal com decisão
    """
    question = market.get("question", "")
    market_prob_yes = market.get("yes_price", 0.5)
    condition_id = market.get("condition_id", "")
    yes_token = market.get("yes_token_id", "")
    no_token = market.get("no_token_id", "")
    
    # Sem previsão = sem edge
    if forecast is None:
        return TradingSignal(
            signal=SignalType.SKIP,
            market_question=question,
            condition_id=condition_id,
            city="Unknown",
            real_prob_yes=0.5,
            market_prob_yes=market_prob_yes,
            edge_yes=0.0,
            edge_no=0.0,
            yes_token_id=yes_token,
            no_token_id=no_token,
            confidence=0.0,
            reasoning="❌ Sem dados meteorológicos",
            forecast=None,
        )
    
    # Detecta tipo de mercado e calcula probabilidade real
    real_prob_yes, reasoning, confidence_bonus = _analyze_market_type(question, forecast)
    
    if real_prob_yes is None:
        return TradingSignal(
            signal=SignalType.SKIP,
            market_question=question,
            condition_id=condition_id,
            city=forecast.city,
            real_prob_yes=0.5,
            market_prob_yes=market_prob_yes,
            edge_yes=0.0,
            edge_no=0.0,
            yes_token_id=yes_token,
            no_token_id=no_token,
            confidence=0.0,
            reasoning=f"❓ Tipo de mercado não reconhecido",
            forecast=forecast,
        )
    
    # Calcula edges
    edge_yes = (real_prob_yes - market_prob_yes) * 100
    edge_no = ((1 - real_prob_yes) - (1 - market_prob_yes)) * 100
    
    # Determina sinal
    if edge_yes >= cfg.MIN_EDGE_PERCENT:
        signal = SignalType.BUY_YES
        effective_edge = edge_yes
    elif edge_no >= cfg.MIN_EDGE_PERCENT:
        signal = SignalType.BUY_NO
        effective_edge = edge_no
    else:
        signal = SignalType.SKIP
        effective_edge = max(abs(edge_yes), abs(edge_no))
    
    # Calcula confiança
    edge_confidence = min(effective_edge / 50 * 60, 60)
    source_bonus = 25
    confidence = min(edge_confidence + source_bonus + confidence_bonus, 100)
    
    return TradingSignal(
        signal=signal,
        market_question=question,
        condition_id=condition_id,
        city=forecast.city,
        real_prob_yes=real_prob_yes,
        market_prob_yes=market_prob_yes,
        edge_yes=round(edge_yes, 2),
        edge_no=round(edge_no, 2),
        yes_token_id=yes_token,
        no_token_id=no_token,
        confidence=round(confidence, 1),
        reasoning=reasoning,
        forecast=forecast,
    )


def _analyze_market_type(question: str, forecast: WeatherForecast) -> tuple[Optional[float], str, float]:
    """
    Identifica tipo de mercado e calcula probabilidade real
    
    Returns:
        (prob_real_yes, reasoning, confidence_bonus)
    """
    q_lower = question.lower()
    
    # ═══ MERCADOS CELSIUS EXATOS (negRisk) ═══
    celsius_exact = extract_celsius_exact(question)
    if celsius_exact is not None:
        real_prob = forecast.prob_exact_c(celsius_exact)
        reasoning = (
            f"🌡️ Temp MAX prevista: {forecast.temp_max_c:.1f}°C | "
            f"Target exato: {celsius_exact}°C | "
            f"Prob: {real_prob:.0%} | "
            f"Fonte: {forecast.source}"
        )
        return real_prob, reasoning, 15
    
    # ═══ TEMPERATURA ACIMA/ABAIXO ═══
    threshold_data = extract_temp_threshold(question)
    if threshold_data:
        threshold_c, direction = threshold_data
        threshold_f = round(threshold_c * 9/5 + 32, 1)
        
        if direction == "above":
            real_prob = forecast.prob_above_c(threshold_c)
            reasoning = (
                f"🌡️ Temp MAX prevista: {forecast.temp_max_c:.1f}°C ({forecast.temp_max_f:.0f}°F) | "
                f"Threshold: {threshold_c}°C ({threshold_f}°F) | "
                f"Prob acima: {real_prob:.0%}"
            )
        else:
            real_prob = 1.0 - forecast.prob_above_c(threshold_c)
            reasoning = (
                f"🌡️ Temp MIN prevista: {forecast.temp_min_c:.1f}°C ({forecast.temp_min_f:.0f}°F) | "
                f"Threshold: {threshold_c}°C ({threshold_f}°F) | "
                f"Prob abaixo: {real_prob:.0%}"
            )
        
        return real_prob, reasoning, 10
    
    # ═══ CHUVA ═══
    if any(w in q_lower for w in ["rain", "rainfall", "precipitation"]):
        real_prob = forecast.rain_prob
        reasoning = (
            f"🌧️ Probabilidade de chuva: {real_prob:.0%} | "
            f"Temp: {forecast.temp_max_c:.1f}°C | "
            f"Fonte: {forecast.source}"
        )
        return real_prob, reasoning, 5
    
    # ═══ DIA QUENTE/FRIO ═══
    if any(w in q_lower for w in ["hot", "warm", "heat"]):
        real_prob = forecast.prob_above_c(30)
        reasoning = f"🔥 'Dia quente' (>30°C) | Temp MAX: {forecast.temp_max_c:.1f}°C | Prob: {real_prob:.0%}"
        return real_prob, reasoning, 0
    
    if any(w in q_lower for w in ["cold", "freeze", "frost"]):
        real_prob = 1.0 - forecast.prob_above_c(10)
        reasoning = f"🥶 'Dia frio' (<10°C) | Temp MIN: {forecast.temp_min_c:.1f}°C | Prob: {real_prob:.0%}"
        return real_prob, reasoning, 0
    
    return None, "", 0
