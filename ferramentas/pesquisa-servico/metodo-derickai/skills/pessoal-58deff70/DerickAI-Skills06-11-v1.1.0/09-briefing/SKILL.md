---
name: briefing-vsl
summary: Converte pesquisa, mecanismos, conceito, naming e repertório em decisões explícitas sobre O QUE cada bloco da campanha deve comunicar antes da escrita.
description: Use quando a estratégia central da campanha já estiver definida e o usuário quiser montar os briefings de Marketing Thesis, Storyline, Product Build-up, Big Offer, Close, Lead, Ads, Micro-lead ou consolidá-los. Não use para escrever copy; a skill decide o que dizer, em que ordem e com quais elementos/referências, enquanto a Skill10 decide como transformar isso em linguagem.
version: 1.1.0
tools:
  - listar_arquivos
  - ler_arquivo
  - consultar_repertorio
  - ler_do_repertorio
  - buscar_web
  - salvar_artefato
  - salvar_resultado_estruturado
  - atualizar_tarefa
---

# Skill 09 — Briefing de VSL

## 1. Objetivo e seleção

A pesquisa descobre possibilidades.

O briefing transforma possibilidades em **decisões**.

A escrita transforma decisões em **copy**.

Esta skill existe para resolver **O QUE será dito**, **em que ordem**, **com quais elementos**, **com quais provas/referências** e **qual estado precisa existir ao final de cada bloco**.

Ela não redige a peça.

### Princípio de fronteira

> Se a posição de um elemento muda a estratégia/persuasão, o briefing decide onde ele entra. Se a escolha é apenas de wording, ritmo, frase, imagem verbal, analogia, performance ou transição de linguagem, a escrita decide.

Exemplo de briefing:

`argumento A → ponto lógico X → prova Y → contraste Z → conclusão`

Exemplo de escrita:

como isso vira parágrafos, fraseado, cena, analogia, cadência e costura natural.

### Acione quando

- mecanismo/conceito/naming já estão suficientemente definidos;
- usuário quer planejar um bloco antes de escrever;
- usuário quer montar vários briefings da campanha;
- usuário quer consolidar todos os briefings aprovados;
- usuário quer modelar estrutura de VSL/Lead/Ad vencedora sem copiar wording.

### Não acione quando

- falta estratégia central: volte para Skills06–08 ou pesquisa;
- o pedido é escrever a peça: Skill10;
- o pedido é revisar texto escrito contra briefing: Skill11.

---

## 2. Ordem canônica dos briefings

1. **Marketing Thesis**
2. **Storyline** — Background + Emotional + Discovery em um único briefing
3. **Product Snapshot** — mini-gate factual de produto antes do Product Build-up, quando necessário
4. **Product Build-up**
5. **Big Offer**
6. **Close**
7. **Lead**
8. **Ads**
9. **Micro-lead** — se houver
10. **Briefing Consolidado**

### Por que Lead e Ads vêm tarde

A Lead vende o conteúdo que será entregue. Para vendê-lo corretamente, o conteúdo precisa estar definido.

Os Ads vêm depois da Lead porque vendem/antecipam uma experiência principal já definida.

A Micro-lead vem depois dos Ads porque sua gramática é mais próxima de **um anúncio dentro da VSL** e deve modelar o que já provou funcionar em anúncios.

---

## 3. Entradas

### Obrigatórias para a campanha completa

- pesquisa aprovada;
- MP/MF/MS aprovados;
- tipo de Marketing Thesis;
- conceito principal aprovado;
- nomes chiclete aprovados ou decisão explícita de não usar;
- avatar/público suficiente;
- referências/campanhas relevantes;
- fatos do especialista/personagens/produto quando aplicáveis.

### Entradas específicas por bloco

Podem incluir:

- extrações de VSLs;
- extrações Skill05 de anúncios;
- provas, estudos, cases;
- história real do especialista;
- produto já existente;
- preço/garantia/bônus já definidos;
- anúncios vencedores próprios ou externos;
- estruturas de nichos primos/cross-niche.

### Regra de informação faltante

Pergunte apenas o que **muda a decisão do briefing**. Não empurre para a escrita perguntas que são estratégicas, e não pare o briefing por detalhes de wording.

