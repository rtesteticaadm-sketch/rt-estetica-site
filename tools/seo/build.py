# -*- coding: utf-8 -*-
"""Gera as páginas de serviço (SEO local), o rodapé de serviços da home e o sitemap.

Uso (na raiz do repositório):  python3 tools/seo/build.py
"""
import json, os, sys, html, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paginas import PAGINAS, REGIAO, CIDADES_REGIAO

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SITE = "https://rtestetica.com.br"
HOJE = datetime.date.today().isoformat()
IG = "https://www.instagram.com/rt_esteticaavancanda/"
FB = "https://www.facebook.com/profile.php?id=61593306115531"
YT = "https://www.youtube.com/@rtesteticaavancada"
WA = "https://wa.me/5564992724619"
MAPS = "https://www.google.com/maps/search/?api=1&query=RT+Est%C3%A9tica+Avan%C3%A7ada+Morrinhos+GO"
BY_SLUG = {p["slug"]: p for p in PAGINAS}
esc = html.escape

def strip_tags(s):
    import re
    return re.sub("<[^>]+>", "", s)

def ld(obj):
    return '  <script type="application/ld+json">\n  ' + json.dumps(obj, ensure_ascii=False) + "\n  </script>\n"

SVG = {
 "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3Zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6Zm4.9-8.95a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0ZM12 3.6c2.7 0 3 0 4.1.06 1 .05 1.6.2 2 .36.5.2.9.44 1.3.84.4.4.64.8.84 1.3.15.4.31.96.36 2 .05 1.1.06 1.4.06 4.1s0 3-.06 4.1c-.05 1-.2 1.6-.36 2-.2.5-.44.9-.84 1.3-.4.4-.8.64-1.3.84-.4.15-.96.31-2 .36-1.1.05-1.4.06-4.1.06s-3 0-4.1-.06c-1-.05-1.6-.2-2-.36a3.4 3.4 0 0 1-1.3-.84 3.4 3.4 0 0 1-.84-1.3c-.15-.4-.31-.96-.36-2C3.6 15 3.6 14.7 3.6 12s0-3 .06-4.1c.05-1 .2-1.6.36-2 .2-.5.44-.9.84-1.3.4-.4.8-.64 1.3-.84.4-.15.96-.31 2-.36C9 3.6 9.3 3.6 12 3.6ZM12 2c-2.7 0-3.1 0-4.1.06-1.1.05-1.8.22-2.4.46-.66.26-1.2.6-1.8 1.15-.55.55-.9 1.1-1.15 1.8-.24.6-.41 1.3-.46 2.4C2 8.9 2 9.3 2 12s0 3.1.06 4.1c.05 1.1.22 1.8.46 2.4.26.66.6 1.2 1.15 1.8.55.55 1.1.9 1.8 1.15.6.24 1.3.41 2.4.46 1 .05 1.4.06 4.1.06s3.1 0 4.1-.06c1.1-.05 1.8-.22 2.4-.46.66-.26 1.2-.6 1.8-1.15.55-.55.9-1.1 1.15-1.8.24-.6.41-1.3.46-2.4.05-1 .06-1.4.06-4.1s0-3.1-.06-4.1c-.05-1.1-.22-1.8-.46-2.4a4.9 4.9 0 0 0-1.15-1.8 4.9 4.9 0 0 0-1.8-1.15c-.6-.24-1.3-.41-2.4-.46C15.1 2 14.7 2 12 2Z"/></svg>',
 "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.4 21.9v-7.7h2.6l.4-3h-3V9.3c0-.87.24-1.46 1.5-1.46h1.6V5.16A21 21 0 0 0 14.2 5c-2.3 0-3.9 1.4-3.9 4v2.2H7.7v3h2.6v7.7h3.1Z"/></svg>',
 "yt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.76-1.77C18.3 5 12 5 12 5s-6.3 0-7.84.43A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.76 1.77C5.7 19 12 19 12 19s6.3 0 7.84-.43a2.5 2.5 0 0 0 1.76-1.77A26 26 0 0 0 22 12a26 26 0 0 0-.4-4.8ZM10 15V9l5.2 3-5.2 3Z"/></svg>',
 "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.7 11.8 11.8 0 0 0 4.5 4c1.7.7 2.3.8 3.1.6a2.7 2.7 0 0 0 1.8-1.2 2.2 2.2 0 0 0 .1-1.2c0-.1-.2-.2-.4-.3Z"/></svg>',
}

