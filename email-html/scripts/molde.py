#!/usr/bin/env python3
"""Molde único dos e-mails da sua marca: tokens, componentes e montagem.

Importado por gerar_modelos.py (que chama os modelos e a galeria). Não gera nada sozinho.
Regras de HTML de e-mail: ../SKILL.md. Identidade (cores, fontes, logo) e dados da empresa: `marca.json`
(variável MARCA_CONFIG) e, para o que muda por mercado, `CONTEXTO-DO-PROJETO.md` (variável CONTEXTO_PROJETO).
Sem nenhum dos dois, vale a paleta neutra (Empresa Exemplo) e o script avisa no stderr.

Sistema ("v3"):
- MODO CLARO É O PADRÃO. O escuro vem sozinho em três camadas: prefers-color-scheme (Apple Mail, iOS, Outlook novo),
  [data-ogsc]/[data-ogsb] (Outlook.com e app Outlook) e, no Gmail, a inversão automática do próprio app. Por isso as
  classes: .bg (fundo claro → escuro), .tx (texto → claro), .vk (cor da marca escura → clara), .bd (fio claro →
  fio escuro), .claro-so / .escuro-so (troca de logo). Bloco escuro e bloco de marca não mudam: já são escuros.
- Escala de espaço em múltiplos de 8 (8 · 16 · 24 · 32 · 40 · 48). Seção: 40 px nas laterais (24 no celular).
- Tipo: a fonte de `marca.json` com Arial de reserva. Título 600 com tracking negativo; corpo 17/1,7; rótulo 11/600 caixa alta.
- Raio: cartão 16, caixa de código 12, botão e pílula totalmente arredondados (60), foto em círculo.
- Borda: fio de 1 px na cor clara da marca; ênfase de 2 px na cor primária.
- Cor: a primária nos detalhes; cor de tema só quando o conteúdo é daquele tema (`email.temas` do marca.json)."""
import os, sys, json, re
from urllib.parse import quote
sys.dont_write_bytecode = True
from pathlib import Path

# ---------------------------------------------------------------- configuração (marca.json + contexto do projeto)
PROJETO = Path(os.environ.get("PROJETO_RAIZ") or Path.cwd())
MARCA_CONFIG = Path(os.environ.get("MARCA_CONFIG") or PROJETO / "marca.json")
CONTEXTO_PROJETO = Path(os.environ.get("CONTEXTO_PROJETO") or PROJETO / "CONTEXTO-DO-PROJETO.md")
ATIVOS_DIR = Path(os.environ.get("ATIVOS_DIR") or PROJETO / "ativos")
# pasta onde os modelos são gravados (galeria incluída); gerar_modelos.py aceita outro caminho como argumento
DESTINO = Path(os.environ.get("EMAIL_SAIDA") or PROJETO / "emails")
EMPRESA_PADRAO = {"nome": "Empresa Exemplo", "site": "https://exemplo.com"}


def _aviso(msg):
    print("aviso:", msg, file=sys.stderr)


def _ler_marca():
    if MARCA_CONFIG.exists():
        try:
            return json.loads(MARCA_CONFIG.read_text(encoding="utf-8"))
        except ValueError as e:
            _aviso(f"{MARCA_CONFIG} não é um JSON válido ({e}); usando a paleta neutra")
    else:
        _aviso(f"marca.json não encontrado em {MARCA_CONFIG}; usando a paleta neutra (defina MARCA_CONFIG ou PROJETO_RAIZ)")
    return {}


def _ler_contexto():
    """Campos `- \\`grupo.campo\\`: valor` do CONTEXTO-DO-PROJETO.md. Campo ausente = chave ausente."""
    campos = {}
    if CONTEXTO_PROJETO.exists():
        for ln in CONTEXTO_PROJETO.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^\s*[-*]\s*`([a-z_]+\.[a-z_]+)`\s*:\s*(.+?)\s*$", ln)
            if m and m.group(2):
                campos[m.group(1)] = m.group(2)
    return campos


MARCA = _ler_marca()
CTX = _ler_contexto()
EMAIL = MARCA.get("email", {}) if isinstance(MARCA.get("email"), dict) else {}


def _hex(h, padrao):
    h = (h or "").strip()
    return h.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", h) else padrao


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _mix(a, b, t):
    """Mistura a→b em proporção t (0 = a, 1 = b)."""
    ra, rb = _rgb(a), _rgb(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(ra, rb))


