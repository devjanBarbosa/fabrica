# O formato de copy do Derick

Este arquivo é a fonte única do formato. O script monta o prompt do modelo a partir dele: mudou aqui, muda a skill inteira.

## A ideia

A copy é lida como é falada: **uma frase, ou um pedaço curto de frase, por linha**, com uma linha em branco entre as linhas. Cada linha se lê num fôlego. Assim dá para ver o ritmo da fala, o peso de cada frase e onde a VSL respira. Também fica fácil comparar, recortar e reaproveitar trechos.

## Molde 1: uma pessoa falando (monólogo)

Só o formato importa; o conteúdo é de outra VSL.

```
Em 2003, cientistas franceses estavam pesquisando um tratamento para uma doença degenerativa rara…

… quando eles acidentalmente descobriram uma proteína tóxica que parece ser a verdadeira causa do envelhecimento das mulheres…

E após 17 anos de pesquisa, eles também descobriram como neutralizar essa proteína…

E criaram um método revolucionário que pode rejuvenescer a pele em pouco tempo…

Porque, ao contrário das outras soluções contra rugas do mercado…

Esse método não tenta fazer as células velhas da pele rejuvenescerem…

Na verdade ele ajuda o corpo a eliminar essas células velhas e substitui elas por células novinhas em folha…

E olha… Após 17 anos pesquisando sobre como mulheres podem rejuvenescer o rosto e recuperar a autoestima…

Eu já vi absolutamente tudo o que há pra se ver desse mundo…

E já vou adiantando… A culpa não é sua!

Bom, vamos começar…

“— Droga… Olha o meu rosto, que bagunça… esqueci de colocar maquiagem”, ela pensou

Mas quando ela olhou no espelho pela segunda vez…

Ela percebeu que já estava maquiada…

… e essa foi a primeira vez que ela realmente viu que ela tinha envelhecido.
```

## Molde 2: mais de uma pessoa falando (entrevista, depoimentos)

Quando o falante muda, entra uma marcação em negrito com o número do falante e quem ele é. A primeira linha da fala vem logo abaixo da marcação, sem linha em branco entre as duas.

```
**\[Speaker 1\] 一 Entrevistadora:**
Fico lisonjeada que você tenha aceitado nosso convite, Dra. Miller!

**\[Speaker 2\] 一 Dra. Diane Miller:**
A honra é toda minha em estar aqui hoje, Helen!

Eu acompanho o programa de vocês há anos…

E estar aqui falando sobre um assunto tão importante, é um privilégio imenso pra mim.

**\[Speaker 1\] 一 Entrevistadora:**
Que bom, doutora!

Agora, eu te pergunto, o que você preparou pra gente aqui hoje?
```

O script insere as marcações. O modelo que organiza o texto não escreve marcação nenhuma.

## Regras do formato

1. **Uma frase, ou um pedaço curto de frase, por linha.** Frases longas são quebradas em pedaços que se leem num fôlego, como nos moldes. Na prática, poucas linhas passam de 25 palavras.
2. **Toda linha termina com pontuação:** "…", ".", "?", "!" ou ":" (ou aspas fechando uma fala citada). Nunca termina em vírgula nem sem pontuação.
3. **Quando a frase continua na linha seguinte,** a linha termina em "…". A linha seguinte começa com "… " e letra minúscula se for o complemento da mesma frase, ou com maiúscula se já puder ser lida sozinha.
4. **"…" também marca as pausas e suspensões da fala.** No resto, vale a pontuação normal do idioma da transcrição: ponto, vírgula, interrogação, exclamação, e travessão e aspas nas falas citadas. A transcrição costuma ter trechos inteiros sem pontuação, ou com pontos no lugar errado. Pontue esses trechos pelo sentido da fala.
5. **Negrito (`**assim**`) só nos nomes que a própria fala dá a conceitos, mecanismos, métodos ou produtos,** na primeira vez que aparecem (por exemplo, o nome de um ciclo, de uma proteína apresentada como a chave, de um sistema ou do produto).
6. **O idioma é o da transcrição.** Uma transcrição em inglês continua em inglês; o formato é o mesmo em qualquer idioma. Nunca traduza.

## Regras de fidelidade (as mais importantes)

A transcrição organizada vai ser lida, analisada (por exemplo, dividida nos blocos de construção da VSL) e usada como referência de copy. Por isso, cada palavra dita precisa estar lá, na mesma ordem.

1. **Não acrescente, não tire, não resuma, não reescreva e não reordene nada.** As marcas de fala ficam ("tá?", "sabe?", "you know", "look"), e as repetições que fazem parte da fala também ("de novo, de novo e de novo").
2. **Só pode corrigir erros evidentes de transcrição**, e toda correção vai para a lista de correções:
   - uma palavra que o reconhecimento de voz trocou por outra de som parecido e que não faz sentido na frase (por exemplo, "bloqueio ocudo" no lugar de "bloqueio oculto");
   - uma palavra cortada, quando o que foi dito é evidente pelo resto da frase;
   - a grafia de um nome (de pessoa, produto, instituição) que a transcrição escreve de jeitos diferentes: use a grafia indicada em `grafia_dos_nomes`, quando ela vier;
   - os artefatos da transcrição, que não são fala: marcas de som ou de idioma (por exemplo, "Foreign.", "[Music]") e a palavra duplicada por erro de reconhecimento ("two weeks weeks"), quando a repetição não faz sentido na fala.
3. **Na dúvida, mantenha como está.** Se um trecho parece cortado ou sem sentido e não dá para ter certeza do que foi dito, ele fica como veio.
