# Monte seu time — eFootball

Site para montar seu time do eFootball a partir das suas cartas, copiando formações de jogadores top.

- **Versão completa (lê prints com IA):** https://claude.ai/artifact/CzQPNnNR9xv5Ddb4Bnm5En
- **Versão GitHub Pages:** cadastro manual das cartas e formações (salvo no navegador).

## Aba "Cartas do meta"
Top 10 cartas de cada posição (pesdb.net, pelo geral no nível máximo), com o estilo de jogo em amarelo.
Para atualizar: `python3 -I tools/meta.py <pasta_temporaria>` (gera `data/meta.json`, `assets/meta/*.webp` e coloca os dados no `index.html`).

## Leitura sem IA (versão GitHub Pages)
Sem o Claude, o print é lido no navegador com OCR (tesseract.js, em `vendor/ocr/`, licença Apache-2.0).
Os nomes lidos são conferidos em `data/nomes.json` (nomes de jogadores do pesdb.net). Lê nome, geral, posição e estilo; o tipo da carta fica "Padrão" para corrigir.

## Meu time
Cada carta tem um grupo: Titulares, Reservas ou Não relacionados. Ao printar, você escolhe o grupo e as cartas entram direto nele.

## Base de cartas
`data/cartas.json`: as cartas especiais do pesdb.net (nome, posição, geral, máximo, tipo e estilos). O site usa para completar cada carta lida (foto, estilo, tipo). Atualizar: `python3 -I tools/base.py` (uns 25 min).
