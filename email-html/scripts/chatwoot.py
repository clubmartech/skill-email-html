"""E-mails do Chatwoot (atendimento) gerados pelo molde único.

Três partes, porque o Chatwoot monta e-mail de três jeitos:
  1. layout `base` e avisos da equipe (Liquid): ficam na tabela `email_templates` (instalação, pt_BR e en);
  2. e-mails de conta (Devise: senha, senha trocada, confirmação e convite) e
  3. respostas ao cliente (continuidade da conversa por e-mail, transcrição): views ERB montadas por cima da imagem.

O texto das mensagens chega do Chatwoot já convertido de Markdown em HTML (render_message_content /
ChatwootMarkdownRenderer); o CSS do `base` dá a ele a tipografia do molde.

Uso: CHATWOOT_URL=https://atendimento.exemplo.com python3 chatwoot.py <pasta-de-saída>   → templates.json + views/**.html.erb
CHATWOOT_URL é obrigatória (endereço da sua instalação, sem padrão). Idioma dos textos: português; ajuste os textos para o seu idioma se precisar.
"""
import json
import os
import sys
from pathlib import Path

import molde as M

V, VC, VE, K, W = M.V, M.VC, M.VE, M.K, M.W
NOME = M.EMPRESA["nome"]
TABELA = '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;">'
CSS_EXTRA = f"""
 .cw-msg p, .cw-hist p {{ margin:0 0 10px 0 !important; }}
 .cw-msg p:last-child, .cw-hist p:last-child {{ margin-bottom:0 !important; }}
 .cw-msg ul, .cw-msg ol, .cw-hist ul, .cw-hist ol {{ margin:0 0 10px 0; padding-left:22px; }}
 .cw-msg li, .cw-hist li {{ margin:0 0 4px 0; }}
 .cw-msg code, .cw-hist code {{ font-family:Menlo, Consolas, 'Courier New', monospace; font-size:90%; background-color:{M.VT}; padding:1px 4px; border-radius:4px; }}
 .cw-msg pre, .cw-hist pre {{ white-space:pre-wrap; word-break:break-word; background-color:{M.VT}; padding:12px; border-radius:8px; }}
 .cw-msg blockquote, .cw-hist blockquote {{ margin:0 0 10px 0; padding-left:12px; border-left:3px solid {VC}; }}
 .cw-msg a, .cw-hist a {{ color:{VE}; font-weight:600; }}
 .cw-msg img, .cw-hist img {{ max-width:100%; height:auto; }}
"""


def _css(html):
    assert html.count("</style>") >= 1
    return html.replace("</style>", CSS_EXTRA + "</style>", 1)


def base():
    motivo = f"Você recebe este e-mail pelo atendimento de {NOME}."
    # Rodapé único (04/12/2026): "Defina suas preferências de comunicação" abre as notificações do Chatwoot quando ele
    # manda o endereço (e-mail para a equipe); sem ele, o padrão do molde.
    pref = ("{% if notification_settings_url != nil and notification_settings_url != '' %}{{ notification_settings_url }}"
            "{% else %}" + M.PREFERENCIAS + "{% endif %}")
    linhas = [M.topo("claro", direita="Atendimento"), M.espaco(28),
              M.secao(TABELA + "{{ content_for_layout }}</table>", pad="0 40px 16px 40px"),
              M.espaco(8), M.rodape(motivo, False, M.url("/", "transacional", "perene-atendimento", "rodape-site"), preferencias=pref)]
    html = M.pagina(f"Atendimento de {NOME}", "", linhas,
                    "  CHATWOOT · layout base dos e-mails do atendimento · gerado por chatwoot.py (molde único). Não editar à mão.")
    return _css(html)


def _linha(conteudo, pb=0):
    return f'<tr><td style="padding:0 0 {pb}px 0;">{conteudo}</td></tr>'


CAMPANHA = "perene-atendimento"
SEM_BOTAO = M.url("/", "transacional", CAMPANHA, "titulo")
CHATWOOT_URL = os.environ.get("CHATWOOT_URL", "").rstrip("/")
if not CHATWOOT_URL:
    sys.exit("defina CHATWOOT_URL (endereço da sua instalação do Chatwoot, ex.: https://atendimento.exemplo.com)")
