# Mesa do mercado, moldes e filtros — Nome Chiclete

Leia este arquivo inteiro na Etapa 2, antes de gerar. Ele traz o método que funciona na prática: a mesa do mercado primeiro, gerar só nos moldes que convertem, cortar com os vetos e escolher comparando. As regras vêm do conceito `027-sticky-name` (peças `conceitos/027-sticky-name#1` e `#2`) e das correções feitas pelo autor do método numa campanha de saúde, em que o nome chiclete foi a etapa com mais correções (22) e "nome fraco" o erro mais comum de todo o caso.

---

## 1. A mesa do mercado (antes de gerar qualquer nome)

1. **Levante os nomes chiclete que o mercado já usa** para o MP, para o MS e para a oportunidade: nas VSLs primas da campanha e em outras VSLs do mesmo tipo de nicho (repertório do usuário com `consultar_repertorio` e `ler_do_repertorio`; web com `buscar_web`).
   - **A fonte é o mesmo tipo de nicho.** Quando a campanha é de saúde, beleza ou relacionamento, a base são VSLs desses nichos; VSL de renda extra ou de criação de conteúdo não serve de base. Quando a campanha é de renda extra ou de outro nicho de ganhar dinheiro, é o contrário: minerar as VSLs de renda extra que estão escalando é obrigatório.
   - Biblioteca de anúncios de e-commerce (DTC) não é fonte de nome chiclete.
   - Errado: buscar nomes numa VSL de renda extra para uma campanha de fibromialgia. Certo: numa campanha de renda extra, minerar as VSLs de renda extra que estão escalando.
2. **Leia como o MP e o MS são embalados na copy**, e não só a tabela de uma dissecação (ela deixa nome passar). "Eu chamo de…" às vezes revela o nome do produto, e não o nome chiclete.
3. **Registre em tabela:** nome | alvo (MP, MS ou oportunidade; inteiro ou parte) | referente (o que batiza, numa frase) | núcleo (palavra e tipo) | modificador (palavra e tipo) | outros rótulos na copy | fonte | quando rodou (ano ou período, se souber).
4. **Tire os padrões:** que núcleos e modificadores se repetem, o que está gasto (seção 6) e que vaga ninguém ocupa.
5. Exemplo de mesa aprovada: peça `app/exemplos/nome-chiclete/mesa-mercado-primos-case002` (em partes: `#1`, `#2`, `#3`), de uma campanha de saúde. Leia os avisos da seção 7 antes de usá-la.

Se a dissecação ou o repertório marcar como chiclete um nome da **função**, trate-o como nome descritivo (a função não recebe nome chiclete).

## 2. Os moldes que convertem (gerar só dentro deles)

Todo molde é **núcleo + modificador** (tipos em `conceitos/038-sticky-name-core-type` e `conceitos/039-sticky-name-modifier-type`).

| Alvo | Molde | Exemplos de forma |
| --- | --- | --- |
| **MP** | um vilão que todo mundo conhece (ou um bicho que faz a ação dele) + onde ele age, que doença causa, quando age ou como se corrompeu (núcleo vilão + intensificador visual do problema, ou qualificador de período, nacionalidade ou local) | Parasita Diabético, Bactéria Noturna, Cupim Cerebral, Testosterona Tóxica, Colesterol Peniano |
| **MS com um ativo** (ingrediente, receita, item) | o ativo, ou a solução dominante que ele imita, + um qualificador (associação à pergunta paradoxal, intensificador de benefício, quebra de objeção, formato da informação) | Iogurte Bariátrico, Truque do Vinagre de Maçã |
| **MS que é protocolo** (em fases) | o que o protocolo faz (limpa, sela, zera, reseta, reprograma…) + onde. O referente é o protocolo inteiro, e não uma fase (R-STICKYNAME-06) | [reset] + [onde age] |
| **Oportunidade** (renda extra) | o que trabalha pela pessoa, o que ela recebe ou o que gera o dinheiro + um modificador curioso (oculto, premiado, anônimo, emprestado). Nunca o acontecimento, nunca uma profissão sozinha, nunca um negócio que ela teria de montar | Estoque Oculto, Micro Jobs |
| **Metáfora** | só um objeto concreto que faz o que aquela parte do mecanismo faz (um alarme, um sensor, um interruptor, um filtro), e sem dizer que um órgão inteiro É o objeto (V3c) | [alarme] + [o que deu errado] |