def social_strip():
    return f'''  <div class="social-strip" aria-label="Redes sociais da RT">
    <div class="social-strip__inner">
      <span class="social-strip__label">Siga a RT nas redes</span>
      <ul class="social">
        <li><a class="social__btn social__btn--ig" href="{IG}" target="_blank" rel="noopener" aria-label="Instagram da RT Estética Avançada" data-track="rede_instagram">{SVG["ig"]}</a></li>
        <li><a class="social__btn social__btn--fb" href="{FB}" target="_blank" rel="noopener" aria-label="Facebook da RT Estética Avançada" data-track="rede_facebook">{SVG["fb"]}</a></li>
        <li><a class="social__btn social__btn--yt" href="{YT}" target="_blank" rel="noopener" aria-label="Canal da RT Estética Avançada no YouTube" data-track="rede_youtube">{SVG["yt"]}</a></li>
        <li><a class="social__btn social__btn--wa" data-wa="Olá! Vim pelo site e quero agendar uma avaliação." data-wa-origem="redes-topo" href="{WA}" aria-label="WhatsApp da RT Estética Avançada">{SVG["wa"]}</a></li>
      </ul>
    </div>
  </div>
'''

MENU = [("/#servicos", "Serviços"), ("/depilacao-a-laser-morrinhos/", "Depilação a laser"), ("/#espaco", "Nosso espaço"),
        ("/#guia", "Dicas"), ("/#duvidas", "Dúvidas"), ("/#contato", "Contato")]

def header():
    m = "\n".join(f'        <a href="{h}">{t}</a>' for h, t in MENU)
    mm = "\n".join(f'      <a href="{h}">{t}</a>' for h, t in MENU)
    return f'''  <header class="topbar" id="topo">
    <div class="topbar__inner">
      <a href="/" class="brand" aria-label="RT Estética Avançada, página inicial">
        <img src="/assets/img/logo.webp" alt="" width="46" height="46">
        <span class="brand__text"><span><strong>RT</strong> Estética Avançada</span><small>Laser e Bem-Estar</small></span>
      </a>
      <nav class="menu" aria-label="Menu principal">
{m}
      </nav>
      <a class="btn btn--wine btn--sm topbar__cta" data-wa="Olá! Vim pelo site e quero agendar uma avaliação." data-wa-origem="topo" href="#">Agendar</a>
      <button class="burger" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu-mobile"><span></span><span></span></button>
    </div>
    <nav class="menu-mobile" id="menu-mobile" aria-label="Menu">
{mm}
      <a class="btn btn--wine" data-wa="Olá! Vim pelo site e quero agendar uma avaliação." data-wa-origem="menu" href="#">Agendar pelo WhatsApp</a>
    </nav>
  </header>
'''

def footer_services():
    links = "\n".join(f'          <li><a href="/{p["slug"]}/">{esc(p["nome"])} em Morrinhos</a></li>' for p in PAGINAS)
    links += f'\n          <li><a href="/{REGIAO["slug"]}/">Atendimento em Caldas Novas, Goiatuba, Pontalina e Piracanjuba</a></li>'
    return f'''<!-- servicos-rodape:inicio -->
    <nav class="wrap footer__svc" aria-label="Serviços em Morrinhos">
      <p class="footer__svc-title">Serviços da RT em Morrinhos - GO</p>
      <ul>
{links}
      </ul>
    </nav>
    <!-- servicos-rodape:fim -->'''

