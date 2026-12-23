from __future__ import annotations
import csv, io, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, make_response
from flask_cors import CORS
from scraper import load_config, refresh_products

ROOT=Path(__file__).resolve().parent
DATA_FILE=ROOT/'products.json'; CONFIG_FILE=ROOT/'config.json'
app=Flask(__name__); CORS(app)

def now(): return datetime.now(timezone.utc).isoformat()
def read_data():
    if DATA_FILE.exists(): return json.loads(DATA_FILE.read_text(encoding='utf-8'))
    return {'updated_at':None,'source':'CheapShark API','products':[]}
def write_data(products,source):
    data={'updated_at':now(),'source':source,'products':products}
    DATA_FILE.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8'); return data

@app.get('/api/products')
def products(): return jsonify(read_data())
@app.post('/api/refresh')
def refresh():
    try: return jsonify(update_data())
    except Exception as exc: return jsonify({'error':str(exc)}),502
@app.get('/api/export/json')
def export_json():
    r=make_response(json.dumps(read_data(),ensure_ascii=False,indent=2)); r.headers['Content-Type']='application/json; charset=utf-8'; r.headers['Content-Disposition']='attachment; filename=radar-jogos.json'; return r
@app.get('/api/export/csv')
def export_csv():
    output=io.StringIO(); fields=['title','store','salePrice','normalPrice','savings','steamRatingText','steamRating','dealUrl','collected_at']; w=csv.DictWriter(output,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(read_data().get('products',[])); r=make_response('\ufeff'+output.getvalue()); r.headers['Content-Type']='text/csv; charset=utf-8'; r.headers['Content-Disposition']='attachment; filename=radar-jogos.csv'; return r
@app.get('/health')
def health(): return jsonify({'ok':True,'time':now()})

def update_data():
    products_data,source=refresh_products(load_config(CONFIG_FILE)); return write_data(products_data,source)

if __name__=='__main__':
    if '--scrape' in sys.argv:
        print(f"Produtos publicados: {len(update_data()['products'])}")
    else:
        existing=read_data().get('products')
        if not existing or 'title' not in existing[0]: update_data()
        app.run(host='127.0.0.1',port=5000,debug=os.getenv('FLASK_DEBUG')=='1')
