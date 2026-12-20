definition: O que a pessoa quer para a vida dela, em resposta ao problema que vive. Tem o mesmo resultado final do mercado, mas num caminho, contexto ou situação específica, e é ele que define um nicho. É sempre de um de dois tipos, realização (quer algo que nunca teve) ou resolução (quer voltar ao que era antes do problema).
properties:
- name: id
  type: string
  required: true
  pattern: ^pd_[a-z0-9]{4,}$
- name: statement
  type: string
  required: true
  description: O desejo no infinitivo, nas palavras do nicho (por exemplo, emagrecer depois dos 40, reverter a diabetes tipo 2).
- name: desire_type
  type: enum
  values:
  - realization
  - resolution
  required: true
  description: realization = o problema sempre existiu e a pessoa quer algo que nunca teve; resolution = o problema apareceu e ela quer voltar ao que era.
- name: niche_language
  type: text
  description: Linguagem do nicho. Palavras e expressões que o nicho usa para falar desse desejo (por exemplo, no vestibular, previsibilidade e carreira sólida).
rules:
- id: R-PRIMARYDESIRE-01
  statement: O desejo primário tem o mesmo resultado final do mercado; se o resultado final muda, ele pertence a outro mercado.
  check: llm
  severity: error
- id: R-PRIMARYDESIRE-02
  statement: O desejo primário e o problema são identificados por convergência. Fazendo a engenharia reversa de todas as dores, medos, benefícios e sonhos do avatar, todos apontam para o mesmo problema e para o mesmo desejo. Um traço que não aponta para eles é de outro nicho, ou o problema e o desejo estão mal definidos.
  check: llm
  severity: error
- id: R-PRIMARYDESIRE-03
  statement: Cada nicho tem exatamente um desejo primário, e cada desejo primário define um único nicho.
  check: code
  severity: error
- id: R-PRIMARYDESIRE-04
  statement: O enunciado está no infinitivo, nas palavras do nicho, e sem mecanismo (como a pessoa acredita que vai conseguir é convicção de cluster, e não desejo).
  check: llm
  severity: error
- id: R-PRIMARYDESIRE-05
  statement: 'Teste da universalidade. O desejo primário é o que TODO mundo que assiste quer. Para separar de um benefício, pergunte nos dois sentidos: todo mundo que quer [B] quer [D]? E todo mundo que quer [D] quer [B]? Se só a primeira resposta é sim, [B] é um benefício de [D]. Exemplo: quem quer ganhar dinheiro pra pagar a escola do filho quer ganhar dinheiro pela internet, mas nem todo mundo que quer ganhar dinheiro pela internet tem filho. Então pagar a escola do filho é um benefício; ganhar dinheiro pela internet é o desejo primário (o nicho); ganhar dinheiro é o desejo de massa.'
  check: llm
  severity: error

# Desejo primário

## Definição

O que a pessoa quer para a vida dela, em resposta ao problema que vive. É o recorte de um mercado (o mesmo resultado final, num caminho ou contexto específico), e é ele que define um nicho.

Ele fica no centro de uma cadeia com dois lados espelhados:

```
LADO DO PROBLEMA                              LADO DO DESEJO
PROBLEMA (o estado atual)                     DESEJO PRIMÁRIO (o que quer, em resposta ao problema)
   │ causa                                       │ resulta em
   ▼                                             ▼
DORES (consequências ruins que já             BENEFÍCIOS (consequências boas, uma a uma,
acontecem hoje)                               se alcançar o desejo)
   │ se agravam em                               │ compõem
   ▼                                             ▼
MEDO (cenário futuro em que as dores          SONHO (cenário em que vários benefícios
pioram, se o problema continuar)              acontecem ao mesmo tempo)
```

A VSL fala na língua do desejo primário, e não na do desejo de massa. A VSL de vestibular não diz "ganhe dinheiro"; diz "carreira sólida, previsibilidade". O desejo primário complementa o desejo de massa sem precisar nomeá-lo.

### Os dois tipos

- **Realização:** a vida da pessoa sempre foi assim, o problema sempre existiu. Ela quer algo que nunca teve. Por exemplo: nunca falou inglês e quer falar fluente; sempre teve falta de dinheiro e quer ganhar dinheiro na internet.
- **Resolução:** a vida era normal, o problema apareceu e virou tudo de cabeça para baixo. Ela quer voltar ao que era. Por exemplo: descobriu a diabetes e quer revertê-la; engordou e quer emagrecer.

É sempre um ou outro. Emagrecer é resolução, porque quase todo mundo já foi mais magro antes.

### Como se chega nele

Ele não é contado em ocorrências; é encontrado por convergência. Todas as falas do público apontam para o mesmo problema e para o mesmo desejo:

- "Estou muito gorda" (problema), "meu marido não olha mais para mim" (dor), "minhas roupas não cabem mais" (dor). Tudo leva ao problema **estar acima do peso**; o contrário dele é **emagrecer**.
- "Não transo por causa da fibromialgia", "tenho dor por causa da fibromialgia", "minha família me humilha por causa da fibromialgia". Tudo leva ao problema **fibromialgia**; o desejo é **acabar com as dores e crises da fibromialgia**.

Depois, o recorte do nicho afina o enunciado. Por exemplo: o desejo de massa é emagrecer; a pesquisa mostra que a maioria são mulheres acima dos 40, e que o nicho acredita que "é muito difícil emagrecer depois dos 40". Por isso, o desejo primário é **emagrecer depois dos 40**.

## Como reconhecer

1. **Tem o mesmo resultado final do mercado,** com um recorte de caminho, contexto ou situação.
2. **É o contrário do problema:** se o problema é "ter diabetes", o desejo é "reverter a diabetes".
3. **Todas as dores, medos, benefícios e sonhos do avatar apontam para ele.**
4. **A pessoa se reconhece nele pelo nome:** "é isso que eu quero".
5. **Fala do que a pessoa quer, e não de como ela acredita que vai conseguir.**

## Relações

- Pertence a um mercado, dentro de um desejo de massa
- Define um nicho
- Responde a um problema
- Resulta em benefícios, que compõem o sonho

## Contraexemplos

- **"Emagrecer."** É o desejo de massa; falta o recorte do nicho.
- **"Emagrecer com Mounjaro."** É a convicção de um cluster (mecanismo), e não o desejo.
- **"Voltar a usar as roupas antigas."** É um benefício: consequência de emagrecer.
- **"Estar acima do peso."** É o problema: o desejo é o contrário dele.

## Perguntas de competência

- Qual é o desejo primário deste nicho, e é de realização ou de resolução?
- Todas as dores e todos os benefícios mapeados apontam para este desejo e para o mesmo problema?
- Que palavras o nicho usa para falar deste desejo?
