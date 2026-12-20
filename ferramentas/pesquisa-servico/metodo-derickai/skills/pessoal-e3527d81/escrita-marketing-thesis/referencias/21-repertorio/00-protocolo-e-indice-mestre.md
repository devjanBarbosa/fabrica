# 21 · Repertório — Protocolo e Índice Mestre

**Status:** v0.1 (30/07/2026). Este é o **motor de acumulação** do sistema: cada dissecação `DX-*` alimenta catálogos transversais indexados por **nicho × país × categoria de produto × tese**, para que o conhecimento deixe de ser "uma peça de cada vez" e vire repertório consultável.

---

## 1 · Por que existe

Uma dissecação isolada responde *"como esta peça foi construída"*. O repertório responde as perguntas que um escritor (ou agente) faz **antes** de escrever:

- "Vou escrever suplemento para US em weight loss — que estrutura de oferta é padrão nesse cruzamento?"
- "Que moldes de nome chiclete já funcionaram para M.U.S. em saúde?"
- "O que muda na Emotional Story quando é info BR em vez de suplemento US?"
- "Que formatos de lead estão vivos neste nicho e quais já expiraram?"

---

## 2 · Os eixos de indexação

Toda peça e toda observação é indexada por:

1. **Nicho / demanda massiva** — weight loss, neuropatia, diabetes, próstata, disfunção erétil, rejuvenescimento, melasma, MMO/BizOpp/Renda Extra, sexualidade e relacionamentos…
2. **País / mercado** — BR · US · LATAM.
3. **Categoria de produto** — suplemento · infoproduto · aplicativo · serviço/alta ticket.
4. **Tese** — T1 Causa Raiz · T2 Solução Superior · T3 Critério Dominante · T4 Nova Oportunidade.
5. **Estágio de consciência e sofisticação** atacados.

**Regra de identidade (Derick, 30/07):** uma campanha se identifica pela **demanda massiva que ataca** e por **como é executada + qual produto entrega** — nunca pelo nome chiclete.

**Por que o nome chiclete não identifica campanha:** quando alguém valida uma ideia ou um nome chiclete novo, **os competidores criam campanhas novas para produtos diferentes usando o mesmo nome chiclete**. Podem existir várias campanhas rodando simultaneamente com o mesmo nome — o que as diferencia é a execução e o produto. *Derick: esse comportamento é **bem mais comum no mercado de suplementos dos EUA**.*

Dois casos distintos, que a indexação precisa separar:
- **Mesmo nome, demandas massivas diferentes** → campanhas sem qualquer parentesco (o "Pink Salt Trick" de neuropatia do DX-001 × o "Pink Salt Trick" de weight loss citado no DX-002).
- **Mesmo nome, mesma demanda massiva** → campanhas concorrentes disputando o mesmo espaço; comparar **execução** (tese, provas, formato, speaker) e **produto/veículo** para diferenciá-las. É onde mora a informação mais valiosa: peças rivais sobre a mesma demanda são um experimento natural de variáveis.

**Consequências para o repertório:**
1. A chave primária de indexação é sempre **demanda massiva**; nome chiclete é atributo, nunca identificador.
2. Ao arquivar duas peças com o mesmo nome chiclete, registrar explicitamente se compartilham ou não a demanda massiva.
3. `[VALIDAR]` **Hipótese sobre a Lei das Velocidades:** se o nome chiclete validado é clonado rapidamente pelos competidores, ele expira **por saturação** e não só por tempo — e mais rápido em suplemento US, onde a clonagem é mais intensa. Se confirmado por Derick, o nome chiclete ganha entrada própria na Lei das Velocidades de Expiração.

---

## 3 · Como uma observação vira repertório (escada de validação)

Adaptado da escada que Derick documentou na Genealogia. **Nada sobe de degrau sem evidência; o degrau 4 exige confirmação explícita dele.**