---

## 4. Recursos

- `referencias/metodo-completo.md` — obrigatório sempre.
- `referencias/fascinations.md` — ler quando o bloco envolver Fascinations/bullets em Lead, Big Offer ou bônus/Close; este recurso não reativa o processo antigo de Gancho/Headline.
- `templates/entrega.md` — obrigatório; contém envelope e templates por bloco.
- `schemas/saida.schema.json` — referência para registro privado.
- `exemplos/exemplo-comentado.md` — consultar quando houver dúvida sobre briefing versus escrita e modelagem.
- `integracao/dependencias.md` — consultar para repertório/ferramentas e integrações pendentes.

---

## 5. Envelope comum de qualquer briefing

Todo bloco deve resolver, explicitamente, estes campos:

### 1. Função do bloco
Qual venda/trabalho este bloco precisa cumprir.

### 2. Ponto de entrada
De onde a conversa vem e o que acabou de ser estabelecido imediatamente antes.

Não é um perfil amplo do avatar. É o estado local da conversa.

### 3. Decisões estratégicas
O que obrigatoriamente precisa ser comunicado.

### 4. Sequência de conteúdo
A ordem lógica/narrativa dos pontos.

### 5. Elementos
Argumentos, provas, fatos, dores, benefícios, objeções, loops, personagens etc. ligados aos pontos em que entram.

### 6. Referências/modelagem
Qual peça/referência está sendo usada e **o que exatamente** está sendo modelado:

- macroestrutura;
- microesqueleto;
- sequência de movimentos;
- formato;
- posição de prova;
- CTA;
- storyline;
- lógica de productização;
- outro componente.

Modelar função/estrutura, não copiar wording literalmente.

### 7. Restrições/continuidade
Fatos, nomes, mecanismos, números e decisões que não podem ser contraditos.

### 8. Ponto de saída
O que precisa estar estabelecido quando o bloco termina.

### 9. Handoff
Para onde a conversa precisa escorregar naturalmente depois.

O briefing define a **necessidade de transição**, não precisa escrever a frase final.

### 10. Pendências
O que ainda exige martelo do usuário.

---

# 6. Operações por bloco

## 6.1 Briefing — Marketing Thesis

### Função
Venda da Esperança: instalar as crenças necessárias para que o prospect conclua que o MF precisa acontecer e que o MS defendido é a solução/oportunidade adequada para exercê-lo.

### Deve decidir

- tipo de Thesis: Causa Raiz / Solução Superior / Nova Oportunidade;
- desejo primário relevante;
- premissas de partida;
- argumento do MP;
- argumento do MF;
- argumento do MS;
- pontos lógicos que sustentam cada argumento;
- provas ligadas aos pontos lógicos;
- crenças/pontos de contato já aceitos pelo prospect usados como entrada;
- soluções/explicações convencionais que precisam ser contrastadas;
- sequência argumentativa completa;
- onde conceito/correlação entra ou é pago;
- conclusão inevitável.

### Regra de prova

A Thesis progride por argumentos sustentados. Quando um novo ponto importante exige prova/justificação, o briefing deve decidir **qual suporte entra ali**, antes de avançar.

### Alternativas

Para Thesis, **não carregar 2–3 direções até a escrita**. Resolver a direção antes. O briefing final deve representar a Thesis que será escrita.

### Ponto de saída

O prospect entende e tende a acreditar na cadeia MP→MF→MS; o próximo desejo natural é saber como essa solução virou algo utilizável/disponível.

---

## 6.2 Briefing — Storyline

### Função
Venda da Confiança em um único arco: **Background → Emotional → Discovery**.

Não criar três briefings independentes.

### Objetivo
Definir a **linha necessária da história**, preservando fatos relevantes e removendo fatos desnecessários.

### Background
Decidir:

- como o especialista/personagem se apresenta;
- quais credenciais realmente autorizam a tese;
- formação/experiência/resultados relevantes;
- fatos que entram;
- fatos que deliberadamente não entram.

### Costura Background → Emotional
Definir qual fato/necessidade torna natural introduzir o personagem ou problema emocional.

