"""Gera um HTML único e animado do deck do Slides a partir do código-fonte.

Entradas: pasta project/ do artefato (deck.json, deck.css, slides/*.html),
o HTML exportado pelo Slides (para reaproveitar imagens e a fonte de ícones)
e os woff2 locais da Montserrat. Saída: um .html autossuficiente.
"""
import argparse, base64, html, json, os, re
import sys as _sys
_sys.stdout.reconfigure(encoding="utf-8")

ap = argparse.ArgumentParser(description='Exporta o deck do Slides como HTML único e animado.')
ap.add_argument('projeto', help='pasta project/ do artefato (deck.json, deck.css, slides/)')
ap.add_argument('exportacao', nargs='?',
                help='HTML exportado pelo Slides (opcional: fonte das imagens e da fonte de ícones). '
                     'Sem ele, use --imagens e os ícones são desenhados pelo próprio script.')
ap.add_argument('saida', nargs='?',
                help='caminho do .html a gerar (padrão: título do deck como nome do arquivo, '
                     'na pasta da exportação ou em --pasta, ex.: "00 - Ciência de Dados A disciplina aprendizado de máquina.html")')
ap.add_argument('--imagens', help='pasta com as imagens do deck salvas como <id do blob>.<png|jpg|webp|gif|svg>')
ap.add_argument('--pasta', help='pasta de saída quando "saida" não é informada (padrão: pasta da exportação, ou a atual)')
ap.add_argument('--fontes', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'),
                help='pasta com os woff2 da Montserrat (padrão: fonts/ ao lado deste script)')
args = ap.parse_args()
proj, export_path, fonts_dir, out_path = args.projeto, args.exportacao, args.fontes, args.saida
if not export_path and not args.imagens:
    ap.error('informe a exportação do Slides ou --imagens')

deck = json.load(open(os.path.join(proj, 'deck.json'), encoding='utf8'))
order = deck['order']
title = deck.get('title', 'Apresentação')


def nome_arquivo(titulo):
    """Título do deck -> nome de arquivo válido no Windows (sem < > : " / \\ | ? *)."""
    nome = re.sub(r'[<>:"/\\|?*\x00-\x1f]', '', titulo)
    nome = re.sub(r'\s+', ' ', nome).strip().rstrip('. ')
    return nome or 'Apresentação'


if not out_path:
    pasta = args.pasta or (os.path.dirname(os.path.abspath(export_path)) if export_path else os.getcwd())
    out_path = os.path.join(pasta, nome_arquivo(title) + '.html')
if export_path and os.path.abspath(out_path) == os.path.abspath(export_path):
    print('AVISO: a saída tem o mesmo nome da exportação do Slides; ela será substituída pela versão animada '
          '(as imagens e ícones já foram lidos dela).')
css = open(os.path.join(proj, 'deck.css'), encoding='utf8').read()
# seletores de elementos próprios do Slides -> equivalentes no HTML gerado
css = re.sub(r'(?<![\w.#-])x-icon(?![\w-])', 'svg.x-icon', css)
css = re.sub(r'(?<![\w.#-])x-shape(?![\w-])', '[data-kind]', css)
css = re.sub(r'(?<![\w.#-])x-embed(?![\w-])', 'iframe.x-embed', css)
exp = open(export_path, encoding='utf8').read() if export_path else ''

# ---------- imagens locais: <id do blob>.<ext> -> data URI ----------
MIME = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp',
        'gif': 'image/gif', 'svg': 'image/svg+xml'}
blob2src = {}
if args.imagens:
    for fn in os.listdir(args.imagens):
        base, _, ext = fn.rpartition('.')
        if base and ext.lower() in MIME:
            with open(os.path.join(args.imagens, fn), 'rb') as fh:
                blob2src[base] = 'data:%s;base64,%s' % (MIME[ext.lower()], base64.b64encode(fh.read()).decode())

