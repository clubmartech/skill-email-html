# Schemas de e-mail do Gmail — o que cada um exige

Fonte: developers.google.com/workspace/gmail/markup (referência de cada tipo e página de registro), schema.org/EmailMessage e as páginas da aba Promoções, lidas em 2026-10-04. Licença das páginas: CC BY 4.0; amostras de código: Apache 2.0. **Correção registrada na leitura:** o resumo automático das páginas inventou campos obrigatórios em Invoice e omitiu o endereço obrigatório em EventReservation; a tabela abaixo foi conferida no HTML original.

## Requisitos para o Gmail exibir (todos os tipos com ação ou cartão)

| Requisito | Detalhe |
| --- | --- |
| Autenticação | DKIM ou SPF, com o domínio de topo igual ao do `From:`; o Gmail confere o SPF no domínio do `Return-Path` |
| Remetente | endereço estático (sempre o mesmo `pedidos@`, `faturas@`) |
| Volume | "da ordem de centenas de e-mails por dia" para o Gmail, por algumas semanas, com reclamação de spam muito baixa |
| Uso | ações são para e-mail **transacional**; não para promocional em massa. Go-To Actions só em casos de alto valor (check-in, rastreio) |
| Registro | enviar um e-mail **real**, do servidor de produção, com o markup para `schema.whitelisting+sample@gmail.com` e preencher o formulário; e-mail de teste ou vazio descarta o pedido |
| Teste sem registro | e-mail de `voce@gmail.com` para `voce@gmail.com` mostra o markup (ainda precisa de autenticação) |
| Encaminhamento | o Gmail remove o markup de e-mail encaminhado |

## Por tipo

| Tipo | Obrigatório | Recomendado | Serve para |
| --- | --- | --- | --- |
| **Order** | `merchant.name` · `orderNumber` · `price` · `priceCurrency` · `acceptedOffer` com `itemOffered.name`, `price`, `priceCurrency`, `eligibleQuantity.value` | `url` (gera o botão "Ver pedido" com ViewAction) · `orderStatus` · `orderDate` · `paymentMethod` · `customer` | confirmação de compra; produto digital entregue = `OrderDelivered`, ainda sem acesso = `OrderProcessing` |
| **Invoice** | nenhum marcado como obrigatório | `provider` · `totalPaymentDue` · `minimumPaymentDue` · `paymentDue` · `paymentStatus` · `accountId` · `referencesOrder` · `paymentMethod` | cobrança em aberto (boleto, transferência, parcela) |
| **EventReservation** | `reservationNumber` · `reservationStatus` · `underName.name` · `reservationFor.name` · `reservationFor.startDate` · **`reservationFor.location.name` e `address` completo** (rua, cidade, região, código postal, país) | `modifiedTime` · `modifyReservationUrl` · `performer` · `bookingTime` · `price` | **só evento presencial**: a página não documenta local virtual |
| **ParcelDelivery** | `deliveryAddress` completo · `expectedArrivalUntil` · `carrier.name` · `itemShipped.name` · `partOfOrder.orderNumber` e `merchant.name` | `trackingNumber` · `trackingUrl` (gera "Rastrear pacote") | envio físico; não se aplica a produto digital |
| **EmailMessage + ViewAction** | `potentialAction` com `url` e `name` (rótulo sem pontuação nem caixa alta) | `description` | botão de ação na lista de e-mails; aprovação só para casos de alto valor |

Exemplo mínimo (Order, da documentação, valores trocados):

```json
{"@context": "http://schema.org", "@type": "Order",
 "merchant": {"@type": "Organization", "name": "Empresa Exemplo"},
 "orderNumber": "EX-104233", "priceCurrency": "USD", "price": "49.00",
 "acceptedOffer": {"@type": "Offer", "itemOffered": {"@type": "Product", "name": "Plano Pro"},
   "price": "49.00", "priceCurrency": "USD", "eligibleQuantity": {"@type": "QuantitativeValue", "value": "1"}}}
```

## Aba Promoções (e-mail de marketing)

Mecanismo diferente das ações: JSON-LD ou Microdata no `<head>`, tipos `PromotionCard` (`image`, `url`) e `DiscountOffer` (`description`, `discountCode`, `availabilityStarts`, `availabilityEnds`). As páginas lidas **não exigem registro**; a exibição depende de filtros de qualidade e frequência, e **só contas pessoais** veem (não Google Workspace).

```json
{"@context": "http://schema.org/", "@type": "PromotionCard", "image": "https://exemplo/imagem.png", "url": "https://exemplo/oferta"}
```
