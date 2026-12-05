---
name: email-html
description: >-
  Diagramação HTML de e-mail que sobrevive a Gmail, Outlook e Apple Mail: molde único que gera todos os
  modelos, tabelas e CSS inline, botão em VML, dark mode, preheader, acessibilidade, rodapé de marketing
  × transacional com requisitos legais por jurisdição (CAN-SPAM, GDPR, LGPD, CCPA…), peso e checklist de envio, e dados estruturados do Gmail (Order, Invoice,
  EventReservation, ParcelDelivery; aba Promoções no e-mail de marketing) com os pré-requisitos de
  autenticação. Use para "monta o HTML do e-mail", "modelo de e-mail", "e-mail transacional",
  "schema do Gmail", "cartão de pedido no Gmail", "o e-mail quebrou no Outlook", "dark mode do e-mail".
  NÃO use para escrever a copy (skill de redação do canal) nem para SPF, DKIM e DMARC (`infra-web`).
license: MIT
metadata:
  author: "Dionatha Rodrigues - Club Martech"
---

<!-- INTERFACE:BEGIN -->
## Interface de entrada e passagem

Consulte [o contrato desta skill](references/interface.md) quando precisar escolher contexto, formato ou encaminhar o resultado. Ele define entrada, saída, limites e relações; o método específico continua abaixo.
<!-- INTERFACE:END -->

## Antes de começar: contexto do projeto

Esta skill se adapta ao seu negócio pelo arquivo de contexto do projeto (`CONTEXTO-DO-PROJETO.md` na raiz
do projeto, ou o caminho em `CONTEXTO_PROJETO`) e pelo `marca.json` (`MARCA_CONFIG`). Campos que ela usa: `marca.nome`,
`marca.site`, `marca.tom_de_voz`, `mercado.paises`, `mercado.idioma`, `mercado.moeda`, `mercado.fuso`,
`mercado.jurisdicao_privacidade`, `oferta.produtos`, `oferta.plataforma_pagamento`, `canais.esp`, `dados.padrao_utm`.
Se o arquivo não existir ou faltar um campo necessário, pergunte ao usuário só o que faltar para a tarefa
atual e ofereça gravar no arquivo (modelo em `references/contexto-do-projeto.md`). Nunca invente valores.

# HTML de e-mail — um molde, todos os clientes

E-mail não é página web. O Outlook de desktop renderiza com o motor do Word, o Gmail descarta parte do CSS, cada app inverte cores no modo escuro do seu jeito, e nada disso dá erro: a peça só chega torta. Por isso a estrutura vive num **molde único** que gera todos os modelos, e a mudança se faz no molde.

## Regras do molde

