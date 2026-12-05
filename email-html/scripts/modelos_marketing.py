"""E-mails de marketing: conversão (três níveis) e a biblioteca por etapa do funil, produto e campanha.

Cada modelo declara FUNIL, ESTRUTURA (AIDA, PAS, BAB, 4Ps, FAB, curadoria…), o MAPA estrutura → bloco e os GATILHOS
(lente de copy; vocabulário de gatilhos: 7 pecados · vaidade, preguiça, ganância,
luxúria, gula, inveja, ira; 7 elementos da criança · amor, diversão, liberdade, curiosidade, pertencimento, recompensa,
segurança). Gatilho é lente de copy, não truque: nada de urgência ou escassez inventada. Prazo, preço, vaga, bônus e
garantia só com valor real, por isso entram como variável: preencha com os dados do seu negócio (campos `oferta.*` do
contexto do projeto). Todo conteúdo dos exemplos é fictício e de nichos variados (curso, loja, clínica, SaaS, serviço):
troque pelo seu; a estrutura é o que fica."""
from molde import *

CAMP = "[CAMPANHA]"   # a ação, igual em todos os canais (registre no padrão de UTM do projeto, skill padrao-de-utm)

def L(caminho, conteudo, midia="promocional", campanha=CAMP):
    return url(caminho, midia, campanha, conteudo)

def gap(h=24):
    return f'<div style="height:{h}px; line-height:{h}px; font-size:1px;">&nbsp;</div>'

VAR_MKT = "[PRIMEIRO_NOME] (com fallback) · [CAMPANHA] (padrão de UTM) · [LINK_PREFERENCIAS] e [LINK_DESCADASTRO] (central de preferências e cancelamento da plataforma de disparo; o cancelamento tem de funcionar em um clique)"

def mkt(nome, *, grupo, funil, estrutura, mapa, gatilhos, descricao, assunto, preheader, linhas, variaveis="", moldura=False,
        midia="promocional", campanha=CAMP, rodape_estilo="claro", promocao=False):
    linhas = linhas + [rodape(MOTIVO_MARKETING, True, L("/", "rodape", midia, campanha), rodape_estilo)]
    montar(nome, assunto=assunto, preheader=preheader, linhas=linhas, grupo=grupo, tipo=f"marketing · {grupo.lower()}",
           funil=funil, estrutura=estrutura, mapa=mapa, gatilhos=gatilhos, descricao=descricao, moldura=moldura,
           variaveis=(variaveis + " · " if variaveis else "") + VAR_MKT, promocao=promocao)

def assin(midia="promocional", campanha=CAMP, **kw):
    return assinatura(link_site=L("/", "assinatura", midia, campanha), **kw)

