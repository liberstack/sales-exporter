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

## Coleta de ofertas

A CheapShark entrega no máximo 60 ofertas por página, então o scraper percorre várias páginas, remove repetidas e tenta novamente em caso de erro temporário. Ajuste em `config.json`:

- `max_pages`: páginas consultadas (50 páginas = até 3.000 ofertas);
- `delay_seconds`: pausa entre as páginas, para evitar bloqueio por excesso de requisições;
- `store_id`: opcional, limita a coleta a uma loja.

Para gerar o `products.json` sem subir o servidor: `python main.py --scrape`.

## GitHub Pages

O arquivo `.github/workflows/pipeline.yml` faz tudo automaticamente:

1. instala as dependências;

1. consulta as ofertas;

1. gera `products.json`;

1. publica `index.html` e `products.json` no GitHub Pages.

O workflow executa a cada push na branch `main`, manualmente pelo botão **Run workflow** e a cada seis horas. No GitHub, configure em **Settings → Pages → Source** a opção **GitHub Actions**.

No GitHub Pages, o frontend usa o `products.json` gerado pelo pipeline e não depende de um servidor Flask ou de `localhost`.