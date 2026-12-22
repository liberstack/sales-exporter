# Radar de Ofertas — Jogos Digitais

Dashboard de preços e descontos de jogos digitais usando a API pública CheapShark.

## Desenvolvimento local

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Abra `index.html` pelo Live Server. Localmente, o frontend tenta usar o Flask em `http://127.0.0.1:5000`.

## GitHub Pages

O arquivo `.github/workflows/pipeline.yml` faz tudo automaticamente:

1. instala as dependências;

1. consulta as ofertas;

1. gera `products.json`;

1. publica `index.html` e `products.json` no GitHub Pages.

O workflow executa a cada push na branch `main`, manualmente pelo botão **Run workflow** e a cada seis horas. No GitHub, configure em **Settings → Pages → Source** a opção **GitHub Actions**.

No GitHub Pages, o frontend usa o `products.json` gerado pelo pipeline e não depende de um servidor Flask ou de `localhost`.