- **Não force "remédio famoso + qualificador" num protocolo.** Esse molde só vale quando o MS é um ingrediente ou uma receita que imita a solução famosa, e a solução famosa só vale quando é de fato a dominante no nicho (R-STICKYNAME-06, 07). Errado, para um protocolo de 4 fases contra a dor: "Morfina Brasileira", "Soro Neural", "Vacina Brasileira", "Ozempic Intestinal". Errado também: um nome que batiza só a fase 1 ("Selagem Intestinal"). Certo: um nome que diz o que o protocolo inteiro faz ([reset] + [neural]: limpa e zera a sensibilidade à dor).
- **Analogia solta não é nome.** O nome nasce de uma parte do mecanismo, e não de uma "analogiazinha". Errado: "Fogo Escondido", "Protocolo Apaga-Fogo", "Comida da Avó", "Transplante de Cozinha". Certo: um vilão que todo mundo conhece + o lugar onde ele age ([veneno] + [neural]), batizando a toxina que escapa do intestino e inflama o sensor de dor.
- **Ao gerar, use palavras simples, fáceis, de memorização rápida, que soem bem juntas na língua do país da VSL.** Prefira a palavra popular à técnica ("canela", e não "berberina"; "veneno", "bactéria", "cérebro", "intestino"). Fale "o [nome]" numa frase da VSL em voz alta. Isso orienta a geração e pesa na comparação; não é um veto (o número de palavras e o som não derrubam um nome sozinho).
- **Não leve para o nome um ingrediente que o usuário tirou da VSL.** Errado: pôr no nome um ingrediente da entrega que o usuário disse que nem quer citar. Quando a solução é o protocolo em si, o nome é do protocolo.
- **Varie a ideia, e não só a forma.** Uma mesa de 6 a 12 nomes com núcleos e universos diferentes (o item, o povo, a figura, o vilão, a tendência), e não sinônimos da mesma cabeça.

**As palavras do método** (camada 1 do 027; não vêm na peça do servidor):
- **Palavra de ação:** um substantivo que nomeia um jeito de fazer ou de usar (truque, ritual, reset), e não um objeto que se compra pronto. O nome pode não ter.
- **Item comum:** alimento, bebida, tempero ou objeto que a maioria das casas do país da VSL tem, ou que todo supermercado de bairro vende, na parte que se come ou se usa (não a casca, o caroço, a semente, a membrana, o talo). Estado, temperatura, preparo, hora e quantidade não tiram o item da categoria.
- **Detalhe de uso:** o momento ("Bedtime", "em jejum", "ao acordar": a hora de uso pesa a favor, e não como esforço), o estado ou a temperatura, o preparo, a quantidade ou o número de itens, passos ou palavras, a duração, o custo.
- **Segundo elemento forte:** um segundo item comum, um bicho, uma figura ou um objeto que o público já liga ao resultado.
- **Vilão:** o núcleo é a causa do problema, algo que faz mal no corpo.
- Quem julga um nome recebe com ele: o país e a língua da VSL, o nicho, o resumo da ideia (o gancho, o mecanismo, os personagens, povos, lugares e ingredientes citados) e o formato do produto. Regra que depende de um dado que não veio não se aplica.

## 3. Os vetos (eliminatórios: um SIM derruba o nome)

Uma pergunta de sim ou não por veto, para cada nome **sozinho**, numa etapa à parte da comparação. Só os que passam vão para a comparação.

