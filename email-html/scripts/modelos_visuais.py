"""Laboratório visual: e-mails com imagem e objetos 3D, cada um testando uma linha de design (estética + UX/UI),
e tipos de e-mail que ainda não existiam na biblioteca (onboarding, progresso, certificado, NPS, acesso, ingresso,
gravação, material rico, indicação…).

IMAGENS LOCAIS: os e-mails apontam para img/<arquivo>, a pasta ao lado dos modelos, preparada por gerar_modelos.py a partir
de `$ATIVOS_DIR/email-img/` (coloque lá, com estes nomes, as imagens que quiser: alvo-3d, dados-3d, conexao-3d, automacao-3d,
conversa-3d, certificado-3d, evento-3d, envelope-3d, ingresso-3d, progresso-3d, chave-3d, cupom-3d, estrela-3d e, opcional,
mascote-3d.png com fundo transparente). Sem a imagem, o modelo sai igual, com o espaço dela; no envio, hospede cada imagem
e troque "img/" pela URL pública. As imagens 3D têm fundo branco: ficam num cartão branco que NÃO escurece no modo escuro
(vitrine), de propósito."""
from molde import *

CAMP = "[CAMPANHA]"
IMG = "img/"
NOTA_IMG = "IMAGENS LOCAIS em img/: hospede e troque o caminho pela URL pública antes do envio"

def L(caminho, conteudo, midia="promocional", campanha=CAMP):
    return url(caminho, midia, campanha, conteudo)

def gap(h=24):
    return f'<div style="height:{h}px; line-height:{h}px; font-size:1px;">&nbsp;</div>'

def imagem(arq, larg, alt, raio=0, alt_px=None, cls="img-m", centro=False):
    h = f' height="{alt_px}"' if alt_px else ""
    m = " margin:0 auto;" if centro else ""
    return f'<img class="{cls}" src="{IMG}{arq}" width="{larg}"{h} alt="{alt}" style="display:block; width:{larg}px; max-width:100%; height:auto; border:0; border-radius:{raio}px;{m} {st(14, 600, 1.3, VE)}">'

def vitrine(arq, alt, larg=240, pad="24px", raio=20, borda=True):
    """Cartão branco que fica branco também no modo escuro (sem classe .bg): a imagem 3D tem fundo branco."""
    b = f"border:1px solid {VC};" if borda else ""
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;">'
            f'<tr><td align="center" bgcolor="#FFFFFF" style="background-color:#FFFFFF; {b} border-radius:{raio}px; padding:{pad};">'
            f'{imagem(arq, larg, alt, centro=True)}</td></tr></table>')

def barra(pct, cor=V, alto=8):
    resto = 100 - pct
    cel_resto = (f'<td class="bd" width="{resto}%" height="{alto}" style="height:{alto}px; font-size:1px; line-height:{alto}px; border:1px solid {VC}; border-left:0; border-radius:0 {alto}px {alto}px 0;">&nbsp;</td>' if resto else "")
    raio_cheio = f"{alto}px" if not resto else f"{alto}px 0 0 {alto}px"
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
            f'<td width="{pct}%" height="{alto}" bgcolor="{cor}" style="height:{alto}px; font-size:1px; line-height:{alto}px; background-color:{cor}; border-radius:{raio_cheio};">&nbsp;</td>'
            f'{cel_resto}</tr></table>')

def mkt(nome, *, grupo, tipo_email, estetica, descricao, assunto, preheader, linhas, variaveis="", moldura=False,
        midia="promocional", campanha=CAMP, transacional=False, motivo=None, rodape_estilo="claro", jsonld=None, jsonld_nota=""):
    site = L("/", "rodape", midia, campanha)
    linhas = linhas + [rodape(motivo or MOTIVO_MARKETING, not transacional, site, rodape_estilo)]
    montar(nome, assunto=assunto, preheader=preheader, linhas=linhas, grupo=grupo, tipo=f"{'transacional' if transacional else 'marketing'} · {tipo_email}",
           funil=tipo_email, estrutura=estetica, descricao=descricao, moldura=moldura, jsonld=jsonld, jsonld_nota=jsonld_nota,
           variaveis=" · ".join(x for x in [variaveis, "[PRIMEIRO_NOME]" , "[CAMPANHA]" if not transacional else "", "[LINK_PREFERENCIAS]" if not transacional else "", NOTA_IMG] if x))

def assin(midia="promocional", campanha=CAMP, **kw):
    return assinatura(link_site=L("/", "assinatura", midia, campanha), **kw)

