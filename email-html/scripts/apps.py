#!/usr/bin/env python3
"""E-mails de sistemas a partir do molde único, com marcadores que cada sistema preenche. Gera:

  Acesso (login por link, confirmação, convite, troca de e-mail, código) · modelos no formato do Supabase Auth (GoTrue,
    variáveis Go: {{ .SiteURL }}, {{ .TokenHash }}, {{ .ConfirmationURL }}, {{ .Token }}, {{ .NewEmail }}) e o modelo
    do link de acesso com marcadores %%ANTES%% e %%FRAG%% (o link dividido no #), para quem envia o link por conta própria.
  CMS (WordPress ou similar) · moldura para e-mail de texto puro do sistema (senha, novo usuário, alertas) e as partes
    avulsas (parágrafo, lista, botão, link) em partes.json, para montar HTML fora do Python (PHP, TS).

Uso: APP_URL=https://app.exemplo.com APP_NOME="Área do cliente" python3 apps.py [--auth PASTA] [--cms PASTA] [--previa PASTA]
APP_URL é obrigatória para o modelo de acesso (endereço do app, sem padrão). Marcadores ficam sem escape: quem preenche escapa o valor."""
import argparse, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
import molde as M

APP_URL = os.environ.get("APP_URL", "").rstrip("/")
APP_NOME = os.environ.get("APP_NOME") or "sua conta"
IGNORE = "Não pediu este acesso? Ignore este e-mail: ninguém entra sem clicar no link."


def _acesso(link, titulo, rot, lead_, botao, nota=IGNORE, dados=None, img="acesso", alt="Ilustração de uma porta se abrindo com uma chave",
            sep=None, titulo_href=None):
    corpo = M.lead(lead_, mb=8)
    if dados:
        corpo += M.dados(dados)
    return dict(imagem=img, alt=alt, rotulo_=rot, titulo=titulo, corpo=corpo, botao=(botao, link) if link else None,
                sep_utm=sep, titulo_href=titulo_href,
                plano_b=link, nota=nota, motivo=f"Você recebe este e-mail porque alguém pediu acesso a {APP_NOME} em {M.EMPRESA['nome']} com este endereço.",
                campanha="perene-acesso",
                # Schema: EmailMessage + ViewAction com a URL fixa do app (o link com token fica só no botão).
                jsonld=M.ld_ver(M.com_utm(APP_URL + "/", "perene-acesso", "schema"), botao) if link else None)


def acesso():
    if not APP_URL:
        sys.exit("defina APP_URL (endereço do app, ex.: https://app.exemplo.com) para gerar os e-mails de acesso")
    out = {}
    app = "%%ANTES%%#%%FRAG%%"   # quem envia divide o link no #: a UTM entra antes do fragmento do token
    out["app"] = (f"Seu link de acesso a {APP_NOME}", "Um clique e você está dentro.", _acesso(
        app, "Seu link para entrar", "Acesso", "Use o botão abaixo para entrar. O link é de uso único e vale por 30 minutos.", "Entrar"))
    base = "{{ .SiteURL }}/auth/confirm#token_hash={{ .TokenHash }}&amp;type="
    out["magic_link"] = out["app"][0:2] + (_acesso(base + "magiclink", "Seu link para entrar", "Acesso",
        "Use o botão abaixo para entrar. O link é de uso único e vale por 30 minutos.", "Entrar"),)
    out["confirmation"] = (f"Confirme seu acesso a {APP_NOME}", "Falta só confirmar seu e-mail.", _acesso(
        base + "signup", "Confirme seu acesso", "Primeiro acesso", f"Falta só confirmar seu e-mail para entrar em {APP_NOME}. O link vale por 30 minutos.", "Confirmar e entrar"))
    out["invite"] = (f"Você foi convidado para {APP_NOME}", "Seu acesso está liberado.", _acesso(
        "{{ .ConfirmationURL }}", "Seu acesso está liberado", "Convite", f"Seu e-mail foi liberado em {APP_NOME}. Use o botão para aceitar o convite e entrar.", "Aceitar convite",
        nota="Não esperava este convite? Ignore este e-mail.", img="envelope", alt="Ilustração de um envelope aberto", sep="&amp;"))
    out["recovery"] = (f"Seu link de acesso a {APP_NOME}", "Um clique e você está dentro.", _acesso(
        "{{ .ConfirmationURL }}", "Seu link para entrar", "Acesso", "Use o botão abaixo para entrar de novo. O link é de uso único e vale por 30 minutos.", "Entrar", sep="&amp;"))
    out["email_change"] = (f"Confirme a troca de e-mail em {APP_NOME}", "Nada muda sem a sua confirmação.", _acesso(
        "{{ .ConfirmationURL }}", "Confirme a troca de e-mail", "Sua conta", f"Pediram para trocar o e-mail da sua conta em {APP_NOME}. Confirme para concluir a mudança.", "Confirmar troca",
        nota="Não pediu a troca? Ignore este e-mail: nada muda sem a sua confirmação.", dados=[("E-mail novo", "{{ .NewEmail }}")],
        img="escudo", alt="Ilustração de um escudo com cadeado", sep="&amp;"))
    d = _acesso(None, "Seu código de confirmação", "Confirmação", f"Use o código abaixo para confirmar a operação em {APP_NOME}. Ele vale por poucos minutos.", "",
                nota="Não pediu o código? Ignore este e-mail.", img="escudo", alt="Ilustração de um escudo com cadeado", titulo_href="{{ .SiteURL }}/")
    d["corpo"] += M.codigo_copiar("Código", "{{ .Token }}")
    out["reauthentication"] = (f"Seu código de confirmação de {APP_NOME}", "Use o código para confirmar a operação.", d)
    return {k: (a, M.cliente(a, pre, comentario="  E-MAIL DE ACESSO · gerado por apps.py (skill email-html). Não editar à mão.", **kw))
            for k, (a, pre, kw) in out.items()}