def footer():
    return f'''  <footer class="footer">
    <div class="wrap footer__grid">
      <a href="/" class="brand"><img src="/assets/img/logo.webp" alt="" width="40" height="40" loading="lazy"><span class="brand__text"><span><strong>RT</strong> Estética Avançada</span><small>Laser e Bem-Estar</small></span></a>
      <nav class="footer__links" aria-label="Rodapé">
        <a href="{IG}" target="_blank" rel="noopener">Instagram</a>
        <a href="{FB}" target="_blank" rel="noopener">Facebook</a>
        <a href="{YT}" target="_blank" rel="noopener">YouTube</a>
        <a data-wa="Olá! Vim pelo site." data-wa-origem="rodape" href="#">WhatsApp</a>
        <button class="linklike" data-cookie-settings>Preferências de cookies</button>
      </nav>
    </div>
    {footer_services()}
    <p class="footer__legal">© <span id="ano"></span> RT Estética Avançada · Rua Gumercindo Inocêncio de Oliveira, 408, Jardim Santa Fé, Morrinhos - GO · (64) 99272-4619. Procedimentos realizados mediante avaliação. Resultados podem variar de pessoa para pessoa.</p>
  </footer>

  <div class="dock" hidden>
    <a class="btn btn--wine" data-wa="Olá! Vim pelo site e quero agendar minha avaliação." data-wa-origem="barra-celular" href="#">Agendar avaliação</a>
    <button class="dock__chat" data-open-chat aria-label="Tirar dúvidas com a assistente"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z"/></svg></button>
  </div>
  <div class="cursor" aria-hidden="true"><span></span></div>

  <button class="chat-fab" aria-label="Abrir conversa com a assistente da RT" aria-expanded="false" aria-controls="chat">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H9l-5 4v-4H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z"/></svg>
    <span class="chat-fab__label">Dúvidas? Fale com a gente</span>
  </button>
  <section class="chat" id="chat" role="dialog" aria-modal="false" aria-labelledby="chat-title" hidden>
    <header class="chat__head">
      <img src="/assets/img/logo.webp" alt="" width="38" height="38">
      <div><strong id="chat-title">Assistente RT</strong><span>Respostas rápidas · atendimento humano no WhatsApp</span></div>
      <button class="chat__close" aria-label="Fechar conversa">×</button>
    </header>
    <div class="chat__body" aria-live="polite"></div>
    <div class="chat__quick"></div>
    <form class="chat__form" autocomplete="off">
      <label class="sr" for="chat-input">Escreva sua dúvida</label>
      <input id="chat-input" type="text" maxlength="200" placeholder="Escreva sua dúvida…">
      <button type="submit" aria-label="Enviar">→</button>
    </form>
  </section>

  <div class="cookies" role="region" aria-label="Aviso de cookies" hidden>
    <p>Usamos cookies para medir as visitas e melhorar nossos anúncios. Você pode aceitar ou recusar.</p>
    <div><button class="btn btn--line btn--sm" data-consent="deny">Recusar</button><button class="btn btn--wine btn--sm" data-consent="grant">Aceitar</button></div>
  </div>

  <script src="/assets/js/config.js"></script>
  <script src="/assets/js/tracking.js"></script>
  <script src="/assets/js/main.js" defer></script>
  <script src="/assets/js/chat.js" defer></script>
  <script src="/assets/js/fx.js" defer></script>
</body>
</html>
'''

def head(p, schemas):
    url = f'{SITE}/{p["slug"]}/'
    img = f'{SITE}/assets/img/fotos/{p["foto"]}-1400.webp'
    return f'''<!DOCTYPE html>
<html lang="pt-BR" class="no-js">
<head>
  <meta charset="UTF-8">
  <script src="/assets/js/guard.js"></script>
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{esc(p["title"])}</title>
  <meta name="description" content="{esc(p["desc"])}">
  <meta name="theme-color" content="#FBF7F2">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="geo.region" content="BR-GO">
  <meta name="geo.placename" content="Morrinhos">
  <link rel="canonical" href="{url}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="pt_BR">
  <meta property="og:site_name" content="RT Estética Avançada">
  <meta property="og:title" content="{esc(p["title"])}">
  <meta property="og:description" content="{esc(p["desc"])}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/assets/img/og.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" type="image/png" href="/assets/img/favicon.png">
  <link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;0,9..144,500;1,9..144,300;1,9..144,400&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="preload" as="image" href="/assets/img/fotos/{p["foto"]}-1400.webp" imagesrcset="/assets/img/fotos/{p["foto"]}-720.webp 720w, /assets/img/fotos/{p["foto"]}-1400.webp 1400w" imagesizes="(max-width: 860px) 100vw, 42vw">
  <link rel="stylesheet" href="/assets/css/style.css">
{"".join(ld(s) for s in schemas)}</head>
<body class="page-svc">
  <a class="skip" href="#conteudo">Pular para o conteúdo</a>
'''

def crumbs(p):
    return f'''        <nav class="crumbs" aria-label="Você está em">
          <a href="/">Início</a><span aria-hidden="true">/</span><a href="/#servicos">Serviços</a><span aria-hidden="true">/</span><span aria-current="page">{esc(p["nome"])}</span>
        </nav>
'''

def hero(p, kicker):
    f = p["foto"]
    return f'''    <section class="page-hero">
      <div class="wrap page-hero__grid">
        <div>
{crumbs(p)}          <p class="kicker">{kicker}</p>
          <h1>{p["h1"]}</h1>
          <p class="page-hero__lead">{esc(p["lead"])}</p>
          <div class="hero__actions">
            <a class="btn btn--wine" data-wa="{esc(p["wa"])}" data-wa-origem="pagina-{p["slug"]}" href="#">{SVG["wa"]} Agendar avaliação</a>
            <a class="btn btn--line" href="#local">Endereço e horário</a>
          </div>
        </div>
        <figure class="page-hero__photo">
          <img src="/assets/img/fotos/{f}-1400.webp" srcset="/assets/img/fotos/{f}-720.webp 720w, /assets/img/fotos/{f}-1400.webp 1400w" sizes="(max-width: 860px) 100vw, 42vw" alt="{esc(p["foto_alt"])}" width="1400" height="1750" fetchpriority="high">
        </figure>
      </div>
    </section>
'''