LOGIN = CHATWOOT_URL + "/app/login"


def _ld(botao, utm):
    """Schema (04/12/2026): EmailMessage + ViewAction. No Liquid o action_url entra cru (o Liquid do Chatwoot não escapa);
    no ERB o Rails escaparia o & dentro do <script>, então vai a URL fixa do login do atendimento."""
    if not botao:
        return ""
    if utm is utm_liquid:
        return M.ld_script(M.ld_ver(utm_liquid(botao[1], "schema"), botao[0]))
    return M.ld_script(M.ld_ver(M.com_utm(LOGIN, CAMPANHA, "schema"), "Abrir o atendimento"))


def utm_liquid(href, conteudo):
    """action_url do Chatwoot (Liquid) é a rota da conversa, sem consulta: a UTM entra com ?."""
    return M.com_utm(href, CAMPANHA, conteudo, sep="?")


# ERB: o link do Devise pode ou não ter consulta (token, route_url); o Ruby decide o separador na hora.
UTM_ERB = ("<% com_utm = ->(u, c) { u.to_s + (u.to_s.include?('?') ? '&' : '?') + "
           "\"utm_source=email&utm_medium=transacional&utm_campaign=" + CAMPANHA + "&utm_content=#{c}\" } %>\n")


def bloco(img, rot, titulo, texto, botao=None, depois="", nota="", lado=None, href=None, utm=utm_liquid):
    """900 px em colunas (04/12/2026): ilustração ao lado do rótulo, do título (link + UTM) e do texto; botão com a nota
    (ou o plano B) ao lado; o histórico vem depois, na largura toda. Nada sai; só muda de lugar.
    utm: função (href, conteudo) → href com UTM; href: destino do título quando não há botão."""
    destino = utm(botao[1], "titulo") if botao else (href or SEM_BOTAO)
    c = _ld(botao, utm) + M.heroi(img, "", rot, titulo, destino, texto, tam_img=104, tam_titulo=26)
    nota_html = M.T("p", nota, tam=14, lh=1.55, cor=VE, mb=0) if nota else ""
    lado = nota_html if lado is None else lado + nota_html
    if botao:
        bt = M.botao(botao[0], utm(botao[1], "botao"))
        c += '<div style="height:16px; line-height:16px; font-size:1px;">&nbsp;</div>' + M.acao(bt, lado)
    elif lado:
        c += '<div style="height:12px; line-height:12px; font-size:1px;">&nbsp;</div>' + lado
    if depois:
        c += '<div style="height:24px; line-height:24px; font-size:1px;">&nbsp;</div>' + depois
    return _linha(c, 8)


def caixa_msg(conteudo):
    return (f'<div class="cw-msg tx" style="margin:0 0 20px 0; padding:4px 0 4px 16px; border-left:3px solid {V}; '
            f'{M.st(M.CORPO, 400, M.LH)} overflow-wrap:anywhere; word-break:break-word;">{conteudo}</div>')


HIST = ("{% if conversation.recent_messages.size > 0 %}"
        + M.T("p", "Mensagens anteriores", tam=11, peso=600, lh=1.4, cor=VE, mb=10, extra="letter-spacing:2px; text-transform:uppercase;")
        + "{% for chat_message in conversation.recent_messages %}"
        + f'<div class="cw-hist" style="margin:0 0 14px 0; padding:0 0 14px 0; border-bottom:1px solid {M.VLINHA};">'
        + M.T("p", "{% if chat_message.sender == user.available_name %}Você{% else %}{{ chat_message.sender | escape }}{% endif %}",
              tam=13, peso=600, lh=1.4, cor=VE, mb=4)
        + f'<div class="tx" style="{M.st(15, 400, 1.55)} overflow-wrap:anywhere; word-break:break-word;">'
        + "{% if chat_message.content %}{{ chat_message.content }}{% endif %}"
        + "{% for attachment in chat_message.attachments %}"
        + f'<p style="margin:6px 0 0 0;"><a href="{{{{ attachment }}}}" target="_blank" style="color:{VE}; font-weight:600;">Abrir anexo</a></p>'
        + "{% endfor %}</div></div>{% endfor %}{% endif %}")
