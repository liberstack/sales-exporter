from __future__ import annotations

import json
import os
import random
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

API_URL = 'https://www.cheapshark.com/api/1.0/deals'
STORES_URL = 'https://www.cheapshark.com/api/1.0/stores'
MAX_PAGE_SIZE = 60  # limite da API: valores maiores não trazem mais ofertas


def user_agent() -> str:
    """A CheapShark exige um User-Agent descritivo; no Actions, inclui o link do repositório."""
    repo = os.getenv('GITHUB_REPOSITORY')
    contact = f'+https://github.com/{repo}' if repo else 'GitHub Pages price tracker'
    return f'RadarOfertas/1.2 ({contact})'


def load_config(path: Path) -> dict:
    if not path.exists() or not path.read_text(encoding='utf-8').strip():
        return {}
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        raise ValueError(f'config.json inválido na linha {exc.lineno}, coluna {exc.colno}.') from exc
    if not isinstance(data, dict):
        raise ValueError('config.json deve ser um objeto JSON.')
    return data


def request_json(session: requests.Session, url: str, params: dict | None = None, retries: int = 3):
    """GET com novas tentativas em caso de limite (429), erro 5xx ou falha de rede."""
    for attempt in range(1, retries + 1):
        wait = 30 * attempt
        try:
            response = session.get(url, params=params, timeout=30)
            if response.status_code == 403:
                raise requests.HTTPError(f'HTTP 403 em {url}: acesso bloqueado pela API.')
            if response.status_code != 429 and response.status_code < 500:
                response.raise_for_status()
                return response.json(), response.headers
            retry_after = response.headers.get('Retry-After', '')
            if retry_after.isdigit():
                wait = int(retry_after)
            error = f'HTTP {response.status_code}'
        except (requests.ConnectionError, requests.Timeout) as exc:
            error = str(exc)
        # Bloqueio longo: não vale a pena segurar o workflow.
        if attempt == retries or wait > 120:
            if wait > 120:
                error += f' (bloqueio de {wait}s informado pela API)'
            break
        print(f'{error}; nova tentativa em {wait}s ({attempt}/{retries})')
        time.sleep(wait)
    raise requests.RequestException(f'Falha ao consultar {url}: {error}')


def fetch_stores(session: requests.Session) -> dict[str, str]:
    try:
        data, _ = request_json(session, STORES_URL)
        return {str(s['storeID']): s['storeName'] for s in data if s.get('isActive')}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        print(f'Aviso: nomes das lojas indisponíveis ({exc})')
        return {}


def parse_deal(item: dict, stores: dict[str, str], collected_at: str) -> dict | None:
    try:
        deal_id = item['dealID']
        sale = float(item.get('salePrice') or 0)
        return {
            'title': item.get('title') or 'Sem título',
            'store': stores.get(str(item.get('storeID')), f"Loja {item.get('storeID', '?')}"),
            'salePrice': sale,
            'normalPrice': float(item.get('normalPrice') or sale),
            'savings': float(item.get('savings') or 0),
            'steamRatingText': item.get('steamRatingText') or 'Sem avaliação',
            'steamRating': int(item.get('steamRatingPercent') or 0),
            'thumb': item.get('thumb', ''),
            # dealID já vem codificado para URL: não codificar de novo.
            'dealUrl': f'https://www.cheapshark.com/redirect?dealID={deal_id}',
            'collected_at': collected_at,
        }
    except (KeyError, TypeError, ValueError):
        return None


def refresh_products(config: dict) -> tuple[list[dict], str]:
    source = (config.get('sources') or [{}])[0]
    api_url = source.get('api_url') or API_URL
    page_size = min(int(source.get('page_size', MAX_PAGE_SIZE)), MAX_PAGE_SIZE)
    max_pages = int(source.get('max_pages', 15))
    delay = float(source.get('delay_seconds', 8))
    params = {
        'pageSize': page_size,
        'sortBy': source.get('sort_by', 'Deal Rating'),
        'onSale': int(source.get('on_sale', 1)),
    }
    if source.get('store_id'):
        params['storeID'] = source['store_id']

    session = requests.Session()
    session.headers['User-Agent'] = user_agent()
    stores = fetch_stores(session)
    time.sleep(delay)
    collected_at = datetime.now(timezone.utc).isoformat()
    deals: dict[str, dict] = {}  # chave = dealUrl, para eliminar repetidas

    start = time.monotonic()
    for page in range(max_pages):
        try:
            raw, headers = request_json(session, api_url, {**params, 'pageNumber': page})
        except (requests.RequestException, ValueError) as exc:
            if not deals:
                raise
            print(f'Coleta interrompida na página {page + 1}: {exc}')
            break
        for item in raw:
            deal = parse_deal(item, stores, collected_at)
            if deal:
                deals[deal['dealUrl']] = deal
        # X-Total-Page-Count indica o índice da última página.
        last_page = headers.get('X-Total-Page-Count', '')
        print(f'Página {page + 1}: {len(deals)} ofertas acumuladas')
        if not raw or time.monotonic() - start > 420 or (last_page.isdigit() and page >= int(last_page)):
            break
        if page + 1 < max_pages:
            time.sleep(delay + random.uniform(0, 2))  # pausa com variação

    if not deals:
        raise RuntimeError('A API não retornou ofertas; os dados anteriores foram preservados.')
    return list(deals.values()), f'CheapShark API — {len(deals)} ofertas'
