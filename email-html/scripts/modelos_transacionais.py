"""E-mails transacionais (pedido, cobrança, evento, entrega) em três níveis: direto, padrão e elaborado.
Transacional: dados estruturados do Gmail, rodapé único com preferências de comunicação (mais o que a jurisdição exige, ver molde.rodape), link do site com utm_medium=transacional.
Link para pagamento, agenda ou transportadora NÃO leva UTM."""
from molde import *

CLUB = {"@type": "Organization", "name": EMPRESA["nome"], "url": SITE}   # emissor/loja nos dados estruturados
LD_PEDIDO = {"@context": "http://schema.org", "@type": "Order", "merchant": CLUB, "orderNumber": "[NUMERO_DO_PEDIDO]",
             "orderStatus": "http://schema.org/OrderDelivered", "orderDate": "[DATA_DO_PEDIDO]", "priceCurrency": MOEDA, "price": "[VALOR_TOTAL]",
             "paymentMethod": {"@type": "PaymentMethod", "name": "[FORMA_DE_PAGAMENTO]"}, "customer": {"@type": "Person", "name": "[NOME_COMPLETO]"},
             "acceptedOffer": {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "[NOME_DO_PRODUTO]", "url": SITE},
                               "price": "[VALOR_UNITARIO]", "priceCurrency": MOEDA, "eligibleQuantity": {"@type": "QuantitativeValue", "value": "1"}},
             "url": "[LINK_AREA_DO_CLIENTE]"}
LD_COBRANCA = {"@context": "http://schema.org", "@type": "Invoice", "accountId": "[CODIGO_DO_CLIENTE]", "provider": CLUB,
               "customer": {"@type": "Person", "name": "[NOME_COMPLETO]"}, "paymentDue": "[VENCIMENTO]", "paymentStatus": "PaymentDue",
               "paymentMethod": {"@type": "PaymentMethod", "name": "[FORMA_DE_PAGAMENTO]"},
               "totalPaymentDue": {"@type": "PriceSpecification", "price": "[VALOR_TOTAL]", "priceCurrency": MOEDA},
               "minimumPaymentDue": {"@type": "PriceSpecification", "price": "[VALOR_TOTAL]", "priceCurrency": MOEDA},
               "referencesOrder": {"@type": "Order", "orderNumber": "[NUMERO_DO_PEDIDO]", "merchant": CLUB}}
LD_EVENTO = {"@context": "http://schema.org", "@type": "EventReservation", "reservationNumber": "[NUMERO_DA_INSCRICAO]",
             "reservationStatus": "http://schema.org/Confirmed", "underName": {"@type": "Person", "name": "[NOME_COMPLETO]"},
             "reservationFor": {"@type": "Event", "name": "[NOME_DO_EVENTO]", "startDate": "[INICIO]", "endDate": "[FIM]",
                                "performer": {"@type": "Person", "name": "[NOME_DO_APRESENTADOR]"},
                                "location": {"@type": "Place", "name": "[NOME_DO_LOCAL]", "address": {"@type": "PostalAddress", "streetAddress": "[RUA_E_NUMERO]",
                                             "addressLocality": "[CIDADE]", "addressRegion": "[REGIAO]", "postalCode": "[CODIGO_POSTAL]", "addressCountry": PAIS_ISO}}},
             "url": "[LINK_ACESSO]"}
LD_ENTREGA = {"@context": "http://schema.org", "@type": "ParcelDelivery",
              "deliveryAddress": {"@type": "PostalAddress", "name": "[NOME_DESTINATARIO]", "streetAddress": "[RUA_E_NUMERO]", "addressLocality": "[CIDADE]",
                                  "addressRegion": "[REGIAO]", "postalCode": "[CODIGO_POSTAL]", "addressCountry": PAIS_ISO},
              "expectedArrivalUntil": "[PREVISAO]", "carrier": {"@type": "Organization", "name": "[TRANSPORTADORA]"},
              "itemShipped": {"@type": "Product", "name": "[ITEM_ENVIADO]"}, "trackingNumber": "[CODIGO_DE_RASTREIO]", "trackingUrl": "[LINK_RASTREIO]",
              "partOfOrder": {"@type": "Order", "orderNumber": "[NUMERO_DO_PEDIDO]", "merchant": CLUB}}

MOTIVO_PEDIDO = f"Você recebe este e-mail porque fez um pedido em {EMPRESA['nome']}."
MOTIVO_EVENTO = f"Você recebe este e-mail porque se inscreveu em um evento de {EMPRESA['nome']}."
AJUDA = "Qualquer dúvida, é só responder este e-mail."