# ---------- ícones desenhados (traço no estilo Lucide), usados sem a exportação ----------
ICON_SVG = {
    'Activity': '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    'Book': '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    'Chart': '<path d="M12 20V10"/><path d="M18 20V4"/><path d="M6 20v-4"/>',
    'Chat': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    'Check': '<path d="M20 6 9 17l-5-5"/>',
    'CheckCircle': '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/>',
    'Clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    'Code': '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    'Database': '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14a9 3 0 0 0 18 0V5"/><path d="M3 12a9 3 0 0 0 18 0"/>',
    'Globe': '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>',
    'GraduationCap': '<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>',
    'Home': '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
    'Lightbulb': '<path d="M9 18h6"/><path d="M10 22h4"/><path d="M15.09 14c.18-.98.65-1.74 1.41-2.5A4.65 4.65 0 0 0 18 8 6 6 0 0 0 6 8c0 1 .23 2.23 1.5 3.5A4.61 4.61 0 0 1 8.91 14"/>',
    'Link': '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    'Lock': '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    'PaperPlane': '<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
    'Play': '<polygon points="6 3 20 12 6 21 6 3"/>',
    'Search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'Star': '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    'Tool': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    'Users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    'Verified': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/>',
    'Warning': '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
}

# ---------- imagens: alt -> data URI (da exportação) ----------
alt2src = {}
for tag in re.findall(r'<img[^>]*>', exp):
    a = re.search(r'alt="([^"]*)"', tag)
    s = re.search(r'src="(data:[^"]+)"', tag)
    if a and s and a.group(1) != 'web embed':
        alt2src.setdefault(html.unescape(a.group(1)), s.group(1))

# ---------- fonte de ícones da exportação ----------
icon_face = re.search(r'@font-face\s*\{\s*font-family:\s*mc-anthropicons;[^}]*\}', exp)
icon_face = icon_face.group(0) if icon_face else ''

# glifos por slide, na ordem do DOM da exportação
exp_slides = re.split(r'(?=<div[^>]*class="[^"]*\bslide\b)', exp)
def glyphs_in(chunk):
    return re.findall(r'font-family="mc-anthropicons"[^>]*>([^<]+)</text>', chunk)

# localizar o trecho de cada slide pela ordem: usamos todos os glifos na ordem global
all_glyphs = glyphs_in(exp)
src_icons = []
for sid in order:
    t = open(os.path.join(proj, 'slides', sid + '.html'), encoding='utf8').read()
    src_icons += re.findall(r'<x-icon[^>]*name="(\w+)"', t)
name2glyph = {}
versao_diferente = False
if not export_path:
    pass  # sem exportação: todos os ícones saem do ICON_SVG
elif len(all_glyphs) == len(src_icons):
    for n, g in zip(src_icons, all_glyphs):
        name2glyph.setdefault(n, g)
else:
    print('AVISO: glifos (%d) e ícones (%d) não batem; ícones viram círculos. '
          'A exportação e a pasta project/ são de versões diferentes.' % (len(all_glyphs), len(src_icons)))
    versao_diferente = True

# ---------- Montserrat local ----------
def b64(path):
    return base64.b64encode(open(path, 'rb').read()).decode()