ABRIR = ("Abrir a conversa", "{{ action_url }}")


def avisos_equipe():
    nome = '{% if user.available_name != blank and user.available_name != "" %}{{ user.available_name | escape }}, a{% else %}A{% endif %}' 
    caixa = "<strong>{{ inbox.name | escape }}</strong> · conversa #{{ conversation.display_id }}"
    sla = lambda tipo, img: bloco(img, "Prazo estourado", "A conversa #{{ conversation.display_id }} passou do prazo de " + tipo,
                                  M.p(f"{nome} conversa da caixa <strong>{{{{ inbox.name | escape }}}}</strong> passou do prazo da política "
                                      "<strong>{{ sla_policy.name | escape }}</strong>. Responda agora para a pessoa não ficar esperando."),
                                  ("Responder agora", "{{ action_url }}"))
    return {
        "conversation_creation": bloco("conversa", "Nova conversa", "{{ conversation.contact_name | escape }} começou uma conversa",
                                       M.p(f"{caixa}. Responda enquanto a pessoa ainda está por perto."), ABRIR, HIST),
        "conversation_assignment": bloco("conversa", "Atribuída a você", "Uma conversa agora é sua",
                                         M.p(f"{nome} conversa #{{{{ conversation.display_id }}}} da caixa <strong>{{{{ inbox.name | escape }}}}</strong> "
                                             "foi atribuída a você. Veja o que já foi dito antes de responder."), ABRIR, HIST),
        "conversation_mention": bloco("conversa", "Menção", "Mencionaram você numa conversa",
                                      M.p("<strong>{{ message.sender_display_name | escape }}</strong> escreveu:", mb=10)
                                      + caixa_msg("{{ message.text_content }}"), ABRIR, HIST),
        "assigned_conversation_new_message": bloco("conversa", "Mensagem nova", "Nova mensagem numa conversa sua",
                                                   M.p(f"{nome.replace(', a{', ', c{').replace('A{%', 'C{%')}hegou resposta na conversa #{{{{ conversation.display_id }}}}, atribuída a você.", mb=10)
                                                   + "{% if message %}" + caixa_msg("{{ message.text_content }}") + "{% endif %}", ("Responder", "{{ action_url }}")),
        "participating_conversation_new_message": bloco("conversa", "Mensagem nova", "Nova mensagem numa conversa que você acompanha",
                                                        M.p(f"{nome.replace(', a{', ', c{').replace('A{%', 'C{%')}hegou resposta na conversa #{{{{ conversation.display_id }}}}, em que você participa.", mb=10)
                                                        + "{% if message %}" + caixa_msg("{{ message.text_content }}") + "{% endif %}", ("Ver a mensagem", "{{ action_url }}")),
        "sla_missed_first_response": sla("primeira resposta", "alerta"),
        "sla_missed_next_response": sla("próxima resposta", "alerta"),
        "sla_missed_resolution": sla("resolução", "alerta"),
        "voice_call_missed": bloco("servidor", "Ligação perdida", "Você perdeu uma ligação de {{ conversation.contact_name | escape }}",
                                   M.p(f"{nome} ligação chegou pela caixa <strong>{{{{ inbox.name | escape }}}}</strong>. Retorne pela conversa."),
                                   ("Ver a conversa", "{{ action_url }}")),
    }


# ---------------------------------------------------------------- ERB (Devise e respostas ao cliente)
def _erb(html):
    """Marcadores @@expr@@ viram <%= expr %> (escapado pelo Rails)."""
    import re
    return re.sub(r"@@(.+?)@@", lambda m: "<%= " + m.group(1) + " %>", html)


def _plano_b(expr):
    return M.link_copiavel("@@" + expr + "@@")


def _ruby_figuras(nomes):
    def q(s):
        return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"
    itens = []
    for n in nomes:
        src, alt = M.figura(n)
        if not src:
            continue
        itens.append(f"{q(n)} => {{ 'src' => {q(src)}, 'alt' => {q(alt or '')} }}")
    return "{ " + ", ".join(itens) + " }"


