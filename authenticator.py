"""
authenticator.py — Autenticação Polymarket
Versão simplificada e otimizada
"""

import json
import logging
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import ApiCreds
from config_bot import cfg

logger = logging.getLogger(__name__)

WALLET_TYPE_MAP = {"EOA": 0, "POLY_PROXY": 1, "GNOSIS": 2}


def _load_cached_creds() -> ApiCreds | None:
    """Carrega credenciais L2 do cache"""
    try:
        if cfg.CREDENTIALS_FILE.exists():
            with open(cfg.CREDENTIALS_FILE, "r") as f:
                data = json.load(f)
            logger.info("✅ Credenciais L2 carregadas do cache")
            return ApiCreds(
                api_key=data["api_key"],
                api_secret=data["api_secret"],
                api_passphrase=data["api_passphrase"],
            )
    except Exception as e:
        logger.warning(f"Cache de credenciais inválido: {e}")
    return None


def _save_creds(creds: ApiCreds):
    """Salva credenciais L2 no cache"""
    try:
        with open(cfg.CREDENTIALS_FILE, "w") as f:
            json.dump({
                "api_key": creds.api_key,
                "api_secret": creds.api_secret,
                "api_passphrase": creds.api_passphrase,
            }, f, indent=2)
        logger.info("💾 Credenciais L2 salvas")
    except Exception as e:
        logger.error(f"Erro ao salvar credenciais: {e}")


def _creds_from_env() -> ApiCreds | None:
    """Usa credenciais do .env se disponíveis"""
    if cfg.POLY_API_KEY and cfg.POLY_API_SECRET and cfg.POLY_API_PASSPHRASE:
        return ApiCreds(
            api_key=cfg.POLY_API_KEY,
            api_secret=cfg.POLY_API_SECRET,
            api_passphrase=cfg.POLY_API_PASSPHRASE,
        )
    return None


def build_client() -> ClobClient:
    """
    Constrói e retorna ClobClient autenticado
    
    Fluxo:
    1. Tenta usar credenciais do .env
    2. Tenta carregar do cache
    3. Deriva novas credenciais via assinatura
    4. Retorna client autenticado
    """
    if not cfg.PRIVATE_KEY:
        raise ValueError("PRIVATE_KEY não configurada no .env")
    
    sig_type = WALLET_TYPE_MAP.get(cfg.WALLET_TYPE, 0)
    logger.info(f"🔐 Autenticando [{cfg.WALLET_TYPE} / sig_type={sig_type}]")
    
    # Client L1 (para derivar credenciais)
    kwargs = {
        "host": cfg.HOST,
        "chain_id": cfg.CHAIN_ID,
        "key": cfg.PRIVATE_KEY,
        "signature_type": sig_type,
    }
    if cfg.FUNDER_ADDRESS:
        kwargs["funder"] = cfg.FUNDER_ADDRESS
    
    client_l1 = ClobClient(**kwargs)
    
    # Obtém credenciais L2
    creds = _creds_from_env() or _load_cached_creds()
    
    if creds is None:
        logger.info("🔑 Derivando novas credenciais L2...")
        creds = client_l1.create_or_derive_api_creds()
        _save_creds(creds)
        logger.info(f"✅ Credenciais derivadas: {creds.api_key[:8]}...")
    
    # Client autenticado
    kwargs["creds"] = creds
    client = ClobClient(**kwargs)
    
    logger.info("✅ Autenticação concluída")
    return client