TIPOS = {
    "pedido": dict(
        assunto="Pedido [NUMERO_DO_PEDIDO] confirmado", preheader="O comprovante está aqui e o acesso fica na sua área de cliente.",
        tipo="transacional · confirmação de compra (schema Order)", camp="perene-confirmacao-pedido", motivo=MOTIVO_PEDIDO,
        ld=LD_PEDIDO, ld_nota="Order. OrderDelivered = acesso liberado (produto digital); use OrderProcessing se o acesso ainda não saiu. O url gera o botão Ver pedido.",
        cta=("Acessar minha conta", "[LINK_AREA_DO_CLIENTE]"), kicker="Pedido confirmado", h1="Seu pedido está confirmado",
        abre="[PRIMEIRO_NOME], recebemos o pagamento do pedido " + destaque("[NUMERO_DO_PEDIDO]") + ". Este e-mail é o seu comprovante: guarde-o.",
        segue="O acesso a [NOME_DO_PRODUTO] fica na sua área de cliente. Comece por [PRIMEIRO_PASSO]: é o caminho mais curto até o primeiro resultado.",
        dados=[("[NOME_DO_PRODUTO]", SIMBOLO + " [VALOR_UNITARIO]"), ("Forma de pagamento", "[FORMA_DE_PAGAMENTO]"), ("Data do pedido", "[DATA_DO_PEDIDO_LOCAL]")],
        total=("Total", SIMBOLO + " [VALOR_TOTAL]"),
        vars="[PRIMEIRO_NOME] [NOME_COMPLETO] [NUMERO_DO_PEDIDO] [VALOR_TOTAL] [VALOR_UNITARIO] [FORMA_DE_PAGAMENTO] [DATA_DO_PEDIDO] (ISO 8601 no JSON-LD) [DATA_DO_PEDIDO_LOCAL] [LINK_AREA_DO_CLIENTE]. Preço no JSON-LD: número com ponto (497.00)."),
    "cobranca": dict(
        assunto="Sua cobrança vence em [VENCIMENTO_LOCAL]", preheader="Valor, vencimento e o código para pagar, tudo neste e-mail.",
        tipo="transacional · cobrança pendente (schema Invoice)", camp="perene-cobranca", motivo=MOTIVO_PEDIDO,
        ld=LD_COBRANCA, ld_nota="Invoice. O Gmail não marca campo obrigatório; estes descrevem a cobrança.",
        cta=("Pagar a cobrança", "[LINK_PAGAMENTO]"), kicker="Cobrança", h1="Falta só o pagamento",
        abre="[PRIMEIRO_NOME], a cobrança do pedido " + destaque("[NUMERO_DO_PEDIDO]") + " está pronta e vence em [VENCIMENTO_LOCAL].",
        segue="Depois do pagamento, a confirmação chega neste mesmo endereço, com o acesso à sua área de cliente.",
        dados=[("Vencimento", "[VENCIMENTO_LOCAL]"), ("Forma de pagamento", "[FORMA_DE_PAGAMENTO]")], total=("Valor", SIMBOLO + " [VALOR_TOTAL]"),
        vars="[PRIMEIRO_NOME] [NOME_COMPLETO] [CODIGO_DO_CLIENTE] [NUMERO_DO_PEDIDO] [VALOR_TOTAL] [VENCIMENTO] (ISO) [VENCIMENTO_LOCAL] [DIA] [MES] [FORMA_DE_PAGAMENTO] [LINK_PAGAMENTO] [CODIGO_DE_PAGAMENTO]."),
    "evento": dict(
        assunto="Inscrição confirmada: [NOME_DO_EVENTO]", preheader="Data, horário e onde assistir. Vale salvar na agenda agora.",
        tipo="transacional · inscrição em evento (schema EventReservation)", camp="perene-inscricao-evento", motivo=MOTIVO_EVENTO,
        ld=LD_EVENTO, ld_nota="EventReservation. SÓ PARA EVENTO PRESENCIAL: o endereço é obrigatório. Evento online: APAGUE este bloco e mande convite .ics.",
        cta=("Salvar na agenda", "[LINK_AGENDA]"), kicker="Inscrição confirmada", h1="Sua vaga está garantida",
        abre="[PRIMEIRO_NOME], você está na lista de " + destaque("[NOME_DO_EVENTO]") + ". A inscrição é a de número [NUMERO_DA_INSCRICAO].",
        segue="Começamos no horário. Entre alguns minutos antes para não perder a abertura.",
        dados=[("Data", "[DATA_LOCAL]"), ("Horário", "[HORARIO_LOCAL] ([FUSO_HORARIO])"), ("Onde", "[LOCAL_OU_LINK]")], total=None,
        vars="[PRIMEIRO_NOME] [NOME_COMPLETO] [NUMERO_DA_INSCRICAO] [NOME_DO_EVENTO] [INICIO] [FIM] (ISO, ex. 2026-10-20T19:00:00-03:00) [DATA_LOCAL] [DIA] [MES] [HORARIO_LOCAL] [LOCAL_OU_LINK] [NOME_DO_LOCAL] [RUA_E_NUMERO] [CIDADE] [REGIAO] [CODIGO_POSTAL] [LINK_AGENDA] [LINK_ACESSO]."),
    "entrega": dict(
        assunto="Seu [ITEM_ENVIADO] está a caminho", preheader="Código de rastreio e previsão de entrega neste e-mail.",
        tipo="transacional · envio físico (schema ParcelDelivery)", camp="perene-envio-pedido", motivo=MOTIVO_PEDIDO,
        ld=LD_ENTREGA, ld_nota="ParcelDelivery. trackingUrl gera o botão Rastrear pacote.",
        cta=("Acompanhar a entrega", "[LINK_RASTREIO]"), kicker="Envio", h1="Seu pedido saiu para entrega",
        abre="[PRIMEIRO_NOME], o " + destaque("[ITEM_ENVIADO]") + " do pedido [NUMERO_DO_PEDIDO] foi postado e deve chegar até [PREVISAO_LOCAL].",
        segue="O rastreio pode levar algumas horas para mostrar o primeiro movimento depois da postagem.",
        dados=[("Transportadora", "[TRANSPORTADORA]"), ("Código de rastreio", "[CODIGO_DE_RASTREIO]"), ("Entrega em", "[CIDADE]/[REGIAO]")],
        total=("Previsão", "até [PREVISAO_LOCAL]"),
        vars="[PRIMEIRO_NOME] [ITEM_ENVIADO] [NUMERO_DO_PEDIDO] [TRANSPORTADORA] [CODIGO_DE_RASTREIO] [LINK_RASTREIO] [PREVISAO] (ISO) [PREVISAO_LOCAL] [NOME_DESTINATARIO] [RUA_E_NUMERO] [CIDADE] [REGIAO] [CODIGO_POSTAL]."),
}