NOME_ERB = "@@@resource.name.presence || @resource.email@@"


def _utm_erb(expr, conteudo):
    """Link do Devise com UTM, montado em Ruby (UTM_ERB) e escapado pelo Rails."""
    return f"@@com_utm.({expr}, '{conteudo}')@@"


# Ilustração opcional por caso (só se houver ilustrações em email.ilustracoes): o bloco Ruby escolhe src/alt.
ILUS_ERB = ("<% if figuras[image] %>" + f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td width="104" style="width:104px; line-height:0; font-size:0;">'
            '<img src="<%= figuras[image][\'src\'] %>" width="104" height="104" alt="<%= figuras[image][\'alt\'] %>" style="display:block; width:104px; height:104px; border:0;"></td></tr></table>'
            "<% end %>") if M.ILUSTRACOES else None


def devise():
    v = {}
    v["devise/mailer/reset_password_instructions.html.erb"] = (
        "<% reset_password_params = { reset_password_token: @token } %>\n"
        "<% reset_password_params[:route_url] = params[:redirect_url] if params[:redirect_url].present? %>\n"
        "<% reset_password_params[:sso_account_id] = params[:sso_account_id] if params[:sso_account_id].present? %>\n"
        "<% action_url = frontend_url('auth/password/edit', **reset_password_params) %>\n" + UTM_ERB
        + _erb(bloco("chave", "Sua conta", "Crie uma nova senha",
                     M.p(f"Olá, {NOME_ERB}. Pediram para trocar a senha da sua conta no atendimento de {NOME}. Use o botão para criar a nova."),
                     ("Criar nova senha", "action_url"),
                     nota="Não pediu a troca? Ignore este e-mail: a senha só muda quando alguém abre o link e cria uma nova.",
                     lado=_plano_b("action_url") + '<div style="height:12px; line-height:12px; font-size:1px;">&nbsp;</div>', utm=_utm_erb)))
    v["devise/mailer/password_change.html.erb"] = UTM_ERB + _erb(bloco(
        "escudo", "Sua conta", "Sua senha foi trocada",
        M.p(f"Olá, {NOME_ERB}. A senha da sua conta no atendimento de {NOME} acabou de ser trocada."),
        nota="Não foi você? Responda este e-mail agora para bloquearmos o acesso.", href=_utm_erb("frontend_url('auth/sign_in')", "titulo")))
    # unlock_instructions fica de fora: o Chatwoot não liga o bloqueio de conta (não há rota unlock_url).
    linha_dado = (f'<tr><td class="tx bd" style="<%= idx.zero? ? \'\' : \'border-top:1px solid {VC};\' %> padding:14px 0; {M.st(15, 400, 1.4)}"><%= rotulo %></td>'
                  f'<td class="tx bd" align="right" style="<%= idx.zero? ? \'\' : \'border-top:1px solid {VC};\' %> padding:14px 0 14px 16px; {M.st(15, 600, 1.4)} word-break:break-word; overflow-wrap:anywhere;"><%= valor %></td></tr>')
    dados = ("<% if detail_rows.any? %>" + M.cartao(TABELA + "<% detail_rows.each_with_index do |(rotulo, valor), idx| %>" + linha_dado + "<% end %></table>",
                                                     pad="8px 24px 16px 24px") + '<div style="height:20px; line-height:20px;">&nbsp;</div><% end %>')
    v["devise/mailer/confirmation_instructions.html.erb"] = """<%
  recipient_name = @resource.name.presence || @resource.email
  account_user = @resource&.account_users&.first
  inviter = account_user&.inviter
  account_name = account_user&.account&.name
  invited_user = inviter.present? && @resource.unconfirmed_email.blank?

  eyebrow = 'Boas-vindas'
  image = 'envelope'
  heading = 'Confirme seu e-mail para começar'
  intro_text = 'Falta só confirmar seu e-mail para usar sua conta no atendimento de __NOME__.'
  action_text = 'Confirmar meu e-mail'
  confirmation_params = { confirmation_token: @token }
  confirmation_params[:route_url] = params[:redirect_url] if params[:redirect_url].present?
  action_url = frontend_url('auth/confirmation', **confirmation_params)
  detail_rows = []
  detail_rows << ['E-mail novo', @resource.unconfirmed_email] if @resource.unconfirmed_email.present?

  if @resource.unconfirmed_email.present?
    eyebrow = 'Troca de e-mail'
    heading = 'Confirme o novo e-mail'
    intro_text = 'Pediram para trocar o e-mail da sua conta no atendimento de __NOME__. Confirme o novo endereço para concluir.'
    action_text = 'Confirmar novo e-mail'
  elsif @resource.confirmed?
    eyebrow = 'Conta pronta'
    image = 'resolvido'
    heading = 'Sua conta está pronta'
    intro_text = 'Sua conta no atendimento de __NOME__ já está ativa. Use o botão para entrar.'
    action_text = 'Entrar no atendimento'
    action_url = frontend_url('auth/sign_in')
    detail_rows = []
  elsif invited_user
    eyebrow = 'Convite'
    image = 'conversa'
    heading = account_name.present? ? "Você foi convidado para #{account_name}" : 'Você foi convidado para o atendimento de __NOME__'
    intro_text = "#{inviter.name} convidou você para atender pelo atendimento de __NOME__. Crie sua senha para entrar."
    action_text = 'Aceitar convite'
    reset_password_params = { reset_password_token: @resource.send(:set_reset_password_token) }
    reset_password_params[:route_url] = params[:redirect_url] if params[:redirect_url].present?
    reset_password_params[:sso_account_id] = params[:sso_account_id] if params[:sso_account_id].present?
    action_url = frontend_url('auth/password/edit', **reset_password_params)
    detail_rows = [['Convite de', inviter.name]]
    detail_rows << ['Espaço', account_name] if account_name.present?
  end
  figuras = """ + _ruby_figuras(("envelope", "resolvido", "conversa")) + """
%>
""" + UTM_ERB + _erb(_linha(
        _ld(("Abrir o atendimento", "x"), _utm_erb) + M.heroi(None, "", "@@eyebrow@@", "@@heading@@", _utm_erb("action_url", "titulo"), M.p("Olá, @@recipient_name@@. @@intro_text@@", mb=0),
                tam_img=104, tam_titulo=26, ilus_html=ILUS_ERB)
        + '<div style="height:20px; line-height:20px; font-size:1px;">&nbsp;</div>' + dados
        + M.acao(M.botao("@@action_text@@", _utm_erb("action_url", "botao")),
                 _plano_b("action_url") + '<div style="height:12px; line-height:12px; font-size:1px;">&nbsp;</div>'
                 + M.T("p", "Não esperava este e-mail? Ignore: nada muda sem a sua confirmação.", tam=14, lh=1.55, cor=VE, mb=0)), 8))
    fig = v["devise/mailer/confirmation_instructions.html.erb"]
    # a ilustração (opcional) depende do caso: troca o src/alt fixos pelo escolhido no bloco Ruby
    fig = fig.replace("__NOME__", NOME.replace("'", "\\'"))
    v["devise/mailer/confirmation_instructions.html.erb"] = fig
    return v