def _lum(h):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (c(v) for v in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contraste(a, b):
    la, lb = sorted((_lum(a), _lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _claro(cor):
    """True quando o texto sobre esta cor deve ser escuro."""
    return _lum(cor) > 0.35


# ---------------------------------------------------------------- dados da empresa (marca.json → email.empresa)
SITE = (MARCA.get("site") or CTX.get("marca.site") or EMPRESA_PADRAO["site"]).rstrip("/")
NOME_MARCA = MARCA.get("nome") or CTX.get("marca.nome") or EMPRESA_PADRAO["nome"]
LARGURA = 900   # largura padrão de todo e-mail; colunas empilham abaixo de 640 px
UP = SITE + "/"   # base para caminhos relativos de imagem (ver _url_ativo)
ATIVOS_URL = (EMAIL.get("ativos_url") or "").rstrip("/")


def _url_ativo(v):
    """URL pública de um ativo: URL completa passa; caminho relativo vai para email.ativos_url (ou o site)."""
    if not v:
        return ""
    if re.match(r"^(https?:)?//", v):
        return v
    return (ATIVOS_URL or SITE) + "/" + v.lstrip("/")


_logo = MARCA.get("logo", {}) if isinstance(MARCA.get("logo"), dict) else {}
LOGO_CLARO = _url_ativo(_logo.get("claro_url") or _logo.get("claro"))    # para fundo claro
LOGO_ESCURO = _url_ativo(_logo.get("escuro_url") or _logo.get("escuro")) or LOGO_CLARO   # para fundo escuro
LOGO_PROPORCAO = float(_logo.get("proporcao") or 894 / 244)               # largura / altura do arquivo do logo
if not LOGO_CLARO:
    _aviso("marca.json sem logo; o topo usa o nome da marca em texto (defina logo.claro e logo.escuro com URL pública)")

_emp = EMAIL.get("empresa", {}) if isinstance(EMAIL.get("empresa"), dict) else {}
EMPRESA = {"nome": _emp.get("nome") or NOME_MARCA,
           "id_fiscal_rotulo": _emp.get("id_fiscal_rotulo") or "",   # ex.: CNPJ, NIF, VAT, EIN, RFC
           "id_fiscal": _emp.get("id_fiscal") or "",
           "endereco": _emp.get("endereco") or "",                   # endereço postal completo (exigido em vários países)
           "email": _emp.get("email") or "contato@" + (re.sub(r"^https?://(www\.)?", "", SITE).split("/")[0] or "exemplo.com"),
           "fone": _emp.get("telefone") or "",
           "politica_privacidade_url": _emp.get("politica_privacidade_url") or "",
           "contato_privacidade": _emp.get("contato_privacidade") or "",   # DPO, encarregado ou caixa de direitos do titular
           "aviso_optout_url": _emp.get("aviso_optout_url") or ""}        # ex.: "Não vender ou compartilhar" (CCPA/CPRA)
_redes = EMAIL.get("redes", {}) if isinstance(EMAIL.get("redes"), dict) else {}
REDES = [(n, u) for n, u in _redes.items() if u]
ICONES = {k.lower(): _url_ativo(v) for k, v in (EMAIL.get("icones") or {}).items() if v}   # ícones PNG de rede social (opcional)
_ass = EMAIL.get("assinatura", {}) if isinstance(EMAIL.get("assinatura"), dict) else {}
FUNDADOR = {"nome": _ass.get("nome") or "", "cargo": _ass.get("cargo") or "", "lema": _ass.get("lema") or "",
            "email": _ass.get("email") or EMPRESA["email"], "tel": _ass.get("telefone") or "",
            "foto": _url_ativo(_ass.get("foto")), "site": _ass.get("site") or "",
            "redes": {k: v for k, v in (_ass.get("redes") or {}).items() if v}}
SITE_PESSOAL = FUNDADOR["site"]
FOTO = FUNDADOR["foto"]
LEMA = EMAIL.get("lema") or MARCA.get("lema") or ""
MOTIVO_MARKETING = EMAIL.get("motivo_marketing") or (
    f"Você recebe este e-mail porque se cadastrou em {re.sub(r'^https?://(www[.])?', '', SITE)} e aceitou receber "
    f"comunicações de {EMPRESA['nome']}.")   # troque se a lista tiver outra origem (compra, evento, parceiro)
IDIOMA = EMAIL.get("idioma") or CTX.get("mercado.idioma") or "pt"
MOEDA = EMAIL.get("moeda") or CTX.get("mercado.moeda") or "USD"
SIMBOLO = {"BRL": "R$", "USD": "$", "EUR": "€", "GBP": "£", "MXN": "$", "ARS": "$", "CLP": "$", "COP": "$", "AOA": "Kz",
           "MZN": "MT", "CAD": "$", "AUD": "$", "JPY": "¥", "CHF": "CHF"}.get(MOEDA.upper(), MOEDA.upper())
PAIS_ISO = EMAIL.get("pais_iso") or "[PAIS_ISO]"      # código ISO-3166 do país do endereço (BR, PT, MX, US...)
JURISDICAO = EMAIL.get("jurisdicao_privacidade") or CTX.get("mercado.jurisdicao_privacidade") or ""
REMETENTES = {k: v for k, v in (EMAIL.get("remetentes") or {}).items() if v}


def remetente(finalidade):
    """Endereço configurado para a finalidade (vendas, marketing, suporte, financeiro, sistema, contato).
    Sem configuração: marcador [REMETENTE_<FINALIDADE>], para o envio não sair de um endereço inventado."""
    return REMETENTES.get(finalidade) or f"[REMETENTE_{finalidade.upper()}]"


# ---------------------------------------------------------------- tokens
_c = MARCA.get("cores", {}) if isinstance(MARCA.get("cores"), dict) else {}
V = _hex(_c.get("primaria"), "#2563EB")        # cor da marca (botões, detalhes)
K = _hex(_c.get("texto"), "#111827")           # texto e blocos escuros
W = _hex(_c.get("fundo"), "#FFFFFF")           # fundo
DK = _hex(_c.get("secundaria"), "#0F172A")     # superfície do modo escuro e faixas escuras
DEST = _hex(_c.get("destaque"), "#F59E0B")     # cor de apoio (selos, cupom, alertas leves)
VE = V
while _contraste(VE, W) < 4.5 and VE != "#000000":   # versão da cor da marca legível como texto sobre o fundo
    VE = _mix(VE, "#000000", 0.15)
VC = _mix(V, W, 0.45)                          # fio e contorno claros
VT = _mix(V, W, 0.92)                          # tinta suave de fundo (código em linha, caixas)
VLINHA = _mix(V, W, 0.85)                      # divisor de histórico
CAIXA_ESCURA = _mix(DK, W, 0.10)               # caixa de código no modo escuro
DEGRADE = f"linear-gradient(165deg,{VE} 0%,{V} 50%,{VC} 100%)"
_fontes = MARCA.get("fontes", {}) if isinstance(MARCA.get("fontes"), dict) else {}
FONTE = (_fontes.get("texto") or "Inter").strip()
FONTE_TITULO = (_fontes.get("titulo") or FONTE).strip()
FONTE_WEB = EMAIL.get("fonte_web", True) is not False   # False: sem Google Fonts (mais privado, usa só as fontes do sistema)
F = f"'{FONTE}', Arial, Helvetica, sans-serif"

# Temas (cores por assunto, categoria, curso, produto): lista [{"nome": ..., "cor": "#hex"}] em email.temas.
# Sem a lista, vale uma série neutra derivada da paleta. Cor de tema muito próxima da primária só vira contorno.
_temas = [(t.get("nome", f"Tema {i + 1}"), _hex(t.get("cor"), V)) for i, t in enumerate(EMAIL.get("temas") or []) if isinstance(t, dict)]
TEMAS = _temas or [("Tema A", V), ("Tema B", DEST), ("Tema C", _mix(V, DEST, 0.5)), ("Tema D", _mix(V, K, 0.45)), ("Tema E", _mix(DEST, K, 0.35))]


def _perto(a, b):
    return sum(abs(x - y) for x, y in zip(_rgb(a), _rgb(b))) < 120


TEMAS_PROXIMOS = {c for _, c in TEMAS if c != V and _perto(c, V)}   # só contorno, nunca fundo cheio

# Corpo do texto: 17 px com entrelinha 1,7. Se existir `leitura-email.json` (gerado por leitura_email.py a partir de uma
# medição de como o público lê), o corpo segue a média medida, com piso e teto.
def _leitura():
    try:
        d = json.loads((PROJETO / "leitura-email.json").read_text(encoding="utf-8"))["email"]
        return int(d["corpo_px"]), int(d.get("corpo_px_celular") or d["corpo_px"]), float(d.get("entrelinha", 1.7))
    except Exception:
        return 17, 17, 1.7
CORPO, CORPO_M, LH = _leitura()
GLIFO = {"artigo": "&para;", "glossario": "Aa", "ferramenta": "&lt;/&gt;", "noticia": "N", "aula": "&#9658;",
         "check": "&#10003;", "x": "&#215;", "seta": "&#8594;", "dinheiro": SIMBOLO, "pergunta": "?", "mais": "+",
         "estrela": "&#9733;", "ponto": "&#9679;", "losango": "&#9670;", "comunidade": "&#9679;&#9679;"}
# Glifos de texto, não emoji: renderizam com a fonte e respeitam o modo escuro. Fora desta lista, teste no iOS.

def tema(n):
    """(nome, cor) do tema n (1, 2, 3...). Passa do fim da lista: volta ao começo."""
    return TEMAS[(n - 1) % len(TEMAS)]

CSS = ("""
  html, body { margin: 0 !important; padding: 0 !important; width: 100% !important; }
  * { -ms-text-size-adjust: 100%; -webkit-text-size-adjust: 100%; }
  table, td { mso-table-lspace: 0pt; mso-table-rspace: 0pt; }
  table { border-spacing: 0; }
  img { display: block; -ms-interpolation-mode: bicubic; border: 0; outline: none; text-decoration: none; }
  a { text-decoration: none; }
  a[x-apple-data-detectors] { color: inherit !important; text-decoration: none !important; }
  u + #body a, #MessageViewBody a { color: inherit; text-decoration: none; font-size: inherit; font-family: inherit; font-weight: inherit; line-height: inherit; }
  @media only screen and (max-width: 920px) {
    .container { width: 100% !important; max-width: 100% !important; }
  }
  @media only screen and (max-width: 640px) {
    .moldura { border-radius: 0 !important; border-left: 0 !important; border-right: 0 !important; }
    .externo { padding: 0 !important; }
    .px { padding-left: 24px !important; padding-right: 24px !important; }
    .h1 { font-size: 28px !important; line-height: 1.15 !important; }
    .h1-xl { font-size: 32px !important; line-height: 1.1 !important; }
    .stack { display: block !important; width: 100% !important; max-width: 100% !important; box-sizing: border-box !important; padding-left: 0 !important; padding-right: 0 !important; }
    .stack-gap { padding-top: 16px !important; }
    .heroi-img { padding-bottom: 8px !important; }
    .hide-m { display: none !important; max-height: 0 !important; overflow: hidden !important; }
    .btn-wrap { width: 100% !important; }
    .btn-a { display: block !important; text-align: center !important; }
    .card-pad { padding: 20px !important; }
    .total-v { font-size: 20px !important; }
    .img-m { width: 100% !important; height: auto !important; max-width: 100% !important; }
    .corpo { font-size: __CM__px !important; }
    .md-tab td, .md-tab th { padding: 8px 10px !important; }
    .ing-a { border-right: 2px solid @V@ !important; border-bottom: 0 !important; border-radius: 20px 20px 0 0 !important; }
    .ing-b { width: auto !important; border-left: 2px solid @V@ !important; border-top: 2px dashed @V@ !important; border-radius: 0 0 20px 20px !important; }
  }
  @media (prefers-color-scheme: dark) {
    .bg { background-color: @DK@ !important; background-image: none !important; }
    .tx { color: @W@ !important; }
    .vk { color: @VC@ !important; }
    .bd { border-color: @VB@ !important; }
    .pill-c { color: @VC@ !important; border-color: @VC@ !important; }
    .btn-out { color: @VC@ !important; border-color: @VC@ !important; }
    .claro-so { display: none !important; }
    .escuro-so { display: block !important; max-height: none !important; overflow: visible !important; }
  }
  [data-ogsb] .bg { background-color: @DK@ !important; background-image: none !important; }
  [data-ogsc] .tx { color: @W@ !important; }
  [data-ogsc] .vk { color: @VC@ !important; }
  [data-ogsc] .bd { border-color: @VB@ !important; }
  [data-ogsc] .pill-c { color: @VC@ !important; border-color: @VC@ !important; }
  [data-ogsc] .btn-out { color: @VC@ !important; border-color: @VC@ !important; }
  [data-ogsc] .claro-so { display: none !important; }
  [data-ogsc] .escuro-so { display: block !important; max-height: none !important; }
  @media (prefers-color-scheme: dark) { .md-code { background-color: @CX@ !important; border-color: @VB@ !important; } .md-code span, .md-ic { color: @W@ !important; } .md-ic { background-color: @CX@ !important; } }
  [data-ogsb] .md-code, [data-ogsb] .md-ic { background-color: @CX@ !important; }
""").replace("__CM__", str(CORPO_M))
_CSS_MAP = {"@V@": V, "@VC@": VC, "@VB@": _mix(V, DK, 0.55), "@DK@": DK, "@W@": W, "@CX@": CAIXA_ESCURA}   # tokens do CSS acima
CSS = re.sub("|".join(map(re.escape, _CSS_MAP)), lambda m: _CSS_MAP[m.group(0)], CSS)

# ---------------------------------------------------------------- texto
# Régua de pesos: máximo 600 em texto; 700 só em selo, botão e número de passo (peso='selo'); 800/900 nunca.
PESO_MAX = 600

def _peso(p):
    if p == "selo":
        return 700
    return min(int(p), PESO_MAX)

def st(tam, peso=400, lh=1.6, cor=K, extra=""):
    s = f"font-family:{F}; font-size:{tam}px; line-height:{lh}; font-weight:{_peso(peso)}; color:{cor};"
    return s + (" " + extra if extra else "")

def _cls(cor, extra=""):
    c = " ".join(x for x in ({K: "tx", VE: "vk"}.get(cor, ""), extra) if x)
    return f' class="{c}"' if c else ""

def T(tag, texto, tam=None, peso=400, lh=None, cor=K, mb=16, extra="", classe=""):
    # overflow-wrap: variável longa sem espaço ([CONDICAO_DA_OFERTA]) não pode alargar o e-mail no celular
    tam = CORPO if tam is None else tam
    lh = LH if lh is None else lh
    if tam == CORPO and CORPO_M != CORPO:
        classe = (classe + " corpo").strip()
    return f'<{tag}{_cls(cor, classe)} style="margin:0 0 {mb}px 0; {st(tam, peso, lh, cor, extra)} overflow-wrap:anywhere; word-break:break-word;">{texto}</{tag}>'

def p(t, mb=16, tam=None, cor=K, peso=400):
    return T("p", t, tam=tam, peso=peso, cor=cor, mb=mb)

def lead(t, mb=20, cor=K):
    return T("p", t, tam=CORPO + 2, lh=1.55, cor=cor, mb=mb)

def titulo_link(t, href, cor=K):
    """Título clicável: mesma cor do texto, sem sublinhado."""
    return f'<a{_cls(cor)} href="{href}" target="_blank" style="color:{cor}; text-decoration:none;">{t}</a>' if href else t

FT = f"font-family:'{FONTE_TITULO}', Arial, Helvetica, sans-serif;"   # fonte dos títulos (a do texto, se não houver outra)

def h1(t, cor=K, tam=34, mb=16, xl=False, href=None):
    return T("h1", titulo_link(t, href, cor), tam=tam, peso=600, lh=1.12, cor=cor, mb=mb, extra="letter-spacing:-0.5px; " + FT, classe="h1-xl" if xl else "h1")

def h2(t, cor=K, mb=12, tam=24, href=None):
    return T("h2", titulo_link(t, href, cor), tam=tam, peso=600, lh=1.2, cor=cor, mb=mb, extra="letter-spacing:-0.3px; " + FT)

def h3(t, cor=K, mb=6, tam=17, href=None):
    return T("h3", titulo_link(t, href, cor), tam=tam, peso=600, lh=1.35, cor=cor, mb=mb)

def rotulo(t, cor=V, mb=12):
    return T("p", t, tam=11, peso=600, lh=1.4, cor=cor, mb=mb, extra="letter-spacing:2px; text-transform:uppercase;")

def destaque(t):
    return f'<strong class="vk" style="font-weight:600; color:{VE};">{t}</strong>'

def forte(t):
    return f'<strong style="font-weight:600;">{t}</strong>'

def link(t, href, cor=VE):
    return f'<a{_cls(cor)} href="{href}" target="_blank" style="color:{cor}; text-decoration:underline; text-underline-offset:3px; font-weight:600;">{t}</a>'

def seta(t, href, cor=V, tam=15):
    return f'<a href="{href}" target="_blank" style="{st(tam, 600, 1.4, cor)} text-decoration:none;">{t}&nbsp;&#8594;</a>'

# ---------------------------------------------------------------- utm
def utm(midia, campanha, conteudo, origem="email"):
    return f"utm_source={origem}&amp;utm_medium={midia}&amp;utm_campaign={campanha}&amp;utm_content={conteudo}"

def url(caminho, midia, campanha, conteudo):
    return f"{SITE}{caminho}?{utm(midia, campanha, conteudo)}"

def com_utm(href, campanha, conteudo="titulo", midia="transacional", sep=None):
    """Acrescenta a UTM do e-mail a qualquer link (inclusive variável de modelo: Go, Liquid, ERB, FreeMarker).
    Não duplica; em rota com # (PocketBase) a UTM entra antes do #. sep força '?' ou '&amp;' quando o link é uma
    variável que não deixa ver se já tem consulta. mailto: e tel: passam direto."""
    if not href or "utm_" in href or href.startswith(("mailto:", "tel:")):
        return href
    if sep is None and re.fullmatch(r"\s*(\{\{.*?\}\}|\$\{.*?\}|<%=.*?%>|%%\w+%%|@@\w+@@|\{[A-Z_]+\})\s*", href, re.S):
        raise ValueError(f"com_utm(): {href!r} é uma variável opaca; passe sep='?' ou sep='&amp;'")
    q = utm(midia, campanha, conteudo)
    base, hash_ = (href.split("#", 1) + [""])[:2] if "#" in href and not href.startswith("#") else (href, "")
    s_ = sep or ("&amp;" if "?" in base else "?")
    return base + s_ + q + (("#" + hash_) if hash_ else "")

# ---------------------------------------------------------------- peças
def pilula(t, escuro=False):
    """Rótulo de contorno do design system: cor da marca escura no claro, clara no escuro."""
    if escuro:
        return f'<span style="display:inline-block; border:2px solid {VC}; border-radius:60px; padding:5px 14px; {st(12, 600, 1.2, W)}">{t}</span>'
    return f'<span class="pill-c" style="display:inline-block; border:2px solid {VE}; border-radius:60px; padding:5px 14px; {st(12, 600, 1.2, VE)}">{t}</span>'

def pilula_tema(t, cor):
    """Pílula de tema do dono: fundo preto, contorno na cor do módulo, texto branco."""
    return f'<span style="display:inline-block; background-color:{K}; border:2px solid {cor}; border-radius:60px; padding:5px 14px; {st(12, 600, 1.2, W)}">{t}</span>'

def icone(glifo, cor=V, tam=44, raio=12, tema=False, fonte=17):
    if tema and cor in TEMAS_PROXIMOS and cor != V:
        fundo, borda, tc = K, f"border:2px solid {cor};", W
    else:
        fundo, borda, tc = cor, "", (K if _claro(cor) else W)
    return (f'<table role="presentation" width="{tam}" cellpadding="0" cellspacing="0" border="0" style="width:{tam}px; min-width:{tam}px; border-collapse:separate;">'
            f'<tr><td align="center" valign="middle" width="{tam}" height="{tam}" bgcolor="{fundo}" style="width:{tam}px; min-width:{tam}px; height:{tam}px; '
            f'background-color:{fundo}; {borda} border-radius:{raio}px; {st(fonte, 'selo', 1, tc)} text-align:center;">{glifo}</td></tr></table>')

def botao(rotulo_, link_, estilo="primario", centro=True, cheio_m=True, cor=None):
    """Sempre no centro do contêiner. primario: cor da marca · escuro: bloco escuro com contorno na cor da marca · contorno: vazado · branco: sobre fundo de marca ou escuro."""
    larg = max(200, min(520, len(re.sub(r"&[a-z#0-9]+;", "x", rotulo_)) * 9 + 76))
    cfg = {"primario": (V, None, W, f"background-color:{V}; border:2px solid {V};", ""),
           "escuro": (K, V, W, f"background-color:{K}; border:2px solid {V};", ""),
           "contorno": (W, VE, VE, f"background-color:transparent; border:2px solid {VE};", " btn-out"),
           "branco": (W, None, K, f"background-color:{W}; border:2px solid {W};", "")}[estilo]
    fill, stroke, tc, css, cls = cfg
    if cor and estilo == "escuro":   # botão do dono: preto com contorno na cor do tema
        stroke, css = cor, f"background-color:{K}; border:2px solid {cor};"
    traco = f'strokecolor="{stroke}" strokeweight="2px"' if stroke else 'stroke="f"'
    wrap = "btn-wrap" if cheio_m else ""
    alinh = ' align="center"' if centro else ""
    return f'''<div{' align="center"' if centro else ''}>
<!--[if mso]><v:roundrect xmlns:v="urn:schemas-microsoft-com:vml" xmlns:w="urn:schemas-microsoft-com:office:word" href="{link_}" style="height:50px; v-text-anchor:middle; width:{larg}px;" arcsize="50%" {traco} fillcolor="{fill}"><w:anchorlock/><center style="color:{tc}; font-family:Arial, sans-serif; font-size:16px; font-weight:bold;">{rotulo_}</center></v:roundrect><![endif]-->
<!--[if !mso]><!--><table role="presentation" class="{wrap}" cellpadding="0" cellspacing="0" border="0"{alinh} style="border-collapse:separate;"><tr><td class="{wrap}" style="border-radius:60px;"><a class="btn-a{cls}" href="{link_}" target="_blank" style="display:inline-block; {css} border-radius:60px; padding:14px 30px; {st(16, 600, 1.2, tc)} text-decoration:none;">{rotulo_}</a></td></tr></table><!--<![endif]-->
</div>'''

def cartao(conteudo, pad="24px", borda=VC, fundo=None, raio=16, largura_borda=1):
    if fundo == "k":
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;">'
                f'<tr><td class="card-pad" bgcolor="{K}" style="background-color:{K}; border-radius:{raio}px; padding:{pad};">{conteudo}</td></tr></table>')
    if fundo == "v":
        return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;">'
                f'<tr><td class="card-pad" bgcolor="{V}" style="background-color:{V}; border-radius:{raio}px; padding:{pad};">{conteudo}</td></tr></table>')
    cls = "bd card-pad" if borda == VC else "card-pad"
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;">'
            f'<tr><td class="{cls}" style="border:{largura_borda}px solid {borda}; border-radius:{raio}px; padding:{pad};">{conteudo}</td></tr></table>')