| Degrau | Nome | Critério | Como é marcado |
|---|---|---|---|
| 0 | **Observação de peça** | visto em 1 peça | `[N=1]` — fica no DX, não entra nos catálogos como padrão |
| 1 | **Recorrência** | visto em 2+ peças do **mesmo** cruzamento (nicho × país × categoria) | `[N=x · mesmo eixo]` |
| 2 | **Padrão do nicho** | recorrente no nicho, com variação de produto/autor | `[PADRÃO DE NICHO]` |
| 3 | **Padrão transversal** | atravessa nichos e/ou países | `[PADRÃO TRANSVERSAL]` |
| 4 | **Canônico** | confirmado por Derick | `[CANÔNICO — Derick]` — vira lei e migra para os docs normativos (`00-visao`, `30-glossario`, `contratos-dos-blocos`) |

**Proibições:** (a) promover degrau por plausibilidade — só por contagem de peças ou palavra de Derick; (b) transformar observação de eixo único em regra geral (foi o erro que apagou o arquivo de rubricas); (c) apagar a contagem `N` de uma afirmação — a força da evidência viaja junto com ela, sempre.

---

## 4 · Fluxo operacional (a cada nova peça)

1. **Dissecação** completa no padrão `DX-*` (usar `51-prompt-dissecacao-dx.md`).
2. **Ficha de índice** preenchida na tabela do §5 abaixo.
3. **Distribuição pelos catálogos** (`10-catalogos-por-componente.md`): cada componente da peça é lançado na seção correspondente, com o eixo e o `N`.
4. **Revisão de degraus:** verificar se alguma observação subiu de degrau com a peça nova.
5. **Diferenciais por eixo** (`20-diferenciais-por-eixo.md`): atualizar o que a peça revelou sobre "o que muda entre X e Y".
6. **Gabarito de Derick** → correções viram lei e podem promover direto ao degrau 4.

---

## 5 · Índice Mestre de Peças

**Legenda de status:** ★ ficha completa (dissecação DX) · ◐ observação parcial (corpus/exemplo, sem dissecação formal) · `[CONFIRMAR]` = eixo que Claude não pode afirmar com o material atual.

| Peça | Nicho | País | Categoria | Tese | Nome chiclete | Formato de lead | Status |
|---|---|---|---|---|---|---|---|
| **DX-001 · NeuroSalt** | neuropatia | US | suplemento | T1 Causa Raiz | Pink Salt Trick (atração) · microplásticos (M.U.P.) | 60 Minutes / CNN breaking news (2 leads modulares) | ★ |
| **DX-002 · JellyBurn** | weight loss | US | suplemento | T2 Solução Superior (+T1 interna) | Gelatina Bariátrica (M.U.S.) | colagem de clipes/react — correção pública | ★ |
| Vitta Carotene | **skin care (beleza)** | **BR** | **suplemento** | T1 Causa Raiz **[CANÔNICO — Derick]** | — | — | ◐ |
| AlphaApp | **disfunção erétil** | **USA** | aplicativo | T1 Causa Raiz **[CANÔNICO — Derick]** | — | — | ◐ |
| Rafaela Chagas | MMO/Renda Extra | BR | info | T4 Nova Oportunidade **[CANÔNICO — Derick]** | — | — | ◐ |
| EX-001 · CDRs / Gestor Express | MMO (tráfego/serviços) | BR | info | T3 Critério Dominante | CDRs — Contratos Digitais Recorrentes | ranking ("6 jeitos famosos") | ◐ |
| Criador Anônimo | MMO | BR | info | `[CONFIRMAR]` | — | — | ◐ |
| **Prisciane = Método Shopee Lucrativo** *(uma única campanha)* | MMO/Renda Extra | BR | info | `[CONFIRMAR]` | — | desafio ("Eu vou te desafiar") | ◐ |
| Formato Criativo de Conteúdo (Hannah) | **criação de conteúdo** *(nicho próprio — não MMO)* | BR | info | `[CONFIRMAR]` | — | — | ◐ — **close de referência** |
| Rayssa Palmeira | **MMO** | BR | **info** | `[CONFIRMAR]` | — | — | ◐ |
| Lipozem | weight loss | **USA** | suplemento | `[CONFIRMAR]` | — | entrevista de TV *(formato registrado como expirado)* | ◐ |
| LipoGummies | weight loss | **USA** | suplemento | `[CONFIRMAR]` | — | — | ◐ — **FAQ Samurai de referência** |
| Iogurte Bariátrico | **weight loss** *(sem recorte pós-parto)* | **BR** | **aplicativo / info** | T1 Causa Raiz `[VALIDAR]` | Iogurte Bariátrico (M.U.S.) · Parasita Diabético (M.U.P.) | — | ◐ — dissecada na Genealogia (8 argumentos) |