def respostas():
    v = {}
    anexos = ("<% if message.attachments.present? %>"
              + M.T("p", "<%= I18n.t('conversations.reply.attachments') %>", tam=13, peso=600, lh=1.4, cor=VE, mb=4)
              + "<% message.attachments.each do |attachment| %>"
              + f'<p style="margin:0 0 4px 0;"><a href="<%= attachment.file_url %>" target="_blank" style="color:{VE}; font-weight:600;"><%= attachment.file.filename.to_s %></a></p>'
              + "<% end %><% end %>")
    msg = f'<div class="cw-msg tx" style="{M.st(M.CORPO, 400, M.LH)} overflow-wrap:anywhere; word-break:break-word;">'
    # 900 px (04/12/2026): a saudação fica ao lado da ilustração; não há título nesta resposta (é a continuação da conversa).
    v["mailers/conversation_reply_mailer/reply_with_summary.html.erb"] = _linha(
        M.colunas([M.ilustracao("conversa", "", tam=88, mb=0),
                   M.p("<%= I18n.t('conversations.reply.greeting', name: @contact.name) %>", mb=8)
                   + M.p("<%= I18n.t('conversations.reply.new_messages') %>", mb=0)], gap=28, larguras=[116, "100%"], valign="middle")
        + '<div style="height:24px; line-height:24px; font-size:1px;">&nbsp;</div>'
        + "<% @messages.each do |message| %>"
        + M.T("p", "<%= message.incoming? ? I18n.t('conversations.reply.contact_label') : message.sender&.available_name || message.sender&.name || I18n.t('conversations.reply.bot_label') %>",
              tam=13, peso=600, lh=1.4, cor=VE, mb=6)
        + f'<div style="margin:0 0 18px 0; padding:4px 0 4px 16px; border-left:3px solid <%= message.incoming? ? \'{VC}\' : \'{V}\' %>;">' + msg
        + "<% if (message.content_type == 'input_csat' && message.message_type == 'template') %>"
        + "<p><%= t('conversations.reply.rate_conversation_html', link: link_to(t('conversations.reply.rate_conversation_link'), message.conversation.csat_survey_link, target: '_blank')) %></p>"
        + "<% elsif message.content.present? %><%= ChatwootMarkdownRenderer.new(message.content).render_message %><% end %>"
        + "</div>" + anexos + "</div><% end %>", 8)
    v["mailers/conversation_reply_mailer/reply_without_summary.html.erb"] = _linha(
        "<% @messages.each do |message| %>" + f'<div style="margin:0 0 18px 0;">' + msg
        + "<% if message.content %><%= ChatwootMarkdownRenderer.new(message.content).render_message %><% end %></div>" + anexos + "</div><% end %>", 8)
    # transcrição em colunas: quem falou e quando à esquerda, a mensagem à direita (empilha no celular)
    quem = (M.T("p", "<%= message.sender&.try(:available_name) || message.sender&.name || '' %>", tam=13, peso=600, lh=1.4, cor=VE, mb=2)
            + M.T("p", "<%= (@inbox.timezone.present? ? message.created_at.in_time_zone(@inbox.timezone) : message.created_at).strftime('%d/%m/%Y %H:%M %Z') %>",
                  tam=12, lh=1.4, cor=VE, mb=0))
    fala = msg + "<% if message.content %><%= ChatwootMarkdownRenderer.new(message.content).render_message %><% end %></div>" + anexos
    v["mailers/conversation_reply_mailer/conversation_transcript.html.erb"] = _linha(
        M.heroi("resumo", "", "Transcrição", "A conversa completa", SEM_BOTAO.replace("utm_content=titulo", "utm_content=titulo-transcricao"), "",
                tam_img=88, tam_titulo=26)
        + '<div style="height:20px; line-height:20px; font-size:1px;">&nbsp;</div>'
        + "<% @messages.each do |message| %>"
        + f'<div style="margin:0 0 16px 0; padding:0 0 16px 0; border-bottom:1px solid {M.VLINHA};">'
        + M.colunas([quem, fala], gap=24, larguras=["26%", "74%"])
        + "</div><% end %>", 8)
    return v


def main(saida):
    out = Path(saida)
    (out / "views").mkdir(parents=True, exist_ok=True)
    b = base()
    eq = avisos_equipe()
    for nome, corpo in [("base", b)] + list(eq.items()):
        assert "{{" in corpo or nome == "base"
    json.dump({"layout": {"base": b}, "content": eq}, open(out / "templates.json", "w"), ensure_ascii=False, indent=1)
    for rel, corpo in {**devise(), **respostas()}.items():
        p = out / "views" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("<%# GERADO por skill email-html, scripts/chatwoot.py (molde único). Não editar à mão. %>\n" + corpo + "\n",
                     encoding="utf-8")
        print("view", rel, len(corpo.encode()), "bytes")
    print("templates", 1 + len(eq), "· base", len(b.encode()), "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