def colunas(celulas, gap=16, valign="top", larguras=None):
    n = len(celulas)
    larguras = larguras or [f"{100 // n}%"] * n
    tds = []
    for i, (c, lw) in enumerate(zip(celulas, larguras)):
        pad = f"padding-left:{gap // 2}px;" if i else ""
        pad += f" padding-right:{gap // 2}px;" if i < n - 1 else ""
        w = lw if str(lw).endswith("%") else f"{lw}px"
        tds.append(f'<td class="stack{" stack-gap" if i else ""}" valign="{valign}" width="{str(lw).rstrip("px")}" style="width:{w}; {pad}">{c}</td>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{"".join(tds)}</tr></table>'

def linha_icone(ic, conteudo, gap=16, valign="top"):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td valign="{valign}" style="width:1%; padding-right:{gap}px;">{ic}</td><td valign="{valign}">{conteudo}</td></tr></table>')

def lista_icones(itens, glifo=GLIFO["check"], cor=V, tam=24, mb=14, fonte_txt=16):
    linhas = []
    for i, t in enumerate(itens):
        g = glifo if isinstance(glifo, str) else glifo[i]
        linhas.append(f'<tr><td valign="top" style="width:1%; padding:1px 14px {mb}px 0;">{icone(g, cor, tam, raio=tam // 2, fonte=12)}</td>'
                      f'<td valign="top" style="padding:0 0 {mb}px 0;">{T("p", t, tam=fonte_txt, lh=1.5, mb=0)}</td></tr>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(linhas)}</table>'

def dados(linhas, total=None, cartao_=True):
    rows = []
    for i, (k, v) in enumerate(linhas):
        topo = f"border-top:1px solid {VC};" if i else ""
        rows.append(f'<tr><td class="tx bd" style="{topo} padding:14px 0; {st(15, 400, 1.4)}">{k}</td>'
                    f'<td class="tx bd" align="right" style="{topo} padding:14px 0 14px 16px; {st(15, 600, 1.4)} word-break:break-word; overflow-wrap:anywhere;">{v}</td></tr>')
    if total:
        rows.append(f'<tr><td style="border-top:2px solid {V}; padding:16px 0 2px 0; {st(11, 600, 1.4, V, "letter-spacing:2px; text-transform:uppercase;")}">{total[0]}</td>'
                    f'<td class="tx total-v" align="right" style="border-top:2px solid {V}; padding:16px 0 2px 16px; {st(24, 700, 1.2)} overflow-wrap:anywhere;">{total[1]}</td></tr>')
    tabela = f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(rows)}</table>'
    return cartao(tabela, pad="8px 24px 16px 24px") if cartao_ else tabela

def passos(itens):
    """itens: (titulo, texto, estado) com estado feito | agora | depois."""
    out = []
    for i, (titulo, texto, estado) in enumerate(itens, 1):
        if estado == "feito":
            bola = f'<td align="center" valign="middle" width="32" height="32" bgcolor="{V}" style="width:32px; height:32px; background-color:{V}; border-radius:50%; font-family:Arial, sans-serif; font-size:15px; font-weight:700; color:{W};">&#10003;</td>'
        elif estado == "agora":
            bola = f'<td class="bg" align="center" valign="middle" width="28" height="28" style="width:28px; height:28px; background-color:{W}; border:2px solid {V}; border-radius:50%; {st(14, 'selo', 1, V)}">{i}</td>'
        else:
            bola = f'<td class="bd" align="center" valign="middle" width="28" height="28" style="width:28px; height:28px; border:2px solid {VC}; border-radius:50%; {st(14, 600, 1, VC)}">{i}</td>'
        fim = i == len(itens)
        out.append(f'''<tr><td valign="top" style="width:32px; padding:0 0 {0 if fim else 20}px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>{bola}</tr></table></td>
<td valign="top" style="padding:4px 0 {0 if fim else 20}px 16px;">{h3(titulo, mb=4, tam=16)}{T("p", texto, tam=15, lh=1.55, mb=0)}</td></tr>''')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(out)}</table>'

def numerados(itens, cor=V):
    """Número de passo do design system (fino e grande) + título + texto, separados por fio."""
    out = []
    for i, (titulo, texto) in enumerate(itens, 1):
        topo = f"border-top:1px solid {VC};" if i > 1 else ""
        out.append(f'<tr><td class="bd" valign="top" style="{topo} width:64px; padding:20px 16px 20px 0; {st(40, 300, 1, cor)}">{i:02d}</td>'
                   f'<td class="bd" valign="top" style="{topo} padding:22px 0 20px 0;">{h3(titulo, mb=6, tam=18)}{T("p", texto, tam=15, lh=1.55, mb=0)}</td></tr>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(out)}</table>'

def data_bloco(mes, dia, info):
    linhas = "".join(f'<p class="tx" style="margin:0 0 6px 0; {st(15, 400, 1.45)}"><strong style="font-weight:600;">{k}</strong>&nbsp; {v}</p>' for k, v in info)
    tile = (f'<table role="presentation" width="96" cellpadding="0" cellspacing="0" border="0" style="width:96px; border-collapse:separate;">'
            f'<tr><td align="center" bgcolor="{V}" style="background-color:{V}; border-radius:14px 14px 0 0; padding:7px 0; {st(11, 600, 1.2, W, "letter-spacing:2px; text-transform:uppercase;")}">{mes}</td></tr>'
            f'<tr><td class="bg tx" align="center" style="background-color:{W}; border:2px solid {V}; border-top:0; border-radius:0 0 14px 14px; padding:10px 0 12px 0; {st(38, 700, 1)}">{dia}</td></tr></table>')
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td class="stack" valign="top" style="width:96px;">{tile}</td>'
            f'<td class="stack stack-gap" valign="middle" style="padding-left:24px;">{linhas}</td></tr></table>')

