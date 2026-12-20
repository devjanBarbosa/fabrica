# Passe de congruência (obrigatório em todo bloco e na VSL montada)

Vem dos erros que só o copy chief pegou numa campanha completa: a lead que revelou o mecanismo e matou o mistério da tese; a solução
citando o que a tese não disse; o preço mudado num bloco e o empilhamento desatualizado; um loop aberto que nunca foi pago; as mesmas
dores repetidas; a anáfora. **A VSL final daquela campanha saiu com um loop sem pagamento**: a lead prometia "dois ajustes antes de ir
ao banheiro" e nenhum bloco explicava os dois ajustes. Este passe existe para isso não sair de novo.

## Como rodar

1. **Monte as duas listas antes de julgar** (elas vão para a entrega):
   - **loops abertos:** cada promessa de "vou te mostrar", fascination, pergunta no ar, "daqui a pouco", número sem explicação ("4
     ajustes simples"), com o trecho literal, o bloco onde abre e o bloco que deveria pagar;
   - **fatos fixos:** os nomes (mecanismo do problema, da solução, produto, fases, personagens), as fases e a ordem delas, os números,
     os preços (oficial, promocional, parcelado, por kit, downsell), o prazo da garantia, os bônus com os valores e a quantidade.
     A fonte é o briefing aprovado (a ficha-briefing: 3.1, 3.2, 4.2, 5.1; ou o briefing da 1.2.0).
2. **Rode a conferência por código** (`conferir_congruencia_vsl`) quando ela existir na sessão (veja `integracao/dependencias.md`):
   ela devolve, por bloco e linha, os loops candidatos, os "lembra que", os valores e as somas, a quantidade de bônus, a maior
   sequência de linhas com a mesma abertura, o nome chiclete por mil palavras e as medidas de estilo. `medir_escrita` dá as palavras por linha e as linhas curtas de um bloco.
   Sem a ferramenta, faça as mesmas contas lendo o texto (o modelo de cada conta está em cada item abaixo).
3. **Confira os 11 itens, um por vez**, sempre citando o trecho literal. Você mesmo confere: não basta "parece ok"; cada item termina
   em `ok` ou `falha`, com o trecho. A conferência por código é evidência, e não veredito: uma soma "que não bate" pode ser o preço por
   frasco; uma sequência de "Se…" pode ser a escada de 3 com virada que o método aceita.
4. **Em cada bloco** rode os itens que cabem nele; **na VSL montada**, rode os 11 na VSL inteira, na ordem em que a pessoa assiste
   (micro-lead, lead, histórias, tese, PBU, Big Offer, close, Q&A).

## Os itens

| # | Checagem | Como conferir | Falha típica (frase real) | Regra |
|---|---|---|---|---|
| 1 | **Todo loop aberto é pago** num bloco posterior (a única exceção é o presente surpresa, pago no produto) | a lista de loops: para cada um, o trecho que paga; sem trecho, falha | a lead promete "dois ajustes antes de ir ao banheiro" e nenhum bloco explica os dois | R-LOOP-01, R-LOOP-02, R-LEAD-05 |
| 2 | **A lead não revela o que a tese guarda** (a causa, o órgão, o nome do mecanismo explicado, as fases): só prévias | a lista do que a tese revela, procurada na lead | lead: "têm a ver com um veneno que nasce num lugar que nenhum médico olhou em você. O seu intestino." Certo: "Há um vazamento tóxico acontecendo agora no seu organismo." e "4 ajustes simples que você pode fazer ainda hoje na sua casa" | R-LEAD-03, R-LEAD-04, R-LOOP-03 |
| 3 | **Todo "lembra que…", "como eu te falei…" tem o referente antes** no texto; o mecanismo da solução não traz nada que a tese não construiu | procurar o referente antes; sem ele, a frase vira afirmação com prova | "Lembra que eu te falei que as células da parede do seu intestino se renovam a cada 3 a 5 dias?" (nunca tinha sido dito). Certo: "As células da parede do seu intestino se renovam a cada 3 a 5 dias…", seguida da prova | R-THESIS-04 |
| 4 | **Nomes, fases e ordem iguais** em toda a VSL; o nome chiclete com a grafia fixa (falar do mecanismo por pistas ou pelo nome comum da coisa, sem repetir o nome, não é sinônimo novo: é o certo) | a lista de fatos fixos contra cada bloco | uma fase de nome antigo sobrevivendo num bloco depois da troca das fases | R-STICKYNAME-09, R-VSL-03 |
| 5 | **Preços e somas batem** em todos os blocos (cada bônus, a soma, o preço, as parcelas, o downsell) | os valores por bloco; cada soma contra os itens listados; os valores novos depois da Big Offer | valor oficial R$ 597 na oferta e R$ 497 no empilhamento | R-CLOSE-03 |
| 6 | **Bônus iguais** entre a apresentação, o empilhamento, a garantia, o Q&A e o downsell (nome, valor e quantidade) | a quantidade citada em cada bloco | "5 presentes" depois que viraram 6 | R-CLOSE-03 |
| 7 | **Dores e sonhos não se repetem em blocos vizinhos** (Big Offer ≠ garantia ≠ "dois caminhos" ≠ leads) | as dores do banco de dores e sonhos do avatar, por bloco | a garantia e a Big Offer batendo de novo em "atropelada", "a água do chuveiro" e "intestino". Certo: puxar do banco o que não foi usado (a vida a dois, a festa da filha, trabalhar escondendo a dor) | R-PAIN-02; guia G-14 |
| 8 | **Sem anáfora**: no máximo 2 linhas seguidas com a mesma abertura ("Até que…", "Já…", "Se você…") | a maior sequência de linhas com a mesma primeira palavra (conectivo como "E" e "Mas", e os itens de uma lista anunciada, até 4) | "Até que você bata a meta… Até que o cliente chegue… Até que você pare…". Certo: "A meta do mês, que antes levava 30 dias, você bate em uma semana. O cliente já chega querendo fechar. Sem pechinchar, sem pedir desconto." | guia G-14 |
| 9 | **Fronteiras de bloco certas** | a tabela "As fronteiras", abaixo | escassez, garantia e "você vai receber por e-mail" antes do 1º CTA ("…menos de 1 real por dia… E lembra: esse valor é só pras primeiras 150 vagas…"); o 1º CTA tratado como Close; o nome do produto dito pela 1ª vez ainda no PBU; um caso contado dentro da tese chamado de Emotional | R-VSL-02, R-VSL-03, R-BIGOFFER-01, R-BIGOFFER-02, R-CLOSE-01, R-CTA-01 |
| 10 | **Fato e número dados como reais vêm do briefing**: o que a copy apresenta como estudo, número, data ou fato do especialista está no briefing (os `[F#]`, a Fonte) ou no material da campanha; o que não está lá é criação da escrita e vai para "Pendências" como `VALIDAR` | comparar cada estudo, número e fato com o briefing | "Anos depois, uma médica de um instituto na Suécia…" sem o ano, quando o briefing tem "2012"; um número que nenhum documento da campanha traz | contrato `vsl-escrita` (regra 1); R-THESIS-10 |
| 11 | **Estilo**: mini-cena, concretude, prova com quando e quem, nada telegráfico, sem bordão, nome chiclete pouco | `referencias/estilo-medivel.md` (os alvos medidos) | "Seu corpo sente a chuva chegar antes da previsão do tempo?"; "Dor. Cansaço. Remédio."; o nome chiclete 6 a 14 vezes por mil palavras | guia G-01 a G-22 |

**O item 10 não é compliance.** A revisão não julga se o estudo existe, se o número é verdadeiro nem se pode ser checado (R-THESIS-10):
isso é do jurídico do cliente. Ela só confere se a escrita **inventou** um fato que o briefing não decidiu, porque a escrita não cria
estratégia factual nova. Nada é cortado nem suavizado por isso: o trecho fica e vai como `VALIDAR`.

## As fronteiras (item 9)

O bloco se decide pela função do trecho inteiro, e não pela aparência (R-VSL-02); começou um bloco, a VSL não volta para um anterior,
nem dentro da tese (problema → função → solução) (R-VSL-03, R-THESIS-08). Um bloco pode faltar.

| Bloco | Começa | Termina / atenção |
|---|---|---|
| Micro-lead | a abertura curta, antes da lead | só existe se uma lead vier depois |
| Lead | a abertura | só prévias e loops; o mecanismo é dito, e não explicado (R-LEAD-03) |
| Background | quando a função passa a ser apresentar quem fala | — |
| Emotional Story | a relação vivida com o problema | um bloco só, antes da tese; um caso contado dentro da tese é tese |
| Discovery Story | a busca e a descoberta do herói ou do narrador | descoberta só de cientistas ou instituições é argumento da tese (R-DISC-04) |
| Marketing Thesis | o ponto de contato, e não o assunto (R-CONTACTPOINT-02) | a seção da solução começa onde a solução é explicada (R-THESIS-09); "eu criei o que chamo de [método]" + como ele funciona ainda é tese |
| Product Build-Up | quando a solução passa a virar produto ("o único jeito de ter acesso era no consultório") | só como o mecanismo virou produto (R-PBU-01); "decidi colocar num formato que qualquer pessoa possa acessar…" ainda é PBU |
| Big Offer | a apresentação do produto (o nome do produto dito pela 1ª vez, em geral) | o preço revelado, com o 1º CTA colado nele (R-BIGOFFER-01, R-CTA-01); bônus e garantia nunca antes do 1º CTA de compra, a menos que o briefing registre o pedido do usuário (R-BIGOFFER-02) |
| Close | sempre logo depois do 1º CTA de compra; sem CTA, no 1º preço real (não ancorado) | escassez, garantia, bônus, empilhamento, "você vai receber por e-mail" são Close (R-CLOSE-01) |
| Q&A | as perguntas e respostas do fim; o título é sempre "Q&A" | "Samurai Q&A" é a forma, com o resultado já vivido na pergunta (R-SQA-01), e vai no anexo |

**As decisões do Derick de 14/10/2026 que o item 9 confere:** (16) o Close começa sempre depois do 1º CTA de compra (sem CTA, no 1º
preço real não ancorado); (17) na VSL escrita, garantia e bônus antes do 1º CTA de compra são **falha**, salvo pedido do usuário
registrado no briefing (na VSL de referência que foi modelada, é só como ela fez, e não se copia); (18) a frase "decidi colocar num
formato que qualquer pessoa possa acessar…" fica no PBU; (21) a credencial dita na lead fica na lead.

## As checagens que vêm junto (no bloco certo)

- **Lead:** o contraste da lead é o paradoxo que a própria VSL construiu, e não um contraste genérico (errado: "Por que duas barbearias
  na mesma rua… uma lota a agenda… e a outra não recebe uma mensagem sequer?"; certo: "Por que um negócio pequeno, com menos de mil
  seguidores, que quase nunca posta nada… vive com a agenda lotada… enquanto um perfil com 1 milhão de seguidores…") (R-BIGIDEA-03).
  A lead não mostra preço e não vende o produto: vende o vídeo (R-LEAD-01, R-LEAD-02).
- **Tese:** toda pesquisa citada tem o quando, o quem (instituição; país quando ajuda) e o que acharam, e cada termo novo é explicado (o
  que é e por que importa): errado "uma médica do Instituto Karolinska, na Suécia… colheu o líquido que banha o cérebro… e encontrou
  substâncias de inflamação"; certo "Dez anos depois, em 2012…", dizer que o líquido é o líquor, por que ele mostra a inflamação, qual
  substância apareceu e o que ela faz. Antes da novidade, a tese prepara o que a pessoa já reconhece ("o cérebro controla tudo → ele tem
  regiões → existe uma região só para a dor… o nosso sensor de dor") (R-CONTACTPOINT-02, R-ARGUMENT-05).
- **Histórias, tese, Big Offer e garantia:** cada dor é uma mini-cena que o público vive ("você vai se arrumar pra dormir, e quando você
  vira de um lado, tá doendo. Quando você vira do outro, tá doendo. E nenhuma posição te alivia."), e não um sintoma raro ("reagir a um
  calor leve como se estivessem se queimando") (R-PAIN-02). A Big Offer e a garantia vendem o sonho em cena, e não só o alívio
  (R-FP-02).
- **Q&A:** o tamanho das respostas segue o molde ou a referência do briefing; "Samurai Q&A" só quando a pergunta vem em tom de resultado
  já vivido (R-SQA-01); dúvida que outro bloco já respondeu sai (R-QA-02).
- **Marcadores em branco:** antes de apontar um `[X]` como pendência, procure nos insumos da campanha (o currículo do especialista, o
  briefing): "a consolidação de X anos de medicina" tinha o número no material.

## Saída

Na entrega (`templates/entrega.md`, seção "Passe de congruência"): a tabela item | status (ok / falha) | trecho | correção proposta; a
lista de loops (abre → paga); a lista de fatos fixos que divergiram. A correção proposta **complementa**: não apaga o que o usuário
escreveu ou aprovou. Uma falha nos itens 1, 2, 3, 5, 6 ou 9 é blocker; nos itens 4, 7, 8 e 10, major (blocker quando muda o
mecanismo, o produto ou a oferta); no item 11, major ou minor, pelo efeito na leitura.
