definition: 'A forma que uma prova assume para dar à pessoa um motivo para acreditar, organizada em cinco grupos (o Derick chama de "famílias de prova"; no sistema, "família" fica só para as famílias de bloco): visuais, lógicas, científicas, sociais e de credibilidade. Uma mesma prova pode combinar vários tipos.'
properties: []
values:
- id: demonstration
  label: Demonstração
  definition: Mostrar o mecanismo acontecendo, com um objeto ou uma encenação (por exemplo, a garrafa com bolinhas que não saem, no Brazilian Mounjaro).
  attributes:
    group: visual
- id: illustration
  label: Ilustração
  definition: Imagem, desenho ou animação na tela que mostra o que está sendo dito (por exemplo, a ressonância do cérebro).
  attributes:
    group: visual
- id: vivid-experience
  label: Experiência vívida
  definition: Uma cena que a pessoa visualiza mentalmente, inclusive a experiência que ela já vive (por exemplo, "nos dias em que o seu intestino trava, você sente o dobro de dor"). Prova visual não é só o que se mostra; é também o que se vê na cabeça.
  attributes:
    group: visual
- id: self-test
  label: Autoteste
  definition: 'A pessoa testa em si mesma durante a VSL e vê o resultado (por exemplo, apertar a barriga no Programa ACTIVE; "você já fez dietas e ainda assim não teve resultado? essa é a maior prova", no Brazilian Mounjaro; "vamos fazer um teste no seu perfil", no Formato Criativo de Conteúdo). Inclui o autodiagnóstico: a lista de sintomas para a pessoa se reconhecer ("se você sofre de algum destes sintomas…", no Sonus360).'
  attributes:
    group: visual
    other_names: autodiagnóstico
- id: example
  label: Exemplo
  definition: Um caso concreto e conhecido que mostra a afirmação valendo (por exemplo, bater o dedinho na quina; Chaves e Faustão para "tudo que faz sucesso é repetitivo").
  attributes:
    group: visual
- id: analogy
  label: Analogia
  definition: Comparar o mecanismo com algo do dia a dia que funciona do mesmo jeito (por exemplo, o cano furado, o copo que transborda, o freio de mão puxado).
  attributes:
    group: visual
- id: metaphor
  label: Metáfora
  definition: Dar ao mecanismo a imagem de outra coisa (por exemplo, "desligando as luzes de cada cômodo"). Só é prova quando sustenta outra afirmação.
  attributes:
    group: visual
- id: logical-argument
  label: Argumento lógico
  definition: Um raciocínio de causa e consequência que a pessoa acompanha sozinha (por exemplo, "enquanto houver buraco, qualquer bactéria boa que entrar é desperdício").
  attributes:
    group: logical
- id: reason-why
  label: Reason why
  definition: A explicação do porquê de algo (por exemplo, o motivo real das vagas limitadas). Pode descartar a explicação que o público costuma dar antes de dar o motivo, como no Prosperity ("Algumas pessoas acreditam que isso é uma provação… Mas, isso não é verdade! Isso acontece, porque… medo, angústia ou ansiedade").
  attributes:
    group: logical
- id: mechanism
  label: Mecanismo
  definition: A explicação de como a coisa funciona por dentro, usada como motivo para acreditar no resultado.
  attributes:
    group: logical
- id: facts
  label: Fatos
  definition: Dados conhecidos ou verificáveis (por exemplo, 9 de cada 10 fibras do nervo vago sobem para o cérebro).
  attributes:
    group: logical
- id: specificity
  label: Especificidade
  definition: Números, prazos e detalhes exatos que tornam a afirmação crível (por exemplo, 7 dias, janela de 12 horas).
  attributes:
    group: logical
- id: study
  label: Estudo
  definition: Pesquisa científica citada, de preferência com ano e instituição (por exemplo, Michigan, 2002).
  attributes:
    group: scientific
- id: scientific-language
  label: Linguagem científica
  definition: Termos técnicos que dão peso científico, de preferência com um apelido (por exemplo, "córtex somatossensorial, ou o nosso sensor de dor").
  attributes:
    group: scientific
- id: statistics
  label: Estatística
  definition: Números de frequência ou de resultado (por exemplo, "só funciona para 1 em cada 10").
  attributes:
    group: scientific