def rastreio(etapas, atual):
    cels = []
    for i, r in enumerate(etapas):
        feito = i <= atual
        barra = (f'<td height="6" bgcolor="{V}" style="height:6px; line-height:6px; font-size:1px; background-color:{V}; border-radius:6px;">&nbsp;</td>' if feito else
                 f'<td class="bd" height="2" style="height:2px; line-height:2px; font-size:1px; border:2px solid {VC}; border-radius:6px;">&nbsp;</td>')
        cor = K if feito else VE
        cels.append(f'<td valign="top" width="{100 // len(etapas)}%" style="padding:0 3px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>{barra}</tr></table>'
                    f'{T("p", r, tam=12, peso=700 if i == atual else 500, lh=1.3, cor=cor, mb=0, extra="padding-top:10px;")}</td>')
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>{"".join(cels)}</tr></table>'

def codigo(rot, valor):
    return (rotulo(rot, cor=VE, mb=8) +
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
            f'<td style="border:2px dashed {V}; border-radius:12px; padding:16px 18px; font-family:\'Courier New\', Courier, monospace; font-size:14px; line-height:1.5; word-break:break-all;">'
            f'<span class="tx" style="color:{K};">{valor}</span></td></tr></table>')

def citacao(texto, autor, fonte, escuro=False):
    c1, c2 = (W, VC) if escuro else (K, VE)
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td style="border-left:3px solid {V}; padding:4px 0 4px 24px;">'
            f'{T("p", "&ldquo;" + texto + "&rdquo;", tam=20, peso=500, lh=1.5, cor=c1, mb=14)}'
            f'{T("p", forte(autor) + " · " + fonte, tam=13, lh=1.5, cor=c2, mb=0)}</td></tr></table>')

def grade_temas(por_linha=3, temas=None):
    """Grade de pílulas de tema (nome + cor de cada tema/categoria/linha de produto). temas: [(nome, cor)] ou o padrão do marca.json."""
    linhas = []
    itens = list(enumerate(temas or TEMAS, 1))
    for i in range(0, len(itens), por_linha):
        cels = "".join(f'<td class="stack" valign="top" width="{100 // por_linha}%" style="padding:4px;">'
                       f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
                       f'<td style="background-color:{K}; border:2px solid {cor}; border-radius:60px; padding:9px 12px; {st(12, 600, 1.25, W)} text-align:center;">{n:02d} · {nome}</td></tr></table></td>'
                       for n, (nome, cor) in itens[i:i + por_linha])
        linhas.append(f"<tr>{cels}</tr>")
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{"".join(linhas)}</table>'

def antes_depois(titulo_a, itens_a, titulo_b, itens_b):
    a = "".join(T("p", "&#215;&nbsp; " + i, tam=15, lh=1.5, mb=10) for i in itens_a)
    b = "".join(T("p", "&#10003;&nbsp; " + i, tam=15, lh=1.5, cor=W, mb=10) for i in itens_b)
    ca = cartao(T("p", titulo_a, tam=17, peso=700, lh=1.3, mb=14) + a)
    cb = cartao(T("p", titulo_b, tam=17, peso=700, lh=1.3, cor=W, mb=14) + b, fundo="v")
    return colunas([ca, cb], gap=16)

def foto(tam=56, anel=True):
    """Foto redonda da pessoa que assina (email.assinatura.foto). Sem foto configurada, não sai nada."""
    if not FOTO:
        return ""
    borda = f"border:2px solid {V};" if anel else "border:0;"
    return f'<img src="{FOTO}" width="{tam}" height="{tam}" alt="{FUNDADOR["nome"] or EMPRESA["nome"]}" style="display:block; width:{tam}px; height:{tam}px; border-radius:50%; {borda}">'

def _icone_rede(u, nome, titulo, tam):
    """Ícone PNG da rede (email.icones) com alt e title; sem ícone configurado, um link de texto (nunca imagem quebrada)."""
    ic = ICONES.get(nome.lower())
    if ic:
        return (f'<a href="{u}" target="_blank" title="{titulo}"><img src="{ic}" width="{tam}" height="{tam}" alt="{titulo}" '
                f'style="display:inline-block; width:{tam}px; height:{tam}px; border:0; vertical-align:middle;"></a>')
    return f'<a{_cls(VE)} href="{u}" target="_blank" style="color:{VE}; text-decoration:underline; {st(13, 600, 1.4, VE)}">{nome}</a>'

def icones_assinatura(link_site, tam=24):
    """Linha de redes da assinatura da pessoa (as redes da empresa ficam no rodapé): site da marca, site pessoal e as redes
    de email.assinatura.redes. Os dois sites levam a UTM do próprio e-mail (utm_content vira assinatura-site-marca e
    assinatura-site-pessoal); rede social não leva."""
    q = link_site.split("?", 1)[1] if "?" in link_site else ""
    def com(sufixo):
        return q.replace("utm_content=assinatura", f"utm_content=assinatura-{sufixo}") if q else ""
    marca_ = link_site.replace("utm_content=assinatura", "utm_content=assinatura-site-marca") if q else SITE
    itens = [(marca_, "site", f"Site de {EMPRESA['nome']}")]
    if SITE_PESSOAL:
        itens.append((SITE_PESSOAL.rstrip("/") + "/" + (("?" + com("site-pessoal")) if q else ""), "site", f"Site de {FUNDADOR['nome'] or EMPRESA['nome']}"))
    itens += [(u, n, f"{n} de {FUNDADOR['nome'] or EMPRESA['nome']}") for n, u in FUNDADOR["redes"].items()]
    tds = "".join(f'<td style="padding:0 10px 0 0;">{_icone_rede(u, n, t, tam)}</td>' for u, n, t in itens)
    return f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>{tds}</tr></table>'

def assinatura(despedida="Abraço,", link_site=SITE, tam=56, escuro=False, cargo=None):
    """Assinatura da pessoa (email.assinatura): foto, nome, cargo, lema, contato e a linha de sites e redes. Sem pessoa
    configurada, assina a equipe da marca."""
    c1, c2 = (W, VC) if escuro else (K, VE)
    desp = T("p", despedida, tam=16, lh=1.6, cor=c1, mb=16) if despedida else ""
    sep = f'<span style="color:{VC};">&nbsp;·&nbsp;</span>'
    partes_contato = [f'<a{_cls(c2)} href="mailto:{FUNDADOR["email"]}" style="color:{c2}; text-decoration:underline;">{FUNDADOR["email"]}</a>']
    fone = FUNDADOR["tel"] or EMPRESA["fone"]
    if fone:
        tel = re.sub(r"[^\d+]", "", fone)
        partes_contato.append(f'<a{_cls(c2)} href="tel:{tel}" style="color:{c2}; text-decoration:underline;">{fone}</a>')
    contato = sep.join(partes_contato)
    f_ = foto(tam)
    cel_foto = f'<td valign="middle" style="width:{tam}px; padding-right:16px;">{f_}</td>' if f_ else ""
    nome = FUNDADOR["nome"] or "Equipe " + EMPRESA["nome"]
    cargo_ = cargo or FUNDADOR["cargo"]
    return desp + (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>{cel_foto}<td valign="middle">'
                   f'{T("p", nome, tam=16, peso=700, lh=1.3, cor=c1, mb=2)}'
                   + (T("p", cargo_, tam=14, lh=1.4, cor=c1, mb=2) if cargo_ else "")
                   + (T("p", FUNDADOR["lema"], tam=12, lh=1.4, cor=c2, mb=8) if FUNDADOR["lema"] else "")
                   + f'{T("p", contato, tam=13, lh=1.5, cor=c1, mb=10)}'
                   f'{icones_assinatura(link_site)}</td></tr></table>')

# ---------------------------------------------------------------- linhas da tabela (cada seção é um <tr>)
def secao(conteudo, fundo="w", pad="0 40px 40px 40px", raio=0):
    r = f" border-radius:{raio}px;" if raio else ""
    if fundo == "k":
        return f'<tr><td class="px" bgcolor="{K}" style="background-color:{K}; padding:{pad};{r}">{conteudo}</td></tr>'
    if fundo == "vs":
        return f'<tr><td class="px" bgcolor="{V}" style="background-color:{V}; padding:{pad};{r}">{conteudo}</td></tr>'
    if fundo == "v":
        return f'''<tr><td class="px" bgcolor="{VE}" style="background-color:{VE}; background-image:{DEGRADE}; padding:{pad};{r}">
<!--[if gte mso 9]><v:rect xmlns:v="urn:schemas-microsoft-com:vml" fill="true" stroke="false" style="width:{LARGURA}px;"><v:fill type="gradient" color="{VE}" color2="{VC}" angle="165"/><v:textbox style="mso-fit-shape-to-text:true" inset="0,0,0,0"><![endif]-->
<div>{conteudo}</div>
<!--[if gte mso 9]></v:textbox></v:rect><![endif]-->
</td></tr>'''
    return f'<tr><td class="px bg" bgcolor="{W}" style="background-color:{W}; padding:{pad};">{conteudo}</td></tr>'

def espaco(h, fundo="w"):
    cor = {"w": W, "k": K}[fundo]
    cls = ' class="bg"' if fundo == "w" else ""
    return f'<tr><td{cls} height="{h}" bgcolor="{cor}" style="height:{h}px; line-height:{h}px; font-size:1px; background-color:{cor};">&nbsp;</td></tr>'

def fio(pad="0 40px"):
    return (f'<tr><td class="px bg" bgcolor="{W}" style="background-color:{W}; padding:{pad};">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td class="bd" style="border-top:1px solid {VC}; font-size:1px; line-height:1px;">&nbsp;</td></tr></table></td></tr>')

def _marca_texto(larg, cor):
    """Sem logo configurado: o nome da marca em texto (nunca imagem quebrada)."""
    return f'<span style="display:block; {st(max(15, larg // 7), 700, 1.2, cor, "letter-spacing:0.5px;")}">{EMPRESA["nome"]}</span>'

def logo_adaptavel(larg=128):
    """Logo para fundo claro e, no modo escuro, a versão para fundo escuro (troca por .claro-so / .escuro-so)."""
    if not LOGO_CLARO:
        return _marca_texto(larg, K)
    alt = round(larg / LOGO_PROPORCAO)
    nome = EMPRESA["nome"]
    if LOGO_ESCURO == LOGO_CLARO:   # um logo só: serve nos dois fundos
        return f'<img src="{LOGO_CLARO}" width="{larg}" height="{alt}" alt="{nome}" style="display:block; width:{larg}px; height:auto; border:0; {st(16, 700, 1.2)}">'
    return (f'<img class="claro-so" src="{LOGO_CLARO}" width="{larg}" height="{alt}" alt="{nome}" style="display:block; width:{larg}px; height:auto; border:0; {st(16, 700, 1.2)}">'
            f'<!--[if !mso]><!--><div class="escuro-so" style="display:none; max-height:0; overflow:hidden;">'
            f'<img src="{LOGO_ESCURO}" width="{larg}" height="{alt}" alt="{nome}" style="display:block; width:{larg}px; height:auto; border:0;"></div><!--<![endif]-->')

def logo_escuro(larg=128):
    if not LOGO_ESCURO:
        return _marca_texto(larg, W)
    alt = round(larg / LOGO_PROPORCAO)
    return f'<img src="{LOGO_ESCURO}" width="{larg}" height="{alt}" alt="{EMPRESA["nome"]}" style="display:block; width:{larg}px; height:auto; border:0; {st(15, 700, 1.2, W, "letter-spacing:2px;")}">'