def local_block(nome):
    cids = ", ".join(CIDADES_REGIAO[:-1]) + " e " + CIDADES_REGIAO[-1]
    return f'''    <section class="section section--cream" id="local">
      <div class="wrap local">
        <div>
          <p class="kicker">Onde fazer {esc(nome.lower())} em Morrinhos</p>
          <h2>RT Estética Avançada, <em>no Jardim Santa Fé.</em></h2>
          <p>Atendemos Morrinhos, a zona rural e clientes de <a href="/{REGIAO["slug"]}/">{cids}</a>, sempre com horário marcado.</p>
        </div>
        <dl class="info">
          <div><dt>Endereço</dt><dd>Rua Gumercindo Inocêncio de Oliveira, 408<br>Jardim Santa Fé · Morrinhos - GO · 75652-124</dd></div>
          <div><dt>Horário</dt><dd>Segunda a sexta, das 9h às 19h<br>Atendimento com horário marcado</dd></div>
          <div><dt>WhatsApp</dt><dd><a data-wa="Olá! Vim pelo site e quero agendar uma avaliação." data-wa-origem="local" href="#">(64) 99272-4619</a></dd></div>
          <div><dd><a class="btn btn--line btn--sm" href="{MAPS}" target="_blank" rel="noopener" data-track="como_chegar">Como chegar no Google Maps</a></dd></div>
        </dl>
      </div>
    </section>
'''