0. **Referente (R-STICKYNAME-01, 12).** Diga numa frase que parte do MP, do MS ou da oportunidade o nome batiza. Se a resposta é um sintoma, um efeito no corpo, o produto, a função ou o acontecimento, o nome cai. Errado: "Pele de Vidro" (é o sintoma). O nome também cai quando é só promessa, benefício ou slogan.
1. **V1, soa como o produto ou como a compra (R-STICKYNAME-01).** (a) Forma em que o produto pronto é vendido: cápsula, comprimido, pílula, goma, gotas, pó, sérum, creme, loção, adesivo, áudio, curso, aplicativo, kit, fórmula; (b) loja ou rede de lojas, e a marca de empresa usada para sugerir o produto ou a venda; (c) palavra de compra: oferta, desconto, frete, grátis, promoção, compre, loja; (d) o nome do produto da VSL, a marca de quem vende ou qualquer ideia de que vai vender algo. **Não é V1:** a marca conhecida que é (1) algo comum e popular que o público já conhece e usa ("Vicks VapoRub Trick") ou (2) algo de qualidade, caro, reposicionado como alternativa barata, natural ou diferente ("Natural Mounjaro", "$2 Korean Mounjaro"); como se toma ou se usa em casa (shot, dose, gole, receita, chá, água, banho); o meio do mecanismo (frequência, onda, sinal); o remédio, procedimento ou produto famoso que o núcleo imita; a loja junto de um preço baixo; um preço sozinho. Errado: "Truque da Goma" numa VSL de goma. Certo: "Truque do Vinagre de Maçã".
2. **V2, dinheiro onde não cabe (R-STICKYNAME-11).** Lei da atração e renda extra: nenhum valor em dinheiro nem a palavra dinheiro, money ou cash (riqueza, prosperidade, bênção não contam). Errado, em renda extra: "Sistema de R$ 500 por Dia". Saúde: nenhum valor acima de 5 na moeda do país (limite ainda a confirmar); o custo baixo de um item comum soma.
3. **V3, soa como piada (R-STICKYNAME-03).** (a) Traço de caráter ou emoção numa parte do corpo ou no problema (guloso, preguiçoso, bravo), ou diminutivo; (b) o problema virando monstro ou criatura inventada; (c) um órgão inteiro virando um objeto; (d) apelido de deboche ou de criança. **Não é V3:** necessidade física (sede, fome, sono), papel de vilão (ladrão, assassino), pessoa, povo, figura religiosa ou bicho que não é o problema, organismo que vive no corpo, peça dentro do corpo. Errado: "Bactéria Gulosa" (caráter), "Intestino Peneira" (o órgão vira objeto; não faz sentido), "Bactéria Furadeira" (cômico).
4. **V4, palavra que o público pode não conhecer (R-STICKYNAME-04).** Se você está em dúvida se o público conhece uma palavra do nome, o nome sai da mesa direto, sem virar pergunta ao usuário (foi o que o autor do método fez na campanha de saúde). Conta como conhecida a palavra que o público ouve no dia a dia do nicho, mesmo técnica ("Ozempic", "GLP-1" em emagrecimento). Exemplos de palavras que o autor do método reprovou como difíceis ou pesadas: "reumática", "dessensibilização", "microfonia".
5. **V5, fora da ideia (R-STICKYNAME-05).** Elemento que contradiz a promessa, ou sem relação nenhuma com o problema, a solução, a origem da ideia e o universo do nicho. Inclui: nada psicológico ("mental", "gatilho") quando o mecanismo é físico. Não é V5 o elemento que reforça o núcleo.
6. **V6, só o que a pessoa já sente (R-STICKYNAME-12).** O nome inteiro cabe em "eu tenho ___" ou "eu quero ___", sem nenhuma palavra que diga algo que ela não sabia.

**Não é veto** (nenhum destes derruba um nome): falar do problema ou de um vilão; citar órgão, hormônio, doença, sintoma, pessoa famosa, figura religiosa, povo ou bicho; ter um número, um preço baixo ou uma duração; ter três palavras ou mais; não ter palavra de ação; usar palavra em inglês ou de tecnologia que o público usa; ter um elemento fora do resumo da ideia que reforça o núcleo; usar um padrão gasto (a saturação é marcada à parte, seção 6).

## 4. A comparação dois a dois (feita por você, com os critérios escritos)

Compare os nomes que passaram nos vetos **dois a dois, para a mesma VSL, nas duas ordens** (A contra B e B contra A), e some as vitórias (R-STICKYNAME-21, 22). Um nome sozinho só passa pelos vetos; as forças só valem comparando.