def partes():
    """Peças avulsas do molde para quem monta HTML fora do Python (PHP): parágrafo, lista, item e link.
    Marcadores {{TEXTO}}, {{N}}, {{ITENS}}, {{HREF}}; quem preenche escapa o valor."""
    import re
    ol = M.md("1. @@T@@")
    ul = M.md("- @@T@@")
    item = lambda h: re.search(r"<table.*</table>", h, re.S).group(0)
    caixa = re.match(r"(<div[^>]*>)", ol).group(1)
    return {
        "p": M.p("@@T@@").replace("@@T@@", "{{TEXTO}}"),
        "titulo": M.p(M.forte("@@T@@"), mb=12).replace("@@T@@", "{{TEXTO}}"),
        "lista": caixa + "{{ITENS}}</div>",
        "item_ol": item(ol).replace(">1.<", ">{{N}}.<").replace("@@T@@", "{{TEXTO}}"),
        "item_ul": item(ul).replace("@@T@@", "{{TEXTO}}"),
        "botao": M.botao("@@T@@", "@@H@@").replace("@@T@@", "{{TEXTO}}").replace("@@H@@", "{{HREF}}"),
        "codigo": M.codigo("@@R@@", "@@T@@").replace("@@R@@", "{{ROTULO}}").replace("@@T@@", "{{TEXTO}}"),
        "figuras": {n: dict(zip(("src", "alt"), M.figura(n))) for n in M.TIPOS_ILUSTRACAO if M.figura(n)[0]},
        "link": M.link("@@T@@", "@@H@@").replace("@@T@@", "{{TEXTO}}").replace("@@H@@", "{{HREF}}"),
    }


def moldura_wp():
    """E-mail de texto puro do WordPress (redefinir senha, novo usuário, alertas de plugins) vestido com a marca.
    {{CORPO}} recebe o texto já convertido em HTML (parágrafos, listas e links) pelo add-on smtp-dominio."""
    linhas = [M.topo("claro", direita="{{SITE}}"), M.espaco(28),
              M.secao(M.heroi("{{IMAGEM}}", "{{IMAGEM_ALT}}", "{{ROTULO}}", "{{TITULO}}", "{{TITULO_HREF}}", "{{CORPO}}", tam_titulo=26),
                      pad="0 40px 16px 40px"),
              M.espaco(8), M.rodape("{{MOTIVO}}", False, M.url("/", "transacional", "perene-sistema", "rodape-site"))]
    return M.pagina("{{TITULO}}", "{{PREHEADER}}", linhas,
                    "  E-MAIL DO WORDPRESS · moldura da marca para e-mails de texto puro · gerado por apps.py (molde único). Não editar à mão.",
                    jsonld_bruto="{{LD_JSON}}")   # schema montado por a função do seu plugin de envio


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--auth", default="", help="pasta onde gravar os modelos de acesso (um .html e um .subject por tipo)")
    ap.add_argument("--cms", default="", help="pasta onde gravar a moldura do CMS e partes.json")
    ap.add_argument("--previa", default="", help="pasta de prévia com os marcadores trocados por exemplos")
    a = ap.parse_args()
    if not (a.auth or a.cms or a.previa):
        ap.print_help(); return
    ac = acesso() if (a.auth or a.previa) else {}
    if a.auth:
        base = Path(a.auth); base.mkdir(parents=True, exist_ok=True)
        for k, (assunto, html) in ac.items():
            (base / f"{k}.html").write_text(html, encoding="utf-8")
            (base / f"{k}.subject").write_text(assunto + "\n", encoding="utf-8")
            print("acesso", k, len(html.encode()), "bytes")
    if a.cms:
        w = Path(a.cms); w.mkdir(parents=True, exist_ok=True)
        (w / "moldura.html").write_text(moldura_wp(), encoding="utf-8")
        (w / "partes.json").write_text(json.dumps(partes(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("cms moldura e partes.json gravados em", w)
    if a.previa:
        p = Path(a.previa); p.mkdir(parents=True, exist_ok=True)
        for k, (assunto, html) in ac.items():
            (p / f"acesso-{k}.html").write_text(html.replace("%%ANTES%%", APP_URL + "/auth/confirm").replace("%%FRAG%%", "token_hash=exemplo&amp;type=magiclink"), encoding="utf-8")
        (p / "cms-moldura.html").write_text(moldura_wp(), encoding="utf-8")


if __name__ == "__main__":
    main()