### Emotional
Decidir:

- personagem afetado;
- problema vivido;
- tentativas anteriores;
- fatos/cenas essenciais;
- consequências;
- ponto de ruptura;
- decisão emocional/prática que dispara a busca.

### Costura Emotional → Discovery
A dor/situação deve produzir a necessidade de descobrir uma resposta.

### Discovery
Decidir:

- o que começou a investigar;
- pistas;
- obstáculos;
- observações/testes;
- descobertas intermediárias;
- elemento/conceito que emerge;
- chegada ao mecanismo.

### Costura Discovery → Thesis
A descoberta cria a necessidade óbvia de explicar **por que aquilo acontece/funciona**.

### História real versus história prototipada

- Se o usuário/especialista trouxe história real: preserve os fatos; alternativas podem variar ponto de vista, seleção e progressão.
- Se não existe história suficiente: é permitido modelar arquiteturas narrativas de VSLs escaladas/nichos primos e prototipar linhas. Qualquer novo fato biográfico sobre pessoa real precisa ser tratado como recast/pendência até confirmação.

### Alternativas

Storyline pode ter 2–3 alternativas quando existirem formas realmente diferentes e úteis de estruturar a história.

---

## 6.3 Product Snapshot — mini-gate factual

Não é uma skill separada.

### Quando usar
Antes do Product Build-up, quando o produto/veículo não está suficientemente definido.

### Se o produto já existe
Recuperar:

- formato;
- o que entrega;
- como entrega o MS;
- componentes/entregáveis;
- uso/acesso;
- diferenciais factuais;
- provas;
- preço/status de preço;
- restrições factuais.

### Se não existe
Perguntar ao usuário o formato desejado quando isso for uma decisão de negócio:

- suplemento;
- infoproduto;
- app;
- IA;
- comunidade;
- serviço;
- outro.

Depois formular um veículo congruente com o MS e pedir aprovação quando necessário.

O Product Snapshot alimenta Product Build-up e Big Offer.

---

## 6.4 Briefing — Product Build-up

### Função
Venda do Valor antes do batismo/apresentação comercial: contar **como a solução descoberta se tornou algo que pode ser colocado nas mãos do prospect**.

É uma história de productização.

### Deve decidir

- ponto de partida: MS descoberto;
- resultado inicial/primeiros casos quando disponíveis;
- por que não bastava deixar a solução no estado original;
- dificuldade/barreira de distribuição, dose, acesso, personalização, estabilidade, complexidade etc.;
- processo de transformar o MS em produto/veículo;
- protótipo/teste/validação;
- resultados/provas;
- refinamentos;
- evento/missão/razão para disponibilizar a mais pessoas;
- estrutura/modelo de referência congruente com o tipo de produto.

### Modelagem por tipo de produto

Não existe uma narrativa universal de “laboratório”.

- app pode justificar productização por personalização/escala;
- suplemento por formulação, dose, combinação, disponibilidade, estabilidade etc.;
- IA por automação/personalização/capacidade;
- infoproduto por sistematização/transmissão;
- outros veículos seguem o que é congruente e o que o mercado já mostra funcionar.

### Alternativas

Pode ter 2–3 alternativas de construção quando houver estruturas realmente plausíveis e diferentes.

### Fronteira com Big Offer

Product Build-up termina **na véspera da apresentação comercial do produto**. O batismo/apresentação do produto pertence à Big Offer.

---

## 6.5 Briefing — Big Offer

### Função
Venda do Valor: apresentar e construir o produto/oferta até o primeiro CTA.

### Deve decidir

- produto/nome/posicionamento;
- para quem é;
- entregáveis/componentes;
- benefícios;
- diferenciais;
- provas;
- valor percebido;
- ancoragem;
- preço;
- opções/tiers quando existirem;
- recomendação de opção quando necessário;
- primeiro CTA.

### Infoproduto

Entregáveis podem/dever ser apresentados por **Fascinations** quando isso torna o conteúdo fascinante. Quando houver Fascinations, ler `referencias/fascinations.md` antes de fechar os bullets/loops. Fascination é um mini-hook que vende a curiosidade de descobrir uma informação/conteúdo do entregável; não é simplesmente listar “Módulo 1, Módulo 2”.

