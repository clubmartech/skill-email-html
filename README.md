# email-html

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Marketing e vendas**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Diagramação HTML de e-mail que sobrevive a Gmail, Outlook e Apple Mail: molde único que gera todos os modelos, tabelas e CSS inline, botão em VML, dark mode, preheader, acessibilidade, rodapé de marketing × transacional com requisitos legais por jurisdição (CAN-SPAM, GDPR, LGPD, CCPA…), peso e checklist de envio, e dados estruturados do Gmail (Order, Invoice, EventReservation, ParcelDelivery; aba Promoções no e-mail de marketing) com os pré-requisitos de autenticação.

**Quando usar.** Use para "monta o HTML do e-mail", "modelo de e-mail", "e-mail transacional", "schema do Gmail", "cartão de pedido no Gmail", "o e-mail quebrou no Outlook", "dark mode do e-mail".

**Quando não usar.** NÃO use para escrever a copy (skill de redação do canal) nem para SPF, DKIM e DMARC (`infra-web`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Preencha o marca.json (cores, fontes, logo) e os dados da empresa no contexto do projeto; sem eles, vale a paleta neutra.
2. Peça o e-mail pelo tipo (marketing, transacional, visual) e informe os dados reais em vez dos marcadores.
3. Gere os modelos, teste em Gmail, Outlook, Apple Mail e celular.
4. Cadastrar remetente e disparar para a base são decisões suas.

## Exemplo

**Pedido ao agente:**

> Cria o e-mail de confirmação de pedido da minha loja de cerâmica, com número do pedido, itens e prazo de entrega.

**O que você recebe:**

HTML compatível com clientes de e-mail (tabelas, estilo embutido, modo escuro) com cabeçalho da marca, resumo do pedido e botão de acompanhamento com UTM.
Marcação de pedido para o Gmail e rodapé com motivo do envio e descadastro.
Lista de variáveis a preencher e checklist de teste.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`email-html/` neste repositório ou `~/.claude/skills/email-html/` depois de instalar):

```bash
python3 scripts/gerar_modelos.py ~/modelos-de-email   # gera os modelos numa pasta sua
```

## O que vem no repositório

```
SKILL.md
references/
  contexto-do-projeto.md
  interface.md
  schemas-gmail.md
scripts/
  apps.py
  chatwoot.py
  chatwoot_assuntos.rb
  gerar_modelos.py
  leitura_email.py
  modelos_marketing.py
  modelos_transacionais.py
  modelos_visuais.py
  molde.py
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `marca.nome` | Empresa Exemplo |
| `marca.site` | https://exemplo.com |
| `marca.tom_de_voz` | ex.: direto e próximo; técnico e sóbrio; divertido |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo) |
| `mercado.paises` | ex.: Brasil; Portugal; México; Estados Unidos |
| `mercado.idioma` | ex.: pt-BR, pt-PT, es-MX, en-US |
| `mercado.moeda` | ex.: BRL, EUR, MXN, USD |
| `mercado.fuso` | ex.: America/Sao_Paulo, Europe/Lisbon |
| `mercado.jurisdicao_privacidade` | ex.: LGPD, GDPR, CCPA/CPRA, nenhuma específica |
| `oferta.produtos` | lista curta com nome e para quem |
| `oferta.plataforma_pagamento` | ex.: Stripe, Hotmart, Kajabi, Shopify, Mercado Pago |
| `canais.esp` | ferramenta de e-mail (ex.: Mailchimp, RD Station, Brevo, HubSpot) |
| `dados.padrao_utm` | link para o registro de campanhas, se houver |
| `operacao.regras_do_projeto` | arquivo de regras/guardrails do projeto, se houver |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `APP_NOME` | não | não | só apps.py: nome do app nos textos | padrão 'sua conta' Ex.: `Área do cliente`. |
| `APP_URL` | sim | não | só apps.py: endereço do app que envia e-mails de acesso | export APP_URL=...; sem padrão Ex.: `https://app.exemplo.com`. |
| `ATIVOS_DIR` | não | não | Pasta de ativos (imagens, vídeos, sons, logos). | padrão $PROJETO_RAIZ/ativos Ex.: `/caminho/ativos`. |
| `CHATWOOT_URL` | sim | não | só chatwoot.py: endereço da instalação do Chatwoot | export CHATWOOT_URL=...; sem padrão Ex.: `https://atendimento.exemplo.com`. |
| `CONTEXTO_PROJETO` | não | não | Caminho do arquivo de contexto do projeto. | padrão $PROJETO_RAIZ/CONTEXTO-DO-PROJETO.md Ex.: `/caminho/CONTEXTO-DO-PROJETO.md`. |
| `EMAIL_SAIDA` | não | não | pasta onde modelos e galeria são gravados | padrão $PROJETO_RAIZ/emails; gerar_modelos.py aceita argumento Ex.: `/caminho/emails`. |
| `MARCA_CONFIG` | não | não | Caminho do `marca.json` (paleta, fontes, logo). | padrão $PROJETO_RAIZ/marca.json; sem ele, paleta neutra e aviso Ex.: `/caminho/marca.json`. |
| `PROJETO_RAIZ` | não | não | Raiz do seu projeto. | padrão: diretório atual Ex.: `/caminho/do/projeto`. |

## Identidade visual (`marca.json`)

Os scripts e modelos visuais leem cores, fontes e logo do `marca.json` (caminho em `MARCA_CONFIG`; padrão
`marca.json` na raiz do projeto). Sem ele, usam uma paleta neutra e avisam. Partida: `marca.exemplo.json`
deste repositório. Para criar a identidade do zero, use a skill
[`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca).

## Requisitos

**Programas de linha de comando**

- `sips` — nativo no macOS

**Pacotes Python** (Python 3.10+)

```bash
python3 -m pip install pillow
```

## Instalação

```bash
gh repo clone clubmartech/skill-email-html
cd skill-email-html
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `email-html` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`crm-lifecycle`](https://github.com/clubmartech/skill-crm-lifecycle)
- [`governanca-e-privacidade`](https://github.com/clubmartech/skill-governanca-e-privacidade)
- [`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca)
- [`infra-web`](https://github.com/clubmartech/skill-infra-web)
- [`padrao-de-utm`](https://github.com/clubmartech/skill-padrao-de-utm)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.