def topo(estilo="claro", direita=""):
    """Sempre o logo oficial da marca (versão para fundo claro, e a de fundo escuro no modo escuro; PNG/SVG com fundo transparente). claro: com fio e texto à direita · faixa: preta · carta: só o logo."""
    if estilo == "faixa":
        d = f'<td class="hide-m" align="right" valign="middle" style="{st(11, 600, 1.4, VC, "letter-spacing:2px; text-transform:uppercase;")}">{direita or LEMA}</td>'
        return (f'<tr><td class="px" bgcolor="{K}" style="background-color:{K}; padding:24px 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td valign="middle">{logo_escuro(128)}</td>{d}</tr></table></td></tr>')
    if estilo == "carta":   # logo oficial sem fio (regra: todo e-mail usa o logo oficial, nunca ícone + nome digitado)
        return (f'<tr><td class="px bg" bgcolor="{W}" style="background-color:{W}; padding:36px 40px 28px 40px;">{logo_adaptavel(124)}</td></tr>')
    fio_ = f"padding-bottom:24px; border-bottom:1px solid {VC};"
    d = (f'<td class="hide-m vk bd" align="right" valign="middle" style="{fio_} {st(12, 600, 1.4, VE)}">{direita}</td>' if direita else "")
    return (f'<tr><td class="px bg" bgcolor="{W}" style="background-color:{W}; padding:32px 40px 0 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td class="bd" valign="middle" style="{fio_}">{logo_adaptavel(124)}</td>{d}</tr></table></td></tr>')

# ---------------------------------------------------------------- rodapé e requisitos legais por jurisdição
# Rodapé único: o mesmo em todo e-mail, transacional ou de marketing, em qualquer estilo. Leva identificação da empresa,
# endereço postal, contato, redes, link de preferências e, no marketing, o cancelamento de inscrição. O que a lei do
# seu mercado exige muda: `mercado.jurisdicao_privacidade` (ou email.jurisdicao_privacidade) escolhe a lista abaixo e
# `avisos_legais()` diz o que falta no seu cadastro. Não é aconselhamento jurídico: confirme com quem responde pela
# conformidade da empresa.
PREFERENCIAS_TXT = EMAIL.get("texto_preferencias") or "Defina suas preferências de comunicação"
DESCADASTRO_TXT = EMAIL.get("texto_cancelar") or "Cancelar inscrição"
_pref_url = EMAIL.get("preferencias_url") or ""
# Transacional sem página de preferências: abre um e-mail para o contato da empresa.
PREFERENCIAS = _pref_url or ("mailto:" + EMPRESA["email"] + "?subject=" + quote("Preferências de comunicação"))
# Marketing: a central de preferências e o cancelamento são da plataforma de disparo (marcadores trocados no envio).
PREFERENCIAS_MKT = "[LINK_PREFERENCIAS]"
DESCADASTRO_MKT = "[LINK_DESCADASTRO]"
AVISO_ANUNCIO = EMAIL.get("aviso_anuncio") or ""   # ex.: "Este é um e-mail promocional." (CAN-SPAM, CASL: identificar anúncio)

# requisito → o que verificar (chaves de _checar). Cada jurisdição lista só o que exige ou recomenda com força.
REGRAS_PRIVACIDADE = {
    "CAN-SPAM": ("CAN-SPAM (EUA)", ["endereco", "descadastro", "anuncio"],
                 "endereço postal físico válido; cancelamento claro, honrado em até 10 dias úteis; remetente e assunto verdadeiros; identificar anúncio quando sem consentimento"),
    "CASL": ("CASL (Canadá)", ["endereco", "descadastro", "identidade", "motivo"],
             "identificação de quem envia e endereço; cancelamento em 10 dias; consentimento comprovável"),
    "GDPR": ("GDPR / ePrivacy (UE, EEE)", ["identidade", "motivo", "preferencias", "descadastro", "politica", "contato_dados"],
             "identidade do controlador, base e motivo do envio, forma simples de retirar o consentimento, política de privacidade e contato para direitos do titular"),
    "UK": ("UK GDPR / PECR (Reino Unido)", ["identidade", "motivo", "preferencias", "descadastro", "politica", "contato_dados"],
           "como GDPR: identidade, motivo, cancelamento simples e política de privacidade"),
    "LGPD": ("LGPD (Brasil)", ["identidade", "motivo", "descadastro", "politica", "contato_dados"],
             "identificação do controlador, finalidade, canal do titular/encarregado e opção de sair"),
    "CCPA": ("CCPA/CPRA (Califórnia)", ["identidade", "politica", "descadastro", "optout"],
             "aviso de privacidade acessível, forma de sair e, quando houver venda ou compartilhamento de dados, link de recusa"),
    "OUTRA": ("Padrão de boas práticas (sem lei específica declarada)", ["identidade", "motivo", "preferencias", "descadastro"],
              "identificação, motivo do envio e uma saída fácil: vale como mínimo mesmo sem exigência legal"),
}
_ALIAS = [("CAN-?SPAM", "CAN-SPAM"), ("CASL", "CASL"), (r"GDPR|RGPD|DSGVO|EEE|\bUE\b|\bEU\b|EPRIVACY|DIRETIVA", "GDPR"),
          (r"\bUK\b|PECR|REINO UNIDO", "UK"), ("LGPD", "LGPD"), ("CCPA|CPRA|CALIF", "CCPA")]


def jurisdicoes(texto=None):
    """Chaves de REGRAS_PRIVACIDADE para o texto de mercado.jurisdicao_privacidade (aceita várias: 'GDPR, CAN-SPAM')."""
    t = (JURISDICAO if texto is None else texto).upper()
    achadas = [k for padrao, k in _ALIAS if re.search(padrao, t)]
    return achadas or ["OUTRA"]


def _checar(item, html, marketing, motivo):
    t = re.sub(r"<[^>]+>", " ", html)
    return {
        "endereco": bool(EMPRESA["endereco"]),
        "identidade": bool(EMPRESA["nome"]) and EMPRESA["nome"] != EMPRESA_PADRAO["nome"],
        "motivo": bool(motivo),
        "preferencias": PREFERENCIAS_TXT in t,
        "descadastro": (not marketing) or DESCADASTRO_TXT in t,
        "politica": bool(EMPRESA["politica_privacidade_url"]),
        "contato_dados": bool(EMPRESA["contato_privacidade"]),
        "anuncio": (not marketing) or bool(AVISO_ANUNCIO),
        "optout": bool(EMPRESA["aviso_optout_url"]),
    }[item]


AVISOS_LEGAIS = {}
_FALTA = {"endereco": "endereço postal da empresa (email.empresa.endereco)", "identidade": "nome da empresa (email.empresa.nome ou marca.nome)",
          "motivo": "motivo do envio (email.motivo_marketing ou o motivo do modelo)", "preferencias": "link de preferências",
          "descadastro": "link de cancelamento de inscrição", "politica": "link da política de privacidade (email.empresa.politica_privacidade_url)",
          "contato_dados": "contato para direitos do titular (email.empresa.contato_privacidade)",
          "anuncio": "identificação de anúncio (email.aviso_anuncio)", "optout": "link de recusa de venda/compartilhamento (email.empresa.aviso_optout_url)"}


def _verificar_legal(html, marketing, motivo):
    for j in jurisdicoes():
        nome, itens, _ = REGRAS_PRIVACIDADE[j]
        for it in itens:
            if it == "anuncio" and not marketing:
                continue
            if not _checar(it, html, marketing, motivo):
                AVISOS_LEGAIS.setdefault((nome, it), _FALTA[it])


def avisos_legais():
    """Lista legível do que falta no cadastro para a(s) jurisdição(ões) declarada(s). Vazia = nada a apontar."""
    return [f"{nome}: falta {txt}" for (nome, _), txt in sorted(AVISOS_LEGAIS.items())]


def motivo_envio(motivo):
    """Por que a pessoa recebe este e-mail: fica no corpo, logo acima do rodapé, para o rodapé ser igual em todos."""
    return secao(T("p", motivo, tam=13, lh=1.55, cor=VE, mb=0), pad="0 40px 20px 40px") if motivo else ""


def rodape(motivo, marketing, link_site, estilo="claro", preferencias=None, descadastro=None):
    """motivo vai para o corpo (motivo_envio); o rodapé é idêntico em todos. estilo fica por compatibilidade e não muda
    nada. preferencias/descadastro: destino dos links quando o sistema tem página própria; o texto não muda.
    O descadastro só aparece no marketing (e-mail transacional não é cancelável, mas leva as preferências)."""
    c1, c2 = K, VE
    sep = f'<span style="color:{VC};">&nbsp;·&nbsp;</span>'
    def a(t, href):
        return f'<a{_cls(c2)} href="{href}" target="_blank" style="color:{c2}; text-decoration:underline; text-underline-offset:2px;">{t}</a>'
    ident = sep.join(x for x in [EMPRESA["nome"],
                                 (EMPRESA["id_fiscal_rotulo"] + " " + EMPRESA["id_fiscal"]).strip() if EMPRESA["id_fiscal"] else "",
                                 EMPRESA["endereco"]] if x)
    contato = "Dúvidas: responda este e-mail ou escreva para " + a(EMPRESA["email"], "mailto:" + EMPRESA["email"]) + (sep + EMPRESA["fone"] if EMPRESA["fone"] else "")
    redes = "&nbsp;&nbsp;".join([_icone_rede(link_site, "site", f"Site de {EMPRESA['nome']}", 22)] +
                                [_icone_rede(u, n, f"{n} de {EMPRESA['nome']}", 22) for n, u in REDES])
    links = [a(PREFERENCIAS_TXT, preferencias or (PREFERENCIAS_MKT if marketing else PREFERENCIAS))]
    if marketing:
        links.append(a(DESCADASTRO_TXT, descadastro or DESCADASTRO_MKT))
    if EMPRESA["politica_privacidade_url"]:
        links.append(a("Política de privacidade", EMPRESA["politica_privacidade_url"]))
    if EMPRESA["aviso_optout_url"]:
        links.append(a(EMAIL.get("texto_optout") or "Não vender nem compartilhar meus dados", EMPRESA["aviso_optout_url"]))
    if EMPRESA["contato_privacidade"]:
        cp = EMPRESA["contato_privacidade"]
        links.append("Direitos sobre seus dados: " + (a(cp, cp if cp.startswith("http") else "mailto:" + cp)))
    aviso = AVISO_ANUNCIO if (marketing and AVISO_ANUNCIO) else ""
    def ln(t, mb=8):
        return T("p", t, tam=12, lh=1.6, cor=c1, mb=mb)
    corpo = colunas([f'<div style="padding-bottom:16px;">{logo_adaptavel(104)}</div>' + ln(ident, 0),
                     ln(contato) + (ln(aviso) if aviso else "") + ln(redes, 12) + ln(sep.join(links), 0)],
                    gap=32, larguras=["44%", "56%"], valign="top")
    html = (motivo_envio(motivo) + '<!-- RODAPÉ ÚNICO (igual em todo e-mail): identificação, endereço, contato, redes, preferências e cancelamento. Não remover. -->'
            f'<tr><td class="px bg" bgcolor="{W}" style="background-color:{W}; padding:0 40px 48px 40px;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td class="bd" style="border-top:1px solid {VC}; padding-top:28px;">{corpo}</td></tr></table></td></tr>')
    _verificar_legal(html, marketing, motivo)
    return html

# ---------------------------------------------------------------- montagem
REGISTRO = []