1. **Estrutura em tabela, 900 px** (`molde.LARGURA`; contêiner `width:100%; max-width:900px`, largura fixa só no Outlook), `role="presentation"`, `cellpadding/cellspacing/border="0"`; tabela-fantasma `<!--[if mso]>` em volta do contêiner e `PixelsPerInch` 96 no `<head>` (sem isso o Outlook escala tudo a 120 DPI).
2. **CSS inline** em todo elemento; o `<style>` do `<head>` só para reset, media queries e dark mode, que são melhoria e não podem ser necessários.
3. **Botão à prova de Outlook, no centro e antes dos links:** `v:roundrect` em VML dentro de `<!--[if mso]>` e o `<a>` estilizado em `<!--[if !mso]><!-->`. Alvo de toque ≥ 44 px. No máximo 2 CTAs; rótulo diz o ganho. O botão fica **centralizado no meio do contêiner** (`botao()` já centraliza) e vem **antes** de qualquer link, plano B ou nota (`acao()` empilha botão → espaço → o resto).
4. **Nada crítico depende de imagem:** a marca é sempre o **logo oficial** (`logo_adaptavel`/`logo_escuro`, nunca ícone + nome digitado), com `alt` igual ao nome da marca; sem logo configurado, o nome em texto. Informação em texto, imagem com `alt`, ≤ 200 KB cada, ≤ 800 KB no total. Fonte web com fallback seguro (e desligável em `email.fonte_web`, porque carregar fonte de terceiros expõe o leitor a um servidor externo: pese isso na GDPR).
5. **Modo claro por padrão, escuro automático em duas camadas:** `prefers-color-scheme` e os atributos `[data-ogsc]`/`[data-ogsb]` do Outlook.com; `color-scheme` e `supported-color-schemes` declarados.
6. **Preheader** oculto (até ~90 caracteres) que complementa o assunto; `lang` correto; invólucro `role="article"`; `<title>` = o assunto.
7. **Rodapé único em todos os e-mails** (`rodape()`): logo, identificação (nome, identificador fiscal e **endereço postal**), contato, redes, o link de **preferências** e, no marketing, o link de **cancelar inscrição** (`[LINK_PREFERENCIAS]` e `[LINK_DESCADASTRO]` da plataforma de disparo, que precisa cancelar em um clique e enviar o cabeçalho `List-Unsubscribe`). No transacional o destino das preferências é a página do produto ou um `mailto:` para o contato. O motivo do recebimento fica no corpo, logo acima do rodapé (`motivo_envio()`). O que a lei do mercado exige muda: ver a tabela abaixo.
8. **Todo título leva o link direto do e-mail, sempre com UTM** (o destino do botão; sem botão, a página do serviço ou o site), e o botão também. Use `com_utm()`: a UTM entra antes do `#`, não duplica e, em variável de modelo cuja consulta não se vê, exige o separador (`sep='?'` ou `'&amp;'`). Os demais links para o próprio site seguem o `padrao-de-utm`; redes sociais, anexo e o endereço do plano B ficam sem UTM. Nenhum dado pessoal em URL.
9. **Peso:** o Gmail corta mensagens grandes (o limite amplamente citado é ~102 KB de HTML); fique bem abaixo.
10. **Markdown nunca chega cru:** texto vindo de sistema, fluxo ou IA passa pelo conversor do molde (`md()`): parágrafo, lista (uma tabela por item), tabela, citação, negrito, código em linha e link viram HTML de e-mail; só o bloco cercado por crases triplas fica literal, como exemplo real de Markdown. Texto puro de terceiros (CMS, plugins, sistemas de notificação) entra numa moldura que faz o mesmo e mantém o original como parte em texto puro.
11. **Tamanho do corpo pela leitura medida:** o corpo é 17 px por padrão e, se você tiver uma medição agregada de como o público lê (botão A−/A+, preferência de acessibilidade), `leitura_email.py` ajusta com piso e teto; sem amostra suficiente, vale o padrão. Cada componente tem seu papel e seu tamanho: rótulo curto em caixa alta, título de uma linha, lead de uma ou duas frases, nota menor, um botão.
12. **Uma ilustração por e-mail, opcional, do mesmo sistema visual** (por tipo de mensagem: alerta, conversa, segurança, comemoração; mascote ou objeto da marca, se houver), vinda de `email.ilustracoes`, escolhida pelo assunto, decorativa e em **PNG com fundo transparente** (nada de cartão branco atrás; o Outlook não mostra WebP). Ela abre a peça; não substitui texto, e sem ilustração configurada o e-mail abre só com texto.
13. **Curto por colunas, sem cortar conteúdo:** abertura em duas colunas (`heroi`: ilustração ao lado do rótulo, do título com link e do texto), dados curtos em grade (`grade`), botão com o plano B ou a nota ao lado (`acao`), "o que fazer" ao lado do botão, versões de idioma lado a lado, rodapé em duas colunas. Tudo empilha abaixo de 640 px. Reorganizar nunca tira texto: compare o texto visível antes e depois.
14. **Remetente pela finalidade** (os endereços vêm de `email.remetentes` do `marca.json`; sem eles, o modelo sai com `[REMETENTE_<FINALIDADE>]` e nunca com um endereço inventado):

    | Finalidade | Usada em |
    | --- | --- |
    | `vendas` | lead, cupom, brinde, carrinho |
    | `marketing` | conteúdo, notícias, newsletter, campanha |
    | `suporte` | conta, login, atendimento, e-mails de plataforma |
    | `financeiro` | fatura, contrato, recibo, cobrança |
    | `sistema` | alertas de servidor e avisos automáticos |
    | `contato` | respostas e preferências |

    Se o seu sistema só autentica um remetente (comum em CMS e SMTP simples), todas as finalidades usam esse endereço, com o nome de exibição trocando; o `From:` precisa continuar alinhado a SPF/DKIM.

## Requisitos legais por jurisdição

`mercado.jurisdicao_privacidade` (ou `email.jurisdicao_privacidade`) aceita uma ou várias: `GDPR`, `UK`, `CAN-SPAM`, `CASL`, `LGPD`, `CCPA/CPRA` ou `nenhuma específica`. `gerar_modelos.py` imprime o que falta no cadastro; a tabela mostra o que cada regime pede no e-mail. Não é aconselhamento jurídico: confirme com quem responde pela conformidade.