# ------------------------------------------------------------------------------------------------ 1. vitrine 3D
def vitrine_ferramenta():
    ferr = "/[CAMINHO_DO_LANCAMENTO]/"
    mkt("visual-vitrine-ferramenta.html", grupo="Visual · vitrine 3D", tipo_email="Produto · lançamento de produto ou recurso",
        estetica="Vitrine de produto: objeto 3D grande num cartão branco, título curto embaixo, três benefícios em linha e um botão",
        descricao="Estilo página de produto: muito respiro, um objeto 3D e quase nenhum texto.",
        assunto="[NOME_DO_LANCAMENTO], conectado ao que você já usa", preheader="[PROMESSA_EM_UMA_FRASE]",
        linhas=[topo("claro"),
                secao(vitrine("conexao-3d.jpg", "Objeto 3D do lançamento", 260, pad="40px 24px") + gap(32) +
                      f'<div align="center">' + rotulo("Novidade") + h1("[NOME_DO_LANCAMENTO]", tam=36) +
                      lead("[PROMESSA_EM_UMA_FRASE]", mb=28) +
                      botao("Experimentar agora", L(ferr, "botao-principal"), centro=True) + '</div>', pad="40px 40px 40px 40px"),
                secao(colunas([f'<div align="center">{T("p", "[NUMERO_1]", tam=32, peso=700, lh=1, cor=V, mb=6)}{T("p", "[LEGENDA_1]", tam=13, lh=1.4, mb=0)}</div>',
                               f'<div align="center">{T("p", "[NUMERO_2]", tam=32, peso=700, lh=1, cor=V, mb=6)}{T("p", "[LEGENDA_2]", tam=13, lh=1.4, mb=0)}</div>',
                               f'<div align="center">{T("p", "[NUMERO_3]", tam=32, peso=700, lh=1, cor=V, mb=6)}{T("p", "[LEGENDA_3]", tam=13, lh=1.4, mb=0)}</div>']),
                      pad="0 40px 40px 40px"), fio(),
                secao(assin(despedida="Um abraço,"), pad="32px 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 2. bento
def bento_boas_vindas():
    m, camp = "automacao", "perene-boas-vindas"
    def cel(arq, alt, titulo, texto, caminho, acao, larg=120):
        return cartao(f'<div align="center">{imagem(arq, larg, alt, centro=True)}</div>' + gap(12) + h3(titulo, mb=4) +
                      T("p", texto, tam=14, lh=1.5, mb=10) + seta(acao, L(caminho, "link-texto", m, camp), tam=14), pad="20px")
    grande = cartao(colunas([h2("Que bom ter você por aqui, [PRIMEIRO_NOME]", tam=26, mb=10) +
                             T("p", "A partir de agora você recebe [O_QUE_A_PESSOA_RECEBE]. Comece por onde fizer mais sentido para você.", tam=15, lh=1.6, mb=0),
                             f'<div align="center"><img class="img-m" src="{IMG}mascote-3d.png" width="150" alt="Mascote da marca" style="display:block; width:150px; max-width:100%; height:auto; border:0; margin:0 auto;"></div>'],
                            gap=16, valign="middle", larguras=["65%", "35%"]), pad="28px")
    mkt("visual-bento-boas-vindas.html", grupo="Visual · grade bento", tipo_email="Topo · boas-vindas",
        estetica="Grade bento: um cartão grande de abertura com o mascote 3D e quatro cartões menores com objetos 3D, em tamanhos diferentes",
        descricao="Layout de painel moderno (bento grid). Os objetos 3D viram ícones das quatro portas.",
        assunto=f"Boas-vindas a {EMPRESA['nome']}", preheader="Quatro portas abertas e por onde começar.", midia=m, campanha=camp,
        linhas=[topo("claro"),
                secao(grande, pad="32px 40px 16px 40px"),
                secao(colunas([cel("alvo-3d.jpg", "Alvo 3D", "[PORTA_1]", "[DESCRICAO_DA_PORTA_1]", "/[CAMINHO_1]/", "[ACAO_1]"),
                               cel("conversa-3d.jpg", "Balões de conversa 3D", "[PORTA_2]", "[DESCRICAO_DA_PORTA_2]", "/[CAMINHO_2]/", "[ACAO_2]")], gap=16),
                      pad="0 40px 16px 40px"),
                secao(colunas([cel("automacao-3d.jpg", "Engrenagem 3D", "[PORTA_3]", "[DESCRICAO_DA_PORTA_3]", "/[CAMINHO_3]/", "[ACAO_3]"),
                               cel("dados-3d.jpg", "Banco de dados 3D", "[PORTA_4]", "[DESCRICAO_DA_PORTA_4]", "/[CAMINHO_4]/", "[ACAO_4]")], gap=16),
                      pad="0 40px 32px 40px"),
                secao(assin(m, camp, despedida="Abraço,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 3. notificação de app
def app_lembrete_evento():
    def notif(tempo, titulo, texto, destaque_=False):
        borda = V if destaque_ else VC
        return cartao(colunas([f'<img src="{IMG}evento-3d.jpg" width="44" height="44" alt="" style="display:block; width:44px; height:44px; border-radius:12px; border:0;">',
                               T("p", forte(EMPRESA["nome"]) + f'<span class="vk" style="color:{VE}; font-weight:400;">&nbsp; · {tempo}</span>', tam=13, lh=1.3, mb=4) +
                               T("p", forte(titulo), tam=15, lh=1.35, mb=2) + T("p", texto, tam=14, lh=1.45, mb=0)],
                              gap=14, valign="top", larguras=["44", "100%"]), pad="16px 18px", borda=borda, largura_borda=2 if destaque_ else 1)
    mkt("visual-app-lembrete-evento.html", grupo="Visual · notificação de app", tipo_email="Evento · lembrete do dia (evento ao vivo)",
        estetica="Interface de app: pilha de notificações com o objeto 3D como ícone, a mais recente em destaque, e um botão grande de entrar",
        descricao="O e-mail imita a tela de notificações do celular: lê-se em dois segundos. Regra: nome do evento no corpo, CTA único.",
        assunto="É hoje: [NOME_DO_EVENTO] às [HORARIO_LOCAL]", preheader="O link da sala está aqui. A gente começa no horário.",
        variaveis="[NOME_DO_EVENTO] [HORARIO_LOCAL] [LINK_SALA]",
        linhas=[topo("carta"),
                secao(rotulo("Hoje") + h1("[NOME_DO_EVENTO] começa às [HORARIO_LOCAL]", tam=30) + gap(8) +
                      notif("agora", "A sala já está aberta", "Entre alguns minutos antes para testar o áudio.", True) + gap(10) +
                      notif("ontem", "Você se inscreveu no evento", "[NOME_DO_EVENTO] · [DATA_LOCAL]") + gap(28) +
                      botao("Entrar na sala", "[LINK_SALA]") + gap(28) + assin(despedida="Até daqui a pouco,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 4. painel de progresso
def painel_progresso():
    mods = [(1, 100), (2, 100), (3, 60), (4, 20), (5, 0)]   # progresso de exemplo por tema
    linhas_mod = ""
    for n, pct in mods:
        nome, cor = tema(n)
        cor_barra = cor if cor not in TEMAS_PROXIMOS or cor == V else V
        linhas_mod += (f'<div style="padding:0 0 16px 0;">' +
                       colunas([T("p", f"{n:02d} · {nome}", tam=14, peso=600, lh=1.3, mb=0), f'<div align="right">{T("p", f"{pct}%", tam=14, peso=700, lh=1.3, cor=VE, mb=0)}</div>'],
                               gap=8, larguras=["80%", "20%"]) + gap(6) + barra(pct, cor_barra) + '</div>')
    resumo = colunas([cartao(T("p", "[ETAPAS]", tam=24, peso=700, lh=1, mb=6) + T("p", "etapas concluídas", tam=13, lh=1.4, mb=0), pad="18px"),
                      cartao(T("p", "[ETAPA_ATUAL]", tam=24, peso=700, lh=1, mb=6) + T("p", "etapa atual", tam=13, lh=1.4, mb=0), pad="18px"),
                      cartao(T("p", "[DIAS]", tam=24, peso=700, lh=1, mb=6) + T("p", "dias de uso na semana", tam=13, lh=1.4, mb=0), pad="18px")], gap=12)
    mkt("visual-painel-progresso.html", grupo="Visual · painel", tipo_email="Pós-venda · resumo semanal do cliente (tipo novo)",
        estetica="Painel (dashboard): três números grandes, barras de progresso por tema na cor de cada um e o próximo passo em destaque",
        descricao="Tipo novo, para quando houver dado de progresso no produto. Barras usam a cor do tema; cores muito próximas da primária usam a cor da marca.",
        assunto="Sua semana em [NOME_DO_PRODUTO]", preheader="Onde você parou, quanto já percorreu e qual o próximo passo.", midia="automacao", campanha="perene-resumo-semanal",
        variaveis="[ETAPAS] [ETAPA_ATUAL] [DIAS] [PROXIMO_PASSO] [LINK_PROXIMO_PASSO] (dados do seu produto; os percentuais por tema são exemplo)",
        linhas=[topo("claro", "Resumo semanal"),
                secao(colunas([rotulo("Sua semana") + h1("Você já percorreu boa parte do caminho", tam=30, mb=8) + T("p", "[PRIMEIRO_NOME], aqui está onde você parou.", tam=16, lh=1.6, mb=0),
                               vitrine("progresso-3d.jpg", "Gráfico de barras 3D", 140, pad="12px", borda=False)], gap=16, valign="middle", larguras=["62%", "38%"]),
                      pad="32px 40px 24px 40px"),
                secao(resumo, pad="0 40px 32px 40px"),
                secao(rotulo("Por tema") + gap(4) + linhas_mod, pad="0 40px 16px 40px"),
                secao(cartao(rotulo("Próximo passo", cor=VC) + h3("[PROXIMO_PASSO]", cor=W, tam=19, mb=16) + botao("Continuar de onde parei", "[LINK_PROXIMO_PASSO]", "branco", cheio_m=False), fundo="k", pad="28px"),
                      pad="0 40px 32px 40px"),
                secao(assin("automacao", "perene-resumo-semanal", despedida="Até breve,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 5. ingresso
def ingresso_evento():
    corpo = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
             f'<td class="stack ing-a" valign="top" style="border:2px solid {V}; border-right:0; border-radius:20px 0 0 20px; padding:24px;">' +
             rotulo("Ingresso · evento presencial") + h2("[NOME_DO_EVENTO]", tam=22, mb=16) +
             colunas([T("p", "Data", tam=11, peso=600, lh=1.3, cor=VE, mb=2, extra="letter-spacing:1px; text-transform:uppercase;") + T("p", "[DATA_LOCAL]", tam=15, peso=600, lh=1.3, mb=0),
                      T("p", "Horário", tam=11, peso=600, lh=1.3, cor=VE, mb=2, extra="letter-spacing:1px; text-transform:uppercase;") + T("p", "[HORARIO_LOCAL]", tam=15, peso=600, lh=1.3, mb=0)], gap=12) + gap(12) +
             T("p", "Local", tam=11, peso=600, lh=1.3, cor=VE, mb=2, extra="letter-spacing:1px; text-transform:uppercase;") + T("p", "[NOME_DO_LOCAL] · [RUA_E_NUMERO], [CIDADE]/[REGIAO]", tam=15, peso=600, lh=1.4, mb=0) +
             f'</td><td class="stack ing-b" valign="middle" align="center" width="150" style="width:150px; border:2px solid {V}; border-left:2px dashed {V}; border-radius:0 20px 20px 0; padding:20px;">'
             f'<img src="{IMG}ingresso-3d.jpg" width="96" alt="Ingresso 3D" style="display:block; width:96px; height:auto; border:0; margin:0 auto; border-radius:12px;">' +
             gap(10) + T("p", "Nº [NUMERO_DA_INSCRICAO]", tam=13, peso=700, lh=1.3, mb=0, extra="text-align:center; letter-spacing:1px;") +
             '</td></tr></table>')
    from modelos_transacionais import LD_EVENTO
    mkt("visual-ingresso-evento.html", grupo="Visual · ingresso", tipo_email="Transacional · ingresso de evento presencial (tipo novo)",
        estetica="Ingresso: cartão com canhoto separado por linha tracejada, número da inscrição no canhoto e o objeto 3D como selo",
        descricao="Formato de bilhete para evento presencial; leva o EventReservation (que exige endereço físico). Empilha no celular.",
        assunto="Seu ingresso: [NOME_DO_EVENTO]", preheader="Data, horário, endereço e o número da sua inscrição.", transacional=True,
        midia="transacional", campanha="perene-inscricao-evento", motivo=f"Você recebe este e-mail porque se inscreveu em um evento de {EMPRESA['nome']}.",
        jsonld=LD_EVENTO, jsonld_nota="EventReservation de evento PRESENCIAL (endereço completo obrigatório).",
        variaveis="[NOME_DO_EVENTO] [DATA_LOCAL] [HORARIO_LOCAL] [NOME_DO_LOCAL] [RUA_E_NUMERO] [CIDADE] [REGIAO] [CODIGO_POSTAL] [NUMERO_DA_INSCRICAO] [INICIO] [FIM] [LINK_AGENDA] [LINK_MAPA] [LINK_ACESSO]",
        linhas=[topo("claro"),
                secao(h1("Seu ingresso está aqui, [PRIMEIRO_NOME]", tam=30) + p("Apresente o número da inscrição na entrada. Pode ser na tela do celular.", mb=24) + corpo, pad="32px 40px 32px 40px"),
                secao(colunas([botao("Salvar na agenda", "[LINK_AGENDA]"), botao("Ver o mapa", "[LINK_MAPA]", "contorno")], gap=12), pad="0 40px 40px 40px"),
                secao(p("Qualquer dúvida, é só responder este e-mail.", mb=20) + assinatura(None, link_site=L("/", "assinatura", "transacional", "perene-inscricao-evento")), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 6. recibo
def recibo_pedido():
    def linha(k, v, forte_=False):
        peso = 700 if forte_ else 400
        return (f'<tr><td class="tx" style="padding:6px 0; font-family:\'Courier New\', Courier, monospace; font-size:14px; font-weight:{peso}; color:{K};">{k}</td>'
                f'<td class="tx" align="right" style="padding:6px 0; font-family:\'Courier New\', Courier, monospace; font-size:14px; font-weight:{peso}; color:{K}; overflow-wrap:anywhere;">{v}</td></tr>')
    pont = f'<tr><td colspan="2" class="bd" style="border-top:2px dashed {VC}; font-size:1px; line-height:1px; padding:8px 0 0 0;">&nbsp;</td></tr>'
    tabela = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">' +
              linha("PEDIDO", "[NUMERO_DO_PEDIDO]") + linha("DATA", "[DATA_DO_PEDIDO_LOCAL]") + pont +
              linha("[NOME_DO_PRODUTO]", SIMBOLO + " [VALOR_UNITARIO]") + linha("Desconto", "[DESCONTO]") + pont +
              linha("TOTAL", SIMBOLO + " [VALOR_TOTAL]", True) + linha("PAGAMENTO", "[FORMA_DE_PAGAMENTO]") + '</table>')
    papel = cartao(f'<div align="center">{imagem("certificado-3d.jpg", 96, "Selo 3D", centro=True)}</div>' + gap(8) +
                   T("p", EMPRESA["nome"], tam=15, peso=700, lh=1.3, mb=2, extra="text-align:center;") +
                   T("p", (EMPRESA["id_fiscal_rotulo"] + " " + EMPRESA["id_fiscal"]).strip(), tam=12, lh=1.3, cor=VE, mb=16, extra="text-align:center; font-family:'Courier New', Courier, monospace;") +
                   tabela + gap(16) + T("p", "Obrigado.", tam=14, lh=1.3, mb=0, extra="text-align:center; font-family:'Courier New', Courier, monospace;"),
                   pad="28px 28px 24px 28px", borda=VC)
    from modelos_transacionais import LD_PEDIDO
    mkt("visual-recibo-pedido.html", grupo="Visual · recibo", tipo_email="Transacional · confirmação de compra",
        estetica="Recibo de papel: fonte monoespaçada, linhas tracejadas de corte, selo 3D no topo, centralizado num cartão estreito",
        descricao="Variação estética do pedido: lê-se como comprovante impresso. Mantém o schema Order.",
        assunto="Recibo do pedido [NUMERO_DO_PEDIDO]", preheader="Seu comprovante, para guardar.", transacional=True, midia="transacional", campanha="perene-confirmacao-pedido",
        motivo=f"Você recebe este e-mail porque fez um pedido em {EMPRESA['nome']}.", jsonld=LD_PEDIDO, jsonld_nota="Order (o mesmo dos outros modelos de pedido).",
        variaveis="[NUMERO_DO_PEDIDO] [DATA_DO_PEDIDO] [DATA_DO_PEDIDO_LOCAL] [VALOR_UNITARIO] [DESCONTO] [VALOR_TOTAL] [FORMA_DE_PAGAMENTO] [NOME_COMPLETO] [LINK_AREA_DO_CLIENTE]",
        linhas=[topo("claro"),
                secao(f'<div align="center">' + h1("Pagamento confirmado", tam=30) + p("[PRIMEIRO_NOME], aqui está o seu recibo.", mb=24) + '</div>' +
                      f'<table role="presentation" align="center" width="380" cellpadding="0" cellspacing="0" border="0" class="container" style="width:380px; max-width:100%;"><tr><td>{papel}</td></tr></table>',
                      pad="32px 40px 32px 40px"),
                secao(botao("Acessar minha conta", "[LINK_AREA_DO_CLIENTE]", centro=True), pad="0 40px 40px 40px"),
                secao(p("Qualquer dúvida, é só responder este e-mail.", mb=20) + assinatura(None, link_site=L("/", "assinatura", "transacional", "perene-confirmacao-pedido")), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 7. revista
def revista_mensal():
    m = "newsletter"
    def materia(img_url, alt, tema, cor, titulo, resumo, caminho):
        return (f'<a href="{L(caminho, "imagem", m)}" target="_blank"><img class="img-m" src="{img_url}" width="252" alt="{alt}" style="display:block; width:252px; max-width:100%; height:auto; border-radius:14px; border:0;"></a>' +
                gap(14) + f'<p style="margin:0 0 8px 0;">{pilula_tema(tema, cor)}</p>' + h3(titulo, mb=6) + T("p", resumo, tam=14, lh=1.55, mb=10) + seta("Ler", L(caminho, "link-texto", m), tam=14))
    capa = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
            f'<td bgcolor="{K}" style="background-color:{K}; border-radius:20px; padding:32px;">' +
            colunas([rotulo("Edição de [MES_DA_EDICAO]", cor=VC) + h1("O mês em [ASSUNTO_DA_REVISTA]", cor=W, tam=34, mb=10) +
                     T("p", "Os conteúdos que mais mexeram com [PUBLICO_DA_REVISTA] neste mês.", tam=15, lh=1.6, cor=W, mb=0),
                     f'<div align="center"><img class="img-m" src="{IMG}envelope-3d.jpg" width="150" alt="Envelope 3D" style="display:block; width:150px; max-width:100%; height:auto; border-radius:16px; border:0; margin:0 auto;"></div>'],
                    gap=16, valign="middle", larguras=["62%", "38%"]) + '</td></tr></table>')
    mkt("visual-revista-mensal.html", grupo="Visual · revista", tipo_email="Topo · resumo mensal de conteúdo (tipo novo)",
        estetica="Revista: capa preta com objeto 3D, matérias em duas colunas com imagem de capa, pílula de tema e link",
        descricao="Diagramação editorial com as capas dos conteúdos (hospede cada imagem, ~300 px, e troque os marcadores).",
        assunto="O mês em [ASSUNTO_DA_REVISTA]: [DESTAQUE_1], [DESTAQUE_2]", preheader="As leituras que mais mexeram com [PUBLICO_DA_REVISTA] neste mês.", midia=m,
        variaveis="[MES_DA_EDICAO] [ASSUNTO_DA_REVISTA] [PUBLICO_DA_REVISTA] [DESTAQUE_1..2] [TEMA_1..2] [TITULO_1..4] [RESUMO_1..2] [URL_IMAGEM_1..2] [ALT_1..2] [CAMINHO_1..4] · campanha da série no padrão revista-aaaa-mm-dd",
        linhas=[topo("claro", "Revista mensal"),
                secao(capa, pad="32px 40px 32px 40px"),
                secao(colunas([materia("[URL_IMAGEM_1]", "[ALT_1]", "[TEMA_1]", tema(1)[1], "[TITULO_1]",
                                       "[RESUMO_1]", "/[CAMINHO_1]/"),
                               materia("[URL_IMAGEM_2]", "[ALT_2]", "[TEMA_2]", tema(2)[1], "[TITULO_2]",
                                       "[RESUMO_2]", "/[CAMINHO_2]/")], gap=24),
                      pad="0 40px 32px 40px"), fio(),
                secao(rotulo("Também neste mês") +
                      linha_icone(icone(GLIFO["glossario"], tema(3)[1], 36, raio=10, fonte=14), h3("[TITULO_3]", tam=16, mb=2) + seta("Ler", L("/[CAMINHO_3]/", "link-texto", m), tam=14)) + gap(16) +
                      linha_icone(icone(GLIFO["noticia"], tema(4)[1], 36, raio=10, fonte=14), h3("[TITULO_4]", tam=16, mb=2) + seta("Ler", L("/[CAMINHO_4]/", "link-texto", m), tam=14)),
                      pad="32px 40px 32px 40px"), fio(),
                secao(assin(m, despedida="Boa leitura,"), pad="32px 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 8. NPS
def nps():
    cels = ""
    for n in range(11):
        cor = V if n >= 9 else (VC if n >= 7 else VE)
        cels += (f'<td align="center" style="padding:2px;"><a href="[LINK_NPS_{n}]" target="_blank" style="display:block; border:2px solid {cor}; border-radius:10px; padding:10px 0; '
                 f'{st(15, 700, 1, VE)} text-decoration:none;"><span class="vk" style="color:{VE};">{n}</span></a></td>')
    escala = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate; table-layout:fixed;"><tr>{cels}</tr></table>' +
              colunas([T("p", "Nada provável", tam=12, lh=1.3, cor=VE, mb=0), f'<div align="right">{T("p", "Muito provável", tam=12, lh=1.3, cor=VE, mb=0)}</div>'], gap=0))
    mkt("visual-pesquisa-nps.html", grupo="Visual · pesquisa", tipo_email="Pós-venda · pesquisa NPS (tipo novo)",
        estetica="Pergunta única com escala de 0 a 10 clicável (um link por nota), objeto 3D de estrela e promessa de tempo",
        descricao="Um clique responde. Cada número é um link da plataforma de pesquisa, então funciona em qualquer cliente de e-mail.",
        assunto="Uma pergunta, um clique", preheader="De 0 a 10: o quanto você indicaria [NOME_DO_PRODUTO] a um amigo ou colega?", midia="automacao", campanha="perene-nps",
        variaveis="[LINK_NPS_0] … [LINK_NPS_10] (um por nota, da ferramenta de pesquisa)",
        linhas=[topo("carta"),
                secao(vitrine("estrela-3d.jpg", "Estrela 3D", 140, pad="20px") + gap(28) +
                      h1("De 0 a 10, o quanto você indicaria [NOME_DO_PRODUTO] a um amigo ou colega?", tam=26) +
                      p("[PRIMEIRO_NOME], é um clique. A sua nota decide o que a gente melhora primeiro.", mb=24) + escala + gap(32) +
                      assin("automacao", "perene-nps", despedida="Obrigado,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 9. certificado
def certificado():
    mkt("visual-conquista-certificado.html", grupo="Visual · conquista", tipo_email="Pós-venda · conclusão de etapa e certificado (tipo novo)",
        estetica="Celebração: mascote 3D sobre o degradê, objeto 3D do certificado em vitrine, pílula da etapa e botão para compartilhar",
        descricao="Tipo novo, para quando o produto emitir certificado ou comprovante de conclusão. Pode usar o mascote da marca, se houver, como assinatura afetiva da conquista.",
        assunto="Etapa concluída: [NOME_DA_ETAPA]", preheader="Seu certificado está pronto para baixar e compartilhar.", midia="automacao", campanha="perene-certificado",
        moldura=True, variaveis="[NOME_DA_ETAPA] [NUMERO_DA_ETAPA] [LINK_CERTIFICADO] [LINK_COMPARTILHAR] [PROXIMA_ETAPA]",
        linhas=[topo("faixa"),
                secao(colunas([pilula("Etapa concluída", escuro=True) + gap(16) + h1("Você fechou mais uma etapa", cor=W, tam=32, mb=10) +
                               T("p", "[NOME_DA_ETAPA]", tam=17, lh=1.5, cor=W, mb=0),
                               f'<div align="center"><img class="img-m" src="{IMG}mascote-3d.png" width="170" alt="Mascote da marca comemorando" style="display:block; width:170px; max-width:100%; height:auto; border:0; margin:0 auto;"></div>'],
                              gap=16, valign="middle", larguras=["62%", "38%"]), fundo="v", pad="44px 40px 40px 40px"),
                secao(colunas([vitrine("certificado-3d.jpg", "Certificado 3D", 150, pad="16px"),
                               rotulo("Seu certificado") + h2("Pronto para baixar", mb=8) + T("p", "Ele comprova a conclusão da etapa [NUMERO_DA_ETAPA] de [NOME_DO_PRODUTO].", tam=15, lh=1.6, mb=16) +
                               botao("Baixar o certificado", "[LINK_CERTIFICADO]", cheio_m=True)], gap=24, valign="middle", larguras=["40%", "60%"]),
                      pad="40px 40px 32px 40px"),
                secao(cartao(linha_icone(icone(GLIFO["seta"], V, 36, raio=18, fonte=15), h3("Próximo: [PROXIMA_ETAPA]", mb=4) +
                                         T("p", "Quer mostrar a conquista? " + link("Compartilhe", "[LINK_COMPARTILHAR]") + ".", tam=14, lh=1.5, mb=0), valign="middle"), pad="20px"),
                      pad="0 40px 32px 40px"), fio(),
                secao(assin("automacao", "perene-certificado", despedida="Parabéns,"), pad="32px 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 10. acesso / senha
def acesso_seguro():
    mkt("visual-acesso-senha.html", grupo="Visual · segurança", tipo_email="Transacional · redefinição de senha da conta (tipo novo)",
        estetica="Segurança: objeto 3D da chave, um botão, validade em destaque e o aviso de quem não pediu, sem nenhum outro link",
        descricao="E-mail de segurança enxuto de propósito: nada que distraia do botão nem pareça phishing. Sem UTM no link de redefinição.",
        assunto="Redefina sua senha", preheader="O link vale por [VALIDADE_DO_LINK]. Se não foi você, ignore.", transacional=True, midia="transacional", campanha="perene-acesso",
        motivo=f"Você recebe este e-mail porque alguém pediu para redefinir a senha da sua conta em {EMPRESA['nome']}.",
        variaveis="[LINK_REDEFINICAO] (da plataforma, sem UTM) [VALIDADE_DO_LINK]",
        linhas=[topo("claro"),
                secao(vitrine("chave-3d.jpg", "Chave 3D", 130, pad="20px", borda=False) + gap(24) +
                      h1("Redefina sua senha", tam=30) + p("[PRIMEIRO_NOME], recebemos um pedido para redefinir a senha da sua conta. O botão abaixo leva para a página de nova senha.", mb=24) +
                      botao("Criar nova senha", "[LINK_REDEFINICAO]") + gap(20) +
                      cartao(linha_icone(icone("!", VE, 28, raio=14, fonte=14), T("p", forte("O link vale por [VALIDADE_DO_LINK].") + " Se não foi você que pediu, ignore este e-mail: sua senha continua a mesma.", tam=14, lh=1.55, mb=0), valign="middle"), pad="16px 18px"),
                      pad="32px 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 11. gravação
def gravacao():
    capitulos = "".join(f'<tr><td class="bd" style="{"border-top:1px solid " + VC + ";" if i else ""} padding:12px 16px 12px 0; width:64px; font-family:\'Courier New\', Courier, monospace; font-size:14px; font-weight:700; color:{V};">{t}</td>'
                        f'<td class="bd tx" style="{"border-top:1px solid " + VC + ";" if i else ""} padding:12px 0; {st(15, 400, 1.45)}">{c}</td></tr>'
                        for i, (t, c) in enumerate([("00:00", "[CAPITULO_1]"), ("[TEMPO_2]", "[CAPITULO_2]"), ("[TEMPO_3]", "[CAPITULO_3]"), ("[TEMPO_4]", "[CAPITULO_4]")]))
    player = (f'<a href="[LINK_GRAVACAO]" target="_blank" style="text-decoration:none;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
              f'<td align="center" bgcolor="{K}" style="background-color:{K}; border-radius:20px; padding:36px 24px;">'
              f'<img src="{IMG}evento-3d.jpg" width="150" alt="Assistir à gravação" style="display:block; width:150px; height:auto; border:0; border-radius:24px; margin:0 auto;">' + gap(16) +
              T("p", "Assistir à gravação &#8594;", tam=16, peso=600, lh=1.3, cor=W, mb=4, extra="text-align:center;") +
              T("p", "[DURACAO]", tam=13, lh=1.3, cor=VC, mb=0, extra="text-align:center;") + '</td></tr></table></a>')
    mkt("visual-gravacao-evento.html", grupo="Visual · vídeo", tipo_email="Evento · gravação disponível (pós-evento)",
        estetica="Player: bloco escuro clicável com o objeto 3D de play, duração e capítulos com marcação de tempo em fonte monoespaçada",
        descricao="O e-mail inteiro aponta para um vídeo; os capítulos deixam a pessoa pular direto para o trecho que interessa.",
        assunto="A gravação de [NOME_DO_EVENTO] está no ar", preheader="Com capítulos, para ir direto ao trecho que interessa.",
        variaveis="[NOME_DO_EVENTO] [LINK_GRAVACAO] (com UTM se for no site) [DURACAO] [CAPITULO_1..4] [TEMPO_2..4] [LINK_CTA]",
        linhas=[topo("claro"),
                secao(rotulo("Gravação") + h1("[NOME_DO_EVENTO]", tam=30) + p("[PRIMEIRO_NOME], quem não conseguiu ir ao vivo, ou quer rever um trecho, assiste quando quiser.", mb=24) + player,
                      pad="32px 40px 32px 40px"),
                secao(rotulo("Capítulos") + f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{capitulos}</table>', pad="0 40px 32px 40px"),
                secao(p("Gostou do assunto? [NOME_DO_PRODUTO] aprofunda isso. " + link("Saiba mais", "[LINK_CTA]") + ".", mb=28) +
                      assin(despedida="Bom vídeo,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 12. onboarding
def onboarding_dia1():
    def tarefa(feito, titulo, texto, link_=None):
        caixa = (f'<td align="center" valign="middle" width="24" height="24" bgcolor="{V}" style="width:24px; height:24px; background-color:{V}; border-radius:7px; font-family:Arial, sans-serif; font-size:13px; font-weight:700; color:{W};">&#10003;</td>' if feito else
                 f'<td class="bd" width="20" height="20" style="width:20px; height:20px; border:2px solid {VC}; border-radius:7px; font-size:1px;">&nbsp;</td>')
        t = h3(titulo, mb=2, tam=16) + T("p", texto + (" " + seta("Fazer agora", link_, tam=14) if link_ else ""), tam=14, lh=1.5, mb=0)
        return (f'<tr><td valign="top" style="width:24px; padding:2px 16px 20px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>{caixa}</tr></table></td>'
                f'<td valign="top" style="padding:0 0 20px 0;">{t}</td></tr>')
    lista = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">' +
             tarefa(True, "Criar o acesso", "Feito. Sua conta já está ativa.") +
             tarefa(False, "[PASSO_2]", "[DESCRICAO_DO_PASSO_2: o que a pessoa ganha ao fazer]", "[LINK_PASSO_2]") +
             tarefa(False, "[PASSO_3]", "[DESCRICAO_DO_PASSO_3]", "[LINK_PASSO_3]") +
             tarefa(False, "Salvar a área de cliente nos favoritos", "Para voltar sem procurar o e-mail.") + '</table>')
    mkt("visual-onboarding-dia1.html", grupo="Visual · checklist", tipo_email="Pós-venda · onboarding do cliente, dia 1 (tipo novo)",
        estetica="Checklist de primeiros passos: caixas de seleção (uma já marcada), barra de progresso do onboarding e objeto 3D do alvo",
        descricao="Efeito do progresso concedido: a primeira tarefa já vem marcada e a barra começa em 25%. Cada tarefa tem o próprio link.",
        assunto="Seu primeiro dia com [NOME_DO_PRODUTO]", preheader="Quatro passos curtos, e o primeiro já está feito.", midia="automacao", campanha="perene-onboarding",
        variaveis="[PASSO_2] [PASSO_3] [LINK_PASSO_2] [LINK_PASSO_3] [NOME_DO_PRODUTO] [LINK_AREA_DO_CLIENTE]",
        linhas=[topo("claro"),
                secao(colunas([rotulo("Dia 1") + h1("Boas-vindas a [NOME_DO_PRODUTO], [PRIMEIRO_NOME]", tam=30, mb=8) +
                               T("p", "Quatro passos curtos para começar com o pé direito.", tam=16, lh=1.6, mb=0),
                               vitrine("alvo-3d.jpg", "Alvo 3D", 140, pad="12px", borda=False)], gap=16, valign="middle", larguras=["62%", "38%"]),
                      pad="32px 40px 24px 40px"),
                secao(colunas([T("p", forte("Seu começo"), tam=14, lh=1.3, mb=0), f'<div align="right">{T("p", "1 de 4", tam=14, peso=700, lh=1.3, cor=VE, mb=0)}</div>'], gap=8) + gap(8) +
                      barra(25) + gap(28) + lista, pad="0 40px 16px 40px"),
                secao(botao("Abrir minha conta", "[LINK_AREA_DO_CLIENTE]"), pad="0 40px 40px 40px"),
                secao(assin("automacao", "perene-onboarding", despedida="Até breve,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 13. material rico
def material_rico():
    mkt("visual-material-rico.html", grupo="Visual · entrega de material", tipo_email="Topo · entrega de material rico",
        estetica="Entrega imediata: o objeto 3D do envelope, o nome do material grande, um botão de baixar e três pontos do que tem dentro",
        descricao="Para entrega de ebook, planilha ou guia. Regra: CTA ao menos duas vezes, um destino só.",
        assunto="Seu material chegou: [NOME_DO_MATERIAL]", preheader="O link para baixar está aqui, e vale guardar este e-mail.", midia="automacao", campanha="perene-material-rico",
        variaveis="[NOME_DO_MATERIAL] [LINK_DOWNLOAD] [PONTO_1..3]",
        linhas=[topo("claro"),
                secao(vitrine("envelope-3d.jpg", "Envelope 3D", 200, pad="28px") + gap(28) +
                      rotulo("Seu material") + h1("[NOME_DO_MATERIAL]", tam=32) + p("[PRIMEIRO_NOME], obrigado por baixar. O arquivo está a um clique.", mb=24) +
                      botao("Baixar o material", "[LINK_DOWNLOAD]"), pad="32px 40px 32px 40px"),
                secao(rotulo("O que tem dentro") + lista_icones(["[PONTO_1]", "[PONTO_2]", "[PONTO_3]"]) + gap(4) +
                      p("Perdeu o botão? " + link("Baixar por aqui", "[LINK_DOWNLOAD]") + ".", tam=15, mb=28) + assin("automacao", "perene-material-rico", despedida="Boa leitura,"),
                      pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 14. cupom 3D
def cupom_3d():
    mkt("visual-cupom-3d.html", grupo="Visual · cupom", tipo_email="Campanha · promocional com cupom",
        estetica="Cupom em destaque: objeto 3D da etiqueta ao lado do código tracejado, validade em linha própria, botão centralizado",
        descricao="Variação visual do promocional, mais leve que a faixa de cor da marca: o objeto 3D faz o papel do banner.",
        assunto="[NOME_DA_CAMPANHA]: [CONDICAO] em [NOME_DO_PRODUTO]", preheader="Cupom e validade aqui dentro. Sem letra miúda.",
        variaveis="[NOME_DA_CAMPANHA] [CONDICAO] [PERCENTUAL] [CUPOM] [VALIDADE_REAL] [CONDICOES_DO_CUPOM] [LINK_CTA]",
        linhas=[topo("claro"),
                secao(f'<div align="center">' + rotulo("[NOME_DA_CAMPANHA]") + h1("[PERCENTUAL]% em [NOME_DO_PRODUTO]", tam=34, xl=True) + '</div>' + gap(8) +
                      colunas([vitrine("cupom-3d.jpg", "Etiqueta de cupom 3D", 150, pad="16px"),
                               f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr><td align="center" style="border:2px dashed {V}; border-radius:16px; padding:24px 16px;">' +
                               rotulo("Seu cupom", cor=VE, mb=6) + T("p", "[CUPOM]", tam=26, peso=700, lh=1.1, mb=10, extra="letter-spacing:3px; font-family:'Courier New', Courier, monospace;") +
                               T("p", "Válido até [VALIDADE_REAL]", tam=13, lh=1.4, cor=VE, mb=0) + '</td></tr></table>'], gap=20, valign="middle", larguras=["42%", "58%"]) + gap(28) +
                      f'<div align="center">{T("p", "O desconto vale para [CONDICOES_DO_CUPOM].", tam=14, lh=1.5, mb=20)}</div>' +
                      botao("Usar meu cupom", "[LINK_CTA]", centro=True), pad="32px 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 15. indicação
def indicacao():
    passos_ = colunas([cartao(f'<div align="center">{imagem("conversa-3d.jpg", 100, "Conversa 3D", centro=True)}</div>' + gap(12) +
                              T("p", "1", tam=13, peso=700, lh=1, cor=V, mb=6, extra="text-align:center;") + h3("Você indica", mb=4, tam=16).replace("<h3 ", '<h3 align="center" ') +
                              T("p", "Manda o seu link para alguém que [PERFIL_DE_QUEM_SE_BENEFICIA].", tam=14, lh=1.5, mb=0, extra="text-align:center;"), pad="20px"),
                       cartao(f'<div align="center">{imagem("certificado-3d.jpg", 100, "Selo 3D", centro=True)}</div>' + gap(12) +
                              T("p", "2", tam=13, peso=700, lh=1, cor=V, mb=6, extra="text-align:center;") + h3("Os dois ganham", mb=4, tam=16).replace("<h3 ", '<h3 align="center" ') +
                              T("p", "[BENEFICIO_PARA_QUEM_INDICA] e [BENEFICIO_PARA_O_INDICADO].", tam=14, lh=1.5, mb=0, extra="text-align:center;"), pad="20px")], gap=16)
    mkt("visual-indicacao.html", grupo="Visual · indicação", tipo_email="Pós-venda · programa de indicação (tipo novo, em desenvolvimento)",
        estetica="Dois passos em cartões com objeto 3D, link pessoal numa caixa para copiar e um botão de compartilhar",
        descricao="Tipo novo para um programa de indicação que ainda não existe: benefícios só em variável até haver regra real.",
        assunto="Conhece alguém que passa pelo mesmo problema?", preheader="Indique [NOME_DO_PRODUTO] e os dois ganham.", midia="automacao", campanha="perene-indicacao",
        variaveis="[PERFIL_DE_QUEM_SE_BENEFICIA] [BENEFICIO_PARA_QUEM_INDICA] [BENEFICIO_PARA_O_INDICADO] [LINK_DE_INDICACAO] [LINK_COMPARTILHAR]",
        linhas=[topo("claro"),
                secao(rotulo("Indicação") + h1("Conhece alguém que passa pelo mesmo problema?", tam=30) +
                      p("[PRIMEIRO_NOME], quem [PERFIL_DE_QUEM_SE_BENEFICIA] costuma estar perto de você.", mb=24) + passos_, pad="32px 40px 32px 40px"),
                secao(codigo("Seu link de indicação", "[LINK_DE_INDICACAO]") + gap(20) + botao("Compartilhar meu link", "[LINK_COMPARTILHAR]"), pad="0 40px 40px 40px"),
                secao(assin("automacao", "perene-indicacao", despedida="Obrigado,"), pad="0 40px 40px 40px")])

# ------------------------------------------------------------------------------------------------ 16. lançamento imersivo
def lancamento_imersivo():
    objetos = colunas([vitrine(a, alt, 96, pad="14px", borda=False) for a, alt in
                       [("alvo-3d.jpg", "Alvo 3D"), ("dados-3d.jpg", "Dados 3D"), ("conexao-3d.jpg", "Conexão 3D"), ("automacao-3d.jpg", "Automação 3D")]], gap=12)
    mkt("visual-lancamento-imersivo.html", grupo="Visual · imersivo", tipo_email="Fundo · abertura de inscrições (lançamento)",
        estetica="Imersivo escuro: bloco escuro de ponta a ponta com o mascote 3D, fileira de objetos 3D como as disciplinas conectadas, números e botão",
        descricao="A versão mais visual do lançamento: as partes do produto viram objetos 3D (alvo, dados, conexão, automação) e o mascote (opcional) assina a abertura.",
        assunto="[NOME_DO_PRODUTO]: inscrições abertas", preheader="Inscrições abertas até [DATA_REAL_DE_ENCERRAMENTO].", moldura=True, rodape_estilo="escuro",
        variaveis="[NOME_DO_PRODUTO] [DATA_REAL_DE_ENCERRAMENTO] (só data real) [NUMERO_1..3] [LEGENDA_1..3] · [LINK_CTA]",
        linhas=[topo("faixa"),
                secao(f'<div align="center"><img class="img-m" src="{IMG}mascote-3d.png" width="220" alt="Mascote da marca" style="display:block; width:220px; max-width:100%; height:auto; border:0; margin:0 auto;"></div>' + gap(24) +
                      f'<div align="center">' + pilula("Inscrições abertas", escuro=True) + gap(16) + h1("[PROMESSA_EM_UMA_FRASE]", cor=W, tam=38, xl=True, mb=12) +
                      T("p", "[NOME_DO_PRODUTO]: [DE_ONDE_O_CLIENTE_PARTE] para [ONDE_O_CLIENTE_CHEGA].", tam=17, lh=1.6, cor=W, mb=28) +
                      botao("Garantir minha vaga", "[LINK_CTA]", centro=True) + gap(12) + T("p", "Inscrições abertas até [DATA_REAL_DE_ENCERRAMENTO].", tam=13, lh=1.5, cor=VC, mb=0) + '</div>',
                      fundo="k", pad="48px 40px 48px 40px"),
                secao(rotulo("O que se conecta") + h2("[AS_QUATRO_PARTES_DO_PRODUTO] no mesmo caminho", mb=20) + objetos + gap(28) +
                      numeros([("[NUMERO_1]", "[LEGENDA_1]"), ("[NUMERO_2]", "[LEGENDA_2]"), ("[NUMERO_3]", "[LEGENDA_3]")]), pad="40px 40px 32px 40px"), fio(),
                secao(assin(despedida="Abraço,"), pad="32px 40px 40px 40px")])

def gerar():
    vitrine_ferramenta(); bento_boas_vindas(); app_lembrete_evento(); painel_progresso(); ingresso_evento(); recibo_pedido()
    revista_mensal(); nps(); certificado(); acesso_seguro(); gravacao(); onboarding_dia1(); material_rico(); cupom_3d(); indicacao(); lancamento_imersivo()