def _fonte_web():
    """Link de fonte web (Google Fonts) para a fonte do marca.json. Desligue com email.fonte_web = false (mais privado:
    o link faz o leitor consultar um servidor de terceiros); o e-mail cai na fonte do sistema."""
    if not FONTE_WEB:
        return ""
    fam = "&amp;family=".join(f"{quote(f).replace('%20', '+')}:wght@300;400;500;600;700" for f in dict.fromkeys([FONTE, FONTE_TITULO]))
    return f'<!--[if !mso]><!--><link href="https://fonts.googleapis.com/css2?family={fam}&amp;display=swap" rel="stylesheet"><!--<![endif]-->'

def _head(assunto, comentario):
    return f'''<!DOCTYPE html>
<html lang="{IDIOMA}" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="x-apple-disable-message-reformatting">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no, url=no">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>{assunto}</title>
<!--[if mso]>
<noscript><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
<style>body, table, td, p, a, h1, h2, h3, span, div {{ font-family: Arial, Helvetica, sans-serif !important; }}</style>
<![endif]-->
<!--
{comentario}
-->
{_fonte_web()}
<style>{CSS}</style>
</head>'''

def _finalidade(tipo):
    """Finalidade do remetente pelo tipo do modelo: marketing, financeiro (pedido, cobrança, fatura), sistema (alerta, acesso) ou contato."""
    t = tipo.lower()
    if "marketing" in t:
        return "marketing"
    if re.search(r"pedido|cobran|fatura|invoice|recibo|compra", t):
        return "financeiro"
    if re.search(r"alerta|acesso|senha|sistema|conta", t):
        return "sistema"
    return "contato"

def montar(nome, *, assunto, preheader, linhas, grupo, tipo, funil="", estrutura="", gatilhos="", descricao="",
           mapa="", variaveis="", largura=LARGURA, moldura=False, jsonld=None, jsonld_nota="", promocao=False):
    meta = [f"  MODELO DE E-MAIL · {EMPRESA['nome'].upper()} · {tipo}",
            "  Gerado pelo molde único (skill email-html, scripts/); a galeria (galeria.html) fica na mesma pasta dos modelos.",
            f"  REMETENTE SUGERIDO: {remetente(_finalidade(tipo))} (finalidade pelo tipo; ajuste em email.remetentes do marca.json)",
            "  Copy de EXEMPLO: troque o texto, mantenha a estrutura. Nenhum colchete [ASSIM] pode sobrar no envio.",
            "  Modo claro é o padrão; o escuro vem sozinho (prefers-color-scheme, [data-ogsc] e a inversão do Gmail)."]
    if funil:
        meta.append(f"  FUNIL: {funil}")
    if estrutura:
        meta.append(f"  ESTRUTURA: {estrutura}")
    if mapa:
        meta.append("  MAPA DA ESTRUTURA → BLOCO: " + mapa)
    if gatilhos:
        meta.append(f"  GATILHOS (lente de copy): {gatilhos}")
    if variaveis:
        meta.append(f"  SUBSTITUIR: {variaveis}")
    meta.append("  Assunto: " + assunto)
    meta.append("  Teste em Gmail, Outlook (desktop e web), Apple Mail e celular antes do disparo.")
    ld = ""
    if jsonld is None:   # schema padrão pelo componente principal
        jsonld, nota_auto = ld_padrao("\n".join(linhas), tipo)
        jsonld_nota = jsonld_nota or nota_auto
        if jsonld and "marketing" in tipo:
            promocao = False   # o PromotionCard já está ativo; o bloco comentado sairia duplicado
    if jsonld is not None:
        ld = (f'\n<!-- DADOS ESTRUTURADOS (Gmail): {jsonld_nota}\n     Os valores precisam BATER com o corpo. Só aparecem com remetente cadastrado no Google e DKIM ou SPF alinhado ao From:. -->\n'
              f'<script type="application/ld+json">\n{json.dumps(jsonld, ensure_ascii=False, indent=2).replace("&amp;", "&")}\n</script>\n')
    promo = ""
    if promocao:
        promo = ('\n<!-- OPCIONAL · ABA PROMOÇÕES DO GMAIL (só contas pessoais; sem registro). Para ativar: imagem real da campanha,\n'
                 '     troque as variáveis e tire as marcas de comentário. Ações do Gmail NÃO valem em e-mail promocional.\n'
                 '<script type="application/ld+json">\n{"@context": "http://schema.org/", "@type": "PromotionCard", "image": "[URL_IMAGEM_PROMOCAO]", "url": "[LINK_CTA]"}\n</script>\n-->')
    borda = f' border:1px solid {VC}; border-radius:20px; overflow:hidden; border-collapse:separate;' if moldura else ""
    cls = "container moldura bd" if moldura else "container"
    html = f'''{_head(assunto, chr(10).join(meta))}
<body id="body" class="bg" style="margin:0; padding:0; background-color:{W};">
{ld}{promo}
<div style="display:none; font-size:1px; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">{preheader}&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<div role="article" aria-roledescription="email" aria-label="{assunto}" lang="{IDIOMA}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" class="bg" bgcolor="{W}" style="background-color:{W};">
<tr><td class="externo" align="center" style="padding:{'32px 16px' if moldura else '0'};">
<!--[if mso]><table role="presentation" width="{largura}" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="{cls}" width="{largura}" cellpadding="0" cellspacing="0" border="0" style="width:100%; max-width:{largura}px;{borda}">
{chr(10).join(linhas)}
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</div>
</body>
</html>
'''
    DESTINO.mkdir(parents=True, exist_ok=True)
    (DESTINO / nome).write_text(html, encoding="utf-8")
    REGISTRO.append({"arquivo": nome, "grupo": grupo, "tipo": tipo, "assunto": assunto, "preheader": preheader, "funil": funil,
                     "estrutura": estrutura, "gatilhos": gatilhos, "descricao": descricao, "bytes": len(html.encode())})
    print("✎", nome, len(html.encode()), "bytes")

def numeros(itens, cor=V):
    """Prova estrutural em números grandes: [(numero, legenda), ...]."""
    cels = [T("p", n, tam=44, peso=700, lh=1, cor=cor, mb=8, extra="letter-spacing:-1px;") + T("p", leg, tam=14, lh=1.4, mb=0) for n, leg in itens]
    return colunas(cels, gap=16)

def item_conteudo(glifo, cor, tema, tipo_, titulo, resumo, href, acao="Ler", tema_borda=False):
    corpo = (f'<p style="margin:0 0 8px 0;">{pilula_tema(tema, cor)}</p>' + rotulo(tipo_, cor=VE, mb=4) +
             h3(titulo, mb=6) + T("p", resumo, tam=15, lh=1.55, mb=10) + seta(acao, href))
    return linha_icone(icone(glifo, cor, tema=True), corpo)

# ---------------------------------------------------------------- ilustrações opcionais
# Uma ilustração por e-mail, do mesmo sistema visual, escolhida pelo tipo de mensagem (alerta, conversa, segurança,
# comemoração…). Vem de `email.ilustracoes` do marca.json: {"padrao": {"alerta": {"url": ..., "alt": ...}, ...},
# "<persona>": {...}}. PNG com fundo transparente (o Outlook não mostra WebP). Sem ilustração configurada, o e-mail
# simplesmente abre sem imagem: ela nunca carrega informação (alt descritivo e tudo o que importa em texto).
TIPOS_ILUSTRACAO = ("alerta", "servidor", "noticia", "lead", "brinde", "escudo", "megafone", "resumo", "resolvido", "acesso",
                    "cupom", "envelope", "chave", "dados", "progresso", "conversa", "estrela", "certificado", "automacao", "conexao")
ILUSTRACOES = EMAIL.get("ilustracoes") if isinstance(EMAIL.get("ilustracoes"), dict) else {}
PERSONA = None   # None = grupo "padrao"; um nome = grupo próprio (ex.: mascote de um sistema, de uma equipe)


class persona:
    """with M.persona("financeiro"): ... — troca o conjunto de ilustrações dos e-mails gerados dentro do bloco."""
    def __init__(self, nome): self.nome = nome
    def __enter__(self):
        global PERSONA
        self.antes, PERSONA = PERSONA, self.nome
    def __exit__(self, *a):
        global PERSONA
        PERSONA = self.antes


def figura(nome):
    """(url, alt) da ilustração do tipo, do grupo da persona atual e, na falta, do grupo "padrao". Sem ilustração: (None, None)."""
    for grupo in (PERSONA, "padrao"):
        item = (ILUSTRACOES.get(grupo) or {}).get(nome) if grupo else None
        if isinstance(item, dict) and item.get("url"):
            return _url_ativo(item["url"]), item.get("alt") or ""
    return None, None


def ilustracao(nome, alt, tam=104, mb=20):
    """Ilustração do tipo solta sobre o fundo do e-mail: PNG transparente, sem cartão (vale no claro e no escuro).
    Sem ilustração configurada devolve "" e a peça segue só com texto."""
    src, alt_cfg = figura(nome)
    if not src:
        return ""
    alt = alt_cfg or alt
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate; margin:0 0 {mb}px 0;"><tr>'
            f'<td width="{tam}" style="width:{tam}px; line-height:0; font-size:0;">'
            f'<img src="{src}" width="{tam}" height="{tam}" alt="{alt}" style="display:block; width:{tam}px; height:{tam}px; border:0;"></td></tr></table>')


# ---------------------------------------------------------------- layout em colunas (900 px)
# Regra: o e-mail fica mais curto reorganizando, nunca cortando conteúdo. Ilustração ao lado do título, botão ao lado
# do plano B, dados em grade, passos ao lado da ação. Tudo empilha no celular (.stack, abaixo de 640 px).

def heroi(img, alt, rotulo_, titulo, href, corpo="", tam_img=144, tam_titulo=30, cor_rotulo=V, rotulo_html=None, ilus_html=None):
    """Abertura em duas colunas: ilustração (opcional) à esquerda; rótulo, título com link (UTM já aplicada pelo chamador)
    e texto à direita. href é obrigatório: todo título leva ao destino do e-mail."""
    if not href:
        raise ValueError("heroi(): o título precisa de link (href)")
    esq = ilus_html if ilus_html is not None else (ilustracao(img, alt, tam=tam_img, mb=0) if img else "")
    dir_ = (rotulo_html if rotulo_html is not None else rotulo(rotulo_, cor=cor_rotulo)) + h1(titulo, tam=tam_titulo, mb=14, href=href) + corpo
    if not esq:
        return dir_
    larg = tam_img + 16 + 28
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td class="stack heroi-img" valign="middle" width="{larg}" style="width:{larg}px; padding-right:28px;">{esq}</td>'
            f'<td class="stack" valign="middle">{dir_}</td></tr></table>')


def acao(botao_html, lado="", larg_botao=None):
    """Botão no centro do contêiner e, embaixo dele, o plano B do link ou a nota."""
    if not lado:
        return botao_html
    return botao_html + '<div style="height:20px; line-height:20px; font-size:1px;">&nbsp;</div>' + lado