| Jurisdição | O que o e-mail precisa mostrar | Campo do `marca.json` |
| --- | --- | --- |
| CAN-SPAM (EUA) | endereço postal físico; cancelamento claro, honrado em até 10 dias úteis; remetente e assunto verdadeiros; identificar anúncio quando não há consentimento | `empresa.endereco`, `aviso_anuncio` |
| CASL (Canadá) | identificação de quem envia e endereço; cancelamento em 10 dias; consentimento comprovável | `empresa.endereco` |
| GDPR / ePrivacy (UE, EEE) e UK GDPR / PECR | identidade do controlador; motivo (base) do envio; retirada do consentimento tão fácil quanto dar; política de privacidade; contato para direitos do titular | `empresa.politica_privacidade_url`, `empresa.contato_privacidade`, `motivo_marketing` |
| LGPD (Brasil) | identificação do controlador; finalidade; canal do titular ou encarregado; opção de sair | `empresa.contato_privacidade` |
| CCPA/CPRA (Califórnia) | aviso de privacidade acessível; forma de sair; link de recusa de venda ou compartilhamento quando houver | `empresa.aviso_optout_url` |
| nenhuma específica | mínimo de boa prática: identificação, motivo do envio, preferências e saída fácil | — |

E-mail transacional puro (pedido, senha, fatura) tem exigências mais leves em quase todos os regimes, mas o rodapé único continua levando identificação e preferências. Mistura de venda dentro de transacional o transforma em marketing para a lei.

## Configuração da marca

Tudo o que era "da empresa" fica no `marca.json` (formato da suíte) mais o bloco opcional `email`:

```json
{"nome": "Empresa Exemplo", "site": "https://exemplo.com",
 "cores": {"primaria": "#2563EB", "secundaria": "#0F172A", "destaque": "#F59E0B", "fundo": "#FFFFFF", "texto": "#111827"},
 "fontes": {"titulo": "Inter", "texto": "Inter"},
 "logo": {"claro": "https://exemplo.com/logo-claro.png", "escuro": "https://exemplo.com/logo-escuro.png"},
 "email": {
   "empresa": {"nome": "Empresa Exemplo Ltda", "id_fiscal_rotulo": "VAT", "id_fiscal": "PT123456789",
               "endereco": "Rua Exemplo 10, 1000-001 Lisboa, Portugal", "email": "contato@exemplo.com", "telefone": "+351 210 000 000",
               "politica_privacidade_url": "https://exemplo.com/privacidade", "contato_privacidade": "privacidade@exemplo.com"},
   "remetentes": {"marketing": "novidades@exemplo.com", "financeiro": "faturas@exemplo.com", "suporte": "ajuda@exemplo.com"},
   "redes": {"Instagram": "https://instagram.com/exemplo", "LinkedIn": "https://linkedin.com/company/exemplo"},
   "assinatura": {"nome": "Ana Exemplo", "cargo": "Fundadora", "foto": "https://exemplo.com/ana.jpg", "redes": {"LinkedIn": "https://linkedin.com/in/ana"}},
   "temas": [{"nome": "Produto", "cor": "#2563EB"}, {"nome": "Educação", "cor": "#F59E0B"}],
   "ilustracoes": {"padrao": {"alerta": {"url": "https://exemplo.com/img/alerta.png", "alt": "Ilustração de um alerta"}}},
   "motivo_marketing": "Você recebe este e-mail porque se cadastrou em exemplo.com.", "idioma": "pt-PT", "moeda": "EUR", "pais_iso": "PT",
   "ativos_url": "https://exemplo.com/email", "fonte_web": true}}
```

Logo, ícones, foto e ilustração precisam de **URL pública** (e-mail não carrega arquivo local). Ícones de rede (`email.icones`) e ilustrações são opcionais: sem eles saem links de texto e peças sem imagem, nunca imagem quebrada.

## Dados estruturados (Gmail)

**Schema certo para cada componente** (o `montar()` aplica o padrão sozinho com `ld_padrao`; o resto se passa em `jsonld`/`jsonld_bruto`):

