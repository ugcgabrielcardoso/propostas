"""Gera as páginas de proposta a partir de marcas.json.

Uso (na raiz do repositório): python3 _gerador/gerar.py
Cada marca vira <slug>/index.html. Pastas que começam com _ não são publicadas pelo GitHub Pages.

Temas (campo "para_quem" da marca):
  gabriel  -> preto e dourado (identidade do Gabriel)
  stephany -> cinza claro, grafite e verde-lima (identidade da Stephany)
  dupla    -> preto, com dourado (Gabriel) e verde-lima (Stephany)
Personalização por marca: logo (arquivo na pasta da marca ou URL), logo_original (true = não pintar),
cor_marca (detalhe fino), contato_nome (quem pediu), o_que_vi (opcional), 3 ideias com vídeo de
referência (creator: gabriel ou stephany).
"""
import json, html, pathlib, urllib.parse

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = json.loads((RAIZ / "_gerador" / "marcas.json").read_text(encoding="utf-8"))
SITE = "https://ugcgabrielcardoso.github.io/propostas/"
e = html.escape

TEMAS = {
    "gabriel": dict(escuro=True, bg="#0e0e0e", card="#171717", linha="#2a2a2a", texto="#f2f2f2", suave="#a9a9a9",
                    acento="#D4AF37", acento2="#f0d77b", sobre_acento="#111", destaque="#D4AF37",
                    fonte_titulo='"Archivo","Arial Black",sans-serif', fonte_url="Archivo:wght@800;900"),
    "stephany": dict(escuro=False, bg="#eeede8", card="#f7f7f3", linha="#d8d7d0", texto="#1b1c1a", suave="#5c5e59",
                     acento="#1b1c1a", acento2="#33352f", sobre_acento="#d6f35a", destaque="#d6f35a",
                     fonte_titulo='"Inter Tight","Segoe UI",sans-serif', fonte_url="Inter+Tight:wght@700;800;900"),
    "dupla": dict(escuro=True, bg="#0e0e0e", card="#171717", linha="#2a2a2a", texto="#f2f2f2", suave="#a9a9a9",
                  acento="#D4AF37", acento2="#f0d77b", sobre_acento="#111", destaque="#D4AF37",
                  fonte_titulo='"Archivo","Arial Black",sans-serif', fonte_url="Archivo:wght@800;900"),
}
COR_CREATOR = {"gabriel": "#D4AF37", "stephany": "#d6f35a"}


def play(v, tema):
    vid = e(v["youtube"])
    quem = v.get("creator", "gabriel")
    nome = DADOS["creators"][quem]["nome"]
    selo = f'<span class="quem" style="--c:{COR_CREATOR[quem]}">{e(nome)}</span>' if tema == "dupla" else ""
    return f'''
        <figure class="video">
          <button class="play" data-id="{vid}" aria-label="Assistir: {e(v['titulo'])}">
            <img src="https://i.ytimg.com/vi/{vid}/oar2.jpg" alt="" loading="lazy" onerror="this.src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg'">
            {selo}<span class="play-ico" aria-hidden="true">▶</span>
          </button>
          <figcaption><strong>{e(v['marca'])}</strong> · {e(v['titulo'])}</figcaption>
        </figure>'''


def ref_txt(v, tema):
    if tema == "dupla":
        return ("Parecido com este que o Gabriel já fez:" if v.get("creator", "gabriel") == "gabriel"
                else "Parecido com este que a Stephany já fez:")
    return "Parecido com este que já fiz:"


def pacotes(chave):
    out = []
    for p in DADOS["precos"][chave]:
        rec = p.get("recomendado")
        itens = "".join(f"<li>{e(i)}</li>" for i in p["itens"])
        out.append(f'''
        <article class="pacote{' rec' if rec else ''}">
          {'<span class="selo">Mais escolhido</span>' if rec else ''}
          <h3>{e(p['nome'])}</h3>
          <p class="preco">{e(p['preco'])}<small>{e(p.get('sufixo', ''))}</small></p>
          {f'<p class="argumento">{e(p["argumento"])}</p>' if p.get('argumento') else ''}
          <ul>{itens}</ul>
        </article>''')
    return "".join(out)


