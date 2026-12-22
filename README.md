# Radar de Ofertas — Jogos Digitais

Projeto simples para consultar preços e descontos de jogos digitais usando a API pública CheapShark. O nicho foi escolhido porque já oferece dados estruturados, muitos produtos e várias lojas, sem precisar depender de seletores HTML frágeis.

## Executar no Windows

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Abra o `index.html` pelo Live Server do VS Code. O Live Server roda o frontend e o `main.py` roda a API em `http://127.0.0.1:5000`.

Teste a API em:

- `http://127.0.0.1:5000/health`

- `http://127.0.0.1:5000/api/products`

## Arquivos

- `index.html`: frontend com CSS e JavaScript inline.

- `main.py`: API Flask e exportações CSV/JSON.

- `scraper.py`: consulta a CheapShark e normaliza as ofertas.

- `config.json`: URL e parâmetros da fonte.

- `products.json`: cache local criado automaticamente.

O GitHub Pages hospeda apenas o frontend. Para o botão de atualização funcionar depois do deploy, a API Flask deverá ser hospedada separadamente e `RADAR_API_BASE` deverá apontar para ela.