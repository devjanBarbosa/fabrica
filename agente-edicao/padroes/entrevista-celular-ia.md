# Padrão de edição · Entrevista de celular com IA · v1

Formato "parente/entrevistado falando para o celular, entrevistador só na voz". Primeiro caso: `ed-diabetico-video-sinais-pai-01` (pai na cadeira de rodas, filho filmando).

**Referências do roteiro:** UltimaPeak 223338177 (celular na mão, entrevistador só na voz, título fixo no topo, legenda palavra a palavra com amarelo, sem música) e Nutribella 223262356 (plano fixo, tarjas grandes por item, produto só no fim, na mão).

## Regras

| Item | Regra |
|---|---|
| Vozes | Uma voz por personagem (Higgsfield `text2speech_v2`/elevenlabs), uma fala por arquivo, juntadas com 0,25 s (mesma pessoa) e 0,3 s (troca de pessoa); pausas acima de 0,4 s encurtadas para 0,35 s. Pai: **Harrison** (escolha do Derick; a primeira, Bob, foi "monótona"). Filho: Dylan. |
| Lip-sync | OmniHuman 2.0 (KieAI) só da pessoa na tela, com a faixa em que as falas do entrevistador ficam em **silêncio** (ela reage calada). Trechos de 4 a 30 s, cortados entre falas, uma imagem inicial por cena. |
| Enquadramento | Imagem inicial gerada em plano aberto e **recortada em plano médio** (peito para cima, objeto-chave no rodapé) antes do lip-sync, para o rosto sair maior. |
| Câmera | Tremida de mão em todos os planos (`tremida.amplitude_px` 9; 2 a 2,5× nos apartes do entrevistador; quase parada nos momentos de silêncio). Zoom de mão lento (`tipo: zoom`) no objeto-chave e no rótulo. Close (1,2×, sem cortar o objeto-chave) como corte seco a cada 4 a 6 s. |
| Inserts | Poucos e curtos (cerca de 3 s): o que a fala mostra (pés, mecanismo). Imagem + Kling 3.0 pro sem som. |
| Texto fixo | Faixa vermelha (214, 24, 30) com texto branco ExtraBold no topo o vídeo todo. Tarjas "SIGN #n" pretas com texto branco no centro, 2 s, escondendo a legenda. |
| Legenda | Palavra a palavra, caixa alta, Montserrat ExtraBold, maiúscula de 64 px, centro a 1140 px (acima do gesso), branca com contorno preto grosso, palavras-chave do roteiro em amarelo (255, 221, 0). |
| Áudio | Sem música e sem efeitos. -14 LUFS. |
| Velocidade | 1,2× no fim (preferência do Derick). |

Editor: `scripts/editar_entrevista.py` (derivado de `editar_autoridade.py`).

## Decisão do Derick (14/11/2026)

- **O objeto-chave (gesso na virilha) nunca sai do quadro nem fica coberto**: "não pode cortar a parte de baixo com a virilha dele pq eh oq chama atenção". Close só de 1,2× (da cabeça ao gesso), zoom do rótulo de 1,45× com o gesso junto, legenda acima do gesso (centro a 1140 px), nada de texto sobre ele.
