"""Получение списка всех активных линейных (USDT) фьючерсных пар Bybit."""

import logging
import aiohttp

from config import Config

logger = logging.getLogger(__name__)

INSTRUMENTS_URL = "https://api.bybit.com/v5/market/instruments-info?category=linear"


async def fetch_all_symbols() -> list[str]:
    """Возвращает список символов вида ['BTCUSDT', 'ETHUSDT', ...].

    Bybit linear perpetuals, оставляем только символы из Config.BYBIT_TARGET_SYMBOLS.
    """
    symbols: list[str] = []
    target_symbols = set(Config.BYBIT_TARGET_SYMBOLS)
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(INSTRUMENTS_URL) as resp:
                data = await resp.json()
                for item in data.get("result", {}).get("list", []):
                    sym = item.get("symbol", "")
                    if sym and sym in target_symbols:
                        symbols.append(sym)
        logger.info("Fetched %d target Bybit linear symbols", len(symbols))
    except Exception as e:
        logger.error("Failed to fetch symbols: %s", e)
        symbols = Config.BYBIT_TARGET_SYMBOLS[:]
    return symbols


def symbol_to_display(symbol: str) -> str:
    """BTCUSDT → BTC/USDT, ETHUSDT → ETH/USDT."""
    if symbol.endswith("USDT"):
        base = symbol[:-4]
        return f"{base}/USDT"
    return symbol