def logo_html(m, tema):
    if not m.get("logo"):
        return f'<span class="logo-txt">{e(m["marca"])}</span>'
    filtro = "none" if m.get("logo_original") else ("brightness(0) invert(1)" if TEMAS[tema]["escuro"] else "brightness(0)")
    return (f'<img class="logo" src="{e(m["logo"])}" alt="{e(m["marca"])}" style="filter:{filtro}" '
            f'onerror="this.outerHTML=\'<span class=logo-txt>{e(m["marca"])}</span>\'">')


def foto_html(tema):
    if tema == "dupla":
        if (RAIZ / "casal.jpg").exists():
            return '<div class="foto"><img src="../casal.jpg" alt="Gabriel e Stephany"></div>'
        return '''<div class="foto dupla-fotos">
      <img class="f1" src="../foto-capa.jpg" alt="Gabriel Cardoso">
      <img class="f2" src="../steph-capa.jpg" alt="Stephany Santos">
    </div>'''
    arq = "steph-capa.jpg" if tema == "stephany" else "foto-capa.jpg"
    return f'<div class="foto"><img src="../{arq}" alt=""></div>'


def pagina(m):
    tema = m["para_quem"]
    T = TEMAS[tema]
    C = DADOS["por_tema"][tema]
    nos = tema == "dupla"
    marca = m["marca"]
    cor_marca = m.get("cor_marca", T["acento"])
    portfolios = [DADOS["creators"][c] for c in C["creators"]]
    links_port = "".join(
        f'<a class="btn-sec" href="{e(c["portfolio"])}" target="_blank" rel="noopener">Ver todos os trabalhos · {e(c["nome"])}</a>'
        for c in portfolios)
    ideias = "".join(f'''
      <article class="ideia">
        <div>
          <span class="num">0{i + 1}</span>
          <h3>{e(d['titulo'])}</h3>
          <p>{e(d['descricao'])}</p>
        </div>
        <p class="ref">{ref_txt(d['referencia'], tema)}</p>
        {play(d['referencia'], tema)}
      </article>''' for i, d in enumerate(m["ideias"]))
    zap = m.get("whatsapp", DADOS["whatsapp"])
    wa = f"https://wa.me/{zap['numero']}?text={urllib.parse.quote(f'Oi! Vi a proposta para a {marca} e quero conversar.')}"
    numeros = "".join(f"<div><strong>{e(n['valor'])}</strong><span>{e(n['rotulo'])}</span></div>" for n in C["numeros"])
    marcas_lista = " · ".join(e(x) for x in C["marcas"])
    saudacao = ""
    if m.get("contato_nome"):
        saudacao = f'<p class="para">{e(m["contato_nome"])}, {"preparamos" if nos else "preparei"} esta página só para a {e(marca)}.</p>'
    o_que_vi = ""
    if m.get("o_que_vi"):
        o_que_vi = f'''
<section class="vi">
  <div class="wrap vi-grid">
    <div>{logo_html(m, tema)}</div>
    <div>
      <p class="rotulo">{'O que vimos' if nos else 'O que eu vi'} na {e(marca)}</p>
      <p class="vi-txt">{e(m['o_que_vi'])}</p>
    </div>
  </div>
</section>'''
    escopo = ""
    if m.get("escopo"):
        linhas = "".join(f'<div class="esc-item"><span>{e(x["pergunta"])}</span><strong>{e(x["resposta"])}</strong>'
                         + (f'<small>{e(x["detalhe"])}</small>' if x.get("detalhe") else "") + '</div>' for x in m["escopo"])
        escopo = f'''
<section id="escopo">
  <div class="wrap">
    <p class="rotulo">O que vocês pediram</p>
    <h2>O orçamento que vocês pediram, <em>direto ao ponto</em></h2>
    <p class="intro">{e(m.get("escopo_intro", "Respondendo o que vocês perguntaram no direct."))}</p>
    <div class="escopo">{linhas}</div>
  </div>
</section>'''
    if T["escuro"]:
        em_css = f"em {{ font-style:normal; color:{T['destaque']}; }}"
    else:
        em_css = f"em {{ font-style:normal; background:linear-gradient(transparent 58%, {T['destaque']} 58%); padding:0 .08em; }}"
    titulo_pag = f"Proposta UGC para {marca} · {C['nome']}"
    whats_quem = "" if tema == "gabriel" else " do Gabriel"
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(titulo_pag)}</title>
<meta property="og:title" content="{e(titulo_pag)}">
<meta property="og:description" content="{e('3 ideias de vídeo feitas para a ' + marca + ', exemplos e pacotes.')}">
<meta property="og:image" content="{SITE}{C['og_foto']}">
<meta name="theme-color" content="{T['bg']}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family={T['fonte_url']}&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {{ --bg:{T['bg']}; --card:{T['card']}; --linha:{T['linha']}; --texto:{T['texto']}; --suave:{T['suave']}; --acento:{T['acento']}; --acento-2:{T['acento2']}; --sobre-acento:{T['sobre_acento']}; --marca:{cor_marca}; --t:{T['fonte_titulo']}; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html {{ scroll-behavior:smooth; }}
  body {{ background:var(--bg); color:var(--texto); font:400 16px/1.6 Montserrat,system-ui,sans-serif; -webkit-font-smoothing:antialiased; }}
  body::before {{ content:""; position:fixed; inset:0 0 auto 0; height:4px; background:linear-gradient(90deg,var(--marca),var(--acento)); z-index:20; }}
  a {{ color:inherit; }}
  .wrap {{ width:min(1080px,100% - 40px); margin-inline:auto; }}
  section {{ padding:72px 0; border-top:1px solid var(--linha); }}
  .rotulo {{ color:var(--suave); font-weight:700; letter-spacing:.18em; text-transform:uppercase; font-size:.75rem; margin-bottom:12px; }}
  .rotulo::before {{ content:""; display:inline-block; width:8px; height:8px; border-radius:50%; background:var(--marca); margin-right:8px; vertical-align:1px; box-shadow:0 0 0 2px var(--linha); }}
  h1,h2 {{ font-family:var(--t); font-weight:900; line-height:1.05; letter-spacing:-.01em; }}
  h1 {{ font-size:clamp(2.3rem,5.6vw,4rem); }}
  h2 {{ font-size:clamp(1.8rem,4vw,2.7rem); margin-bottom:14px; }}
  {em_css}
  .intro {{ color:var(--suave); max-width:640px; }}
  .capa {{ padding:52px 0 64px; border:0; }}
  .capa-grid {{ display:grid; grid-template-columns:1.3fr .9fr; gap:48px; align-items:center; }}
  .feito {{ display:inline-flex; align-items:center; gap:12px; border:1px solid var(--linha); border-left:4px solid var(--marca); background:var(--card); padding:9px 16px; border-radius:12px; margin-bottom:22px; }}
  .feito span {{ font-size:.72rem; font-weight:700; letter-spacing:.14em; text-transform:uppercase; color:var(--suave); }}
  .logo {{ height:26px; width:auto; max-width:150px; object-fit:contain; display:block; }}
  .logo-txt {{ font-family:var(--t); font-weight:900; font-size:1.1rem; }}
  .para {{ font-weight:600; margin-top:18px; }}
  .capa p.lead {{ font-size:1.08rem; color:var(--suave); margin:10px 0 26px; max-width:560px; }}
  .foto img {{ width:100%; aspect-ratio:4/5; object-fit:cover; border-radius:20px; border:1px solid var(--linha); display:block; }}
  .dupla-fotos {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  .dupla-fotos img {{ aspect-ratio:3/5; }}
  .dupla-fotos .f1 {{ object-position:50% 20%; border:2px solid #D4AF37; }}
  .dupla-fotos .f2 {{ object-position:50% 25%; margin-top:44px; border:2px solid #d6f35a; }}
  .numeros {{ display:flex; gap:32px; flex-wrap:wrap; margin-top:30px; }}
  .numeros strong {{ display:block; font-family:var(--t); font-weight:900; font-size:1.9rem; line-height:1; }}
  .numeros span {{ font-size:.82rem; color:var(--suave); font-weight:600; }}
  .btn {{ display:inline-flex; align-items:center; gap:10px; background:var(--acento); color:var(--sobre-acento); font-weight:700; padding:15px 26px; border-radius:999px; text-decoration:none; transition:transform .2s, background .2s; }}
  .btn:hover {{ transform:translateY(-2px); background:var(--acento-2); }}
  .btn-sec {{ display:inline-block; border:1.5px solid var(--texto); font-weight:700; padding:13px 22px; border-radius:999px; text-decoration:none; margin:6px; transition:background .2s,color .2s; }}
  .btn-sec:hover {{ background:var(--texto); color:var(--bg); }}
  .vi {{ padding:44px 0; }}
  .vi-grid {{ display:grid; grid-template-columns:200px 1fr; gap:36px; align-items:center; }}
  .vi-grid > div:first-child {{ display:grid; place-items:center; aspect-ratio:1; border-radius:20px; background:var(--card); border:1px solid var(--linha); border-top:4px solid var(--marca); padding:24px; }}
  .vi-grid .logo {{ height:auto; width:100%; max-height:70px; }}
  .vi-txt {{ font-size:1.12rem; line-height:1.6; max-width:720px; }}
  .ideias {{ display:grid; grid-template-columns:repeat(3,1fr); gap:22px; margin-top:36px; }}
  .ideia {{ display:flex; flex-direction:column; background:var(--card); border:1px solid var(--linha); border-top:3px solid var(--marca); border-radius:20px; padding:24px 22px; }}
  .num {{ font-family:var(--t); font-weight:900; font-size:.95rem; color:var(--suave); }}
  .ideia h3 {{ font-family:var(--t); font-size:1.25rem; margin:4px 0 10px; line-height:1.15; }}
  .ideia p {{ color:var(--suave); font-size:.93rem; line-height:1.55; }}
  .ideia .ref {{ margin-top:auto; padding-top:18px; text-align:center; color:var(--texto); font-weight:700; font-size:.82rem; }}
  .ideia .video {{ padding-top:10px; }}
  .video {{ width:100%; max-width:215px; margin-inline:auto; }}
  .play {{ position:relative; display:block; width:100%; aspect-ratio:9/16; border:0; border-radius:16px; overflow:hidden; cursor:pointer; background:#000; }}
  .play img {{ width:100%; height:100%; object-fit:cover; opacity:.92; transition:transform .4s, opacity .3s; }}
  .play:hover img {{ transform:scale(1.04); opacity:1; }}
  .play-ico {{ position:absolute; inset:0; margin:auto; width:56px; height:56px; border-radius:50%; background:var(--acento); color:var(--sobre-acento); display:grid; place-items:center; font-size:1.2rem; padding-left:4px; }}
  .quem {{ position:absolute; top:10px; left:10px; background:var(--c); color:#111; font-weight:800; font-size:.72rem; padding:4px 10px; border-radius:999px; }}
  .video iframe {{ width:100%; aspect-ratio:9/16; border:0; border-radius:16px; display:block; background:#000; }}
  .video figcaption {{ font-size:.8rem; color:var(--suave); margin-top:10px; text-align:center; line-height:1.4; min-height:2.8em; }}
  .portfolio-cta {{ margin-top:40px; text-align:center; }}
  .portfolio-cta p {{ color:var(--suave); margin-bottom:12px; }}
  .escopo {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:16px; margin-top:32px; }}
  .esc-item {{ background:var(--card); border:1px solid var(--linha); border-left:4px solid var(--acento); border-radius:16px; padding:20px 22px; display:flex; flex-direction:column; gap:6px; }}
  .esc-item span {{ color:var(--suave); font-size:.88rem; font-weight:600; }}
  .esc-item strong {{ font-family:var(--t); font-size:1.45rem; font-weight:900; line-height:1.15; }}
  .esc-item small {{ color:var(--suave); font-size:.85rem; line-height:1.45; }}
  .pacotes {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:18px; margin-top:36px; align-items:stretch; }}
  .pacote {{ position:relative; background:var(--card); border:1px solid var(--linha); border-radius:20px; padding:28px 24px; }}
  .pacote.rec {{ border:2px solid var(--acento); }}
  .selo {{ position:absolute; top:-13px; left:24px; background:var(--acento); color:var(--sobre-acento); font-weight:800; font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; padding:5px 12px; border-radius:999px; }}
  .pacote h3 {{ font-size:1.05rem; font-weight:700; }}
  .preco {{ font-family:var(--t); font-size:2.2rem; font-weight:900; margin:8px 0 4px; line-height:1.1; }}
  .preco small {{ font-family:Montserrat,sans-serif; font-size:.85rem; color:var(--suave); font-weight:600; margin-left:4px; }}
  .argumento {{ font-size:.85rem; color:var(--suave); font-weight:700; margin-bottom:12px; }}
  .pacote ul {{ list-style:none; display:grid; gap:9px; margin-top:14px; }}
  .pacote li {{ padding-left:22px; position:relative; font-size:.92rem; }}
  .pacote li::before {{ content:"✓"; position:absolute; left:0; font-weight:800; }}
  .validade {{ margin-top:26px; display:inline-block; border:1px dashed var(--suave); padding:10px 16px; border-radius:12px; font-weight:600; font-size:.92rem; }}
  .passos {{ display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-top:30px; counter-reset:p; }}
  .passo {{ border-top:2px solid var(--acento); padding-top:14px; }}
  .passo::before {{ counter-increment:p; content:"0" counter(p); font-family:var(--t); font-weight:900; }}
  .passo h4 {{ margin:6px 0 4px; font-size:1rem; }}
  .passo p {{ color:var(--suave); font-size:.9rem; }}
  .marcas {{ color:var(--suave); font-size:.92rem; margin-top:22px; line-height:1.9; }}
  footer {{ padding:72px 0 90px; border-top:1px solid var(--linha); text-align:center; }}
  footer h2 {{ margin-bottom:12px; }}
  footer .contatos {{ margin-top:22px; color:var(--suave); font-size:.92rem; }}
  .flutuante {{ position:fixed; right:18px; bottom:18px; z-index:9; box-shadow:0 10px 30px rgba(0,0,0,.35); }}
  @media (max-width:980px) {{ .ideias {{ grid-template-columns:1fr; max-width:520px; margin-inline:auto; }} }}
  @media (max-width:820px) {{
    section {{ padding:48px 0; }}
    .passos {{ grid-template-columns:1fr 1fr; }}
    .capa {{ padding:20px 0 28px; }}
    .capa-grid {{ grid-template-columns:1fr; gap:0; }}
    .foto {{ order:-1; margin-bottom:14px; }}
    .foto img {{ width:100px; height:100px; aspect-ratio:auto; border-radius:50%; border:3px solid var(--acento); object-position:50% 15%; }}
    .dupla-fotos {{ display:flex; gap:0; }}
    .dupla-fotos img {{ aspect-ratio:auto; }}
    .dupla-fotos .f2 {{ margin:0 0 0 -20px; }}
    .feito {{ display:flex; width:fit-content; margin-bottom:12px; padding:7px 12px; }}
    .feito span {{ font-size:.64rem; }}
    .logo {{ height:20px; max-width:110px; }}
    .para {{ margin-top:10px; font-size:.92rem; }}
    h1 {{ font-size:1.9rem; }}
    .capa p.lead {{ font-size:.92rem; line-height:1.5; margin:8px 0 16px; }}
    .btn {{ padding:13px 22px; font-size:.95rem; }}
    .numeros {{ gap:10px; flex-wrap:nowrap; margin-top:18px; }}
    .numeros > div {{ flex:1; }}
    .numeros strong {{ font-size:1.3rem; }}
    .numeros span {{ font-size:.7rem; line-height:1.3; display:block; margin-top:4px; }}
    .vi-grid {{ grid-template-columns:1fr; gap:18px; }}
    .vi-grid > div:first-child {{ aspect-ratio:auto; padding:18px; }}
    .vi-txt {{ font-size:1rem; }}
    .ideias {{ gap:18px; }}
    .ideia {{ padding:20px 18px; }}
    .ideia h3 {{ font-size:1.15rem; }}
    .ideia p {{ font-size:.88rem; }}
    .ideia .ref {{ padding-top:12px; }}
    .video {{ max-width:min(205px, 30vh); }}
    .flutuante {{ padding:11px 18px; right:12px; bottom:12px; }}
  }}
</style>
</head>
<body>

<section class="capa">
  <div class="wrap capa-grid">
    <div>
      <div class="feito"><span>Proposta feita para</span>{logo_html(m, tema)}</div>
      <h1>{m['titulo']}</h1>
      {saudacao}
      <p class="lead">{e(m['abertura'])}</p>
      <a class="btn" href="#pacotes">Ver pacotes e valores ↓</a>
      <div class="numeros">{numeros}</div>
    </div>
    {foto_html(tema)}
  </div>
</section>
{o_que_vi}
<section id="ideias">
  <div class="wrap">
    <p class="rotulo">Ideias para a {e(marca)}</p>
    <h2>3 vídeos pensados <em>só para vocês</em></h2>
    <p class="intro">Cada ideia vem com um vídeo {'nosso' if nos else 'meu'} parecido, para vocês verem o estilo antes de qualquer coisa. Toque no vídeo para assistir aqui mesmo.</p>
    <div class="ideias">{ideias}</div>
    <div class="portfolio-cta">
      <p>Quer ver mais? {'Nossos portfólios têm' if nos else 'Meu portfólio tem'} vídeos de vários nichos.</p>
      {links_port}
    </div>
  </div>
</section>

{escopo}
<section id="pacotes">
  <div class="wrap">
    <p class="rotulo">{'Para testar mais criativos' if m.get('escopo') else 'Pacotes e valores'}</p>
    <h2>Escolha o formato que <em>cabe no plano</em> de vocês</h2>
    <p class="intro">{m['intro_pacotes'] if m.get('intro_pacotes') else 'Todos os vídeos já incluem roteiro aprovado antes da gravação, legendas, <strong>até 2 rodadas de ajuste</strong> e <strong>6 meses de direito de uso em anúncios</strong>.'}</p>
    <div class="pacotes">{pacotes(m['tabela'])}</div>
    <p class="validade">{e(m['nota_valores']) if m.get('nota_valores') else 'Valores válidos até ' + e(m['validade'])}</p>
  </div>
</section>

<section>
  <div class="wrap">
    <p class="rotulo">Como funciona</p>
    <h2>Simples do <em>começo ao fim</em></h2>
    <div class="passos">
      <div class="passo"><h4>Briefing</h4><p>Vocês contam o objetivo e o produto foco.</p></div>
      <div class="passo"><h4>Roteiro</h4><p>{'Mandamos' if nos else 'Mando'} o roteiro e só {'gravamos' if nos else 'gravo'} depois do OK de vocês.</p></div>
      <div class="passo"><h4>Gravação</h4><p>Produto em uso de verdade, no {'nosso' if nos else 'meu'} dia a dia.</p></div>
      <div class="passo"><h4>Entrega</h4><p>Vídeos prontos para postar e rodar em anúncio, com até 2 rodadas de ajuste.</p></div>
    </div>
    <p class="marcas"><strong style="color:var(--texto)">Marcas que já confiaram no {'nosso' if nos else 'meu'} trabalho:</strong> {marcas_lista}</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <h2>Bora <em>fazer acontecer</em>?</h2>
    <p class="intro" style="margin:0 auto 26px">É só tocar no botão: abre o WhatsApp{whats_quem} com a mensagem pronta.</p>
    <a class="btn" href="{wa}" target="_blank" rel="noopener">Falar no WhatsApp</a>
    <div style="margin-top:22px">{links_port}</div>
    <p class="contatos">{e(zap['email'])} · {e(zap['exibir'])}</p>
  </div>
</footer>

<a class="btn flutuante" href="{wa}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">WhatsApp</a>

<script>
  document.querySelectorAll('.play').forEach(b => b.addEventListener('click', () => {{
    const f = document.createElement('iframe');
    f.src = 'https://www.youtube.com/embed/' + b.dataset.id + '?autoplay=1&playsinline=1&rel=0';
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.title = b.getAttribute('aria-label');
    b.replaceWith(f);
  }}));
</script>
</body>
</html>
'''


for m in DADOS["marcas"]:
    pasta = RAIZ / m["slug"]
    pasta.mkdir(exist_ok=True)
    (pasta / "index.html").write_text(pagina(m), encoding="utf-8")
    print("gerado:", m["slug"], "·", m["para_quem"])
