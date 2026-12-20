# Fontes de produtos
- Achados do Java (achadosdojava.netlify.app/ig): varrido 14/12/2026, 3.067 produtos limpos nomeados.
- Hype Achados (collshp.com/hypeachadoss): coleção oficial Shopee, enviada 14/12/2026. Extrair produtos, decodificar loja+item, gerar links do Adriano via API quando liberada, publicar na vitrine. Não usar links do outro afiliado.
  - Leitura 14/12 noite: 140 produtos, perfil "achados shopee", foco streetwear (conjuntos 28, roupas 25, camisetas 19, shorts/bermuda 16, moletom 13, calças 11, periféricos 5, tênis só 4 — ex. Air Max TN Supreme R$ 263,15 e Air Max TN 7 R$ 344,85). Preços nos cards; alguns títulos truncados/repetidos. Complementa o Java (3.067 produtos, 271 tênis); deduplicar na extração.

## Fonte 3 — Busca Promo (buscapromoofertas.com.br/busca)
- Indicada por Adriano em 16/12/2026: "Podemos usar essa página também para garimpar, ela atualiza 24hrs por dia".
- Varredura 16/12/2026 ~12h44: feed ao vivo de ofertas/cupons replicando grupo em tempo real; ~16.860 ofertas no contador, lotes de 25 via botão "Ver mais".
- Primeiros 50 produtos: Mercado Livre 44 (88%), Amazon 4, Magalu 1, AliExpress 1, Shopee 0. Cupons: 13 (ML 11, Shopee 2).
- Cards com foto, loja, tempo, categoria, preço de/por, cupom copiável. Links de produto via redirecionador próprio /ir/<código>; cupons apontam direto (s.shopee.com.br, mercadolivre.com.br/cupons).
- Uso previsto: garimpo diário de ofertas novas (principalmente ML) e cupons; decodificar destino e gerar link próprio — nunca usar link deles.

## Fonte 4 — Boomtrend.br (Shopee), salva em 16/12/2026
- Loja vendedora internacional (chinesa) de streetwear na Shopee, indicada pelo Adriano.
- 4.9 de avaliação, 12,2 mil seguidores, 15K+ vendidos recentemente, 301K+ produtos.
- Cupom da loja: R$10 de desconto em compras acima de R$100, válido até 31/12/2026.
- Exemplos vistos: camisetas streetwear R$103–121 no Pix, moletom R$242+.
- Plano: garimpar ofertas dela quando a Open API da Shopee liberar (links em lote).
- Link de referência enviado pelo Adriano: https://s.shopee.com.br/2qWyEHxBtI
- Dados conferidos em 16/12: shop_id 1270783450, 286 produtos, avaliação 4.9 (5,5 mil notas), 12,2 mil seguidores, na Shopee há 30 meses. Página: https://shopee.com.br/boomtrend.br

## Fonte 5 — Central de Tênis (cccca.br, Shopee), salva em 16/12/2026
- Loja de tênis de basquete indicada pelo Adriano. Página: https://shopee.com.br/cccca.br
- shop_id 1938424756, 17 produtos, 28 seguidores, sem avaliações ainda, loja há 28 dias (nova).
- Modelos camuflados A1/A3/A4/A5/A6/A9/A13, j1/j3/j4/j5/j7/j11, JA3, PS3 — preços R$265–292 no Pix, descontos de 45–46%.
- Plano: garimpar quando a Open API liberar; atenção por ser loja nova/sem avaliações.
- Links enviados: https://br.shp.ee/VJobRqZc e https://s.shopee.com.br/2gDY29kVvD

## Fonte 6 — magictshirts1 (Shopee), salva em 19/12/2026
- Loja de roupa streetwear indicada pelo Adriano em 19/12/2026: "Guarde pra gente buscar produtos para a nossa vitrine" / "Quando liberar a API" / "Categoria roupa streetwear".
- Link enviado (página da loja, não anúncio específico): https://br.shp.ee/tYW2nknQ → https://shopee.com.br/magictshirts1
- shop_id, nº de produtos, avaliação e vendidos ainda não conferidos (leitura de texto da Shopee bloqueada; conferir no navegador real ou via API).
- Plano: quando a Open API da Shopee liberar, puxar o catálogo dela e da Boomtrend.br (Fonte 4), filtrar por vendidos e comissão, gerar links do Adriano em lote e montar a seção de roupa streetwear da vitrine. Nunca usar link de outro afiliado.
- Confirmado por Adriano em 19/12: as duas últimas lojas enviadas (magictshirts1 e Boomtrend.br) são a frente de roupa streetwear.
