from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
import requests

UA='RadarOfertas/1.0 (local price tracker)'

def load_config(path: Path)->dict:
    if not path.exists() or not path.read_text(encoding='utf-8').strip(): return {'sources':[]}
    try: data=json.loads(path.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc: raise ValueError(f'config.json inválido na linha {exc.lineno}, coluna {exc.colno}.') from exc
    if not isinstance(data,dict): raise ValueError('config.json deve ser um objeto JSON.')
    return data

def refresh_products(config:dict)->tuple[list[dict],str]:
    source=config.get('sources',[{}])[0]
    api_url=source.get('api_url','https://www.cheapshark.com/api/1.0/deals')
    params={'pageSize':source.get('page_size',100),'sortBy':source.get('sort_by','Deal Rating'),'onSale':1}
    if source.get('store_id'): params['storeID']=source['store_id']
    response=requests.get(api_url,params=params,headers={'User-Agent':UA},timeout=30)
    response.raise_for_status(); raw=response.json(); now=datetime.now(timezone.utc).isoformat()
    stores={}
    try:
        stores_raw=requests.get('https://www.cheapshark.com/api/1.0/stores',headers={'User-Agent':UA},timeout=20).json()
        stores={str(x['storeID']):x['storeName'] for x in stores_raw if x.get('isActive')}
    except requests.RequestException: pass
    products=[]
    for item in raw:
        try:
            products.append({'title':item.get('title','Sem título'),'store':stores.get(str(item.get('storeID')),f"Loja {item.get('storeID','?')}"),'salePrice':float(item.get('salePrice') or 0),'normalPrice':float(item.get('normalPrice') or item.get('salePrice') or 0),'savings':float(item.get('savings') or 0),'steamRatingText':item.get('steamRatingText') or 'Sem avaliação','steamRating':int(item.get('steamRating') or 0),'thumb':item.get('thumb',''),'dealUrl':f"https://www.cheapshark.com/redirect?dealID={item.get('dealID')}",'collected_at':now})
        except (TypeError,ValueError): continue
    return products,f"CheapShark API — {len(products)} ofertas"