def grade(itens, por_linha=3, cartao_=True):
    """Dados curtos em grade (rótulo pequeno em cima, valor embaixo), por_linha colunas. itens: [(rotulo, valor), ...]."""
    linhas = []
    for i in range(0, len(itens), por_linha):
        grupo = itens[i:i + por_linha]
        cels = [T("p", k, tam=11, peso=600, lh=1.4, cor=VE, mb=4, extra="letter-spacing:1.5px; text-transform:uppercase;")
                + T("p", v, tam=15, peso=600, lh=1.4, mb=0) for k, v in grupo]
        cels += [""] * (por_linha - len(grupo))
        linhas.append(colunas(cels, gap=20, larguras=[f"{100 // por_linha}%"] * por_linha))
    corpo = f'<div style="height:14px; line-height:14px; font-size:1px;">&nbsp;</div>'.join(linhas)
    return cartao(corpo, pad="18px 24px") if cartao_ else corpo


def assinatura_agente(avatar_url, nome, papel):
    """Autoria de um texto escrito por um agente de IA: avatar (se houver) + nome + o que ele fez. Transparência sobre o uso de IA."""
    av = (f'<td valign="middle" style="width:44px; padding-right:12px;"><img src="{avatar_url}" width="44" height="44" alt="Avatar do agente {nome}" '
          f'style="display:block; width:44px; height:44px; border:0;"></td>') if avatar_url else ""
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>{av}'
            f'<td valign="middle">{T("p", forte("Escrito pelo agente " + nome), tam=14, lh=1.35, mb=2)}'
            f'{T("p", papel, tam=13, lh=1.4, cor=VE, mb=0)}</td></tr></table>')


# ---------------------------------------------------------------- Markdown → HTML de e-mail
# Texto livre (resumo de IA, nota de lead, mensagem de script) chega em Markdown. Nunca vai cru para o e-mail:
# título, negrito, itálico, link, lista, citação, tabela e código viram componentes do molde. EXCEÇÃO: bloco cercado
# por ``` é exemplo real (de Markdown ou de código) e sai literal numa caixa de código, sem conversão.
import html as _html

_FENCE = re.compile(r"^```[ \t]*([\w+-]*)[ \t]*\n(.*?)\n?```[ \t]*$", re.S | re.M)
_OL = re.compile(r"^(\s*)(\d{1,3})[.)]\s+(.*)$")
_UL = re.compile(r"^(\s*)[-*+•]\s+(.*)$")
_TAB_SEP = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def _md_inline(t, cor=K):
    """Escapa o HTML e aplica o Markdown de linha. Código em linha é protegido antes do resto."""
    guard = []
    def keep(h):
        guard.append(h)
        return f"\x00{len(guard) - 1}\x00"
    t = re.sub(r"`([^`\n]+)`", lambda m: keep(
        f'<code class="md-ic" style="font-family:Menlo,Consolas,\'Courier New\',monospace; font-size:0.9em; background-color:{VT}; '
        f'color:{VE}; border-radius:6px; padding:1px 6px;">{_html.escape(m.group(1), quote=False)}</code>'), t)
    t = _html.escape(t, quote=False)
    def a(m):
        rot, href = m.group(1), _html.unescape(m.group(2)).strip()
        if not re.match(r"^(https?://|mailto:)", href):
            return m.group(0)
        return keep(link(rot, _html.escape(href, quote=True), cor=VE if cor == K else cor))
    t = re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", a, t)
    t = re.sub(r"(?<![\"'=>\w])(https?://[^\s<]+[^\s<.,;:!?)\]])", lambda m: keep(link(
        _html.unescape(m.group(1)).split("://", 1)[1][:48] + ("…" if len(m.group(1).split("://", 1)[1]) > 48 else ""),
        m.group(1), cor=VE if cor == K else cor)), t)
    t = re.sub(r"(\*\*|__)(?=\S)(.+?)(?<=\S)\1", lambda m: forte(m.group(2)), t)
    t = re.sub(r"(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"(?<![\w_])_(?=\S)([^_\n]+?)(?<=\S)_(?![\w_])", r"<em>\1</em>", t)
    t = re.sub(r"~~(?=\S)(.+?)(?<=\S)~~", r"<s>\1</s>", t)
    return re.sub(r"\x00(\d+)\x00", lambda m: guard[int(m.group(1))], t)


def _md_codigo(lang, corpo):
    rot = {"md": "Exemplo em Markdown", "markdown": "Exemplo em Markdown", "": "Exemplo"}.get(lang.lower(), lang)
    return (rotulo(rot, cor=VE, mb=8) +
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate; margin:0 0 20px 0;"><tr>'
            f'<td class="md-code" bgcolor="{VT}" style="background-color:{VT}; border:1px solid {VC}; border-radius:12px; padding:14px 16px;">'
            f'<span style="display:block; font-family:Menlo,Consolas,\'Courier New\',monospace; font-size:13px; line-height:1.55; color:{K}; '
            f'white-space:pre-wrap; word-break:break-word; overflow-wrap:anywhere;">{_html.escape(corpo, quote=False)}</span></td></tr></table>')


def _md_lista(itens, ordenada, cor):
    linhas = []
    for i, (nivel, texto) in enumerate(itens, 1):
        marca = (f'<span style="{st(CORPO - 1, "selo", 1.5, V)}">{i}.</span>' if ordenada else
                 f'<span style="display:inline-block; width:7px; height:7px; border-radius:50%; background-color:{V}; margin-top:{round(CORPO * 0.62)}px;"></span>')
        recuo = 22 * nivel
        # uma tabela por item: o recuo do subitem não alarga a coluna do marcador dos outros
        linhas.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                      f'<td valign="top" width="1%" style="width:1%; white-space:nowrap; padding:0 12px 10px {recuo}px; line-height:0;">{marca}</td>'
                      f'<td valign="top" style="padding:0 0 10px 0;">{T("p", _md_inline(texto, cor), cor=cor, mb=0)}</td></tr></table>')
    return f'<div style="margin:0 0 10px 0;">{"".join(linhas)}</div>'


def _md_tabela(linhas, cor):
    def cel(t):
        return [c.strip() for c in t.strip().strip("|").split("|")]
    cab, corpo = cel(linhas[0]), [cel(l) for l in linhas[2:]]
    th = "".join(f'<th align="left" class="tx bd" style="border-bottom:2px solid {V}; padding:10px 12px; {st(CORPO - 3, 600, 1.35, cor)}">{_md_inline(c, cor)}</th>' for c in cab)
    trs = "".join("<tr>" + "".join(f'<td class="tx bd" valign="top" style="border-bottom:1px solid {VC}; padding:10px 12px; {st(CORPO - 2, 400, 1.45, cor)}">{_md_inline(c, cor)}</td>'
                                    for c in (r + [""] * (len(cab) - len(r)))[:len(cab)]) + "</tr>" for r in corpo)
    return (f'<table role="presentation" class="md-tab" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse; margin:0 0 20px 0;">'
            f'<tr>{th}</tr>{trs}</table>')


