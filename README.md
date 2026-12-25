# Radar de Ofertas — Jogos Digitais

Dashboard estático de preços e descontos de jogos digitais, com dados da API pública [CheapShark](https://apidocs.cheapshark.com/).

O GitHub Actions gera o `products.json` e o GitHub Pages publica o site. Não há servidor.

## Desenvolvimento local

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
python -m http.server 8000
```

Abra `http://localhost:8000`. O Live Server também funciona.

## Coleta de ofertas

Ajustes em `config.json`:

- `max_pages`: páginas consultadas, com 60 ofertas cada (15 páginas = até 900 ofertas);
- `delay_seconds`: pausa entre as páginas;
- `store_id`: opcional, limita a coleta a uma loja.

A CheapShark limita requisições e avisa que coletas automáticas excessivas podem causar bloqueio, inclusive permanente. Aumente `max_pages` com cuidado.

Se a coleta falhar no Actions, o site é publicado com os dados que já estavam no ar, e a execução mostra um aviso. Depois de 30 horas sem dados novos, a página informa que os preços podem estar desatualizados.

## GitHub Pages

Em **Settings → Pages → Source**, escolha **GitHub Actions**.

O workflow `.github/workflows/pipeline.yml` roda a cada push na `main`, a cada 12 horas e manualmente em **Actions → Run workflow**.

### Se o agendamento parar

- Em repositórios públicos, o GitHub desativa workflows agendados após 60 dias sem atividade. Reative na aba **Actions**.
- O agendamento pode atrasar em horários de pico.
- Para outros erros, abra a última execução e veja o passo **Atualizar produtos**.
