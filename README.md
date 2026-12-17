# Leilão da Caixa · oportunidades

Site com os apartamentos da Caixa em Recife, Jaboatão e Olinda com 40% ou mais de desconto.
Atualizado todo dia às 11h.

- `site/` é o que vai ao ar (Vercel).
- `tools/processar_lista.py` lê a lista da Caixa (CSV) e gera `apartamentos.json`.
- `tools/gerar.py apartamentos.json DD/MM/AAAA pasta` gera o HTML independente e atualiza `site/`.