| Componente | Schema | Função do molde |
| --- | --- | --- |
| botão de ação (acessar, confirmar, abrir) | EmailMessage + ViewAction | `ld_ver` |
| cupom, oferta, código de desconto | DiscountOffer + PromotionCard (aba Promoções, chip "copiar código") | `ld_oferta` |
| fatura, invoice | Invoice | `ld_fatura` (Financeiro: `ldInvoice`) |
| evento presencial | EventReservation | `ld_evento` |
| evento online | sem schema: convite `.ics` | — |
| código de uso único (OTP) | sem schema: bloco de copiar | `codigo_copiar` |

O JSON-LD vai num `<script>`, onde `&amp;` não é decodificado: a URL vai com `&` cru (`ld_script` resolve), e `</` vira `<\/`. Em modelo de plataforma, use a variável dela: Liquid (`{{ action_url }}`), FreeMarker (`?json_string`) ou URL fixa do produto quando a variável não cabe em JSON (Go template do GoTrue, ERB do Devise).

- **Ações e cartões (Order, Invoice, EventReservation, ParcelDelivery, ViewAction) só em e-mail transacional.** O Google veta em e-mail promocional em massa.
- O JSON-LD só aparece com **DKIM ou SPF alinhados ao `From:`, remetente fixo, volume e registro com o Google**. Antes disso, é inofensivo e testável enviando de uma conta Gmail para ela mesma.
- Os valores do JSON-LD **batem com o corpo** (número, valor, data); data em ISO 8601 com fuso.
- **Evento online não tem schema que sirva:** EventReservation exige endereço físico completo. Inventar endereço é alucinação; use convite `.ics`.
- **E-mail de marketing** usa as anotações da aba Promoções (`PromotionCard`, `DiscountOffer`), sem registro, só em contas pessoais.

Propriedades obrigatórias, exemplos e a quem cada tipo serve: [`references/schemas-gmail.md`](references/schemas-gmail.md).

## Processo

1. **Tipo primeiro:** marketing ou transacional. Decide rodapé, schema e mídia da UTM.
2. **Copy pronta** vem da skill de redação do canal; aqui só entra estrutura.
3. **Modelo do molde**, nunca HTML do zero. Mudou a estrutura? Edite o gerador e regenere todos.
4. **Preencha as variáveis** pelas da plataforma de disparo, com fallback; gere os links com o validador de UTM do projeto.
5. **Valide, conteúdo primeiro e técnica depois.** Conteúdo: o texto visível está inteiro (antes × depois), nada cortado, hierarquia rótulo → título → texto → ação, título com link, tom da marca. Técnica: nenhum Markdown cru nem variável sobrando, todo título e botão com UTM, ilustração em PNG transparente, logo oficial, 900 px no desktop e coluna única no celular sem rolagem lateral, modo escuro, botão em VML, tags balanceadas, JSON-LD com os obrigatórios, peso.
6. **Teste** em Gmail, Outlook (desktop e web), Apple Mail e celular antes do disparo.

## Referências

| Se a pergunta é… | Abra |
| --- | --- |
| propriedades obrigatórias, exemplo e uso de cada schema; requisitos de registro do Gmail | [`references/schemas-gmail.md`](references/schemas-gmail.md) |
| como gerar os modelos, variáveis de ambiente, scripts, campos do contexto e o que verificar na entregabilidade do domínio | [`references/contexto-do-projeto.md`](references/contexto-do-projeto.md) |

## Conecta com

| Quando o trabalho for… | Vá para |
| --- | --- |
| Links com UTM, campanha por ação | [`padrao-de-utm`](../padrao-de-utm/SKILL.md) |
| SPF, DKIM, DMARC, entrega na caixa de entrada | [`infra-web`](../infra-web/SKILL.md) |
| Régua, segmentação, fluxo de e-mails | [`crm-lifecycle`](../crm-lifecycle/SKILL.md) |
| Peso de fonte: texto até 600, `peso='selo'` (700) só em selo, botão e número de passo; o `st()` do `molde.py` já limita | as regras visuais do seu projeto (se houver) |
| Cor, logo, tipografia exatas | [`identidade-de-marca`](../identidade-de-marca/SKILL.md) |
| Base legal, consentimento, descadastro | [`governanca-e-privacidade`](../governanca-e-privacidade/SKILL.md) |

## Guard-rails

Montar, gerar e validar modelo: livre. Seguir as regras de aprovação e de privacidade do seu projeto (`operacao.regras_do_projeto`, se houver). Disparar para a base, cadastrar remetente no Google ou mudar DNS: pergunte antes. Texto gerado por IA passa por revisão humana antes do envio.