def _sem_nome(t):
    """Tira o "[PRIMEIRO_NOME], " do começo (a carta já abre com Oi) e devolve a frase com maiúscula."""
    resto = t.split(", ", 1)[1]
    return resto[0].upper() + resto[1:]

def _links(c):
    return url("/", "transacional", c["camp"], "rodape"), url("/", "transacional", c["camp"], "assinatura")

def direto(nome, c):
    site, assin = _links(c)
    linhas_dados = "".join(p(forte(k + ":") + " " + v, mb=4) for k, v in c["dados"] + ([c["total"]] if c["total"] else []))
    corpo = (p("Oi, [PRIMEIRO_NOME].", mb=20) + p(_sem_nome(c["abre"])) +
             f'<div style="padding:4px 0 20px 0;">{linhas_dados}</div>' +
             p(c["segue"]) + p(seta(c["cta"][0], c["cta"][1], tam=16), mb=24) + p(AJUDA, mb=24) + assinatura("Abraço,", assin))
    montar(f"modelo-email-{nome}-direto.html", assunto=c["assunto"], preheader=c["preheader"], grupo="Transacional · direto",
           tipo=c["tipo"] + " · nível DIRETO (carta)", descricao="Carta curta, sem cartão nem botão: dados em linhas e um link no texto.",
           variaveis=c["vars"], jsonld=c["ld"], jsonld_nota=c["ld_nota"],
           linhas=[topo("carta"), secao(corpo, pad="0 40px 40px 40px"), rodape(c["motivo"], False, site, "carta")])

def padrao(nome, c, extra=None):
    site, assin = _links(c)
    blocos = [topo("claro"),
              secao(rotulo(c["kicker"]) + h1(c["h1"]) + p(c["abre"]) + p(c["segue"], mb=0), pad="40px 40px 32px 40px"),
              secao(dados(c["dados"], c["total"]), pad="0 40px 24px 40px")]
    if extra:
        blocos.append(secao(extra, pad="8px 40px 24px 40px"))
    blocos += [secao(botao(*c["cta"]), pad="8px 40px 40px 40px"),
               secao(p(AJUDA, mb=20) + assinatura(None, assin), pad="0 40px 40px 40px"),
               rodape(c["motivo"], False, site)]
    montar(f"modelo-email-{nome}.html", assunto=c["assunto"], preheader=c["preheader"], grupo="Transacional · padrão",
           tipo=c["tipo"] + " · nível PADRÃO", descricao="Cabeçalho claro, título no corpo, cartão de dados e um botão.",
           variaveis=c["vars"], jsonld=c["ld"], jsonld_nota=c["ld_nota"], linhas=blocos)

