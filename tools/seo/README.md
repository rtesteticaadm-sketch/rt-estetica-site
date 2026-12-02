# SEO local — RT Estética Avançada

- `paginas.py`: conteúdo das páginas de serviço (uma por serviço, foco em "serviço + Morrinhos")
  e da página da região (Caldas Novas, Goiatuba, Pontalina, Piracanjuba).
- `build.py`: gera `/<slug>/index.html` de cada página, atualiza a lista de serviços no rodapé
  da home (entre os marcadores `servicos-rodape`) e o `sitemap.xml`.
  Uso: `python3 tools/seo/build.py` e depois commit + deploy manual no Render.
- Para criar uma página nova: acrescente um item em `PAGINAS`, rode o build e envie a URL
  no Search Console (Inspeção de URL > Solicitar indexação).
- Regras: uma página por intenção de busca, sem páginas duplicadas por cidade (o Google trata
  como spam); sem preço, sem promessa de resultado; injetáveis e vasos só com "profissional
  habilitado" e "mediante avaliação".
- Search Console: propriedade de prefixo https://rtestetica.com.br/ verificada pelo arquivo
  `googledda92cadd1593226.html` na raiz. Não apague esse arquivo.