# ===================================================================================== conversão · três níveis
def conversao():
    comum = dict(grupo="Fundo · conversão", funil="Fundo · primeiro envio de conversão (até 90 palavras no direto e no padrão)",
                 estrutura="PAS (problema, agitação, solução)", gatilhos="Curiosidade · Vaidade (reconhece quem já faz) · Segurança",
                 assunto="O que falta entre [PROBLEMA] e [RESULTADO]",
                 preheader="[PROMESSA_EM_UMA_FRASE]",
                 variaveis="[PROBLEMA] [RESULTADO] [PROMESSA_EM_UMA_FRASE] [NOME_DO_PRODUTO] [LINK_CTA] (página da oferta, com UTM)")
    mkt("modelo-email-conversao-direto.html", **comum, descricao="Carta curta de quem assina, um link no texto. A versão que mais parece e-mail de pessoa.",
        mapa="P: o problema que ninguém explicou · A: o custo de seguir assim · S: o produto e o critério · link",
        linhas=[topo("carta"), secao(
            p("Oi, [PRIMEIRO_NOME].", mb=20) +
            p("Você já faz [O_QUE_O_PUBLICO_JA_FAZ]. O que quase ninguém explica é [O_QUE_FALTA]: [SINTOMA_1], [SINTOMA_2].") +
            p("[NOME_DO_PRODUTO] resolve isso com [DIFERENCIAL_EM_UMA_FRASE]. Não adianta [ESFORCO_QUE_NAO_RESOLVE] se falta [CRITERIO_QUE_FALTA].", mb=20) +
            p(seta("Ver como funciona [NOME_DO_PRODUTO]", "[LINK_CTA]", tam=16), mb=28) + assin(despedida="Abraço,"),
            pad="0 40px 40px 40px")])
    mkt("modelo-email-conversao.html", **comum, descricao="Cabeçalho claro, título no corpo, um botão e assinatura com foto.", promocao=True,
        mapa="rótulo + título (P) · parágrafo 1 (A) · parágrafo 2 com destaque (S) · botão",
        linhas=[topo("claro"), secao(
            rotulo("[NOME_DO_PRODUTO]") + h1("[PROMESSA_EM_UMA_FRASE]") + lead("[DE_ONDE_O_CLIENTE_PARTE] para [ONDE_O_CLIENTE_CHEGA].", mb=24) +
            p("[PRIMEIRO_NOME], você já faz [O_QUE_O_PUBLICO_JA_FAZ]. O que ninguém explicou foi [O_QUE_FALTA]: [SINTOMA_1], [SINTOMA_2].") +
            p("[NOME_DO_PRODUTO] reúne [O_QUE_ESTA_INCLUIDO] num caminho só. " + destaque("Não adianta [ESFORCO_QUE_NAO_RESOLVE] se falta [CRITERIO_QUE_FALTA]."), mb=28) +
            botao("Ver como funciona", "[LINK_CTA]"), pad="40px 40px 40px 40px"),
            secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")])
    mkt("modelo-email-conversao-elaborado.html", **{**comum, "funil": "Fundo · novo argumento (passa de 90 palavras: não use no primeiro envio)"},
        descricao="Moldura, degradê, faixa antes e depois, grade das partes do produto e citação verificada (só com fonte real).", moldura=True, rodape_estilo="escuro",
        mapa="destaque (P) · antes × depois (A) · grade das partes + citação (S) · botão",
        linhas=[topo("faixa"),
                secao(pilula("[NOME_DO_PRODUTO]", escuro=True) + gap(20) + h1("[PROMESSA_EM_UMA_FRASE]", cor=W, tam=38) +
                      p("[DE_ONDE_O_CLIENTE_PARTE] para [ONDE_O_CLIENTE_CHEGA].", cor=W, tam=18, mb=0), fundo="v", pad="56px 40px 52px 40px"),
                secao(p("[PRIMEIRO_NOME], você já faz [O_QUE_O_PUBLICO_JA_FAZ]. O que ninguém explicou foi [O_QUE_FALTA]: [SINTOMA_1], [SINTOMA_2], [SINTOMA_3].", mb=0), pad="40px 40px 32px 40px"),
                secao(rotulo("A virada") + h2("De [PERFIL_ANTES] a [PERFIL_DEPOIS]", mb=24) +
                      antes_depois("[PERFIL_ANTES]", ["[COMPORTAMENTO_ANTES_1]", "[COMPORTAMENTO_ANTES_2]", "[COMPORTAMENTO_ANTES_3]"],
                                   "[PERFIL_DEPOIS]", ["[COMPORTAMENTO_DEPOIS_1]", "[COMPORTAMENTO_DEPOIS_2]", "[COMPORTAMENTO_DEPOIS_3]"]),
                      pad="8px 40px 40px 40px"),
                secao(rotulo("O que está incluído", cor=VC) + h2("As partes de [NOME_DO_PRODUTO], num mapa só", cor=W, mb=24) + grade_temas(), fundo="k", pad="40px 36px 40px 36px"),
                secao(citacao("[FRASE_REAL_DE_CLIENTE_OU_DO_FUNDADOR_COM_FONTE]",
                              "[AUTOR_DA_CITACAO]", "[FONTE_DA_CITACAO]"), pad="40px 40px 32px 40px"),
                secao(botao("Ver como funciona", "[LINK_CTA]"), pad="0 40px 40px 40px"), fio(),
                secao(assin(despedida="Abraço,"), pad="32px 40px 40px 40px")])

# ===================================================================================== topo de funil
def topo_newsletter():
    camp, m = CAMP, "newsletter"
    destaque_ = colunas([
        f'<a href="{L("/blog/[SLUG_DO_DESTAQUE]/", "imagem", m)}" target="_blank"><img class="img-m" src="[URL_IMAGEM_DO_DESTAQUE]" width="200" height="133" alt="[ALT_DA_IMAGEM_DO_DESTAQUE]" style="display:block; width:200px; height:auto; border-radius:12px; border:0;"></a>',
        f'<p style="margin:0 0 10px 0;">{pilula_tema("[TEMA_DO_DESTAQUE]", tema(1)[1])}</p>' + rotulo("Artigo", cor=VE, mb=4) +
        h2("[TITULO_DO_DESTAQUE]", tam=21, mb=8) +
        T("p", "[RESUMO_DO_DESTAQUE_EM_UMA_OU_DUAS_FRASES]", tam=15, lh=1.55, mb=12) +
        seta("Ler o artigo", L("/blog/[SLUG_DO_DESTAQUE]/", "link-texto", m))], gap=24, larguras=["200", "100%"])
    itens = [
        item_conteudo(GLIFO["glossario"], tema(2)[1], "[TEMA_DO_ITEM_1]", "Guia", "[TITULO_DO_ITEM_1]",
                      "[RESUMO_DO_ITEM_1: o que a pessoa aprende ou ganha, em uma ou duas frases]",
                      L("/[CAMINHO_DO_ITEM_1]/", "link-texto", m), "Ler o guia"),
        item_conteudo(GLIFO["ferramenta"], tema(3)[1], "[TEMA_DO_ITEM_2]", "Ferramenta", "[TITULO_DO_ITEM_2]",
                      "[RESUMO_DO_ITEM_2]",
                      L("/[CAMINHO_DO_ITEM_2]/", "link-texto", m), "Abrir a ferramenta"),
        item_conteudo(GLIFO["noticia"], tema(4)[1], "[TEMA_DO_ITEM_3]", "Novidade", "[TITULO_DO_ITEM_3]",
                      "[RESUMO_DO_ITEM_3: fato, data e o que muda para o leitor]",
                      L("/[CAMINHO_DO_ITEM_3]/", "link-texto", m), "Ler a novidade")]
    byline = linha_icone(foto(40, anel=False), T("p", forte(FUNDADOR["nome"] or EMPRESA["nome"]), tam=14, lh=1.3, mb=0) + T("p", "Edição [NUMERO_DA_EDICAO]", tam=13, lh=1.3, cor=VE, mb=0), gap=12, valign="middle") if FOTO else \
        T("p", forte(FUNDADOR["nome"] or EMPRESA["nome"]) + " · Edição [NUMERO_DA_EDICAO]", tam=14, lh=1.3, mb=0)
    corpo_itens = "".join(f'<div class="bd" style="border-top:1px solid {VC}; padding:24px 0;">{i}</div>' for i in itens)
    mkt("email-topo-newsletter.html", grupo="Topo · newsletter", funil="Topo · relacionamento recorrente com a base",
        estrutura="Curadoria (destaque + três itens curtos)", mapa="byline e abertura · destaque com imagem · itens com ícone, tema e link · despedida",
        gatilhos="Curiosidade · Pertencimento (a mesma leitura da comunidade) · Preguiça (a seleção vem pronta)",
        descricao="Newsletter de curadoria: destaque com imagem, três itens com ícone e a cor do tema de cada um (marca.json → email.temas).",
        assunto="[DESTAQUE_DA_EDICAO] e mais três leituras", preheader="Quatro leituras da semana: um artigo, um guia, uma ferramenta e uma novidade.",
        midia=m, variaveis="[DATA_DA_EDICAO] [NUMERO_DA_EDICAO] [DESTAQUE_DA_EDICAO] e os campos [..._DO_DESTAQUE] / [..._DO_ITEM_n] · campanha da série no padrão newsletter-aaaa-mm-dd",
        linhas=[topo("claro", "Newsletter · [DATA_DA_EDICAO]"),
                secao(byline + gap(20) + p("[PRIMEIRO_NOME], a seleção desta semana vai de [ASSUNTO_A] a [ASSUNTO_B]. Quatro leituras, um fio em comum: [FIO_EM_COMUM].", mb=0), pad="32px 40px 32px 40px"),
                secao(cartao(destaque_, pad="24px"), pad="0 40px 16px 40px"),
                secao(corpo_itens, pad="0 40px 8px 40px"), fio(),
                secao(assin(m, despedida="Até a próxima edição,"), pad="32px 40px 40px 40px")])

def topo_boas_vindas():
    m, camp = "automacao", "perene-boas-vindas"
    def porta(glifo, titulo, texto, caminho, acao):
        return cartao(icone(glifo, V) + gap(16) + h3(titulo) + T("p", texto, tam=15, lh=1.55, mb=14) + seta(acao, L(caminho, "link-texto", m, camp)), pad="24px")
    grade = (colunas([porta(GLIFO["artigo"], "[PORTA_1]", "[DESCRICAO_DA_PORTA_1: o que a pessoa encontra e por que importa]", "/[CAMINHO_1]/", "[ACAO_1]"),
                      porta(GLIFO["glossario"], "[PORTA_2]", "[DESCRICAO_DA_PORTA_2]", "/[CAMINHO_2]/", "[ACAO_2]")]) +
             gap(16) +
             colunas([porta(GLIFO["ferramenta"], "[PORTA_3]", "[DESCRICAO_DA_PORTA_3]", "/[CAMINHO_3]/", "[ACAO_3]"),
                      porta(GLIFO["noticia"], "[PORTA_4]", "[DESCRICAO_DA_PORTA_4]", "/[CAMINHO_4]/", "[ACAO_4]")]))
    canal = cartao(rotulo("Comunidade", cor=VC) + h3("Prefere acompanhar pelo [CANAL_DA_COMUNIDADE]?", cor=W) +
                   T("p", f"O canal de {EMPRESA['nome']} avisa quando sai coisa nova.", tam=15, lh=1.55, cor=W, mb=20) +
                   botao("Entrar no canal", "[LINK_DO_CANAL]", "branco", cheio_m=False), fundo="k", pad="28px")
    mkt("email-topo-boas-vindas.html", grupo="Topo · boas-vindas", funil="Topo · primeiro e-mail depois do cadastro (régua automática)",
        estrutura="Mapa de boas-vindas (o que existe, por onde começar, próximo passo)", mapa="destaque de boas-vindas · quatro portas · comunidade · menção leve à oferta principal",
        gatilhos="Pertencimento · Liberdade (escolha por onde entrar) · Recompensa (o que já está aberto e é gratuito)",
        descricao="Grade 2 × 2 com ícones, cartão escuro da comunidade e menção leve à oferta. Moldura com faixa escura.",
        assunto=f"Boas-vindas a {EMPRESA['nome']}", preheader="O que já está aberto e por onde começar.", midia=m, campanha=camp, moldura=True,
        linhas=[topo("faixa"),
                secao(pilula("Boas-vindas", escuro=True) + gap(20) + h1("Que bom ter você por aqui, [PRIMEIRO_NOME]", cor=W, tam=34) +
                      p("A partir de agora você recebe [O_QUE_A_PESSOA_RECEBE]. Antes, um mapa do que já está aberto para você.", cor=W, tam=17, mb=0),
                      fundo="v", pad="52px 40px 48px 40px"),
                secao(rotulo("Por onde começar") + h2("Quatro portas abertas", mb=24) + grade, pad="40px 40px 32px 40px"),
                secao(canal, pad="0 40px 32px 40px"),
                secao(p(f"Uma última coisa: {EMPRESA['nome']} também tem [OFERTA_PRINCIPAL], para quem quer [RESULTADO_DA_OFERTA]. Quando fizer sentido, ela está " + link("aqui", "[LINK_CTA]") + ".", mb=0),
                      pad="0 40px 32px 40px"), fio(),
                secao(assin(m, camp, despedida="Abraço,"), pad="32px 40px 40px 40px")],
        variaveis="[LINK_CTA] (oferta principal) [LINK_DO_CANAL] [PORTA_1..4] [CAMINHO_1..4]")

def topo_diagnostico():
    caixa = cartao(h3("Se você se viu em dois deles, o que falta não é [A_SOLUCAO_QUE_NAO_RESOLVE].", cor=W, tam=19, mb=10) +
                   T("p", "É [O_QUE_REALMENTE_FALTA]. É isso que [NOME_DO_PRODUTO] organiza, em [FORMATO_DO_PRODUTO].", tam=15, lh=1.6, cor=W, mb=24) +
                   botao("Ver como funciona", "[LINK_CTA]"), fundo="k", pad="32px")
    mkt("email-topo-diagnostico.html", grupo="Topo · diagnóstico", funil="Topo para meio · nutrição de quem baixou material ou lê o blog",
        estrutura="PAS em lista numerada (problema nomeado em três sinais, agitação na consequência, solução no fechamento)",
        mapa="título-pergunta · três sinais numerados (P e A) · caixa escura com a saída (S) · botão",
        gatilhos="Curiosidade (será que sou eu?) · Vaidade (quem já faz se reconhece) · Segurança (nomear o problema alivia)",
        descricao="Lista com o número de passo do design system (fino e grande) e caixa escura de fechamento.",
        assunto="Três sinais de que você bateu no teto", preheader="Se dois deles parecem familiares, o problema não é o que você está tentando.",
        linhas=[topo("claro"),
                secao(rotulo("Diagnóstico") + h1("Três sinais de que você bateu no teto") + p("[PRIMEIRO_NOME], quem já [O_QUE_O_PUBLICO_JA_FAZ] costuma reconhecer pelo menos um destes.", mb=8) +
                      numerados([("[SINAL_1]", "[CONSEQUENCIA_DO_SINAL_1]"),
                                 ("[SINAL_2]", "[CONSEQUENCIA_DO_SINAL_2]"),
                                 ("[SINAL_3]", "[CONSEQUENCIA_DO_SINAL_3]")]), pad="40px 40px 32px 40px"),
                secao(caixa, pad="0 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")],
        variaveis="[LINK_CTA] [SINAL_1..3] [CONSEQUENCIA_DO_SINAL_1..3] [A_SOLUCAO_QUE_NAO_RESOLVE] [O_QUE_REALMENTE_FALTA]")

def topo_conteudo_tema():
    m = "newsletter"
    cor_tema = tema(2)[1]
    faixa = f'<div style="height:6px; line-height:6px; font-size:1px; background-color:{cor_tema}; border-radius:6px; width:64px;">&nbsp;</div>'
    texto = (T("p", "[RESUMO_DO_CONTEUDO: o que a pessoa vai aprender, em uma ou duas frases]", tam=16, lh=1.6, mb=16) +
             lista_icones(["[O_QUE_ELA_LEVA_1]", "[O_QUE_ELA_LEVA_2]", "[O_QUE_ELA_LEVA_3]"],
                          cor=cor_tema, tam=22, mb=10, fonte_txt=15))
    mkt("email-topo-conteudo-tema.html", grupo="Topo · conteúdo por tema", funil="Topo · distribuição de um conteúdo para a base",
        estrutura="AIDA (atenção na faixa e no título, interesse no resumo, desejo no que o leitor leva, ação no botão)",
        mapa="faixa e pílula do tema + título (A) · resumo (I) · lista do que o conteúdo entrega (D) · botão na cor do tema (A)",
        gatilhos="Curiosidade · Preguiça (o atalho para não refazer trabalho) · Recompensa (leitura gratuita)",
        descricao="E-mail tematizado pela cor do tema (marca.json → email.temas): faixa, pílula, marcadores e contorno do botão na cor do tema.",
        assunto="[TITULO_DO_CONTEUDO]: [PROMESSA_CURTA]", preheader="[PREHEADER_COM_O_GANHO_DO_LEITOR]", midia=m,
        variaveis="[TEMA] [TITULO_DO_CONTEUDO] [SUBTITULO] [RESUMO_DO_CONTEUDO] [O_QUE_ELA_LEVA_1..3] [URL_IMAGEM] [ALT_DA_IMAGEM] [SLUG]",
        linhas=[topo("claro"),
                secao(faixa + gap(24) + f'<p style="margin:0 0 16px 0;">{pilula_tema("[TEMA]", cor_tema)}</p>' +
                      h1("[TITULO_DO_CONTEUDO]") + lead("[SUBTITULO]", mb=28) +
                      colunas([texto, f'<a href="{L("/blog/[SLUG]/", "imagem", m)}" target="_blank"><img class="img-m" src="[URL_IMAGEM]" width="200" height="133" alt="[ALT_DA_IMAGEM]" style="display:block; width:200px; height:auto; border-radius:12px; border:0;"></a>'],
                              gap=24, larguras=["100%", "200"]), pad="40px 40px 32px 40px"),
                secao(botao("Ler o conteúdo completo", L("/blog/[SLUG]/", "botao-principal", m), "escuro", cor=cor_tema), pad="0 40px 40px 40px"), fio(),
                secao(assin(m, despedida="Boa leitura,"), pad="32px 40px 40px 40px")])

# ===================================================================================== meio de funil
def meio_convite_evento():
    inscr = "[LINK_INSCRICAO]"
    quem = cartao(rotulo("Quem conduz", cor=VE) + assinatura(None, link_site=L("/", "assinatura"), tam=72, cargo=FUNDADOR["cargo"] or "[CARGO_DE_QUEM_CONDUZ]"), pad="24px")
    mkt("email-meio-convite-evento.html", grupo="Meio · convite para evento", funil="Meio · convite #1 para evento ao vivo (aula, webinar, demonstração, visita)",
        estrutura="AIDA de evento (data no primeiro bloco, percurso, quem conduz, CTA duas vezes)",
        mapa="destaque com título e promessa (A) · data e local (I) · percurso em três tópicos (D) · quem conduz · botão e link (A)",
        gatilhos="Curiosidade · Pertencimento (evento ao vivo com o grupo) · Recompensa (o que se leva do evento)",
        descricao="Convite com bloco de data, percurso numerado e cartão de quem conduz, com foto.",
        assunto="Ao vivo: [TEMA_DO_EVENTO]", preheader="[DATA_LOCAL], às [HORARIO_LOCAL] ([FUSO_HORARIO]). O que você leva do evento está aqui dentro.", moldura=True,
        variaveis="[TEMA_DO_EVENTO] [TITULO_DO_EVENTO] [PROMESSA_DO_EVENTO] [DATA_LOCAL] [DIA] [MES] [HORARIO_LOCAL] [FUSO_HORARIO] [PLATAFORMA] [GRATUITO_OU_VALOR] [TOPICO_1..3] [DETALHE_1..3] [LINK_INSCRICAO] (com UTM)",
        linhas=[topo("faixa"),
                secao(pilula("Ao vivo", escuro=True) + gap(20) + h1("[TITULO_DO_EVENTO]", cor=W, tam=36) + p("[PROMESSA_DO_EVENTO]", cor=W, tam=17, mb=0), fundo="v", pad="52px 40px 48px 40px"),
                secao(data_bloco("[MES]", "[DIA]", [("Quando", "[DATA_LOCAL], às [HORARIO_LOCAL] ([FUSO_HORARIO])"), ("Onde", "Online, no [PLATAFORMA]"), ("Inscrição", "[GRATUITO_OU_VALOR]")]) + gap(28) +
                      botao("Garantir minha vaga", inscr), pad="40px 40px 40px 40px"), fio(),
                secao(rotulo("O que você vai ver") + h2("O percurso", mb=8) +
                      numerados([("[TOPICO_1]", "[DETALHE_1]"), ("[TOPICO_2]", "[DETALHE_2]"), ("[TOPICO_3]", "[DETALHE_3]")]), pad="32px 40px 32px 40px"),
                secao(quem, pad="0 40px 32px 40px"),
                secao(p("Ficou com vontade de ir? " + link("Garantir minha vaga", inscr) + ".", mb=0), pad="0 40px 40px 40px")])

def meio_comparativo():
    mkt("email-meio-comparativo.html", grupo="Meio · comparativo", funil="Meio · novo argumento para quem abriu e não clicou",
        estrutura="BAB (before, after, bridge: antes, depois e a ponte)", mapa="título · antes · depois · a ponte (o produto) · botão",
        gatilhos="Vaidade (a pessoa que você quer ser) · Liberdade (decidir pelo critério) · Segurança (defender a decisão)",
        descricao="Dois cartões lado a lado, vazado e de marca, que empilham no celular.",
        assunto="[PERFIL_ANTES] ou [PERFIL_DEPOIS]?", preheader="A diferença não está no que você sabe fazer.",
        linhas=[topo("claro"),
                secao(rotulo("Antes e depois") + h1("A diferença não está no que você sabe fazer") +
                      p("[PRIMEIRO_NOME], duas pessoas podem ter as mesmas ferramentas e entregar resultados muito diferentes. O que separa as duas é [O_QUE_SEPARA].", mb=0), pad="40px 40px 32px 40px"),
                secao(antes_depois("Antes", ["[COMPORTAMENTO_ANTES_1]", "[COMPORTAMENTO_ANTES_2]", "[COMPORTAMENTO_ANTES_3]"],
                                   "Depois", ["[COMPORTAMENTO_DEPOIS_1]", "[COMPORTAMENTO_DEPOIS_2]", "[COMPORTAMENTO_DEPOIS_3]"]), pad="0 40px 32px 40px"),
                secao(rotulo("A ponte") + h2("Como se atravessa") +
                      p("[NOME_DO_PRODUTO] leva você de um lado ao outro: primeiro [PRIMEIRO_PASSO_DA_PONTE], depois [SEGUNDO_PASSO_DA_PONTE].", mb=24) +
                      botao("Ver como funciona", "[LINK_CTA]"), pad="8px 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")],
        variaveis="[LINK_CTA] [NOME_DO_PRODUTO] [PERFIL_ANTES] [PERFIL_DEPOIS] [COMPORTAMENTO_ANTES_1..3] [COMPORTAMENTO_DEPOIS_1..3] [O_QUE_SEPARA]")

def meio_objecoes():
    def qa(pergunta, resposta):
        return linha_icone(icone(GLIFO["pergunta"], V, 32, raio=16, fonte=15), h3(pergunta, mb=6) + T("p", resposta, tam=15, lh=1.6, mb=0), gap=16)
    pares = [("[OBJECAO_1: ex.: É só para quem já tem experiência?]", "[RESPOSTA_1: curta e verdadeira; diga também para quem NÃO serve]"),
             ("[OBJECAO_2: ex.: Quanto tempo preciso dedicar?]", "[RESPOSTA_2]"),
             ("[OBJECAO_3: ex.: E se não funcionar para o meu caso?]", "[RESPOSTA_3: garantia, política de reembolso ou teste, só se for real]"),
             ("Quanto custa e como funciona o acesso?", "[PRECO_E_CONDICOES]. O acesso é por [FORMA_DE_ACESSO].")]
    corpo = "".join(f'<div class="bd" style="{"border-top:1px solid " + VC + ";" if i else ""} padding:24px 0;">{qa(q, a)}</div>' for i, (q, a) in enumerate(pares))
    mkt("email-meio-objecoes.html", grupo="Meio · objeções", funil="Meio · quem visitou a página da oferta e não comprou",
        estrutura="Objeção → resposta (perguntas reais, respostas curtas, sem rodeio)", mapa="título · quatro perguntas com ícone · botão",
        gatilhos="Segurança (tirar a dúvida que trava) · Preguiça (decidir sem pesquisar) · Pertencimento (para quem é e para quem não é)",
        descricao="Lista de perguntas e respostas com ícone de pergunta. Use as objeções que seu time de vendas e seu suporte realmente ouvem. Preço e condições ficam em variável até haver valor real.",
        assunto="As perguntas que mais ouço sobre [NOME_DO_PRODUTO]", preheader="[PERGUNTA_MAIS_COMUM]? [OUTRA_PERGUNTA]? Respondo aqui.",
        linhas=[topo("claro"),
                secao(rotulo("Perguntas e respostas") + h1("Antes de decidir, as perguntas que mais ouço") +
                      p("[PRIMEIRO_NOME], se alguma destas está na sua cabeça, a resposta vem curta.", mb=8) + corpo, pad="40px 40px 24px 40px"),
                secao(botao("Ver [NOME_DO_PRODUTO] por dentro", "[LINK_CTA]"), pad="0 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")],
        variaveis="[LINK_CTA] [NOME_DO_PRODUTO] [OBJECAO_1..3] [RESPOSTA_1..3] [PRECO_E_CONDICOES] [FORMA_DE_ACESSO]")

def meio_manifesto():
    mkt("email-meio-manifesto.html", grupo="Meio · manifesto", moldura=True, funil="Meio · posicionamento para a base morna",
        estrutura="Manifesto pela negação da marca (para quem não é, para quem é, a crença, o convite)",
        mapa="frase-manifesto em fundo escuro · não é pra você que · é pra você que · citação · botão",
        gatilhos="Pertencimento (o grupo de quem pensa assim) · Ira (contra o que a marca rejeita) · Vaidade (é pra quem já faz)",
        descricao="Abertura tipográfica grande em fundo escuro, duas listas com ícone e a citação com fonte de quem assina.",
        assunto=f"{EMPRESA['nome']} não é pra todo mundo", preheader="E isso é de propósito.",
        linhas=[topo("faixa"),
                secao(rotulo("Manifesto", cor=VC, mb=20) + h1(f"{EMPRESA['nome']} não é pra você que [O_QUE_A_MARCA_REJEITA].", cor=W, tam=40, mb=0, xl=True), fundo="k", pad="16px 40px 56px 40px"),
                secao(h2("Não é pra você que", mb=16) +
                      lista_icones(["[NAO_E_PRA_VOCE_1];", "[NAO_E_PRA_VOCE_2];", "[NAO_E_PRA_VOCE_3]."], glifo=GLIFO["x"], cor=VE) +
                      gap(16) + h2("É pra você que", mb=16) +
                      lista_icones(["[E_PRA_VOCE_1];", "[E_PRA_VOCE_2];", "[E_PRA_VOCE_3]."]),
                      pad="48px 40px 24px 40px"),
                secao(citacao("[A_CRENCA_DA_MARCA_NAS_PALAVRAS_DE_QUEM_ASSINA]",
                              "[AUTOR_DA_CITACAO]", "[FONTE_DA_CITACAO]"), pad="16px 40px 32px 40px"),
                secao(botao("Ver se é pra você", "[LINK_CTA]"), pad="0 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")],
        variaveis="[LINK_CTA] [O_QUE_A_MARCA_REJEITA] [NAO_E_PRA_VOCE_1..3] [E_PRA_VOCE_1..3] [A_CRENCA_DA_MARCA_NAS_PALAVRAS_DE_QUEM_ASSINA] [AUTOR_DA_CITACAO] [FONTE_DA_CITACAO]")

# ===================================================================================== fundo de funil
def fundo_oferta():
    preco = cartao(rotulo("Investimento", cor=VE, mb=8) + T("p", "[PRECO]", tam=40, peso=700, lh=1.1, mb=6, extra="letter-spacing:-1px;") +
                   T("p", "[PARCELAMENTO]", tam=15, lh=1.5, mb=16) +
                   linha_icone(icone(GLIFO["check"], V, 24, raio=12, fonte=12), T("p", forte("Garantia: ") + "[GARANTIA]", tam=14, lh=1.5, mb=0), gap=10, valign="middle"),
                   pad="28px", borda=V, largura_borda=2)
    mkt("email-fundo-oferta.html", grupo="Fundo · oferta", funil="Fundo · oferta para quem já conhece o produto",
        estrutura="AIDA completo (atenção no destaque, interesse no problema, desejo no que está incluído e no preço, ação no botão)",
        mapa="destaque com a condição (A) · parágrafo do problema (I) · lista do que está incluído + cartão de preço e garantia (D) · botão (A)",
        gatilhos="Ganância (o que entra pelo investimento) · Recompensa (bônus reais) · Segurança (garantia e condições claras)",
        descricao="Oferta com lista do que está incluído e cartão de preço com contorno na cor da marca. Tudo que é comercial fica em variável.",
        assunto="[NOME_DO_PRODUTO], com [CONDICAO_DA_OFERTA]", preheader="O que está incluído, quanto custa e como entrar.", promocao=True,
        variaveis="[NOME_DO_PRODUTO] [CONDICAO_DA_OFERTA] [PRECO] [PARCELAMENTO] [GARANTIA] [ITEM_INCLUIDO_1..3] [ACESSO_E_PRAZO] [BONUS_1] [BONUS_2] [LINK_CTA]: só com valor real (campo oferta.* do contexto do projeto)",
        linhas=[topo("claro"),
                secao(pilula("[NOME_DO_PRODUTO]", escuro=True) + gap(20) + h1("[PROMESSA_EM_UMA_FRASE]", cor=W, tam=34) +
                      p("[CONDICAO_DA_OFERTA_EM_UMA_FRASE]", cor=W, tam=17, mb=0), fundo="v", pad="48px 40px 44px 40px", raio=20),
                secao(p("[PRIMEIRO_NOME], quem [SITUACAO_DO_PUBLICO] passa o mês apagando incêndio: [DOR_1], [DOR_2], [DOR_3].", mb=0), pad="40px 40px 32px 40px"),
                secao(rotulo("O que está incluído") + h2("Tudo o que entra na sua compra", mb=20) +
                      lista_icones(["[ITEM_INCLUIDO_1]", "[ITEM_INCLUIDO_2]", "[ACESSO_E_PRAZO]", "[BONUS_1]", "[BONUS_2]"]), pad="0 40px 24px 40px"),
                secao(preco, pad="0 40px 32px 40px"),
                secao(botao("Quero [NOME_DO_PRODUTO]", "[LINK_CTA]"), pad="0 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")])

def fundo_abertura():
    mkt("email-fundo-abertura-turma.html", grupo="Fundo · lançamento", funil="Fundo · abertura das vendas ou inscrições (lançamento do produto)",
        estrutura="4Ps (promessa, imagem, prova, proposta)", mapa="destaque com a promessa · parágrafo que pinta o depois (imagem) · números e citação (prova) · botão e prazo real (proposta)",
        gatilhos="Curiosidade · Vaidade (a pessoa que decide) · Pertencimento (o grupo) · Segurança (prova estrutural, sem depoimento inventado)",
        descricao="Lançamento com prova em números grandes (três números reais do produto) e a citação com fonte.",
        assunto="[NOME_DO_PRODUTO]: inscrições abertas", preheader="Inscrições abertas até [DATA_REAL_DE_ENCERRAMENTO].", moldura=True, rodape_estilo="escuro",
        variaveis="[NOME_DO_PRODUTO] [DATA_REAL_DE_ENCERRAMENTO] (só com data real) · [NUMERO_1] [LEGENDA_1] [NUMERO_2] [LEGENDA_2] [NUMERO_3] [LEGENDA_3] (números verificáveis) · [LINK_CTA]",
        linhas=[topo("faixa"),
                secao(pilula("Inscrições abertas", escuro=True) + gap(20) + h1("[NOME_DO_PRODUTO] abriu as portas", cor=W, tam=38) +
                      p("[PROMESSA_EM_UMA_FRASE]", cor=W, tam=18, mb=0), fundo="v", pad="56px 40px 52px 40px"),
                secao(rotulo("Imagine") + p("[PRIMEIRO_NOME], imagine [CENA_DO_DEPOIS_1]. [CENA_DO_DEPOIS_2]. [CENA_DO_DEPOIS_3].", mb=0),
                      pad="40px 40px 32px 40px"),
                secao(rotulo("O que sustenta a promessa") + gap(8) + numeros([("[NUMERO_1]", "[LEGENDA_1]"), ("[NUMERO_2]", "[LEGENDA_2]"), ("[NUMERO_3]", "[LEGENDA_3]")]), pad="0 40px 32px 40px"), fio(),
                secao(citacao("[CITACAO_REAL_COM_FONTE]",
                              "[AUTOR_DA_CITACAO]", "[FONTE_DA_CITACAO]"), pad="32px 40px 32px 40px"),
                secao(botao("Garantir minha vaga", "[LINK_CTA]") + gap(12) + T("p", "Inscrições abertas até [DATA_REAL_DE_ENCERRAMENTO].", tam=14, lh=1.5, mb=0), pad="0 40px 40px 40px"), fio(),
                secao(assin(despedida="Abraço,"), pad="32px 40px 40px 40px")])

def fundo_ultima_chamada():
    mkt("email-fundo-ultima-chamada.html", grupo="Fundo · última chamada", funil="Fundo · último e-mail da campanha (SÓ com encerramento real)",
        estrutura="Carta curta + P.S. (CTA em link, menção aos e-mails anteriores, P.S. que desarma a pressão)",
        mapa="aviso do prazo · retomada sem argumento novo · link · assinatura · P.S. que desarma a pressão",
        gatilhos="Segurança (sem pressão: se não é o momento, tudo bem) · Preguiça (um clique) · Liberdade",
        descricao="Carta de quem assina, sem cartão nem botão, com P.S. Prazo só se for real.",
        assunto="Encerra hoje às [HORA]", preheader="Este é o último e-mail sobre esta campanha.",
        variaveis="[HORA] [HORA_REAL_DE_ENCERRAMENTO] (só prazo real; urgência inventada é prática enganosa e, em vários países, ilegal) · [NOME_DO_PRODUTO] · [LINK_CTA]",
        linhas=[topo("carta"),
                secao(p("Oi, [PRIMEIRO_NOME].", mb=20) +
                      p("As inscrições de [NOME_DO_PRODUTO] encerram hoje, às [HORA_REAL_DE_ENCERRAMENTO].") +
                      p("Nos últimos e-mails eu falei de [ASSUNTO_DOS_EMAILS_ANTERIORES]. Hoje é só para avisar, sem argumento novo: se fazia sentido para você, é agora.", mb=20) +
                      p(seta("Entrar em [NOME_DO_PRODUTO]", "[LINK_CTA]", tam=16), mb=28) + assin(despedida="Abraço,") + gap(24) +
                      p(forte("P.S.:") + " não adianta entrar por pressão. Se não é o momento, este e-mail não muda isso, e tudo bem.", tam=15, mb=0),
                      pad="0 40px 40px 40px")])

def fundo_carrinho():
    m, camp = "automacao", "perene-checkout-abandonado"
    mkt("email-fundo-carrinho-abandonado.html", grupo="Fundo · carrinho abandonado", funil="Fundo · compra ou inscrição iniciada e não concluída (régua automática)",
        estrutura="PAS curto + ajuda (lembra o passo, oferece resposta à dúvida, retoma)", mapa="lembrete · oferta de ajuda · resumo do pedido · botão",
        gatilhos="Segurança (dúvida tem resposta) · Preguiça (retomar de onde parou)",
        descricao="Lembrete curto com resumo do pedido e botão para retomar. Link do checkout sem UTM.",
        assunto="Sua compra ficou pela metade", preheader="O link para retomar está aqui.", midia=m, campanha=camp,
        variaveis="[NOME_DO_PRODUTO] [PRECO] [LINK_CHECKOUT] (plataforma de pagamento: sem UTM)",
        linhas=[topo("claro"),
                secao(rotulo("Pedido") + h1("Sua compra ficou pela metade") +
                      p("[PRIMEIRO_NOME], você começou a compra de [NOME_DO_PRODUTO] e não concluiu.") +
                      p("Se travou em alguma coisa, como a forma de pagamento ou uma dúvida sobre o produto, é só responder este e-mail.", mb=0), pad="40px 40px 32px 40px"),
                secao(dados([("[NOME_DO_PRODUTO]", "[PRECO]")], cartao_=True), pad="0 40px 32px 40px"),
                secao(botao("Retomar a compra", "[LINK_CHECKOUT]"), pad="0 40px 40px 40px"),
                secao(assin(m, camp, despedida="Abraço,"), pad="0 40px 40px 40px")])

# ===================================================================================== produto
def produto_ferramenta():
    exemplo = "https://seusite.com/?utm_source=newsletter&amp;utm_medium=email&amp;utm_campaign=2026-10-lancamento&amp;utm_content=botao"
    fab = [("[RECURSO_1]", "[VANTAGEM_1].", "[BENEFICIO_1]."),
           ("[RECURSO_2]", "[VANTAGEM_2].", "[BENEFICIO_2]."),
           ("[RECURSO_3]", "[VANTAGEM_3].", "[BENEFICIO_3]."),
           ("[RECURSO_4]", "[VANTAGEM_4].", "[BENEFICIO_4].")]
    linhas_fab = "".join(
        f'<div class="bd" style="{"border-top:1px solid " + VC + ";" if i else ""} padding:20px 0;">' +
        linha_icone(icone(f"{i + 1}", V, 32, raio=16, fonte=14), h3(f, mb=4) + T("p", a + " " + forte(b), tam=15, lh=1.55, mb=0), gap=16) + '</div>'
        for i, (f, a, b) in enumerate(fab))
    mkt("email-produto-lancamento.html", grupo="Produto · lançamento", funil="Topo · lançamento de produto, recurso ou ferramenta gratuita",
        estrutura="FAB (feature, advantage, benefit: o que faz, por que importa, o que muda para você)",
        mapa="destaque com o nome e a promessa · exemplo do resultado · quatro linhas FAB · botão",
        gatilhos="Preguiça (poupa trabalho) · Recompensa · Curiosidade · Segurança (o resultado é verificável)",
        descricao="Lançamento de produto ou recurso: exemplo concreto do resultado (aqui, um link gerado; troque pelo seu: uma tela, um número, um trecho) e quatro linhas FAB numeradas.",
        assunto="Novo: [NOME_DO_LANCAMENTO]", preheader="[PROMESSA_EM_UMA_FRASE]",
        variaveis="[NOME_DO_LANCAMENTO] [PROMESSA_EM_UMA_FRASE] [PROBLEMA_QUE_RESOLVE] [RECURSO_1..4] [VANTAGEM_1..4] [BENEFICIO_1..4] [EXEMPLO_DO_RESULTADO] [LINK_CTA]",
        linhas=[topo("claro"),
                secao(pilula("Novidade", escuro=True) + gap(20) + h1("[NOME_DO_LANCAMENTO]", cor=W, tam=36) +
                      p("[PROMESSA_EM_UMA_FRASE]", cor=W, tam=17, mb=0), fundo="v", pad="48px 40px 44px 40px", raio=20),
                secao(p("[PRIMEIRO_NOME], [PROBLEMA_QUE_RESOLVE]. Este lançamento resolve isso antes de o problema aparecer.", mb=24) +
                      codigo("Exemplo do resultado", exemplo), pad="40px 40px 24px 40px"),
                secao(rotulo("O que faz e o que muda") + linhas_fab, pad="8px 40px 24px 40px"),
                secao(botao("Experimentar agora", L("[CAMINHO_DO_LANCAMENTO]", "botao-principal")), pad="0 40px 40px 40px"), fio(),
                secao(assin(despedida="Um abraço,"), pad="32px 40px 40px 40px")])

def produto_novidade():
    def bloco(glifo, titulo, texto):
        return linha_icone(icone(glifo, V, 40), h3(titulo, mb=4) + T("p", texto, tam=15, lh=1.6, mb=0), gap=16)
    mkt("email-produto-novidade.html", grupo="Produto · novidade", funil="Pós-venda · novidade para quem já é cliente",
        estrutura="Release (o que mudou, por que mudou, como usar)", mapa="pílula e título · resumo · três blocos com ícone · botão",
        gatilhos="Curiosidade · Recompensa (o produto cresceu para quem já está dentro) · Pertencimento",
        descricao="Aviso de novidade de produto com três blocos de ícone. Estrutura das release notes.",
        assunto="Novidade em [NOME_DO_PRODUTO]: [NOME_DA_NOVIDADE]", preheader="O que mudou, por que mudou e como usar.",
        variaveis="[NOME_DA_NOVIDADE] [RESUMO_EM_UMA_FRASE] [AREA_DO_PRODUTO] [O_QUE_MUDOU] [POR_QUE_MUDOU] [COMO_USAR] [LINK_AREA_DO_CLIENTE]",
        linhas=[topo("claro", "Para clientes"),
                secao(f'<p style="margin:0 0 16px 0;">{pilula("Novidade")}&nbsp; {pilula_tema("[AREA_DO_PRODUTO]", V)}</p>' + h1("[NOME_DA_NOVIDADE]") + lead("[RESUMO_EM_UMA_FRASE]", mb=8),
                      pad="40px 40px 24px 40px"),
                secao(cartao(bloco(GLIFO["mais"], "O que mudou", "[O_QUE_MUDOU]") + gap(20) + bloco(GLIFO["pergunta"], "Por que mudou", "[POR_QUE_MUDOU]") + gap(20) +
                             bloco(GLIFO["seta"], "Como usar", "[COMO_USAR]"), pad="28px"), pad="0 40px 32px 40px"),
                secao(botao("Ver na minha conta", "[LINK_AREA_DO_CLIENTE]"), pad="0 40px 40px 40px"),
                secao(assin(despedida="Até breve,"), pad="0 40px 40px 40px")])

def produto_pre_lancamento():
    mkt("email-produto-pre-lancamento.html", grupo="Produto · pré-lançamento", moldura=True, funil="Topo e meio · aquecimento antes de abrir (lista de espera)",
        estrutura="Ciclo aberto (conta o problema, guarda o produto, convida para a lista)",
        mapa="frase em fundo preto · o problema que resolve · o que a lista recebe · botão",
        gatilhos="Curiosidade (ciclo aberto) · Vaidade (saber antes) · Pertencimento (a lista)",
        descricao="Teaser em fundo preto, sem revelar o produto, com lista do que quem entra na espera recebe.",
        assunto=f"Tem coisa nova chegando em {EMPRESA['nome']}", preheader="Quem está na lista fica sabendo antes, com todos os detalhes.",
        variaveis="[PROBLEMA_QUE_RESOLVE] [DATA_DE_ABERTURA] [LINK_LISTA_DE_ESPERA] (com UTM)",
        linhas=[topo("faixa"),
                secao(rotulo("Em breve", cor=VC, mb=20) + h1(f"Uma coisa nova está chegando em {EMPRESA['nome']}.", cor=W, tam=40, xl=True, mb=20) +
                      p("Ainda não dá para contar tudo. Dá para contar o problema que ela resolve.", cor=W, tam=17, mb=0), fundo="k", pad="16px 40px 56px 40px"),
                secao(rotulo("O problema") + lead("[PROBLEMA_QUE_RESOLVE]", mb=28) +
                      rotulo("Quem entra na lista recebe") +
                      lista_icones(["O aviso da abertura antes de todo mundo", "Os detalhes completos: o que é, como funciona e quanto custa", "A data de abertura: [DATA_DE_ABERTURA]"]),
                      pad="48px 40px 24px 40px"),
                secao(botao("Entrar na lista de espera", "[LINK_LISTA_DE_ESPERA]"), pad="0 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")])

# ===================================================================================== campanha
def campanha_promocional():
    cupom = (f'<table role="presentation" align="center" cellpadding="0" cellspacing="0" border="0" style="border-collapse:separate;"><tr>'
             f'<td align="center" style="border:2px dashed {V}; border-radius:14px; padding:18px 32px;">' +
             rotulo("Use o cupom", cor=VE, mb=6) + T("p", "[CUPOM]", tam=28, peso=700, lh=1.1, mb=0, extra="letter-spacing:3px; font-family:'Courier New', Courier, monospace;") +
             '</td></tr></table>')
    mkt("email-campanha-promocional.html", grupo="Campanha · promocional", funil="Fundo · campanha sazonal com cupom",
        estrutura="AIDA promocional (a condição em destaque, o cupom, o que está incluído, um botão)",
        mapa="faixa violeta centralizada com a condição (A) · cupom (I) · parágrafo e lista (D) · botão (A)",
        gatilhos="Ganância (a condição) · Recompensa · Segurança (validade e regra claras, sem letra miúda)",
        descricao="Layout centralizado em faixa violeta com cupom tracejado. Percentual e validade só reais.",
        assunto="[NOME_DA_CAMPANHA]: [CONDICAO] em [NOME_DO_PRODUTO]", preheader="Cupom e validade aqui dentro. Sem letra miúda.", promocao=True,
        variaveis="[NOME_DA_CAMPANHA] [CONDICAO] [PERCENTUAL] [VALIDADE_REAL] [CUPOM] [CONDICOES_DO_CUPOM] [LINK_CTA]",
        linhas=[topo("claro"),
                secao(f'<div align="center">' + rotulo("[NOME_DA_CAMPANHA]", cor=W, mb=16) + h1("[PERCENTUAL]% em [NOME_DO_PRODUTO]", cor=W, tam=40, xl=True, mb=12) +
                      p("Válido até [VALIDADE_REAL].", cor=W, tam=17, mb=0) + '</div>', fundo="vs", pad="56px 40px 52px 40px", raio=20),
                secao(cupom + gap(16) + f'<div align="center">{T("p", "O desconto vale para [CONDICOES_DO_CUPOM].", tam=14, lh=1.5, mb=0)}</div>', pad="40px 40px 32px 40px"), fio(),
                secao(p("[PRIMEIRO_NOME], se você estava esperando o momento certo, a condição é esta:", mb=20) +
                      lista_icones(["[ITEM_INCLUIDO_1]", "[ITEM_INCLUIDO_2]", "[ACESSO_E_PRAZO]"]) + gap(12) +
                      botao("Usar meu cupom", "[LINK_CTA]", centro=True), pad="32px 40px 40px 40px"),
                secao(assin(despedida="Abraço,"), pad="0 40px 40px 40px")])

def campanha_reengajamento():
    mkt("email-campanha-reengajamento.html", grupo="Campanha · reengajamento", funil="Base inativa · limpeza e reativação",
        estrutura="Pergunta de permissão (reconhece o silêncio, pergunta, dá três saídas)", mapa="abertura sem culpa · pergunta · três escolhas · o que acontece sem resposta",
        gatilhos="Liberdade (você escolhe) · Segurança (sem ressentimento) · Pertencimento",
        descricao="Carta com três escolhas: continuar (botão), receber menos (botão vazado) ou sair (link).",
        assunto="Ainda faz sentido a gente aparecer aqui?", preheader="Um clique e a gente ajusta. Sem ressentimento.",
        variaveis="[LINK_CONTINUAR] [LINK_PREFERENCIAS] [PRAZO] (links da plataforma de disparo)",
        linhas=[topo("carta"),
                secao(p("Oi, [PRIMEIRO_NOME].", mb=20) +
                      p("Faz um tempo que você não abre os e-mails de " + EMPRESA["nome"] + ". Tudo bem: caixa de entrada cheia é a regra, não a exceção.") +
                      p("Antes de seguir mandando, a gente prefere perguntar:", mb=24) +
                      botao("Quero continuar recebendo", "[LINK_CONTINUAR]") + gap(12) + botao("Prefiro receber menos", "[LINK_PREFERENCIAS]", "contorno") + gap(16) +
                      p(link("Defina suas preferências de comunicação", "[LINK_PREFERENCIAS]"), tam=15, mb=24) +
                      p("Se você não escolher nada, a gente entende o recado e para de enviar em [PRAZO].", tam=15, mb=28) + assin(despedida="Abraço,"),
                      pad="0 40px 40px 40px")])

def gerar():
    conversao()
    topo_newsletter(); topo_boas_vindas(); topo_diagnostico(); topo_conteudo_tema()
    meio_convite_evento(); meio_comparativo(); meio_objecoes(); meio_manifesto()
    fundo_oferta(); fundo_abertura(); fundo_ultima_chamada(); fundo_carrinho()
    produto_ferramenta(); produto_novidade(); produto_pre_lancamento()
    campanha_promocional(); campanha_reengajamento()
