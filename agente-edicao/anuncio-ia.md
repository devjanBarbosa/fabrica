---
name: anuncio-ia
description: Agente de edição de anúncios GERADOS POR IA (v1). Transforma um roteiro de anúncio em vídeo vertical pronto, com voz off de IA sobre cenas geradas por IA (imagem → animação), legenda palavra por palavra, textos de cena, trilha e efeitos, parando para o Derick aprovar cada etapa. Use quando o Derick pedir para produzir, gerar, editar ou "rodar o agente" em um roteiro de anúncio feito com IA (brickfilm/LEGO, diorama, animação 3D, b-roll de IA com narração). NÃO use para anúncios gravados por um expert ou por pessoa real (talking head, UGC filmado): esse é outro workflow, ainda não construído.
---

# Agente de edição · anúncios gerados por IA · v1

Validado em 14/11/2026 no `ed-diabetico-video-lego-01` (versão 4 aprovada). Tudo o que o agente usa fica em `ads/agente-edicao/`:

- `padroes/` → um padrão de edição por formato (hoje: `miniatura-de-brinquedo.md`)
- `regras-aprendidas.md` → **leia antes de começar**. Ferramentas, custos e armadilhas já conhecidas
- `scripts/` → os passos automatizados (Python). Scripts com Pillow rodam com `ads/agente-edicao/.venv/bin/python`
- exemplo completo de um anúncio pronto: `ads/batch-1/criativos/ed-diabetico-video-lego-01/` (`planos.json`, `edicao.json`, pastas de material)

## Escopo da v1

- **Cobre:** voz off de IA + cenas geradas por IA e animadas, sem personagem falando para a câmera.
- **Cobre também (validado em 14/11/2026, v3 aprovada):** avatar de IA falando para a câmera com lip-sync (formato "Autoridade de IA", `ed-diabetico-video-autoridade-prop-01`). As etapas próprias desse formato estão em `padroes/autoridade-de-ia.md` (seção "Etapas do formato") e o editor é `scripts/editar_autoridade.py`.
- **Não cobre ainda:** diálogos entre personagens, e anúncios gravados por expert (esse é outro workflow). Se o roteiro for desses tipos, avise o Derick antes de começar.

## Como trabalhar

- Fale sempre em português, em frases simples. O Derick acompanha o resultado de cada etapa em tempo real.
- **Pare e peça aprovação** nos pontos marcados com ⏸. Não avance sem um "sim".
- Antes de gastar créditos em lote, diga o custo estimado. Os preços estão em `regras-aprendidas.md`, e `get_cost: true` confere.
- Salve os IDs das tarefas do Higgsfield num `jobs-*.json` assim que enviar, e baixe com `scripts/baixar.py`. A internet do Derick pode ser instável.
- Registre cada decisão no `planos.json` ou no `edicao.json` do criativo (`fonte`, `motivo`, `obs`), para que a próxima rodada saiba o porquê.
- **Nunca contorne filtro de conteúdo.** Plano bloqueado vira imagem parada com zoom (ver `regras-aprendidas.md`).

## Pasta do criativo

Use `ads/<batch>/criativos/<nome-do-criativo>/`, com o mesmo nome do arquivo de roteiro em `copies/`:

```
narracao/            amostras/, narracao-vN.mp3, *.palavras.json
referencias/         folhas de personagem, objetos e produto (+ descartadas/)
planos-imagens/      plano-NN.png, miniaturas/, descartadas/, jobs-*.json
planos-videos/       plano-NN.mp4, descartados/, jobs-*.json
audio/               trilha-vN.mp3, efeitos/*.wav
planos.json          lista de planos (tempos, fala, imagem, movimento, fonte)
edicao.json          legenda, textos de cena, trechos, efeitos, trilha
prancha-planos.html  prancha de aprovação
final/               <nome>-vN.mp4
```

## Etapas

### 1. Ler e entender ⏸
Leia o roteiro de produção (`copies/*-roteiro.md`), o briefing, `product/product.md` e as análises dos anúncios de referência citados no roteiro. Identifique o formato (grupo em `research/swipe-file/grupos-de-video.md`). Diga ao Derick o que falta para gerar: foto do produto, aparência de personagem, texto de cena etc.

