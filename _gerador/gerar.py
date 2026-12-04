"""Gera as páginas de proposta a partir de marcas.json.

Uso: python3 _gerador/gerar.py   (na raiz do repositório)
Cada marca vira <slug>/index.html. Pastas que começam com _ não são publicadas pelo GitHub Pages.
"""
import json, html, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
DADOS = json.loads((RAIZ / "_gerador" / "marcas.json").read_text(encoding="utf-8"))
PRECOS = DADOS["precos"]
CREATORS = DADOS["creators"]
WHATS = "5511976311538"

e = html.escape


def video_card(v):
    vid = e(v["youtube"])
    return f'''
      <figure class="video">
        <button class="play" data-id="{vid}" aria-label="Assistir: {e(v['titulo'])}">
          <img src="https://i.ytimg.com/vi/{vid}/oar2.jpg" alt="" loading="lazy" onerror="this.src='https://i.ytimg.com/vi/{vid}/hqdefault.jpg'">
          <span class="play-ico" aria-hidden="true">▶</span>
        </button>
        <figcaption><strong>{e(v['marca'])}</strong> · {e(v['titulo'])}</figcaption>
      </figure>'''


def pacotes_html(chave):
    out = []
    for p in PRECOS[chave]:
        rec = p.get("recomendado")
        itens = "".join(f"<li>{e(i)}</li>" for i in p["itens"])
        selo = '<span class="selo">Mais escolhido</span>' if rec else ""
        extra = f'<p class="argumento">{e(p["argumento"])}</p>' if p.get("argumento") else ""
        out.append(f'''
        <article class="pacote{' rec' if rec else ''}">
          {selo}
          <h3>{e(p['nome'])}</h3>
          <p class="preco">{e(p['preco'])}<small>{e(p.get('sufixo',''))}</small></p>
          {extra}
          <ul>{itens}</ul>
        </article>''')
    return "".join(out)