mont = []
for style, sub, fn, rng in [
    ('normal', 'latin', 'montserrat-latin.woff2', 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'),
    ('normal', 'latin-ext', 'montserrat-latin-ext.woff2', 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF'),
    ('italic', 'latin', 'montserrat-italic-latin.woff2', 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'),
    ('italic', 'latin-ext', 'montserrat-italic-latin-ext.woff2', 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF')]:
    mont.append("@font-face{font-family:'Montserrat';font-style:%s;font-weight:300 900;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}" % (style, b64(os.path.join(fonts_dir, fn)), rng))

# ---------- converter cada slide ----------
missing_imgs = []
missing_icons = []
def convert(t):
    t = re.sub(r'<aside>.*?</aside>', '', t, flags=re.S)
    # x-embed -> iframe (mesma posição e tamanho). A cena fica em data-srcdoc e o visualizador
    # só a carrega quando o slide entra: assim a coreografia de entrada começa na chegada,
    # como no Slides, e não no carregamento da página (quando o slide ainda está escondido).
    def emb(m):
        style = m.group(1)
        return '<iframe class="x-embed" style="%s;border:0;background:transparent" data-srcdoc="%s" title="cena animada"></iframe>' % (style, html.escape(m.group(2), quote=True))
    t = re.sub(r'<x-embed style="([^"]*)">(.*?)</x-embed>', emb, t, flags=re.S)
    # x-icon -> glifo da fonte de ícones do Slides
    def icon(m):
        attrs = m.group(1)
        name = re.search(r'name="(\w+)"', attrs).group(1)
        cls = re.search(r'class="([^"]*)"', attrs)
        style = re.search(r'style="([^"]*)"', attrs)
        g = name2glyph.get(name)
        cl, st = (cls.group(1) if cls else ''), (style.group(1) if style else '')
        if not g and name in ICON_SVG:
            return ('<svg class="x-icon %s" style="%s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                    'stroke-linecap="round" stroke-linejoin="round" role="img" aria-label="%s">%s</svg>') % (cl, st, name, ICON_SVG[name])
        if not g:
            missing_icons.append(name)
        inner = ('<text x="50" y="54" text-anchor="middle" dominant-baseline="central" font-family="mc-anthropicons" font-size="90" fill="currentColor">%s</text>' % g) if g else '<circle cx="50" cy="50" r="40" fill="currentColor"/>'
        return '<svg class="x-icon %s" style="%s" viewBox="0 0 100 100" role="img" aria-label="%s">%s</svg>' % (cl, st, name, inner)
    t = re.sub(r'<x-icon([^>]*)></x-icon>', icon, t)
    # x-shape -> div
    def shape(m):
        attrs = m.group(1)
        kind = re.search(r'kind="(\w+)"', attrs)
        kind = kind.group(1) if kind else 'rect'
        attrs = re.sub(r'\skind="\w+"', '', attrs)
        return '<div data-kind="%s" %s></div>' % (kind, attrs.strip())
    t = re.sub(r'<x-shape([^>]*)></x-shape>', shape, t)
    # imagens -> data URI pelo texto alternativo
    def img(m):
        tag = m.group(0)
        a = re.search(r'alt="([^"]*)"', tag)
        b = re.search(r'src="/_blob/([0-9a-zA-Z]+)"', tag)
        if b:
            src = blob2src.get(b.group(1)) or (alt2src.get(html.unescape(a.group(1))) if a else None)
            if src:
                return re.sub(r'src="/_blob/[^"]+"', 'src="%s"' % src, tag)
            missing_imgs.append(a.group(1) if a else b.group(1))
        return tag
    t = re.sub(r'<img[^>]*>', img, t)
    return t

sections = []
ocultos = []  # slides com hidden: fora da navegação; guardam o conteúdo das janelas de ajuda (.mdl-<id>)
n = 0
for sid in order:
    t = open(os.path.join(proj, 'slides', sid + '.html'), encoding='utf8').read()
    t = convert(t)
    if re.match(r'\s*<section\b[^>]*\shidden(?=[\s>=])', t):
        ocultos.append(t)
        continue
    n += 1
    t = re.sub(r'<section\b', '<section data-n="%d"' % n, t, count=1)
    sections.append(t)

viewer_css = """
html,body{margin:0;height:100%;background:#0b0e1a;overflow:hidden}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;transform-origin:center center}
.deck>section{position:absolute!important;left:0;top:0;width:1920px;height:1080px;box-sizing:border-box;overflow:hidden;display:none!important}
.deck>section.active{display:flex!important;animation:deck-in .55s ease both}
@keyframes deck-in{from{opacity:0}}
.x-embed{position:absolute;display:block}
svg.x-icon{display:block;overflow:visible;width:24px;height:24px;flex:none}
[data-kind]{display:block}
/* fragmento sem regra própria no deck: o Slides dá um fade fixo (especificidade zero, o deck manda) */
:where(.fragment){transition:opacity .4s ease}
:where(.fragment:not(.visible)){opacity:0}
[data-kind="ellipse"]{border-radius:50%}
[data-kind="rounded"]{border-radius:16px}
.foot .pg::after{content:attr(data-n)!important}
#hud{position:fixed;right:16px;bottom:12px;font:600 13px Montserrat,Arial,sans-serif;color:#9AA3C7;opacity:.0;transition:opacity .3s;z-index:9;user-select:none}
body:hover #hud{opacity:.85}
#nav{position:fixed;left:0;bottom:0;height:4px;background:linear-gradient(90deg,#2942F2,#0BF4E3);transition:width .4s;z-index:9}
/* janelas de ajuda: um elemento .qm-<id> abre o card .mdl-<id> de um slide oculto */
.qm-open{cursor:pointer;transition:background-color .2s,color .2s}
.qm-open:hover,.qm-open:focus-visible{background-color:#0BF4E3!important;color:#0D24D9!important;outline:none}
#mdl{position:absolute;left:0;top:0;width:1920px;height:1080px;display:none;font-family:'Montserrat',Arial,sans-serif;color:#121728;align-items:center;justify-content:center;background:rgba(18,23,40,.55);z-index:5}
#mdl.on{display:flex;animation:fadein .25s ease both}
#mdl .mdl-box{position:relative}
#mdl .mdl{box-shadow:0 30px 90px rgba(5,8,30,.45)}
#mdl .mdl-x{position:absolute;right:28px;top:28px;width:56px;height:56px;border:0;border-radius:28px;background:#F1F3FF;color:#2942F2;font:700 34px/56px Montserrat,Arial,sans-serif;text-align:center;padding:0;cursor:pointer;box-shadow:6px 6px 14px rgba(146,156,204,.6),-6px -6px 14px #fff}
#mdl .mdl-box:focus{outline:none}
#mdl .mdl-x:hover{background:#0BF4E3;color:#0D24D9;outline:none}
"""

viewer_js = r"""
(function(){
  const stage=document.getElementById('stage');
  const secs=[...document.querySelectorAll('.deck>section')];
  const hud=document.getElementById('hud'), bar=document.getElementById('nav');
  secs.forEach(s=>{const pg=s.querySelector('.foot .pg'); if(pg) pg.setAttribute('data-n', s.getAttribute('data-n'));});
  // ?final abre cada slide com todos os passos de clique já mostrados (usado nas capturas)
  const FINAL=/[?&]final\b/.test(location.search);
  // Passos de clique como no Slides (palavras do reveal.js): primeiro os fragmentos com
  // data-fragment-index, do menor para o maior (o mesmo índice é um clique só), depois os
  // sem índice, um clique cada, na ordem do arquivo.
  function steps(s){
    const fr=[...s.querySelectorAll('.fragment')], byIdx=new Map(), rest=[];
    fr.forEach(f=>{ const v=f.getAttribute('data-fragment-index');
      if(v!==null && v!=='' && !isNaN(+v)){ const k=+v; if(!byIdx.has(k)) byIdx.set(k,[]); byIdx.get(k).push(f); }
      else rest.push([f]); });
    return [...[...byIdx.keys()].sort((a,b)=>a-b).map(k=>byIdx.get(k)), ...rest];
  }
  const ST=secs.map(steps);
  let i=0, k=0;  // slide atual e quantos passos dele já foram mostrados
  function paint(){
    ST[i].forEach((g,j)=>g.forEach(f=>{ f.classList.toggle('visible', j<k); f.classList.toggle('current-fragment', j===k-1); }));
  }
  function embeds(s,on){
    s.querySelectorAll('iframe.x-embed').forEach(f=>{
      if(on) f.srcdoc=f.getAttribute('data-srcdoc'); else if(f.hasAttribute('srcdoc')){ f.removeAttribute('srcdoc'); f.src='about:blank'; }
    });
  }
  function fit(){const kk=Math.min(innerWidth/1920, innerHeight/1080); stage.style.transform='translate(-50%,-50%) scale('+kk+')';}
  function show(n, fim){
    n=Math.max(0,Math.min(secs.length-1,n));
    const old=secs[i]; old.classList.remove('active'); if(n!==i) embeds(old,false);
    i=n; const s=secs[i];
    k=(fim||FINAL)?ST[i].length:0; paint();
    s.classList.add('active'); embeds(s,true);
    s.querySelectorAll('svg').forEach(v=>{ if(v.setCurrentTime && v.ownerSVGElement===null){ try{ v.setCurrentTime(0);}catch(e){} } });
    hud.textContent=(i+1)+' / '+secs.length; bar.style.width=((i+1)/secs.length*100)+'%';
    if(history.replaceState) history.replaceState(null,'',location.search+'#'+(i+1));
  }
  function next(){ if(k<ST[i].length){ k++; paint(); } else if(i<secs.length-1) show(i+1); }
  function prev(){ if(k>0){ k--; paint(); } else if(i>0) show(i-1, true); }
  // Janelas de ajuda: o card .mdl-<id> vem de um slide oculto (guardado no <template id="mdl-src">)
  // e abre só no clique do elemento .qm-<id>. Esc, clique fora ou × fecham; com ela aberta, a seta não avança.
  const tpl=document.getElementById('mdl-src'), ov=document.getElementById('mdl');
  let mdlOn=false, mdlFrom=null;
  function closeM(){ if(!mdlOn) return; mdlOn=false; ov.classList.remove('on'); ov.innerHTML=''; if(mdlFrom) mdlFrom.blur(); }
  function openM(id, from){
    const src=tpl && tpl.content.querySelector('.mdl-'+CSS.escape(id)); if(!src) return;
    const box=document.createElement('div'); box.className='mdl-box';
    box.setAttribute('role','dialog'); box.setAttribute('aria-modal','true');
    const card=src.cloneNode(true); box.appendChild(card);
    const nm=card.querySelector('.mdl-n'); if(nm) box.setAttribute('aria-label', nm.textContent);
    const x=document.createElement('button'); x.className='mdl-x'; x.type='button'; x.textContent='×'; x.setAttribute('aria-label','Fechar');
    x.addEventListener('click',e=>{ e.stopPropagation(); closeM(); });
    box.appendChild(x); box.addEventListener('click',e=>e.stopPropagation());
    box.tabIndex=-1; ov.innerHTML=''; ov.appendChild(box); ov.classList.add('on'); mdlOn=true; mdlFrom=from||null; box.focus();
  }
  if(ov) ov.addEventListener('click',e=>{ e.stopPropagation(); closeM(); });
  document.querySelectorAll('.deck [class*="qm-"]').forEach(el=>{
    const c=[...el.classList].find(c=>/^qm-./.test(c)); if(!c) return;
    const id=c.slice(3); el.classList.add('qm-open'); el.setAttribute('role','button'); el.tabIndex=0;
    el.setAttribute('aria-label','O que esperar desta métrica');
    el.addEventListener('click',e=>{ e.stopPropagation(); openM(id, el); });
    el.addEventListener('keydown',e=>{ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); e.stopPropagation(); openM(id, el); } });
  });
  addEventListener('resize',fit); fit();
  addEventListener('keydown',e=>{
    if(mdlOn){ if(e.key==='Escape'||['ArrowRight','PageDown',' ','Enter','ArrowDown','ArrowLeft','PageUp','Backspace','ArrowUp'].includes(e.key)){ e.preventDefault(); closeM(); } return; }
    if(['ArrowRight','PageDown',' ','Enter','ArrowDown'].includes(e.key)){e.preventDefault();next();}
    else if(['ArrowLeft','PageUp','Backspace','ArrowUp'].includes(e.key)){e.preventDefault();prev();}
    else if(e.key==='Home') show(0); else if(e.key==='End') show(secs.length-1);
    else if(e.key==='f'||e.key==='F'){ if(!document.fullscreenElement) document.documentElement.requestFullscreen().catch(()=>{}); else document.exitFullscreen(); }
  });
  addEventListener('click',e=>{ if(e.target.closest('a')) return; if(e.clientX < innerWidth*0.25) prev(); else next(); });
  const start=parseInt((location.hash||'#1').slice(1))||1; i=0; show(start-1);
})();
"""

doc = ['<!DOCTYPE html>', '<html lang="pt-BR">', '<head>', '<meta charset="utf-8">',
       '<meta name="viewport" content="width=device-width, initial-scale=1">',
       '<title>%s</title>' % html.escape(title),
       '<style>', icon_face, '\n'.join(mont), css, viewer_css, '</style>', '</head>', '<body>',
       '<div id="stage"><div class="deck">', '\n'.join(sections), '</div><div id="mdl"></div></div>',
       '<template id="mdl-src">%s</template>' % '\n'.join(ocultos),
       '<div id="nav"></div><div id="hud"></div>',
       '<script>', viewer_js, '</script>', '</body>', '</html>']
open(out_path, 'w', encoding='utf8').write('\n'.join(doc))
print('arquivo:', out_path)
print('slides:', len(sections), '| ocultos (janelas de ajuda):', len(ocultos), '| imagens sem par:', missing_imgs, '| ícones sem desenho:', sorted(set(missing_icons)),
      '| tamanho: %.1f MB' % (os.path.getsize(out_path) / 1e6))
if versao_diferente or missing_imgs or missing_icons:
    raise SystemExit(2)  # gerou, mas com ícones ou imagens faltando
