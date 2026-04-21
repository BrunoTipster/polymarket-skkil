"""
weather_api.py — API de Dados Meteorológicos
Coleta previsões de Open-Meteo e Weather Underground
"""

import logging
import requests
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)

# Coordenadas das principais cidades
CITY_COORDS = {
    "new york": (40.7128, -74.0060),
    "los angeles": (34.0522, -118.2437),
    "chicago": (41.8781, -87.6298),
    "miami": (25.7617, -80.1918),
    "london": (51.5074, -0.1278),
    "paris": (48.8566, 2.3522),
    "tokyo": (35.6762, 139.6503),
    "seoul": (37.4602, 126.4407),  # Incheon Airport (RKSI)
    "sydney": (-33.8688, 151.2093),
    "dubai": (25.2048, 55.2708),
}


@dataclass
class WeatherForecast:
    """Previsão meteorológica processada"""
    city: str
    temp_max_c: float
    temp_min_c: float
    temp_max_f: float
    temp_min_f: float
    rain_prob: float  # 0.0 a 1.0
    source: str
    
    def prob_above_f(self, threshold_f: float) -> float:
        """Probabilidade de temperatura máxima acima do threshold (°F)"""
        import math
        diff = self.temp_max_f - threshold_f
        sigma = 3.0  # Desvio padrão em °F
        return max(0.0, min(1.0, 0.5 + 0.5 * math.erf(diff / (sigma * math.sqrt(2)))))
    
    def prob_below_f(self, threshold_f: float) -> float:
        """Probabilidade de temperatura mínima abaixo do threshold (°F)"""
        import math
        diff = threshold_f - self.temp_min_f
        sigma = 3.0
        return max(0.0, min(1.0, 0.5 + 0.5 * math.erf(diff / (sigma * math.sqrt(2)))))
    
    def prob_above_c(self, threshold_c: float) -> float:
        """Probabilidade de temperatura máxima acima do threshold (°C)"""
        import math
        diff = self.temp_max_c - threshold_c
        sigma = 1.5  # Desvio padrão em °C
        return max(0.0, min(1.0, 0.5 + 0.5 * math.erf(diff / (sigma * math.sqrt(2)))))
    
    def prob_exact_c(self, target_c: int) -> float:
        """Probabilidade de temperatura máxima ser exatamente target_c°C"""
        import math
        sigma = 1.5
        # Probabilidade no range [target-0.5, target+0.5]
        from scipy.stats import norm
        prob = norm.cdf(target_c + 0.5, loc=self.temp_max_c, scale=sigma) - \
               norm.cdf(target_c - 0.5, loc=self.temp_max_c, scale=sigma)
        return max(0.0, min(1.0, prob))


def get_forecast(city: str) -> Optional[WeatherForecast]:
    """
    Obtém previsão meteorológica para uma cidade
    
    Args:
        city: Nome da cidade em inglês
    
    Returns:
        WeatherForecast ou None se falhar
    """
    city_lower = city.lower().strip()
    coords = CITY_COORDS.get(city_lower)
    
    if not coords:
        logger.warning(f"Cidade não encontrada: {city}")
        return None
    
    lat, lon = coords
    
    # Tenta Open-Meteo
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "temperature_2m,precipitation_probability",
            "current_weather": "true",
            "forecast_days": 2,
            "timezone": "auto",
        }
        
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        
        hourly = data.get("hourly", {})
        temps = [float(t) for t in hourly.get("temperature_2m", [])[:24] if t is not None]
        precip = [float(p)/100 for p in hourly.get("precipitation_probability", [])[:24] if p is not None]
        
        if not temps:
            raise ValueError("Sem dados de temperatura")
        
        temp_max_c = max(temps)
        temp_min_c = min(temps)
        temp_max_f = temp_max_c * 9/5 + 32
        temp_min_f = temp_min_c * 9/5 + 32
        rain_prob = sum(precip) / len(precip) if precip else 0.0
        
        forecast = WeatherForecast(
            city=city.title(),
            temp_max_c=round(temp_max_c, 1),
            temp_min_c=round(temp_min_c, 1),
            temp_max_f=round(temp_max_f, 1),
            temp_min_f=round(temp_min_f, 1),
            rain_prob=round(rain_prob, 3),
            source="open-meteo.com",
        )
        
        logger.info(f"🌤 {city.title()}: {temp_max_f:.0f}°F ({temp_max_c:.1f}°C) via Open-Meteo")
        return forecast
        
    except Exception as e:
        logger.error(f"Erro ao obter previsão para {city}: {e}")
        return None


def extract_city_from_question(question: str) -> Optional[str]:
    """Extrai nome da cidade de uma pergunta de mercado"""
    question_lower = question.lower()
    
    # Verifica cidades conhecidas
    for city in CITY_COORDS:
        if city in question_lower:
            return city.title()
    
    # Padrões comuns
    import re
    patterns = [
        r"in ([A-Z][a-z]+(?: [A-Z][a-z]+)?)",
        r"for ([A-Z][a-z]+(?: [A-Z][a-z]+)?)",
    ]
    for pat in patterns:
        match = re.search(pat, question)
        if match:
            return match.group(1).strip()
    
    return None


def extract_temp_threshold(question: str) -> Optional[tuple[float, str]]:
    """
    Extrai threshold de temperatura de uma pergunta
    
    Returns:
        (threshold_celsius, "above"|"below") ou None
    """
    import re
    
    # Fahrenheit
    match_f = re.search(r'(\d+(?:\.\d+)?)\s*[°º]?\s*[Ff]', question)
    if match_f:
        f = float(match_f.group(1))
        c = (f - 32) * 5 / 9
        direction = "below" if any(w in question.lower() for w in ["below", "under"]) else "above"
        return (round(c, 1), direction)
    
    # Celsius
    match_c = re.search(r'(\d+(?:\.\d+)?)\s*[°º]?\s*[Cc]', question)
    if match_c:
        c = float(match_c.group(1))
        direction = "below" if any(w in question.lower() for w in ["below", "under"]) else "above"
        return (c, direction)
    
    return None


def extract_celsius_exact(question: str) -> Optional[int]:
    """
    Extrai temperatura exata em Celsius (mercados negRisk)
    
    Exemplo: "Will temp be 14°C?" → 14
    """
    import re
    patterns = [
        r'be\s+(\d+)\s*°c',
        r'be\s+(\d+)\s*degrees?\s*celsius',
        r'temperature.*be\s+(\d+)\s*°c',
    ]
    
    question_lower = question.lower()
    for pattern in patterns:
        match = re.search(pattern, question_lower)
        if match:
            return int(match.group(1))
    
    return None
