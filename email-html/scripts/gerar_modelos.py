#!/usr/bin/env python3
"""Gera a biblioteca de e-mails da sua marca a partir do molde único e monta a galeria de comparação.

Uso:  PROJETO_RAIZ=/caminho/do/projeto python3 gerar_modelos.py [pasta-de-saida]
Entrada: marca.json (MARCA_CONFIG) e CONTEXTO-DO-PROJETO.md (CONTEXTO_PROJETO); imagens opcionais em $ATIVOS_DIR/email-img/.
Saída: $EMAIL_SAIDA (padrão $PROJETO_RAIZ/emails) com os modelos .html + galeria.html. Rodar de novo regera tudo.
Ao final lista o que falta no cadastro para a(s) jurisdição(ões) de privacidade declarada(s) (endereço, cancelamento, política…).
Não edite os .html gerados: edite molde.py (componentes), modelos_transacionais.py, modelos_marketing.py ou modelos_visuais.py."""
import sys, json, html, os
sys.dont_write_bytecode = True
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import molde
import modelos_transacionais
import modelos_marketing
import modelos_visuais
import subprocess, shutil

ORDEM = ["Topo", "Meio", "Fundo", "Produto", "Campanha", "Visual", "Transacional"]

# Imagens locais dos modelos visuais: $ATIVOS_DIR/email-img/<nome> → <saida>/img/<nome> (JPEG 560 px ou PNG 480 px).
# Origem ausente vira aviso, não erro: o e-mail continua apontando para img/<nome>.
IMAGENS = ["alvo-3d.jpg", "dados-3d.jpg", "conexao-3d.jpg", "automacao-3d.jpg", "conversa-3d.jpg", "certificado-3d.jpg",
           "evento-3d.jpg", "envelope-3d.jpg", "ingresso-3d.jpg", "progresso-3d.jpg", "chave-3d.jpg", "cupom-3d.jpg",
           "estrela-3d.jpg", "mascote-3d.png"]

def _redimensionar(o, d, nome):
    """Reduz a imagem para e-mail: sips (macOS) ou Pillow (qualquer sistema), o que existir; senão apenas copia."""
    png = nome.endswith(".png")
    if shutil.which("sips"):
        cmd = ["sips", "-Z", "480", str(o), "--out", str(d)] if png else \
              ["sips", "-s", "format", "jpeg", "-s", "formatOptions", "72", "-Z", "560", str(o), "--out", str(d)]
        subprocess.run(cmd, check=True, capture_output=True)
        return
    try:
        from PIL import Image
        im = Image.open(o)
        im.thumbnail((480, 480) if png else (560, 560))
        im.convert("RGBA" if png else "RGB").save(d, "PNG" if png else "JPEG", **({} if png else {"quality": 72}))
    except ImportError:
        shutil.copyfile(o, d)

