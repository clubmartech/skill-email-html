# Interface — email-html

**Quando entra:** Diagramação HTML de e-mail que sobrevive a Gmail, Outlook e Apple Mail: molde único que gera todos os modelos, tabelas e CSS inline, botão em VML, dark mode, preheader, acessibilidade, rodapé de marketing × transacional, peso e checklist de envio, e dados estruturados do Gmail (Order, Invoice, EventReservation, ParcelDelivery; aba Promoções no e-mail de marketing) com os pré-requisitos de autenticação. Use para "monta o HTML do e-mail", "modelo de e-mail", "e-mail transacional", "schema do Gmail", "cartão de pedido no Gmail", "o e-mail quebrou no Outlook", "dark mode do e-mail". NÃO use para escrever a copy (skill de redação do canal) nem para SPF, DKIM e DMARC (`infra-web`).

**Recebe:** copy aprovada, tipo de mensagem, dados dinâmicos e destino

**Entrega:** HTML de e-mail testado, com links, rodapé e estados de fallback

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Negócio** — `../roteador-de-skills/references/interfaces/negocio.md`. Quando produto, público, promessa, números ou decisão da empresa importarem.
- **Escrita e linguagem** — `../roteador-de-skills/references/interfaces/linguagem.md`. Quando houver texto destinado a um público ou pessoa que assina.
- **Crenças e princípios documentados** — `../roteador-de-skills/references/interfaces/crencas.md`. Quando uma afirmação representar opinião, convicção, posicionamento ou limite.
- **Narrativa** — `../roteador-de-skills/references/interfaces/narrativa.md`. Quando houver progressão de argumento, história, ensino ou oferta.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se a entrega entrar em uma régua de relacionamento → crm-lifecycle** (`propria:crm-lifecycle`). Entregue: HTML de e-mail testado, com links, rodapé e estados de fallback; decisões, fontes, restrições e pendências preservadas. Localização: `../crm-lifecycle/SKILL.md`.
- **Se for necessário obter URL rastreável e registro de campanha no padrão vigente → padrao-de-utm** (`propria:padrao-de-utm`). Entregue: HTML de e-mail testado, com links, rodapé e estados de fallback; decisões, fontes, restrições e pendências preservadas. Localização: `../padrao-de-utm/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir voz, formato, fidelidade às fontes, clareza e destino; rascunho e publicação são estados diferentes.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.