### Produto físico/suplemento

Não fabricar Fascinations de conteúdo. Apresentar componentes/ingredientes/características e ligar:

`componente → função → benefício percebido/vida da pessoa`

### Fronteira

A Big Offer vai até o **primeiro CTA**.

---

## 6.6 Briefing — Close

### Função
Venda do Impulso: tudo que acontece depois do primeiro CTA para reduzir risco e aumentar a decisão de agir agora.

### Deve decidir

- garantia/segurança;
- objeções finais;
- bônus;
- função de cada bônus;
- Fascinations para bônus de conteúdo, quando cabível;
- razão para agir agora;
- urgência/escassez quando real/congruente;
- redução de risco;
- custo da inação;
- future pacing;
- dois caminhos/decisão;
- argumentos finais;
- CTAs e instrução operacional;
- FAQ/pós-fechamento quando existir.

### Regra de congruência

Benefícios finais devem dialogar com dores/desejos já instalados na VSL, não surgir como promessas aleatórias no fechamento.

---

## 6.7 Briefing — Lead

### Função
Venda do Conteúdo: vender a experiência/conteúdo que a VSL vai entregar.

### Deve decidir

- nível de consciência de entrada, quando relevante;
- conceito da Lead:
  - conceito principal da VSL;
  - conceito próprio da Lead;
  - nenhum conceito identificável;
- nome chiclete/âncora principal;
- headline;
- gancho;
- formato;
- speaker;
- referência estrutural;
- microesqueleto completo;
- dores que entram;
- desejos;
- benefícios;
- promessas;
- pistas do mecanismo;
- objeções;
- provas;
- Fascinations/loops (ler `referencias/fascinations.md` quando houver);
- o que será revelado;
- o que continua retido;
- sequência dos movimentos;
- ponto de chegada;
- costura para Storyline.

### Pistas do mecanismo

A Lead pode mostrar efeitos, consequências, diferenciais, atributos e **pedaços do como**, mas não precisa entregar a engrenagem em alta resolução.

Regra operacional:

> revelar o suficiente para tornar mecanismo plausível/desejável e reter o suficiente para continuar existindo razão forte para assistir.

### Modelagem de Lead

Pode modelar quase toda a composição estrutural de uma Lead vencedora:

- macroestrutura;
- microesqueleto;
- sequência de movimentos;
- posição de prova;
- posição de objeção;
- loops;
- formato;
- construção funcional.

Preservar função e adaptar conteúdo à campanha.

---

## 6.8 Briefing — Ads

### Função
Planejar anúncios que vendem a experiência da Lead/VSL usando componentes vencedores e modelagem funcional.

### Princípio

Na primeira bateria, **não dependemos de um vencedor nosso**. Podemos recombinar componentes que já venceram no mercado:

- gancho de A;
- microesqueleto de body de B;
- CTA de C;
- benefício/tópico de D;
- formato de E;
- speaker de F.

Cada componente mantém sua **função**, mas é preenchido com conteúdo congruente da campanha.

### Ordem de decisão

1. escolher microesqueleto/estrutura;
2. identificar os slots/funções internos;
3. preencher cada slot com decisão estratégica.

Não montar um saco de “dor + prova + objeção” sem estrutura.

### Cada Ad deve decidir

- formato;
- speaker — pode variar por anúncio e pode haver mais de um;
- conceito:
  - principal da VSL;
  - conceito próprio do Ad;
  - nenhum;
- ângulo;
- hook;
- visual hook quando houver evidência visual;
- microesqueleto do body;
- slots do body e conteúdo escolhido;
- dores/benefícios/promessas relevantes;
- pistas do mecanismo;
- provas;
- objeções;
- CTA e seu microesqueleto;
- matriz de modelagem: elemento → fonte → o que foi preservado.

### Definições para não confundir

- **Conceito:** ideia interessante.
- **Ângulo:** perspectiva pela qual a ideia/mensagem é apresentada.
- **Gancho:** execução inicial que captura atenção e introduz a ideia/motivo de atenção.
- **Formato:** forma de execução/apresentação.
- **Microesqueleto:** sequência funcional de movimentos/slots.