def preparar_imagens():
    origem = molde.ATIVOS_DIR / "email-img"
    pasta = molde.DESTINO / "img"
    pasta.mkdir(parents=True, exist_ok=True)
    for nome in IMAGENS:
        o, d = origem / nome, pasta / nome
        if not o.exists():
            print("  ! imagem ausente (opcional):", origem / nome)
            continue
        if d.exists() and d.stat().st_mtime >= o.stat().st_mtime:
            continue
        _redimensionar(o, d, nome)
        print("  ▣ img/" + nome, d.stat().st_size // 1024, "KB")


def galeria():
    itens = []
    for r in molde.REGISTRO:
        r = dict(r)
        r["html"] = (molde.DESTINO / r["arquivo"]).read_text(encoding="utf-8")
        itens.append(r)
    itens.sort(key=lambda r: (ORDEM.index(r["grupo"].split(" ·")[0]) if r["grupo"].split(" ·")[0] in ORDEM else 9, r["arquivo"]))
    dados = json.dumps(itens, ensure_ascii=False).replace("</", "<\\/")
    pagina = PAGINA.replace("__DADOS__", dados).replace("__TOTAL__", str(len(itens))).replace("__LOGO_C__", molde.LOGO_CLARO or "").replace("__LOGO_E__", molde.LOGO_ESCURO or "").replace("__IDIOMA__", molde.IDIOMA).replace("__NOME__", html.escape(molde.EMPRESA["nome"])).replace("__V__", molde.V).replace("__VE__", molde.VE).replace("__VC__", molde.VC).replace("__K__", molde.K).replace("__W__", molde.W).replace("__DK__", molde.DK).replace("__FONTE__", molde.FONTE)
    (molde.DESTINO / "galeria.html").write_text(pagina, encoding="utf-8")
    print("✎ galeria.html", len(pagina.encode()), "bytes ·", len(itens), "modelos")

PAGINA = r"""<!doctype html>
<html lang="__IDIOMA__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Galeria de e-mails</title>
<style>
:root { --bg:__W__; --tx:__K__; --mut:__VE__; --fio:__VC__; --v:__V__; --card:__W__; --chip:__W__; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:__DK__; --tx:__W__; --mut:__VC__; --fio:__VE__; --card:__DK__; --chip:__DK__; } }
:root[data-theme="dark"] { --bg:__DK__; --tx:__W__; --mut:__VC__; --fio:__VE__; --card:__DK__; --chip:__DK__; }
* { box-sizing:border-box; }
body { margin:0; background:var(--bg); color:var(--tx); font-family:'__FONTE__', Arial, sans-serif; }
header { padding:32px 24px 8px; max-width:1320px; margin:0 auto; }
.logo img { height:32px; display:block; } .logo .e { display:none; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) .logo .c { display:none; } :root:not([data-theme="light"]) .logo .e { display:block; } }
:root[data-theme="dark"] .logo .c { display:none; } :root[data-theme="dark"] .logo .e { display:block; }
h1 { font-size:32px; font-weight:600; letter-spacing:-0.5px; margin:24px 0 6px; }
.sub { margin:0 0 20px; font-size:15px; line-height:1.55; max-width:760px; }
.barra { position:sticky; top:0; z-index:5; background:var(--bg); border-bottom:1px solid var(--fio); }
.barra-in { max-width:1320px; margin:0 auto; padding:12px 24px; display:flex; flex-wrap:wrap; gap:10px 16px; align-items:center; }
.grupo { display:flex; border:2px solid var(--v); border-radius:60px; overflow:hidden; }
.grupo button { border:0; background:transparent; color:var(--tx); font:600 13px '__FONTE__', sans-serif; padding:8px 14px; cursor:pointer; }
.grupo button.on { background:var(--v); color:#FFFFFF; }
.chips { display:flex; flex-wrap:wrap; gap:8px; }
.chip { border:2px solid var(--mut); color:var(--mut); background:var(--chip); border-radius:60px; padding:6px 14px; font:600 13px '__FONTE__', sans-serif; cursor:pointer; }
.chip.on { background:var(--v); border-color:var(--v); color:#FFFFFF; }
main { max-width:1320px; margin:0 auto; padding:24px; display:grid; grid-template-columns:repeat(auto-fill, minmax(300px, 1fr)); gap:24px; }
.card { border:1px solid var(--fio); border-radius:16px; overflow:hidden; background:var(--card); display:flex; flex-direction:column; }
.prev { height:440px; overflow:hidden; position:relative; border-bottom:1px solid var(--fio); cursor:zoom-in; background:#FFFFFF; }
.prev.esc { background:#000000; }
.prev iframe { border:0; transform-origin:0 0; position:absolute; top:0; left:0; pointer-events:none; }
.meta { padding:16px 18px 18px; display:flex; flex-direction:column; gap:6px; }
.tag { align-self:flex-start; border:2px solid var(--mut); color:var(--mut); border-radius:60px; padding:3px 10px; font-size:11px; font-weight:600; letter-spacing:1px; text-transform:uppercase; }
.meta h2 { font-size:16px; line-height:1.3; margin:4px 0 0; font-weight:600; }
.meta p { margin:0; font-size:13px; line-height:1.5; }
.meta .k { color:var(--mut); font-weight:600; }
.meta code { font-size:12px; color:var(--mut); word-break:break-all; }
.abrir { align-self:flex-start; margin-top:8px; background:var(--v); color:__W__; border:0; border-radius:60px; padding:9px 18px; font:600 13px '__FONTE__', sans-serif; cursor:pointer; }
dialog { border:0; padding:0; width:min(1100px, 96vw); height:92vh; border-radius:16px; background:var(--bg); color:var(--tx); }
dialog::backdrop { background:rgba(0,0,0,.6); }
.dlg { display:grid; grid-template-columns:1fr 300px; height:100%; }
.dlg .vis { overflow:auto; display:flex; justify-content:center; padding:24px; background:#FFFFFF; }
.dlg .vis.esc { background:#000000; }
.dlg .vis iframe { border:0; height:2600px; background:transparent; }
.dlg aside { border-left:1px solid var(--fio); padding:24px; overflow:auto; display:flex; flex-direction:column; gap:10px; font-size:14px; line-height:1.55; }
.dlg aside h2 { margin:0; font-size:20px; }
.fechar { align-self:flex-start; border:2px solid var(--v); background:transparent; color:var(--tx); border-radius:60px; padding:7px 16px; font:600 13px '__FONTE__', sans-serif; cursor:pointer; }
@media (max-width: 760px) { .dlg { grid-template-columns:1fr; grid-template-rows:1fr auto; } .dlg aside { border-left:0; border-top:1px solid var(--fio); max-height:38vh; } main { padding:16px; } header { padding:24px 16px 8px; } .barra-in { padding:12px 16px; } }
</style>
</head>
<body>
<header>
  <div class="logo"><img class="c" src="__LOGO_C__" alt="__NOME__"><img class="e" src="__LOGO_E__" alt="__NOME__"></div>
  <h1>Modelos de e-mail</h1>
  <p class="sub">__TOTAL__ modelos gerados pelo molde único. Cada cartão mostra a etapa do funil, a estrutura de copy e os gatilhos. Troque entre claro e escuro para ver a adaptação automática, e entre computador e celular para ver o empilhamento.</p>
</header>
<div class="barra"><div class="barra-in">
  <div class="grupo" id="tema"><button data-v="claro" class="on">Claro</button><button data-v="escuro">Escuro</button></div>
  <div class="grupo" id="larg"><button data-v="640" class="on">Computador</button><button data-v="375">Celular</button></div>
  <div class="chips" id="filtros"></div>
</div></div>
<main id="grade"></main>
<dialog id="dlg"><div class="dlg"><div class="vis" id="vis"><iframe id="ifr" title="Pré-visualização"></iframe></div><aside id="info"></aside></div></dialog>
<script type="application/json" id="dados">__DADOS__</script>
<script>
const DADOS = JSON.parse(document.getElementById('dados').textContent);
const estado = { tema: 'claro', larg: 640, filtro: 'Todos' };
const FILTROS = ['Todos', 'Visual', 'Topo', 'Meio', 'Fundo', 'Produto', 'Campanha', 'Transacional'];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function doc(html) {
  if (estado.tema !== 'escuro') return html;
  return html.split('@media (prefers-color-scheme: dark)').join('@media all');
}
function render() {
  const g = document.getElementById('grade'); g.innerHTML = '';
  DADOS.filter(d => estado.filtro === 'Todos' || d.grupo.startsWith(estado.filtro)).forEach(d => {
    const c = document.createElement('article'); c.className = 'card';
    c.innerHTML = `<div class="prev ${estado.tema === 'escuro' ? 'esc' : ''}"><iframe loading="lazy" title="${esc(d.assunto)}"></iframe></div>
      <div class="meta"><span class="tag">${esc(d.grupo)}</span><h2>${esc(d.assunto)}</h2>
      ${d.estrutura ? `<p><span class="k">Estrutura</span> · ${esc(d.estrutura)}</p>` : ''}
      ${d.gatilhos ? `<p><span class="k">Gatilhos</span> · ${esc(d.gatilhos)}</p>` : ''}
      <p>${esc(d.descricao || '')}</p><code>${esc(d.arquivo)} · ${(d.bytes/1024).toFixed(1)} KB</code>
      <button class="abrir">Abrir</button></div>`;
    g.appendChild(c);
    const box = c.querySelector('.prev'), f = c.querySelector('iframe');
    const w = estado.larg, esc_ = () => { const s = box.clientWidth / w; f.style.width = w + 'px'; f.style.height = (440 / s) + 'px'; f.style.transform = `scale(${s})`; };
    f.srcdoc = doc(d.html); esc_(); new ResizeObserver(esc_).observe(box);
    const abre = () => abrir(d); box.onclick = abre; c.querySelector('.abrir').onclick = abre;
  });
}
function abrir(d) {
  const f = document.getElementById('ifr'); f.style.width = estado.larg + 'px'; f.srcdoc = doc(d.html);
  document.getElementById('vis').className = 'vis' + (estado.tema === 'escuro' ? ' esc' : '');
  document.getElementById('info').innerHTML = `<button class="fechar" onclick="document.getElementById('dlg').close()">Fechar</button>
    <span class="tag">${esc(d.grupo)}</span><h2>${esc(d.assunto)}</h2>
    <p><span class="k">Preheader</span><br>${esc(d.preheader)}</p>
    ${d.funil ? `<p><span class="k">Funil</span><br>${esc(d.funil)}</p>` : ''}
    ${d.estrutura ? `<p><span class="k">Estrutura</span><br>${esc(d.estrutura)}</p>` : ''}
    ${d.gatilhos ? `<p><span class="k">Gatilhos (lente de copy)</span><br>${esc(d.gatilhos)}</p>` : ''}
    <p>${esc(d.descricao || '')}</p><p><code>${esc(d.arquivo)}</code></p>`;
  document.getElementById('dlg').showModal();
}
function grupoBtn(id, chave, conv) {
  document.querySelectorAll(`#${id} button`).forEach(b => b.onclick = () => {
    document.querySelectorAll(`#${id} button`).forEach(x => x.classList.toggle('on', x === b));
    estado[chave] = conv(b.dataset.v); render();
  });
}
grupoBtn('tema', 'tema', v => v); grupoBtn('larg', 'larg', v => +v);
const fz = document.getElementById('filtros');
FILTROS.forEach(n => { const b = document.createElement('button'); b.className = 'chip' + (n === 'Todos' ? ' on' : ''); b.textContent = n;
  b.onclick = () => { estado.filtro = n; fz.querySelectorAll('.chip').forEach(x => x.classList.toggle('on', x === b)); render(); }; fz.appendChild(b); });
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    if len(sys.argv) > 1:
        molde.DESTINO = Path(sys.argv[1])
    elif os.environ.get("EMAIL_SAIDA"):
        molde.DESTINO = Path(os.environ["EMAIL_SAIDA"])
    preparar_imagens()
    modelos_transacionais.gerar()
    modelos_marketing.gerar()
    modelos_visuais.gerar()
    galeria()
    pend = molde.avisos_legais()
    print("\nRequisitos de privacidade (jurisdição declarada: %s):" % (", ".join(molde.REGRAS_PRIVACIDADE[j][0] for j in molde.jurisdicoes())))
    print("\n".join("  ! " + p for p in pend) if pend else "  nada a apontar no cadastro")
    print("Confirme com quem responde pela conformidade da empresa; isto não é aconselhamento jurídico.")