- id: chart
  label: Gráfico
  definition: Um gráfico ou tabela na tela que mostra o dado.
  attributes:
    group: scientific
- id: testimonial
  label: Depoimento
  definition: Uma pessoa contando o próprio resultado.
  attributes:
    group: social
- id: review
  label: Avaliação
  definition: Avaliações, comentários e notas de clientes.
  attributes:
    group: social
- id: social-scale
  label: Escala social
  definition: Muita gente fala, usa, compra ou sofre do mesmo, com ou sem número, e isso é o motivo para acreditar (por exemplo, "tá todo mundo comentando", "mais de 16 mil pessoas já usaram", "esgotou três vezes"). É prova social junto com o depoimento e a avaliação (Derick, 08/10/2026).
  attributes:
    group: social
- id: before-after
  label: Antes e depois
  definition: A comparação do estado antes e depois da solução (por exemplo, as fotos da irmã da Dra. Miller).
  attributes:
    group: social
- id: case-study
  label: Estudo de caso
  definition: A história de um paciente ou cliente contada em detalhe, como prova (por exemplo, a paciente com fascite plantar).
  attributes:
    group: social
- id: shielding-proof
  label: Prova de blindagem
  definition: Um grupo que vive a solução e não tem o problema (por exemplo, os rarámuri que quase não têm fibromialgia; as brasileiras que comem comida gordurosa e continuam magras).
  attributes:
    group: social
- id: track-record
  label: Histórico
  definition: A trajetória e os números de quem fala (por exemplo, 24 anos de medicina, coordenador de duas UTIs).
  attributes:
    group: credibility
- id: expert-endorsement
  label: Apoio de especialista ou instituição
  definition: Um especialista ou uma instituição de peso por trás da afirmação (por exemplo, "o mesmo instituto que escolhe o Prêmio Nobel").
  attributes:
    group: credibility
- id: media
  label: Mídia
  definition: Aparições em programas, jornais e veículos.
  attributes:
    group: credibility
- id: publication
  label: Publicação
  definition: Livros, artigos e publicações de quem fala.
  attributes:
    group: credibility
- id: celebrity
  label: Celebridade
  definition: Uma pessoa famosa ligada à afirmação (por exemplo, Lady Gaga, Gisele Bündchen).
  attributes:
    group: credibility
- id: quote
  label: Citação
  definition: Uma frase de uma autoridade ou o título de um estudo, citado literalmente.
  attributes:
    group: credibility
rules:
- id: R-PROOFTYPE-01
  statement: Uma prova pode ter vários tipos ao mesmo tempo; classificar todos os que ela cumpre.
  check: llm
  severity: warning

# Tipo de prova

Classifica cada prova. Uma prova pode combinar vários tipos.

| Família | Tipos |
| --- | --- |
| **Visuais** (o que se mostra e o que se visualiza) | Demonstração, ilustração, experiência vívida, autoteste, exemplo, analogia, metáfora |
| **Lógicas** | Argumento lógico, reason why, mecanismo, fatos, especificidade |
| **Científicas** | Estudo, linguagem científica, estatística, gráfico |
| **Sociais** | Depoimento, avaliação, escala social, antes e depois, estudo de caso, prova de blindagem |
| **De credibilidade (as credenciais)** | Histórico, apoio de especialista ou instituição, mídia, publicação, celebridade, citação |

**Credenciais (Derick, 08/10/2026):** "credencial" é o grupo de credibilidade inteiro, e não um tipo. O histórico (`track-record`) é um tipo dentro dele, ao lado da publicação, da mídia e dos outros. Uma marca "Prova de Credencial" diz o grupo; o tipo diz qual credencial é.

**Prova visual não é só o que aparece na tela.** A experiência que a pessoa já vive, quando a copy a descreve, é uma prova visual de experiência vívida: ela vê a cena na cabeça.

**Três tipos vieram das VSLs analisadas:**

- **Experiência vívida:** "nos dias em que o seu intestino trava, você sente o dobro de dor" (Dr. Demian).
- **Autoteste:** a pessoa testa em si mesma (apertar a barriga no ACTIVE; a pergunta das dietas no Brazilian Mounjaro; o teste do perfil no FCC).
- **Prova de blindagem:** um grupo que vive a solução e não tem o problema (os rarámuri; as brasileiras).
