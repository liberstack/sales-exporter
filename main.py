"""Gera o products.json. Usado pelo pipeline e também localmente."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

from scraper import load_config, refresh_products, user_agent

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / 'products.json'
CONFIG_FILE = ROOT / 'config.json'


def save(data: dict) -> None:
    DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')


def published_data(pages_url: str) -> dict | None:
    """Baixa o products.json que já está no ar, para usar como reserva."""
    try:
        response = requests.get(
            f"{pages_url.rstrip('/')}/products.json",
            headers={'User-Agent': user_agent()},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        return data if data.get('products') else None
    except (requests.RequestException, ValueError, AttributeError) as exc:
        print(f'Sem dados publicados para reaproveitar: {exc}')
        return None


def main() -> int:
    try:
        products, source = refresh_products(load_config(CONFIG_FILE))
    except (requests.RequestException, RuntimeError, ValueError) as exc:
        # "::warning::" e "::error::" aparecem destacados no GitHub Actions.
        pages_url = os.getenv('PAGES_URL')
        previous = published_data(pages_url) if pages_url else None
        if not previous:
            print(f'::error::Coleta falhou: {exc}')
            return 1
        save(previous)  # mantém o updated_at antigo: o site mostra a data real
        print(f'::warning::Coleta falhou, mantendo os dados anteriores: {exc}')
        return 0

    save({
        'updated_at': datetime.now(timezone.utc).isoformat(),
        'source': source,
        'products': products,
    })
    print(f'Produtos publicados: {len(products)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
