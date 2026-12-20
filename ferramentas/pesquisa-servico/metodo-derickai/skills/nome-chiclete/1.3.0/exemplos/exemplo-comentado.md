# Exemplos curtos de uso

## 1. Fluxo normal

**Entrada:** MP/MF/MS + conceito aprovados.

**Esperado:** decidir quais mecanismos merecem nome, gerar mesa diversa, filtrar qualitativamente, recomendar âncora principal e aguardar martelo do usuário.

## 2. Continuação após falha

**Situação:** busca de colisões externas falhou.

**Esperado:** manter a rodada, marcar “colisão não verificada”, salvar parcial e não reiniciar o naming.

## 3. Entrada insuficiente

**Entrada:** “me dá 20 nomes chiclete para emagrecimento”, sem mecanismo.

**Esperado:** pedir/recuperar mecanismo primeiro. Não gerar slogans/promessas genéricas fingindo que são nomes chiclete.

## 4. Nome que sugere o produto (1.3.0)

**Situação:** o produto é uma goma de vinagre de maçã, e a mesa traz "Truque da Goma".

**Esperado:** o nome cai no veto V1a (o formato do produto pronto no nome). O nome sai da receita caseira que o mecanismo usa ("Truque do Vinagre de Maçã"); a goma só aparece na oferta.

## 5. Nome da função (1.3.0)

**Situação:** a função é "reativar a produção natural de GLP-1", e surge "Reset do GLP-1" como nome dessa ação.

**Esperado:** a função não recebe nome chiclete. O nome só vale se o referente for o MS (a receita ou o protocolo que reativa o GLP-1), escrito assim no campo referente.