def elaborado(nome, c, miolo, sub):
    site, assin = _links(c)
    hero = secao(pilula(c["kicker"], escuro=True) + '<div style="height:20px; line-height:20px; font-size:1px;">&nbsp;</div>' +
                 h1(c["h1"], cor=W, tam=36) + p(sub, cor=W, mb=0, tam=17), fundo="v", pad="48px 40px 44px 40px")
    blocos = [topo("faixa"), hero, secao(p(c["abre"], mb=0), pad="40px 40px 32px 40px")] + miolo + [
              secao(botao(*c["cta"]), pad="8px 40px 40px 40px"), fio(),
              secao(p(AJUDA, mb=20) + assinatura(None, assin), pad="32px 40px 40px 40px"),
              rodape(c["motivo"], False, site, "escuro")]
    montar(f"modelo-email-{nome}-elaborado.html", assunto=c["assunto"], preheader=c["preheader"], grupo="Transacional · elaborado",
           tipo=c["tipo"] + " · nível ELABORADO", descricao="Moldura, faixa preta com o logo oficial, destaque em degradê e componentes visuais.",
           variaveis=c["vars"], jsonld=c["ld"], jsonld_nota=c["ld_nota"], moldura=True, linhas=blocos)

def gerar():
    for nome, c in TIPOS.items():
        direto(nome, c)
    padrao("pedido", TIPOS["pedido"])
    padrao("cobranca", TIPOS["cobranca"], codigo("Código para pagar", "[CODIGO_DE_PAGAMENTO]"))
    padrao("evento", TIPOS["evento"])
    padrao("entrega", TIPOS["entrega"])

    t = TIPOS["pedido"]
    elaborado("pedido", t, [
        secao(dados(t["dados"], t["total"]), pad="0 40px 40px 40px"),
        secao(rotulo("Próximos passos") + h2("Do pagamento ao primeiro uso", mb=24) + passos([
            ("Pagamento confirmado", "Pedido [NUMERO_DO_PEDIDO] registrado.", "feito"),
            ("Acesse a área de cliente", "É lá que fica tudo o que você comprou.", "agora"),
            ("Comece por [PRIMEIRO_PASSO]", "É o caminho mais curto até o primeiro resultado.", "depois")]),
            pad="0 40px 32px 40px")], "Pedido [NUMERO_DO_PEDIDO] · [DATA_DO_PEDIDO_LOCAL]")
    t = TIPOS["cobranca"]
    elaborado("cobranca", t, [
        secao(data_bloco("[MES]", "[DIA]", [("Vence em", "[VENCIMENTO_LOCAL]"), ("Valor", SIMBOLO + " [VALOR_TOTAL]"), ("Pagamento", "[FORMA_DE_PAGAMENTO]")]), pad="0 40px 32px 40px"),
        secao(codigo("Código para pagar", "[CODIGO_DE_PAGAMENTO]"), pad="0 40px 40px 40px"),
        secao(rotulo("Como pagar") + h2("Três passos", mb=24) + passos([
            ("Copie o código", "Ou use o botão abaixo para abrir a página de pagamento.", "agora"),
            ("Pague pelo meio escolhido", "Cartão, transferência, boleto ou carteira digital, conforme a forma escolhida no pedido.", "depois"),
            ("Receba a confirmação", "Ela chega neste endereço, com o acesso à sua área de cliente.", "depois")]), pad="0 40px 32px 40px")],
        "Pedido [NUMERO_DO_PEDIDO] · [NOME_DO_PRODUTO]")
    t = TIPOS["evento"]
    elaborado("evento", t, [
        secao(data_bloco("[MES]", "[DIA]", [("Data", "[DATA_LOCAL]"), ("Horário", "[HORARIO_LOCAL] ([FUSO_HORARIO])"), ("Onde", "[LOCAL_OU_LINK]")]), pad="0 40px 40px 40px"),
        secao(rotulo("Antes do evento") + h2("Para aproveitar melhor", mb=24) + passos([
            ("Salve na agenda", "O botão abaixo cria o lembrete com data, horário e link.", "agora"),
            ("Chegue alguns minutos antes", "A abertura apresenta o percurso do evento inteiro.", "depois"),
            ("Traga uma dúvida do seu caso", "Exemplo real rende mais que pergunta genérica.", "depois")]), pad="0 40px 32px 40px")],
        "[NOME_DO_EVENTO]")
    t = TIPOS["entrega"]
    elaborado("entrega", t, [
        secao(rastreio(["Pedido confirmado", "Postado", "Em trânsito", "Entregue"], 2), pad="0 40px 32px 40px"),
        secao(dados(t["dados"], t["total"]), pad="0 40px 32px 40px"),
        secao(p(t["segue"], mb=0), pad="0 40px 24px 40px")],
        "[ITEM_ENVIADO] · pedido [NUMERO_DO_PEDIDO]")