O mesmo conceito pode gerar dezenas de ganchos.

### Repertório

Preferir peças realmente extraídas/analisadas pela Skill05. O briefing deve registrar de onde veio cada componente.

---

## 6.9 Briefing — Micro-lead

### Função
Micro-lead é **um anúncio dentro da VSL**.

### Dependência

Lead pronta + Ads briefados/escritos/referências vencedoras suficientes.

### Regra preferencial

Por padrão, escolher **um anúncio vencedor específico** e adaptar sua construção quase integralmente para funcionar como micro-lead.

Não preferir recombinação ampla quando existe uma peça vencedora especialmente adequada para modelagem integral.

### Deve decidir

- anúncio-fonte principal;
- por que foi escolhido;
- estrutura/microesqueleto preservado;
- elementos substituídos;
- conteúdo adaptado para a campanha;
- o que a micro-lead abre;
- o que ela entrega à Lead;
- ponte/costura para a Lead.

---

## 6.10 Briefing Consolidado

### Regra

Depois de todos os briefings aprovados, gerar **um único briefing consolidado**.

Ele não é uma nova rodada criativa.

Não deve:

- mudar decisões aprovadas;
- escolher uma nova Thesis;
- trocar nomes;
- reescrever estruturas;
- “melhorar” silenciosamente o conteúdo.

A função é unir, organizar e explicitar a fonte de verdade para a escrita.

---

# 7. Portões

## Portão 1 — Thesis
Aprovar a direção da Thesis antes de tratá-la como canônica.

## Portão 2 — Storyline/PBU quando houver alternativas
O usuário escolhe a direção antes da escrita.

## Portão 3 — Product Snapshot
Se formato/entregáveis são decisão de negócio ainda aberta, pedir martelo antes de consolidar PBU/Offer.

## Portão 4 — Briefs por bloco
Cada brief pode ser aprovado/revisado separadamente.

## Portão 5 — Consolidação
Somente briefings aprovados entram como decisão canônica.

### Continuidade

“Sim”, “segue”, “é isso” continua a proposta imediatamente anterior da mesma conversa; não repetir pergunta resolvida.

---

# 8. Saída

Use `templates/entrega.md`.

Cada briefing deve ter o envelope comum e sua seção específica.

Nenhum campo obrigatório some silenciosamente. Quando não se aplica, registrar **“não se aplica”** com motivo. Quando falta evidência/decisão, registrar **pendência**.

---

# 9. Persistência e continuidade

- Salvar cada briefing aprovado como artefato próprio ou versão dentro do documento da campanha.
- Salvar registro estruturado privado quando útil ao writer/revisor.
- Atualizar tarefa depois de cada bloco com feito/próximo passo.
- Não repetir pesquisa já consolidada.
- Não importar fatos de outro projeto automaticamente.
- Reutilizar referências/modelagens salvas com rastreabilidade.
- Se houver falha de ferramenta/repertório, salvar o brief parcial e declarar a lacuna.

---

# 10. Checklist final

- [ ] Mantive briefing = O QUE e escrita = COMO?
- [ ] Usei a ordem canônica dos briefings?
- [ ] Storyline ficou em um único briefing com Background/Emotional/Discovery e costuras?
- [ ] Product Snapshot foi resolvido antes do PBU quando necessário?
- [ ] PBU conta productização, não apresentação comercial?
- [ ] Big Offer vai até o primeiro CTA?
- [ ] Close começa depois do primeiro CTA?
- [ ] Lead vende conteúdo já definido e pode ter conceito VSL/próprio/nenhum?
- [ ] Ads foram estruturados por microesqueleto e componentes vencedores, com matriz de fonte?
- [ ] Speaker pode variar por Ad?
- [ ] Micro-lead preferiu modelagem quase integral de um ad vencedor quando disponível?
- [ ] Provas/objeções/benefícios estão ligados a posições estratégicas quando isso importa?
- [ ] Modelagem preserva função e não copia wording?
- [ ] Briefing consolidado apenas une decisões aprovadas?
- [ ] Salvei/checkpoint e confirmei o retorno antes de afirmar persistência?
