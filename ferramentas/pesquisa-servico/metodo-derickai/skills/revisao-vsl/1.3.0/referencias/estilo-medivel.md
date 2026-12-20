# Estilo medível (item 11 do passe de congruência)

Tirado de 75 pares "texto da IA → texto aprovado pelo copy chief", medidos. Diz **como as frases são escritas**; não decide a estrutura
dos blocos, a lead, a oferta nem o vocabulário do nicho (esse vem da pesquisa do público e do banco de dores). Os papéis entre
colchetes ([sintoma], [solução comum]…) são para trocar pelo caso.

**Ordem da revisão:** primeiro o que **sai** (G-06, G-08, G-15), depois a **forma** das linhas (G-01 a G-03), as **ligações** (G-04),
as **provas** (G-05) e o resto.

## As regras, com o teste de cada uma

| Regra | Teste (sim ou não) |
|---|---|
| G-01 Mini-cena no lugar do sintoma | Dá para filmar a linha, e a maior parte do público já viveu essa cena? (cena rara ou pitoresca também é erro) |
| G-02 A estranheza dita com lógica | Quem nunca teve o problema entende, só pela frase, por que aquilo é estranho? ("uma pancada forte causa uma dor forte… e um toque leve causa uma dor leve") |
| G-03 Frase inteira e ligada, que se lê num fôlego, e não fragmento (item 40, 14/10/2026) | Há 2 ou mais linhas seguidas com até 3 palavras e sem verbo? Se sim, junte. (O golpe curto que responde à linha de cima fica: "Não." / "Viu só?") Errado: "Em 4 fases. E nessa ordem." Certo: "[O método] é um protocolo de 4 fases que faz exatamente isso." |
| G-04 Ponte entre as linhas | Dá para dizer com uma palavra (porque, então, depois, mas) por que esta linha vem depois da anterior? "E" de enfeite não é ponte |
| G-05 Prova em passos, com quando e com quem | A prova tem quando, quem, o que fizeram e o que acharam, em linhas separadas, e termina no "você"? Sem nome de pesquisador (salvo famoso) nem de revista |
| G-06 Um argumento, uma prova forte | Apagando o trecho, a crença que o argumento precisa instalar continua de pé? Se continua, sai |
| G-07 Comparação de sensação, sim; analogia de mecanismo, no máximo uma por argumento | A comparação descreve uma sensação (fica) ou um mecanismo (no máximo uma)? |
| G-08 Sem bordão de fecho | Apagando a expressão, a linha perde informação? "Resumindo? … Simples assim.", "O xis da questão é…", "Isso mesmo que você ouviu.", "Entendeu o tamanho disso?", "Olha que loucura…", "Eu sei que o nome pode parecer complicado…" (no máximo um por bloco, onde faz trabalho) |
| G-09 Chamar a pessoa antes da revelação | Antes da revelação principal do bloco há uma linha que chama a pessoa e diz o que ela ganha se ouvir? |
| G-10 Retomada curta | O nome ou a lista repetida estava a até 2 linhas? Troque por pronome ou pela categoria ("a caneta", "esse remédio") |
| G-11 Nome chiclete pouco, e sempre com o que ele é | Aparece mais de 2 vezes a cada mil palavras (fora da apresentação)? Aparece solto, sem dizer o que é? Na lead, pistas variadas |
| G-12 Promessa concreta, com as soluções comuns negadas | A promessa diz o resultado no vocabulário do problema e nega pelo menos duas soluções que o público já tentou? |
| G-13 Validação com quem garante | "Não é frescura", "não é culpa sua" e a afirmação contra o senso comum dizem quem garante (o narrador com a credencial, ou a fonte)? |
| G-14 Listas curtas, variadas, sem a mesma abertura | Há 5 ou mais linhas seguidas com a mesma abertura, ou 10 ou mais itens? Corte os fracos e varie a forma (pergunta, condição, progressão no tempo, duas dores numa frase) |
| G-15 Entrar direto, sair direto | Apagando as palavras antes do sujeito ("Poucas pessoas sabem disso, mas", "Pra você ter uma ideia", "Veja,", "Agora, imagina"), a frase perde algo? |
| G-16 Intensidade na dor e na certeza; um adjetivo por coisa | A dor ou a afirmação central tem intensidade? Algum substantivo tem dois adjetivos de enfeite? Nunca atenuar ("pode", "talvez") o que a copy afirma |
| G-17 Marcas de fala para o locutor | A palavra do contraste está em caixa alta ("SEM [problema]")? A virada forte tem travessão (一)? Nada de frase inteira em caixa alta |
| G-18 A objeção acalmada onde nasce | Depois de uma linha que pede esforço, renúncia ou fé, a seguinte acalma a dúvida? |
| G-19 Resumo em tópicos no fim do argumento | A cadeia de causas termina em 3 ou 4 tópicos, cada um com sujeito e verbo? (não em história nem em lead) |
| G-20 O narrador vive a história | Em cada passo da história, o narrador faz, aprende ou reage, na 1ª pessoa? |
| G-21 Detalhe verdadeiro para quem fala e para o público inteiro | O detalhe é verdade para o especialista e serve ao público todo ("se você ou alguém que você conhece…")? |
| G-22 Lead: pista no lugar da explicação | Quem só viu a lead consegue dizer a causa, o nome do método ou as fases? Se consegue, entregou demais |

## Os alvos medidos

A 1ª versão da IA está entre parênteses para mostrar onde ela costuma errar. Os números vêm da versão aprovada.

| Item | Alvo | Como medir |
|---|---|---|
| Palavras por frase, em história e tese | 12 a 16 (IA: cerca de 9) | palavras ÷ frases (`medir_escrita` ou a conferência por código) |
| Linhas com até 3 palavras, em história e tese | até 7% (IA: 9% a 14%) | linhas curtas ÷ linhas |
| Bordões da G-08 | até 1 por bloco (IA: 5 por mil palavras na tese) | contar |
| Analogias de mecanismo | até 1 por argumento | contar "é como", "como se" que explicam funcionamento |
| Nome chiclete | até 2 por mil palavras, fora da apresentação (IA: 6 a 14) | contar o nome e as variações |
| Mesma abertura em linhas seguidas | até 2 (passe, item 8); conectivos e itens de lista anunciada, até 4 (IA chegou a 13) | a maior sequência |
| Itens numa lista de dor ou benefício | 4 a 9 (IA: 11 a 13) | contar |
| Números | em algarismos ("8 vezes", "3 dias", "3h da manhã") | procurar números por extenso |
| Nomes próprios numa prova | 1 instituição; nenhum pesquisador, salvo famoso | contar |
| Chamada antes da revelação central | pelo menos 1 por bloco de discovery, tese e lead | procurar a linha |
| Promessa | resultado no vocabulário do problema + pelo menos 2 soluções comuns negadas | ler o fecho |
| Adjetivos empilhados | nenhum substantivo com 2 adjetivos de enfeite | ler |

**Três regras antigas que estes pares contradizem:** as marcas de fala não são checklist (use onde o locutor precisa); "frases curtas"
levou ao texto picado (o alvo é 12 a 16 palavras por frase, com uma batida por linha); lista longa na lead (o alvo é 4 a 9 itens).
**Assunto sensível** (estatística de suicídio, cena íntima negativa): pergunte ao usuário antes de manter.