def md(texto, cor=K):
    """Markdown → HTML do molde. cor=W para texto sobre fundo escuro."""
    if not texto:
        return ""
    texto = str(texto).replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    blocos, fences = [], []
    def guarda(m):
        fences.append((m.group(1), m.group(2)))
        return f"\n\x01{len(fences) - 1}\x01\n"
    texto = _FENCE.sub(guarda, texto)
    linhas = texto.split("\n")
    i, par = 0, []
    def fecha_par():
        if par:
            blocos.append(T("p", "<br>".join(_md_inline(x.strip(), cor) for x in par), cor=cor, mb=16))
            par.clear()
    while i < len(linhas):
        ln = linhas[i]
        m = re.match(r"^\x01(\d+)\x01$", ln.strip())
        if m:
            fecha_par(); blocos.append(_md_codigo(*fences[int(m.group(1))])); i += 1; continue
        if not ln.strip():
            fecha_par(); i += 1; continue
        h = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", ln)
        if h:
            fecha_par()
            n, t = len(h.group(1)), _md_inline(h.group(2), cor)
            blocos.append(h2(t, cor=cor, tam=CORPO + 5, mb=10) if n <= 1 else h3(t, cor=cor, tam=CORPO + 2 if n == 2 else CORPO, mb=8))
            i += 1; continue
        if re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", ln):
            fecha_par()
            blocos.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 24px 0;"><tr>'
                          f'<td class="bd" style="border-top:1px solid {VC}; font-size:1px; line-height:1px;">&nbsp;</td></tr></table>')
            i += 1; continue
        if "|" in ln and i + 1 < len(linhas) and _TAB_SEP.match(linhas[i + 1]):
            fecha_par()
            j = i + 2
            while j < len(linhas) and "|" in linhas[j] and linhas[j].strip():
                j += 1
            blocos.append(_md_tabela(linhas[i:j], cor)); i = j; continue
        if ln.lstrip().startswith(">"):
            fecha_par()
            q = []
            while i < len(linhas) and linhas[i].lstrip().startswith(">"):
                q.append(re.sub(r"^\s*>\s?", "", linhas[i])); i += 1
            dentro = md("\n".join(q), cor=cor if cor != K else VE)
            blocos.append(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 16px 0;"><tr>'
                          f'<td style="border-left:3px solid {V}; padding:2px 0 2px 18px;">{dentro}</td></tr></table>')
            continue
        if _UL.match(ln) or _OL.match(ln):
            fecha_par()
            ordenada = bool(_OL.match(ln))
            itens = []
            while i < len(linhas):
                mu, mo = _UL.match(linhas[i]), _OL.match(linhas[i])
                mm = mo if ordenada else mu
                if mm:
                    nivel = min(2, len(mm.group(1).replace("\t", "  ")) // 2)
                    itens.append([nivel, mm.group(3) if ordenada else mm.group(2)])
                elif (mu or mo) and (mu or mo).group(1):   # lista do outro tipo, só se aninhada (recuada)
                    m2 = mu or mo
                    itens.append([max(1, len(m2.group(1)) // 2), m2.group(m2.lastindex)])
                elif linhas[i].strip() and linhas[i].startswith((" ", "\t")) and itens:
                    itens[-1][1] += " " + linhas[i].strip()   # continuação do item
                else:
                    break
                i += 1
            blocos.append(_md_lista(itens, ordenada, cor)); continue
        par.append(ln); i += 1
    fecha_par()
    return "".join(blocos)


def md_texto(texto):
    """Versão em texto puro (parte text/plain): sem marcação, links como 'texto (url)'. Blocos ``` ficam como estão."""
    if not texto:
        return ""
    partes = re.split(r"(```.*?```)", str(texto), flags=re.S)
    out = []
    for p_ in partes:
        if p_.startswith("```"):
            out.append(p_); continue
        p_ = re.sub(r"\[([^\]\n]+)\]\(([^)\s]+)\)", r"\1 (\2)", p_)
        p_ = re.sub(r"(\*\*|__)(.+?)\1", r"\2", p_)
        p_ = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"\1", p_)
        p_ = re.sub(r"`([^`\n]+)`", r"\1", p_)
        p_ = re.sub(r"^#{1,6}\s+", "", p_, flags=re.M)
        p_ = re.sub(r"^\s*[*+•]\s+", "- ", p_, flags=re.M)
        out.append(p_)
    return "".join(out).strip()



# ---------------------------------------------------------------- dados estruturados por componente
# Regra: todo e-mail leva o schema do seu componente principal, em JSON-LD, com valores que BATEM com o corpo.
#   botão para abrir algo (acesso, conversa, painel, alerta) → EmailMessage + ViewAction   (ld_ver)
#   cupom / código de desconto ("copiar código")              → DiscountOffer + PromotionCard (ld_oferta)
#   invoice / cobrança                                        → Invoice                      (ld_fatura)
#   evento presencial                                         → EventReservation             (ld_evento)
#   evento on-line                                            → .ics anexo (o Gmail não mostra cartão de evento sem endereço)
#   código de uso único (OTP)                                 → sem schema: o Gmail oferece "Copiar código" sozinho quando o
#                                                               código está no assunto e num bloco próprio (codigo_copiar)
# Ações e cartões só aparecem com remetente cadastrado no Google (schema.whitelisting+sample@gmail.com) e SPF/DKIM
# alinhados; a aba Promoções (PromotionCard/DiscountOffer) não pede cadastro. Valores com variável de modelo só onde a
# linguagem não escapa o conteúdo do <script> (Liquid, FreeMarker, Python, PHP, TS); em Go e ERB, URL fixa do produto.
ORG = {"@type": "Organization", "name": EMPRESA["nome"], "url": SITE + "/", **({"logo": LOGO_CLARO} if LOGO_CLARO else {})}


def ld_ver(url_, nome, descricao=""):
    """Botão principal que abre uma página: EmailMessage com ViewAction (Gmail: botão ao lado do assunto)."""
    d = {"@context": "http://schema.org", "@type": "EmailMessage", "publisher": ORG,
         "potentialAction": {"@type": "ViewAction", "url": url_, "name": nome}}
    if descricao:
        d["description"] = descricao
    return d


def ld_oferta(codigo_, descricao, url_, imagem, inicio="", fim=""):
    """Cupom: DiscountOffer (chip do código, com cópia, na aba Promoções) + PromotionCard."""
    oferta = {"@context": "http://schema.org/", "@type": "DiscountOffer", "description": descricao, "discountCode": codigo_}
    if inicio:
        oferta["availabilityStarts"] = inicio
    if fim:
        oferta["availabilityEnds"] = fim
    return [{"@context": "http://schema.org/", **ORG}, oferta,
            {"@context": "http://schema.org/", "@type": "PromotionCard", "image": imagem, "url": url_}]


def ld_fatura(*, numero, valor, moeda, vencimento, url_, situacao="PaymentDue", cliente_=""):
    """Invoice (Gmail: cartão de conta a pagar). situacao: PaymentDue, PaymentComplete, PaymentPastDue."""
    d = {"@context": "http://schema.org", "@type": "Invoice", "accountId": numero, "provider": ORG,
         "paymentDueDate": vencimento, "paymentStatus": "http://schema.org/" + situacao,
         "totalPaymentDue": {"@type": "PriceSpecification", "price": valor, "priceCurrency": moeda}, "url": url_,
         "potentialAction": {"@type": "ViewAction", "url": url_, "name": "Ver invoice"}}
    if cliente_:
        d["customer"] = {"@type": "Person", "name": cliente_}
    return d


def ld_evento(*, nome, inicio, fim, local, endereco, cidade, uf, cep, pessoa, reserva, url_):
    """EventReservation (só presencial: o Gmail exige endereço físico). Evento on-line: anexar .ics, sem este schema."""
    return {"@context": "http://schema.org", "@type": "EventReservation", "reservationNumber": reserva,
            "reservationStatus": "http://schema.org/Confirmed", "underName": {"@type": "Person", "name": pessoa},
            "reservationFor": {"@type": "Event", "name": nome, "startDate": inicio, "endDate": fim, "organizer": ORG,
                               "location": {"@type": "Place", "name": local, "address": {"@type": "PostalAddress",
                                            "streetAddress": endereco, "addressLocality": cidade, "addressRegion": uf,
                                            "postalCode": cep, "addressCountry": PAIS_ISO}}},
            "potentialAction": {"@type": "ViewAction", "url": url_, "name": "Ver inscrição"}}


def ld_padrao(html, tipo):
    """Schema do componente principal quando o modelo não declarou outro: primeiro botão do e-mail → transacional:
    EmailMessage + ViewAction; marketing: PromotionCard (aba Promoções), mais DiscountOffer quando há cupom."""
    m = re.search(r'<a class="btn-a[^"]*" href="([^"]+)"[^>]*>(.*?)</a>', html)
    if not m:
        return None, ""
    href, nome = m.group(1), re.sub(r"<[^>]+>|&[a-z#0-9]+;", "", m.group(2)).strip()
    if "marketing" in tipo:
        cartao_ = {"@context": "http://schema.org/", "@type": "PromotionCard", "image": "[URL_IMAGEM_PROMOCAO]", "url": href}
        if "[CUPOM]" in html:
            oferta = {"@context": "http://schema.org/", "@type": "DiscountOffer", "description": "[DESCRICAO_DO_DESCONTO]",
                      "discountCode": "[CUPOM]", "availabilityEnds": "[VALIDADE_ISO]"}
            return [{"@context": "http://schema.org/", **ORG}, oferta, cartao_], ("PromotionCard + DiscountOffer (aba Promoções do Gmail, "
                    "sem cadastro; o código aparece com botão de copiar). Troque a imagem, a descrição e a validade em ISO 8601.")
        return [{"@context": "http://schema.org/", **ORG}, cartao_], "PromotionCard (aba Promoções do Gmail, sem cadastro): troque a imagem real da campanha."
    return ld_ver(href, nome), "EmailMessage + ViewAction com o destino e o rótulo do botão principal."


def ld_script(dados_):
    """Bloco <script type="application/ld+json"> pronto para o corpo do e-mail."""
    if not dados_:
        return ""
    # Dentro de <script> entidade HTML não é decodificada: a UTM do com_utm() (&amp;) volta a ser & aqui.
    texto = json.dumps(dados_, ensure_ascii=False, separators=(",", ":")).replace("&amp;", "&").replace("</", "<\\/")
    return '<script type="application/ld+json">' + texto + "</script>\n"


def codigo_copiar(rot, valor, ajuda="Toque no código para selecionar e copiar."):
    """Código para copiar (cupom, OTP): bloco próprio, fonte grande, seleção do código inteiro num toque."""
    return (rotulo(rot, cor=VE, mb=8) +
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
            f'<td align="center" style="border:2px dashed {V}; border-radius:12px; padding:18px;">'
            f'<span class="tx" style="color:{K}; font-family:Menlo,Consolas,\'Courier New\',monospace; font-size:26px; font-weight:700; '
            f'letter-spacing:3px; -webkit-user-select:all; user-select:all;">{valor}</span></td></tr></table>'
            + T("p", ajuda, tam=12, lh=1.5, cor=VE, mb=0, extra="padding-top:8px; text-align:center;"))

# ---------------------------------------------------------------- página como texto
def pagina(assunto, preheader, linhas, comentario="", moldura=True, largura=LARGURA, jsonld=None, jsonld_bruto=""):
    """Documento completo como string, para sistemas que enviam e-mail (avisos, área de login, CMS). Mesmo esqueleto do montar()."""
    borda = f' border:1px solid {VC}; border-radius:20px; overflow:hidden; border-collapse:separate;' if moldura else ""
    cls = "container moldura bd" if moldura else "container"
    return f'''{_head(assunto, comentario or f"  E-MAIL · {EMPRESA['nome'].upper()} · gerado pelo molde único (skill email-html, scripts/molde.py).")}
<body id="body" class="bg" style="margin:0; padding:0; background-color:{W};">
{jsonld_bruto or ld_script(jsonld)}<div style="display:none; font-size:1px; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden; mso-hide:all;">{preheader}&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<div role="article" aria-roledescription="email" aria-label="{assunto}" lang="{IDIOMA}">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" class="bg" bgcolor="{W}" style="background-color:{W};">
<tr><td class="externo" align="center" style="padding:{'24px 12px' if moldura else '0'};">
<!--[if mso]><table role="presentation" width="{largura}" align="center" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="{cls}" width="{largura}" cellpadding="0" cellspacing="0" border="0" style="width:100%; max-width:{largura}px;{borda}">
{chr(10).join(linhas)}
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table></div></body></html>
'''


def link_copiavel(href, rotulo_="Se o botão não abrir, copie e cole este endereço no navegador:"):
    """Plano B do botão: o endereço inteiro, quebrável, numa caixa discreta."""
    return (T("p", rotulo_, tam=13, lh=1.5, cor=VE, mb=8) +
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
            f'<td class="md-code" bgcolor="{VT}" style="background-color:{VT}; border:1px solid {VC}; border-radius:12px; padding:12px 14px;">'
            f'<a href="{href}" target="_blank" class="vk" style="font-family:Menlo,Consolas,\'Courier New\',monospace; font-size:12px; line-height:1.5; color:{VE}; '
            f'word-break:break-all; overflow-wrap:anywhere; text-decoration:underline;">{href}</a></td></tr></table>')


def cliente(assunto, preheader, *, imagem, alt, rotulo_, titulo, corpo, botao=None, plano_b=None, depois="", nota="", motivo="",
            campanha="perene-acesso", assinar=False, comentario="", titulo_href=None, sep_utm=None, utm=True,
            jsonld=None, jsonld_bruto=""):
    """Moldura dos e-mails para clientes e alunos (transacional), 900 px em colunas: topo com o logo oficial; abertura
    com ilustração ao lado do rótulo, título (com link + UTM) e texto; botão no centro e o plano B embaixo; conteúdo depois do
    botão no centro e a nota abaixo; assinatura; rodapé único (identificação, contato e preferências de comunicação).
    titulo_href: destino do título (padrão: o do botão, senão o site), sempre com UTM. sep_utm: '?' ou '&amp;' quando
    o link é uma variável de modelo cuja consulta não se vê. utm=False: quem preenche o marcador já põe a UTM (PHP)."""
    U = (lambda h, c: com_utm(h, campanha, c, sep=sep_utm)) if utm else (lambda h, c: h)
    destino = U(titulo_href or (botao[1] if botao else url("/", "transacional", campanha, "titulo")), "titulo")
    linhas = [topo("claro"), espaco(32), secao(heroi(imagem, alt, rotulo_, titulo, destino, corpo), pad="0 40px 8px 40px")]
    if botao:
        bt = botao_(botao[0], U(botao[1], "botao"))
        lado = link_copiavel(plano_b) if plano_b else ""
        linhas.append(secao(acao(bt, lado), pad="16px 40px 24px 40px"))
    elif plano_b:
        linhas.append(secao(link_copiavel(plano_b), pad="0 40px 24px 40px"))
    nota_html = T("p", nota, tam=14, lh=1.55, cor=VE, mb=0) if nota else ""
    if depois and nota_html:
        linhas.append(secao(colunas([depois, nota_html], gap=32, larguras=["62%", "38%"]), pad="0 40px 24px 40px"))
    elif depois:
        linhas.append(secao(depois, pad="0 40px 16px 40px"))
    elif nota_html:
        linhas.append(secao(nota_html, pad="0 40px 24px 40px"))
    if assinar:
        linhas.append(secao(assinatura("Abraço,", link_site=url("/", "transacional", campanha, "assinatura")), pad="8px 40px 32px 40px"))
    linhas += [espaco(8), rodape(motivo or f"Você recebe este e-mail porque pediu este acesso em {EMPRESA['nome']}.", False,
                                 url("/", "transacional", campanha, "rodape-site"))]
    return pagina(assunto, preheader, linhas, comentario, jsonld=jsonld, jsonld_bruto=jsonld_bruto)


botao_ = botao