def schemas_for(p, faq):
    url = f'{SITE}/{p["slug"]}/'
    s = [
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Serviços", "item": SITE + "/#servicos"},
        {"@type": "ListItem", "position": 3, "name": p["nome"], "item": url}]},
      {"@context": "https://schema.org", "@type": "Service", "@id": url + "#servico", "name": f'{p["nome"]} em Morrinhos - GO',
       "serviceType": p["nome"], "url": url, "description": p["desc"],
       "image": f'{SITE}/assets/img/fotos/{p["foto"]}-1400.webp',
       "provider": {"@type": "BeautySalon", "@id": SITE + "/#rt", "name": "RT Estética Avançada", "telephone": "+55 64 99272-4619",
                    "address": {"@type": "PostalAddress", "streetAddress": "Rua Gumercindo Inocêncio de Oliveira, 408 - Jardim Santa Fé",
                                "addressLocality": "Morrinhos", "addressRegion": "GO", "postalCode": "75652-124", "addressCountry": "BR"}},
       "areaServed": [{"@type": "City", "name": c} for c in ["Morrinhos"] + CIDADES_REGIAO]},
    ]
    if faq:
        s.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
          {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    return s

def faq_block(faq, titulo):
    items = "\n".join(f'          <details{" open" if i == 0 else ""}><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for i, (q, a) in enumerate(faq))
    return f'''        <div class="page-faq">
          <h2 class="page-h2">Perguntas frequentes sobre {esc(titulo.lower())}</h2>
          <div class="faq">
{items}
          </div>
        </div>
'''

def related(slugs):
    cards = "\n".join(f'          <a class="rel" href="/{s}/"><span class="rel__k">Também na RT</span><b>{esc(BY_SLUG[s]["nome"])}</b><span class="rel__go">Ver detalhes →</span></a>' for s in slugs)
    return f'''    <section class="section">
      <div class="wrap">
        <h2 class="page-h2">Outros serviços em Morrinhos</h2>
        <div class="rels">
{cards}
        </div>
      </div>
    </section>
'''

def page(p):
    secs = "\n".join(f'          <h2 class="page-h2">{esc(t)}</h2>\n' + "\n".join(f'          <p>{esc(x)}</p>' for x in ps) for t, ps in p["secoes"])
    lst = "\n".join(f'            <li>{esc(x)}</li>' for x in p["lista"])
    body = f'''{social_strip()}{header()}
  <main id="conteudo">
{hero(p, "Serviço · Morrinhos - GO")}
    <section class="section">
      <div class="wrap page-body">
        <article class="prose">
{secs}
        </article>
        <aside class="page-aside">
          <h2 class="page-h2">{esc(p["lista_titulo"])}</h2>
          <ul class="ticks">
{lst}
          </ul>
          <a class="btn btn--wine" data-wa="{esc(p["wa"])}" data-wa-origem="pagina-{p["slug"]}-lateral" href="#">Tirar dúvidas no WhatsApp</a>
        </aside>
      </div>
      <div class="wrap">
{faq_block(p["faq"], p["nome"])}      </div>
    </section>
{local_block(p["nome"])}{related(p["rel"])}  </main>
'''
    return head(p, schemas_for(p, p["faq"])) + body + footer()

def page_regiao():
    p = REGIAO
    top = ["depilacao-a-laser-morrinhos", "depilacao-a-laser-masculina-morrinhos", "limpeza-de-pele-morrinhos", "botox-morrinhos",
           "harmonizacao-facial-morrinhos", "drenagem-linfatica-morrinhos", "massagem-morrinhos", "tratamento-de-estrias-morrinhos"]
    svc = "\n".join(f'            <li><a href="/{s}/">{esc(BY_SLUG[s]["nome"])}</a></li>' for s in top)
    cid = "\n".join(f'''          <article class="city">
            <h2>Para quem é de {c}</h2>
            <p>Se você mora em {c} e procura depilação a laser, limpeza de pele ou outro tratamento estético, a RT te atende em Morrinhos com horário marcado. Chame no WhatsApp, conte o que quer tratar e a gente encaixa a avaliação no melhor dia para a sua viagem.</p>
            <a class="svc__link" data-wa="Olá! Sou de {c}, vim pelo site e quero agendar uma avaliação." data-wa-origem="regiao-{c.lower().replace(" ", "-")}" href="#">Agendar sendo de {c} →</a>
          </article>''' for c in CIDADES_REGIAO)
    faq = [
      ("A RT atende clientes de Caldas Novas, Goiatuba, Pontalina e Piracanjuba?", "Sim. A clínica fica em Morrinhos - GO e atende clientes da região com horário marcado."),
      ("Preciso agendar antes de ir?", "Sim. Todo atendimento é com horário marcado, para você não esperar. Agende pelo WhatsApp (64) 99272-4619."),
      ("Onde fica a RT Estética Avançada?", "Rua Gumercindo Inocêncio de Oliveira, 408, Jardim Santa Fé, Morrinhos - GO, CEP 75652-124."),
    ]
    body = f'''{social_strip()}{header()}
  <main id="conteudo">
{hero(p, "Morrinhos · Caldas Novas · Goiatuba · Pontalina · Piracanjuba")}
    <section class="section">
      <div class="wrap">
        <div class="page-body">
          <article class="prose">
            <h2 class="page-h2">Vale a viagem até Morrinhos</h2>
            <p>Na RT você encontra depilação a laser para mulheres e homens, tratamentos faciais e corporais, massagens e beleza do olhar em um espaço renovado, climatizado e tranquilo. Cada tratamento começa por uma avaliação, e o horário é reservado só para você.</p>
            <p>Para quem vem de fora, a gente organiza a agenda para aproveitar a viagem: dá para combinar mais de uma área de laser na mesma sessão, ou juntar dois serviços no mesmo dia.</p>
          </article>
          <aside class="page-aside">
            <h2 class="page-h2">Serviços mais procurados</h2>
            <ul class="ticks ticks--links">
{svc}
            </ul>
          </aside>
        </div>
        <div class="cities">
{cid}
        </div>
{faq_block(faq, "o atendimento na região")}      </div>
    </section>
{local_block("estética")}  </main>
'''
    q = dict(p, nome="Atendimento na região")
    return head(p, schemas_for(q, faq)) + body + footer()

def write(slug, content):
    d = os.path.join(ROOT, slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w").write(content)

def main():
    for p in PAGINAS:
        assert len(p["title"]) <= 65, (p["slug"], len(p["title"]))
        assert len(p["desc"]) <= 170, (p["slug"], len(p["desc"]))
        write(p["slug"], page(p))
    write(REGIAO["slug"], page_regiao())
    # rodapé de serviços na home
    idx = os.path.join(ROOT, "index.html"); s = open(idx).read()
    a, b = "<!-- servicos-rodape:inicio -->", "<!-- servicos-rodape:fim -->"
    if a in s:
        s = s[:s.index(a)] + footer_services() + s[s.index(b) + len(b):]
        open(idx, "w").write(s)
    # sitemap
    urls = [("", "1.0", "weekly")] + [(p["slug"] + "/", "0.9", "monthly") for p in PAGINAS] + [(REGIAO["slug"] + "/", "0.8", "monthly")]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    xml += "".join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{HOJE}</lastmod><changefreq>{c}</changefreq><priority>{pr}</priority></url>\n' for u, pr, c in urls)
    xml += "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(xml)
    print(len(PAGINAS) + 1, "páginas geradas")

if __name__ == "__main__":
    main()