- **Mesmo núcleo → decide a construção:** cada palavra trabalha, e nenhuma sobra (F1, R-13; entre duas versões da mesma ideia, ganha a de menos palavras, a não ser que a palavra a mais faça algo que a menor não faz); não entrega de bandeja (F2, R-14); não lembra esforço nem desgosto, como dieta, treino ou engolir algo ruim (F3, R-15); o item comum ganha especificidade com um detalhe de uso, a palavra de ação ou um segundo elemento forte (F5, R-16); a forma natural na língua do país, fácil de falar e de lembrar (F8, R-19); diz o item, e não a categoria dele (F9, R-20). Errado, por som e tamanho: "Fio Desencapado" ("nome grande, nome feio"), "Termostato Inflamado", "Fusível Inflamado", "Sentinela Inflamada".
- **Núcleos diferentes →** ganha o que mais dá vontade de saber o que é, é mais fácil de lembrar e é mais crível como descoberta, pesando a ideia e a construção: o núcleo tem poder para o público (um item comum pesa mais que um item que ele não reconhece ou não sabe onde comprar; F4, R-07); o vilão que dá para ver acontecendo no corpo (F6, R-17); o núcleo do universo que o público liga ao resultado e que carrega a promessa da ideia (F7, R-18). Em saúde, quando a solução é um item comum, o nome dele com um detalhe de uso costuma ganhar de um nome de vilão (tendência, e não lei).

## 5. Nunca encher a mesa com nome fraco

- Mostre ao usuário só os nomes que passaram nos vetos e ficaram no topo da comparação.
- Se nenhum ficou forte, diga isso e volte à geração com **ideias novas** (outro núcleo, outro universo, outro molde), e não com sinônimos da rodada que falhou. "Legalzinho, mas ainda não é marcante" é rodada sem acerto.
- Quando o usuário aponta uma linha ("trabalhe mais na linha do alarme, do interruptor"), a rodada seguinte fica nessa linha.
- Não atribua ao usuário uma técnica ou um método; diga de onde vem (o método da skill) e não volte a usar o que ele tirou.
- Mostre todas as opções que passaram antes da recomendação; a escolha é do usuário (portão B).

## 6. A saturação (à parte, com período)

Quem julga o nome não julga a saturação (R-STICKYNAME-08). Os vetos (seção 3) e a comparação (seção 4) valem do mesmo jeito em todo nicho, inclusive os que não são saúde, lei da atração ou renda extra (relacionamento, por exemplo). Cada finalista leva um campo à parte, **saturado: sim/não**, com o período. A saturação não muda a comparação e **não corta o nome**: o usuário decide (numa campanha de saúde, a IA cortou como "saturado" justamente o nome que o autor do método escolheu). Se a peça `conceitos/027-sticky-name` trouxer uma tabela mais nova, vale a dela.

| Padrão ou objeto | Nicho | Saturado em |
| --- | --- | --- |
| "Natural" + solução dominante (Natural Mounjaro, Natural Viagra, Natural Botox, Natural Metformin) | todos | 2025 a 2026 |
| Nacionalidade + Mounjaro (Japanese Mounjaro, Mounjaro Japonês) | emagrecimento | 2025 a 2026 |
| Pink salt | emagrecimento | registrado antes de 2026 |
| "Truque da banana" | saúde | a partir de 2026 |

No lugar do modificador gasto, um específico e curioso: preço + lugar ("$2 Walmart Mounjaro"), origem ("African Viagra"), preço + cor ("$2 Blue Retinol"), povo associado ao resultado ("Korean Minoxidil"). Um nome igual ou quase igual ao de um concorrente ativo ("já existe") é colisão: sinalize, sem cortar.

## 7. Os exemplos do servidor (`app/exemplos/nome-chiclete/…`) e o que tirar deles

Peça o exemplo do passo em que está; nenhum é leitura obrigatória inteira. Quando um exemplo contradiz o método, vale o método.

| Peça | Para quê | O que tirar dele (e o que não) |
| --- | --- | --- |
| `o-que-e-nome-chiclete` | o que é o nome chiclete, as três técnicas (Mecanismo Viral, Paradoxo, Timing) e exemplos de núcleo + modificador | As técnicas e os exemplos. Hoje: "Mounjaro" é núcleo do tipo **solução dominante**; "Mounjaro Natural" está saturado; o nome também batiza a oportunidade |
| `mesa-mercado-primos-case002` (`#1` a `#3`) | uma mesa do mercado aprovada (saúde) | **Só os nomes e os padrões de mercado.** Não a arquitetura: a coluna "cabeça + complemento" vinha invertida (o "truque" é o modificador; o núcleo é a coisa), e "Sexy Opportunity" e os outros estilos não são tipos do método. A vaga "Mounjaro natural" hoje está saturada |
| `nomes-aprovados-case002` | uma entrega de nomes aprovados | O nível de concretude do referente; o formato é o da seção "Nomes canônicos" do `templates/entrega.md` |