**Não são campanhas — são exemplos didáticos do glossário** (não indexar como peças): *"Mounjaro de Grávida"* (exemplo de raciocínio de nome chiclete para a demanda "emagrecer depois da gravidez") e a *VSL Utópica da Ferrari*. **Correção de Derick (30/07):** Claude havia fundido "Mounjaro de Grávida" e "Iogurte Bariátrico" numa só campanha — são exemplos separados, de entradas diferentes do glossário. Erro de costura entre materiais adjacentes.

### Vazios de cobertura

**Objetivo declarado por Derick (30/07):** o sistema precisa ser **especialista em tudo** — info, aplicativo e suplemento; BR, EUA e LATAM; saúde, beleza, dating/sexualidade, MMO/BizOpp/Renda Extra. Não há nicho "principal": a cobertura tem que ser completa. *(Registro de correção: Claude havia inferido, a partir do corpus inicial — majoritariamente MMO/BR —, que esse seria o nicho-sede. Errado. A atuação histórica de Derick concentra-se em **saúde, beleza e dating, inclusive nos EUA**; o foco em BR é conjuntural, do momento atual.)*

**Ordem de preenchimento: definida por Derick, não pela contagem.** A tabela abaixo é só o estado de cobertura — ela informa, não decide.

| Cruzamento | Fichas completas |
|---|---|
| neuropatia × US × suplemento | 1 (DX-001) |
| weight loss × US × suplemento | 1 (DX-002) |
| weight loss × BR × qualquer categoria | 0 (Iogurte Bariátrico: observação parcial — WL · BR · app/info) |
| saúde masculina (próstata, disfunção erétil) × US e BR | 0 (AlphaApp: observação parcial, DE/USA) |
| diabetes × US e BR | 0 |
| beleza / skin care × US e BR | 0 (Vitta Carotene: observação parcial — skin care · BR · suplemento) |
| dating / sexualidade e relacionamentos × US e BR | 0 |
| MMO/BizOpp/Renda Extra × BR × info | 0 (só observações parciais do corpus) |
| MMO/BizOpp × US × info | 0 |
| qualquer nicho × qualquer país × **aplicativo** | 0 (AlphaApp e Iogurte Bariátrico: observações parciais) |
| qualquer nicho × **LATAM** | 0 |

**Leitura honesta do estado atual:** 2 fichas completas, ambas em suplemento US. Toda generalização dos catálogos que dependa de outro eixo é hipótese, não padrão.

---

## Changelog
- **v0.5 (30/07/2026):** eixos fechados por Derick — Vitta Carotene é suplemento; Iogurte Bariátrico é BR.
- **v0.4 (30/07/2026):** regra de identidade expandida (Derick): competidores clonam nomes chiclete validados para produtos diferentes — várias campanhas podem rodar com o mesmo nome; diferenciar por execução + produto. Separados os casos "mesmo nome/demandas diferentes" e "mesmo nome/mesma demanda". Hipótese aberta sobre expiração por saturação.
- **v0.3 (30/07/2026):** índice mestre corrigido por Derick — Vitta Carotene (skin care/BR); AlphaApp (disfunção erétil/USA); Prisciane e Método Shopee Lucrativo são a MESMA campanha; Formato Criativo de Conteúdo é nicho de criação de conteúdo (não MMO); Rayssa Palmeira (MMO/BR/info); Lipozem e LipoGummies (USA); Iogurte Bariátrico é weight loss sem recorte pós-parto, categoria aplicativo/info. Separados os **exemplos didáticos** ("Mounjaro de Grávida", VSL Utópica) das campanhas reais.
- **v0.2 (30/07/2026):** escopo corrigido por Derick — o sistema deve ser especialista em TODOS os eixos (info/app/suplemento × BR/US/LATAM × saúde/beleza/dating/MMO); não existe nicho-sede. Removida a atribuição de prioridade por Claude: a ordem de preenchimento é decisão de Derick.
- **v0.1 (30/07/2026):** criação do motor de repertório — eixos de indexação, escada de validação com marcação de força de evidência, fluxo operacional por peça, índice mestre e mapa de vazios de cobertura.
