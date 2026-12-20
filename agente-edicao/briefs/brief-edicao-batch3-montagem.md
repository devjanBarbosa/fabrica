Sua tarefa: editar SÓ o vídeo `ads/batch-3/copies/np-video-montagem-voz-off-01-roteiro.md` ("Neuropathy has stages…") até o final pronto. Trabalhe em `ads/batch-3/criativos/np-video-montagem-voz-off-01/`, que já tem os ganchos, prompts.json e `descartadas/`. Outros 3 agentes estão editando ao mesmo tempo a simulação, o pé na clínica e a selfie, então não mexa nas pastas deles.

Como fazer:
- Leia o roteiro e o briefing inteiros e `ads/agente-edicao/regras-aprendidas.md`.
- Ainda não há padrão para "montagem UGC com voz off": crie `ads/agente-edicao/padroes/montagem-ugc-voz-off.md` com o que medir nas referências do roteiro (Nuubu 194173656, Root of Nature 224995904). Use os arquivos em `ads/batch-3/research/swipe-file/` e `scripts/medir_referencia.py` quando der.
- O pipeline é voz off masculina firme (Higgsfield) → Whisper → pausas → planos (um clipe por frase, com cara de UGC de celular e de banco de imagem realista) → Nano Banana → Kling 3.0 pro sem som → trilha → `editar.py`.
- Legenda como o roteiro pede: rosa-coral grande no gancho, depois branca com a palavra-chave em destaque.
- Os rótulos STAGE no pé são aplicados com Pillow em Arial, nunca gerados pela IA. Siga o critério nº 1.

Regras:
- Autonomia total, sem parar para aprovação.
- Plano bloqueado pelo filtro vira imagem parada; nunca reescreva o prompt para passar.
- Não suavize a copy (palavrão sem censura).
- Fontes só sem serifa.
- Confira TODOS os planos (um quadro de cada), a legenda e a sincronia antes de terminar.
- Orçamento de cerca de 400 créditos do Higgsfield.
- O disco tem só ~9 GB livres e é compartilhado com 3 agentes: fique abaixo de 1,5 GB e apague os temporários ao longo do trabalho.
- Não altere scripts compartilhados de forma incompatível. Se precisar, use `scripts-locais/` no criativo.
- Se usar upload na KieAI, use nome único.

Entrega:
- `final/np-video-montagem-voz-off-01-v1.mp4` (-14 LUFS) e uma cópia `-leve.mp4` com menos de 30 MB.
- Mande a cópia leve ao Derick com SendUserFile (proactive), com uma legenda curta em português.
- Acrescente os aprendizados em `ads/agente-edicao/regras-aprendidas.md` (seção batch 3, só acrescentando).
- Termine com um relatório curto em português: caminho, duração, planos como imagem parada e por quê, créditos e problemas.