def pagina(m):
    quem = m["para_quem"]  # gabriel | dupla | stephany
    nomes = {"gabriel": "Gabriel Cardoso", "dupla": "Gabriel & Stephany", "stephany": "Stephany Santos"}[quem]
    portfolios = [CREATORS[c] for c in m["creators"]]
    links_port = "".join(
        f'<a class="btn-sec" href="{e(c["portfolio"])}" target="_blank" rel="noopener">Ver todos os trabalhos · {e(c["nome"])}</a>'
        for c in portfolios)
    ideias = "".join(f'''
      <article class="ideia">
        <div class="ideia-txt">
          <span class="num">0{i+1}</span>
          <h3>{e(d['titulo'])}</h3>
          <p>{e(d['descricao'])}</p>
        </div>
        <p class="ref">Parecido com este que já fiz:</p>
        {video_card(d['referencia'])}
      </article>''' for i, d in enumerate(m["ideias"]))
    msg = f"Oi Gabriel! Vi a proposta para a {m['marca']} e quero conversar."
    wa = f"https://wa.me/{WHATS}?text={html.escape(msg).replace(' ', '%20')}"
    numeros = "".join(f"<div><strong>{e(n['valor'])}</strong><span>{e(n['rotulo'])}</span></div>" for n in DADOS["numeros"])
    marcas = " · ".join(e(x) for x in DADOS["marcas_atendidas"])
    return f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Proposta UGC · {e(m['marca'])} × {e(nomes)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@800;900&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {{ --preto:#0e0e0e; --carvao:#171717; --linha:#2a2a2a; --ouro:#D4AF37; --ouro-2:#f0d77b; --texto:#f2f2f2; --suave:#a9a9a9; --t:"Archivo","Arial Black",sans-serif; }}
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  html {{ scroll-behavior:smooth; }}
  body {{ background:var(--preto); color:var(--texto); font:400 16px/1.6 Montserrat,system-ui,sans-serif; -webkit-font-smoothing:antialiased; }}
  a {{ color:inherit; }}
  .wrap {{ width:min(1080px,100% - 40px); margin-inline:auto; }}
  section {{ padding:72px 0; border-top:1px solid var(--linha); }}
  .rotulo {{ color:var(--ouro); font-weight:700; letter-spacing:.18em; text-transform:uppercase; font-size:.75rem; margin-bottom:12px; }}
  h1,h2 {{ font-family:var(--t); font-weight:900; line-height:1.05; letter-spacing:-.01em; }}
  h1 {{ font-size:clamp(2.3rem,6vw,4.2rem); }}
  h2 {{ font-size:clamp(1.8rem,4vw,2.8rem); margin-bottom:14px; }}
  em {{ font-style:normal; color:var(--ouro); }}
  .intro {{ color:var(--suave); max-width:640px; }}
  /* capa */
  .capa {{ padding:56px 0 64px; border:0; }}
  .capa-grid {{ display:grid; grid-template-columns:1.3fr .9fr; gap:48px; align-items:center; }}
  .capa p.lead {{ font-size:1.12rem; color:#d9d9d9; margin:20px 0 28px; max-width:560px; }}
  .capa img {{ width:100%; aspect-ratio:4/5; object-fit:cover; border-radius:20px; border:1px solid var(--linha); }}
  .numeros {{ display:flex; gap:32px; flex-wrap:wrap; margin-top:32px; }}
  .numeros strong {{ display:block; font-family:var(--t); font-size:1.9rem; color:var(--ouro); line-height:1; }}
  .numeros span {{ font-size:.82rem; color:var(--suave); font-weight:600; }}
  .btn {{ display:inline-flex; align-items:center; gap:10px; background:var(--ouro); color:#111; font-weight:700; padding:15px 26px; border-radius:999px; text-decoration:none; transition:transform .2s, background .2s; }}
  .btn:hover {{ transform:translateY(-2px); background:var(--ouro-2); }}
  .btn-sec {{ display:inline-block; border:1.5px solid var(--ouro); color:var(--ouro); font-weight:700; padding:13px 22px; border-radius:999px; text-decoration:none; margin:6px 10px 6px 0; transition:background .2s,color .2s; }}
  .btn-sec:hover {{ background:var(--ouro); color:#111; }}
  /* ideias */
  .ideias {{ display:grid; grid-template-columns:repeat(3,1fr); gap:22px; margin-top:36px; }}
  .ideia {{ display:flex; flex-direction:column; background:var(--carvao); border:1px solid var(--linha); border-radius:20px; padding:24px 22px; }}
  .num {{ font-family:var(--t); color:var(--ouro); font-size:.95rem; }}
  .ideia h3 {{ font-family:var(--t); font-size:1.25rem; margin:4px 0 10px; line-height:1.15; }}
  .ideia p {{ color:#cfcfcf; font-size:.93rem; line-height:1.55; }}
  .ideia .ref {{ margin-top:auto; padding-top:18px; text-align:center; color:var(--ouro); font-weight:600; font-size:.82rem; }}
  .ideia .video {{ padding-top:10px; }}
  .video {{ width:100%; max-width:215px; margin-inline:auto; }}
  .play {{ position:relative; display:block; width:100%; aspect-ratio:9/16; border:0; border-radius:16px; overflow:hidden; cursor:pointer; background:#000; }}
  .play img {{ width:100%; height:100%; object-fit:cover; opacity:.92; transition:transform .4s, opacity .3s; }}
  .play:hover img {{ transform:scale(1.04); opacity:1; }}
  .play-ico {{ position:absolute; inset:0; margin:auto; width:56px; height:56px; border-radius:50%; background:rgba(212,175,55,.95); color:#111; display:grid; place-items:center; font-size:1.2rem; padding-left:4px; }}
  .video iframe {{ width:100%; aspect-ratio:9/16; border:0; border-radius:16px; display:block; background:#000; }}
  .video figcaption {{ font-size:.8rem; color:var(--suave); margin-top:10px; text-align:center; line-height:1.4; min-height:2.8em; }}
  .portfolio-cta {{ margin-top:40px; text-align:center; }}
  .portfolio-cta p {{ color:var(--suave); margin-bottom:12px; }}
  /* pacotes */
  .pacotes {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(230px,1fr)); gap:18px; margin-top:36px; align-items:stretch; }}
  .pacote {{ position:relative; background:var(--carvao); border:1px solid var(--linha); border-radius:20px; padding:28px 24px; }}
  .pacote.rec {{ border:2px solid var(--ouro); box-shadow:0 0 0 6px rgba(212,175,55,.08); }}
  .selo {{ position:absolute; top:-13px; left:24px; background:var(--ouro); color:#111; font-weight:800; font-size:.72rem; letter-spacing:.08em; text-transform:uppercase; padding:5px 12px; border-radius:999px; }}
  .pacote h3 {{ font-size:1.05rem; font-weight:700; color:#e6e6e6; }}
  .preco {{ font-family:var(--t); font-size:2.2rem; color:var(--ouro); margin:8px 0 4px; line-height:1.1; }}
  .preco small {{ font-family:Montserrat,sans-serif; font-size:.85rem; color:var(--suave); font-weight:600; margin-left:4px; }}
  .argumento {{ font-size:.85rem; color:var(--ouro-2); font-weight:600; margin-bottom:12px; }}
  .pacote ul {{ list-style:none; display:grid; gap:9px; margin-top:14px; }}
  .pacote li {{ padding-left:22px; position:relative; font-size:.92rem; color:#d6d6d6; }}
  .pacote li::before {{ content:"✓"; position:absolute; left:0; color:var(--ouro); font-weight:800; }}
  .validade {{ margin-top:26px; display:inline-block; border:1px dashed var(--ouro); color:var(--ouro-2); padding:10px 16px; border-radius:12px; font-weight:600; font-size:.92rem; }}
  .incluso {{ margin-top:14px; color:var(--suave); font-size:.9rem; }}
  /* como funciona */
  .passos {{ display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-top:30px; counter-reset:p; }}
  .passo {{ border-top:2px solid var(--ouro); padding-top:14px; }}
  .passo::before {{ counter-increment:p; content:"0" counter(p); font-family:var(--t); color:var(--ouro); }}
  .passo h4 {{ margin:6px 0 4px; font-size:1rem; }}
  .passo p {{ color:var(--suave); font-size:.9rem; }}
  .marcas {{ color:var(--suave); font-size:.92rem; margin-top:18px; line-height:1.9; }}
  footer {{ padding:72px 0 90px; border-top:1px solid var(--linha); text-align:center; }}
  footer h2 {{ margin-bottom:12px; }}
  footer .contatos {{ margin-top:22px; color:var(--suave); font-size:.92rem; }}
  .flutuante {{ position:fixed; right:18px; bottom:18px; z-index:9; box-shadow:0 10px 30px rgba(0,0,0,.5); }}
  @media (max-width:980px) {{
    .ideias {{ grid-template-columns:1fr; max-width:520px; margin-inline:auto; }}
  }}
  @media (max-width:820px) {{
    section {{ padding:48px 0; }}
    .passos {{ grid-template-columns:1fr 1fr; }}
    /* capa inteira na primeira dobra */
    .capa {{ padding:22px 0 30px; }}
    .capa-grid {{ grid-template-columns:1fr; gap:0; }}
    .capa-grid > img {{ order:-1; width:118px; height:118px; aspect-ratio:auto; border-radius:50%; border:3px solid var(--ouro); object-position:50% 15%; margin-bottom:16px; }}
    h1 {{ font-size:2rem; }}
    .capa .rotulo {{ margin-bottom:8px; }}
    .capa p.lead {{ font-size:.95rem; line-height:1.5; margin:12px 0 18px; }}
    .btn {{ padding:13px 22px; font-size:.95rem; }}
    .numeros {{ gap:10px; flex-wrap:nowrap; margin-top:20px; }}
    .numeros > div {{ flex:1; }}
    .numeros strong {{ font-size:1.35rem; }}
    .numeros span {{ font-size:.7rem; line-height:1.3; display:block; margin-top:4px; }}
    /* ideia + video na mesma dobra */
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
      <p class="rotulo">Proposta UGC · {e(m['marca'])}</p>
      <h1>{m['titulo']}</h1>
      <p class="lead">{e(m['abertura'])}</p>
      <a class="btn" href="#pacotes">Ver pacotes e valores ↓</a>
      <div class="numeros">{numeros}</div>
    </div>
    <img src="../{e(m.get('foto','foto-capa.jpg'))}" alt="{e(nomes)}">
  </div>
</section>

<section id="ideias">
  <div class="wrap">
    <p class="rotulo">Ideias para a {e(m['marca'])}</p>
    <h2>3 vídeos pensados <em>para vocês</em></h2>
    <p class="intro">Cada ideia vem com um vídeo meu parecido, para vocês verem o estilo antes de qualquer coisa. Toque no vídeo para assistir aqui mesmo.</p>
    <div class="ideias">{ideias}</div>
    <div class="portfolio-cta">
      <p>Quer ver mais? Tem vídeo de esporte, culinária, moda, tecnologia e muito mais.</p>
      {links_port}
    </div>
  </div>
</section>

<section id="pacotes">
  <div class="wrap">
    <p class="rotulo">Pacotes e valores</p>
    <h2>Escolha o formato que <em>cabe no plano</em> de vocês</h2>
    <p class="intro">Todos os vídeos já incluem roteiro aprovado antes da gravação, legendas e <strong>6 meses de direito de uso em anúncios</strong>.</p>
    <div class="pacotes">{pacotes_html(m['tabela'])}</div>
    <p class="validade">Valores válidos até {e(m['validade'])}</p>
  </div>
</section>

<section>
  <div class="wrap">
    <p class="rotulo">Como funciona</p>
    <h2>Simples do <em>começo ao fim</em></h2>
    <div class="passos">
      <div class="passo"><h4>Briefing</h4><p>Vocês me contam o objetivo e o produto foco.</p></div>
      <div class="passo"><h4>Roteiro</h4><p>Mando o roteiro e só gravo depois do OK de vocês.</p></div>
      <div class="passo"><h4>Gravação</h4><p>Produto em uso de verdade, na minha rotina.</p></div>
      <div class="passo"><h4>Entrega</h4><p>Vídeos prontos para postar e rodar em anúncio.</p></div>
    </div>
    <p class="marcas"><strong style="color:var(--texto)">Marcas que já confiaram no meu trabalho:</strong> {marcas}</p>
  </div>
</section>

<footer>
  <div class="wrap">
    <h2>Bora <em>fazer acontecer</em>?</h2>
    <p class="intro" style="margin:0 auto 26px">É só me chamar no WhatsApp que a gente alinha os detalhes e começa.</p>
    <a class="btn" href="{wa}" target="_blank" rel="noopener">Falar no WhatsApp</a>
    <div style="margin-top:22px">{links_port}</div>
    <p class="contatos">ugcgabrielcardoso@gmail.com · (11) 97631-1538 · @gab.cardos</p>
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
    print("gerado:", m["slug"])