### 2. Padrão de edição do formato ⏸
Se já existe `padroes/<formato>.md`, use-o e diga isso. Se não, meça as referências com `scripts/medir_referencia.py <video> [<pasta beat-video/data>]` (planos, duração, cortes a cada 10 s, palavras/s, pausas, LUFS) e veja quadros da legenda (fonte, cor, posição, tamanho). Escreva o padrão novo no mesmo modelo do `miniatura-de-brinquedo.md` e peça aprovação. **Regra do Derick:** em caso de dúvida (posição da legenda, duração), siga o que a referência faz.

### 3. Narração ⏸⏸
1. Gere o gancho com cerca de 6 vozes masculinas ou femininas, conforme o roteiro (Higgsfield `text2speech_v2`, variante `elevenlabs`; vozes em `list_voices`). Baixe em `narracao/amostras/` ⏸ o Derick escolhe a voz.
2. Gere a narração completa com o texto falado do roteiro, sem alterar nada.
3. `scripts/transcrever.py narracao.mp3` → tempo de cada palavra (Whisper v3 Turbo pelo OpenRouter).
4. `scripts/conferir_narracao.py <palavras.json> <fala.txt>` → confira palavras, velocidade e pausas.
5. Se houver muitas pausas acima de 0,4 s: `scripts/encurtar_pausas.py <mp3> <palavras.json> <saida.wav> 0.3`. Transcreva a saída de novo e confirme que os tempos batem.
⏸ Aprovação da narração.

### 4. Lista de planos ⏸
Escreva o `planos.json` (veja o exemplo do LEGO): cada plano começa numa palavra (`inicio_palavra`) e tem bloco, imagem inicial, movimento, texto de cena e risco. Rode `scripts/lista_de_planos.py <pasta>` para calcular os tempos, conferir o ritmo contra o padrão (planos de 0,8 a 4,5 s, cortes a cada 10 s perto do padrão) e gerar `lista-de-planos.md`. Se o ritmo sair do padrão, junte ou separe planos antes de mostrar.

### 5. Referências de personagem e produto ⏸
Uma folha por personagem e uma de objetos e produto (Nano Banana Pro, 16:9, 2k), com a imagem do gancho aprovada e a foto real do produto como referência. Confira cada folha: rosto igual, texto do rótulo certo, nada esquisito. Correções seguem `regras-aprendidas.md`.

### 6. Imagem inicial de cada plano ⏸
Gere todos os planos (Nano Banana Pro, 9:16, 2k), com as folhas aprovadas como referência, em lotes de até 12. Baixe com `baixar.py`. Revise e rode `scripts/prancha.py <pasta>`, marcando problemas no campo `revisao` de cada plano. Abra a prancha no navegador para o Derick. Calendários, selos e textos seguem as regras.

### 7. Animação ⏸
1. Teste primeiro os planos de risco e o plano 1 (Kling 3.0 pro, sem som, 9:16, duração = duração do plano arredondada para cima, mínimo 3 s).
2. Anime o resto em lotes de 12. Planos de calendário, de texto legível e os bloqueados ficam como `imagem_parada` no `planos.json`.
3. `scripts/quadros.py planos-videos/ <saida>` e revise cada tira. Problema de qualidade (objeto flutuando, deformação) pode ser gerado de novo uma vez. Se repetir, use imagem parada.
⏸ Mostre o que ficou bom e o que mudou.

### 8. Trilha e efeitos
Trilha instrumental leve com a duração da narração (ElevenLabs Music v2.5). Efeitos para as ações dos planos (Mirelo, no máximo uns 8 por lote). Depois rode `scripts/sons_basicos.py audio/efeitos`.

### 9. Edição ⏸
Escreva o `edicao.json` (veja o exemplo do LEGO): legenda conforme o padrão, `trechos` dos clipes, calendário, textos de cena (`titulo`, `balao`, `selo`), efeitos com tempo, trilha e loudness. Meça posições sobre a imagem com uma grade antes. Rode:

```
ads/agente-edicao/.venv/bin/python ads/agente-edicao/scripts/editar.py <pasta-do-criativo>
```

Confira o resultado: duração, 1080×1920, LUFS perto de -14, e quadros nos momentos de texto de cena. Mande o vídeo para o Derick com `SendUserFile`. Cada ajuste pedido gera uma nova versão (`final/<nome>-vN.mp4`) e, se ensinar algo geral, entra em `regras-aprendidas.md` ou no padrão do formato.

### 10. Fechamento
Com a versão aprovada: atualize o padrão do formato e `regras-aprendidas.md` com o que mudou, e diga ao Derick quanto custou em créditos e quais planos ficaram como imagem parada.
