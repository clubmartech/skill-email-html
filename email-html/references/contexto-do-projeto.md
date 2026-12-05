# Contexto do projeto — HTML de e-mail

Como esta skill lê o seu negócio. O `SKILL.md` descreve o método; aqui ficam os campos, as variáveis de ambiente e o que verificar no seu domínio.

## Variáveis de ambiente

| Variável | Para que serve | Obrigatória | Padrão |
| --- | --- | --- | --- |
| `PROJETO_RAIZ` | raiz do projeto do usuário | não | diretório atual |
| `MARCA_CONFIG` | caminho do `marca.json` (cores, fontes, logo e bloco `email`) | não | `$PROJETO_RAIZ/marca.json`; sem ele, paleta neutra e aviso no stderr |
| `CONTEXTO_PROJETO` | caminho do `CONTEXTO-DO-PROJETO.md` | não | `$PROJETO_RAIZ/CONTEXTO-DO-PROJETO.md` |
| `ATIVOS_DIR` | pasta de ativos; as imagens opcionais dos modelos visuais ficam em `email-img/` | não | `$PROJETO_RAIZ/ativos` |
| `EMAIL_SAIDA` | pasta onde os modelos e a galeria são gravados | não | `$PROJETO_RAIZ/emails` |
| `APP_URL`, `APP_NOME` | só `apps.py`: endereço e nome do app que envia os e-mails de acesso | `APP_URL` sim, nesse script | sem padrão |
| `CHATWOOT_URL` | só `chatwoot.py`: endereço da instalação do Chatwoot | sim, nesse script | sem padrão |

## Campos do contexto que a skill usa

| Campo | Para que serve | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `marca.nome` | nome no topo, rodapé, `alt` do logo e dados estruturados | Empresa Exemplo | sim (sem ele, "Empresa Exemplo") |
| `marca.site` | base dos links com UTM e do logo | https://exemplo.com | sim |
| `marca.tom_de_voz` | orienta os textos de exemplo que você trocar | direto e próximo | não |
| `marca.config_visual` | caminho do `marca.json` | marca.json | não |
| `mercado.paises` | país do endereço e dos dados estruturados | Portugal | não |
| `mercado.idioma` | atributo `lang` do HTML | pt-PT | não (padrão `pt`) |
| `mercado.moeda` | símbolo e `priceCurrency` dos modelos transacionais | EUR | não (padrão USD) |
| `mercado.fuso` | fuso citado em horários de evento | Europe/Lisbon | não |
| `mercado.jurisdicao_privacidade` | escolhe os requisitos legais do rodapé (ver `SKILL.md`) | GDPR, CAN-SPAM | recomendado |
| `oferta.produtos` | nome do produto nos exemplos | Plano Pro | não |
| `oferta.plataforma_pagamento` | origem dos links de checkout (sem UTM) | Stripe | não |
| `canais.esp` | de onde vêm `[LINK_PREFERENCIAS]` e `[LINK_DESCADASTRO]` | Brevo | não |
| `dados.padrao_utm` | registro de campanhas dos links | link da planilha | não |

Sem um campo, o agente pergunta só o que a tarefa atual precisa e oferece gravar no arquivo. Campos de endereço, identificador fiscal, política de privacidade e remetentes vivem no bloco `email` do `marca.json` (ver "Configuração da marca" no `SKILL.md`), porque são lidos pelo script.

## Onde está cada coisa

| O quê | Onde |
| --- | --- |
| Molde (tokens e componentes), gerador e modelos | `scripts/molde.py` · `modelos_transacionais.py` · `modelos_marketing.py` · `modelos_visuais.py` · `gerar_modelos.py` (gera tudo e a galeria: `python3 scripts/gerar_modelos.py [pasta]`) |
| E-mails de sistemas (acesso por link, CMS) | `scripts/apps.py` (formato Supabase Auth/GoTrue e moldura de CMS) |
| E-mails de atendimento (Chatwoot) | `scripts/chatwoot.py` + `scripts/chatwoot_assuntos.rb` (assuntos em português; confira a cada upgrade do Chatwoot) |
| Corpo do texto pela leitura do público | `scripts/leitura_email.py` (opcional) |
| Conversor de Markdown | `md()`, `md_texto()` e `_md_inline()` no `molde.py` |
| Requisitos legais por jurisdição | `REGRAS_PRIVACIDADE`, `rodape()` e `avisos_legais()` no `molde.py` |

## Entregabilidade do domínio: o que conferir antes do primeiro disparo

| Registro | Estado desejado | Efeito se estiver errado |
| --- | --- | --- |
| DMARC | **um** registro, com política definida | dois registros equivalem, pela RFC, a nenhuma política; prejudica a entrega de tudo |
| DKIM do provedor de envio | publicado e alinhado ao `From:` | o markup do Gmail não é aprovado |
| SPF | inclui todos os servidores que enviam em nome do domínio (ESP, plataforma de pedidos, CMS) | e-mail que sai por outro servidor falha no SPF |

Correção: skill `infra-web`. Enquanto isso, os modelos levam o JSON-LD correto, e ele simplesmente não aparece.

## Regras que valem para quase todo projeto (ajuste ao seu)

- **Remetente:** marketing costuma sair em nome da pessoa que assina (voz do fundador ou do time); transacional sai em nome da empresa, de um endereço fixo.
- **Preço, plataforma de entrega, forma de pagamento, certificado e garantia** entram nos modelos só como variável, nunca como valor inventado.
- **Base legal do e-mail de marketing** tem de estar escrita (`motivo_marketing`): sem ela, não há disparo (skill `governanca-e-privacidade`).
- **Uso de IA na copy:** texto gerado por IA passa por revisão humana antes do envio.
