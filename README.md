# Monte seu time — eFootball

Site para montar seu time do eFootball a partir das suas cartas, copiando formações de jogadores top.

- **Versão completa (lê prints com IA):** https://claude.ai/artifact/CzQPNnNR9xv5Ddb4Bnm5En
- **Versão GitHub Pages:** cadastro manual das cartas e formações (salvo no navegador).

## Aba "Cartas do meta"
Top 10 cartas de cada posição (pesdb.net, pelo geral no nível máximo), com o estilo de jogo em amarelo.
Para atualizar: `python3 -I tools/meta.py <pasta_temporaria>` (gera `data/meta.json`, `assets/meta/*.webp` e coloca os dados no `index.html`).
