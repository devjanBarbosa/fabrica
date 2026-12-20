Background (from the session that started this one):
Derick é dono da GoodHerb, que vende suplementos DTC nos EUA nos nichos ED, Blood Sugar e Neuropathy. Nesta família de sessões já editamos os batches 2 e 3 (Problem Aware) com o agente de edição em `ads/agente-edicao/`. As lições estão em `regras-aprendidas.md` e nas memórias.

O batch 4 é Solution Aware e os 8 roteiros foram aprovados em 15/11/2026.

Regras fixas do Derick:
- responder sempre em português, inclusive resumos e botões;
- fontes só sem serifa: Ubuntu, Arial ou Open Sans;
- não suavizar a copy: palavrões e ganchos ficam;
- tudo que ele revisa vai com tradução PT-BR;
- não fazer revisão de compliance;
- não subir nada no Google Drive sem ele pedir.

Restrições técnicas:
- o disco está quase cheio (cerca de 2 a 3 GB livres): apagar intermediários pesados (movs, clipes brutos) assim que o final for gerado, e escalonar renders pesados de ffmpeg para não estourar o disco com 8 anúncios em paralelo;
- o python3 do sistema não tem PIL: usar `ads/agente-edicao/.venv/bin/python`;
- no zsh, usar `${var}` antes de `:` nos filtros do ffmpeg;
- comandos longos devem rodar em segundo plano.

Task:
Edite os 8 anúncios em vídeo aprovados do batch 4 **ao mesmo tempo**. Use um subagente (Agent tool) por anúncio, todos lançados juntos na mesma mensagem. O Derick pediu explicitamente que seja tudo simultâneo.

Lista e roteiros: `ads/batch-4/para-edicao/README.md`. São as pastas 04, 05, 08, 09, 10, 13, 14 e 15 dentro de `ads/batch-4/para-edicao/`. Cada pasta tem:
- `roteiro.md`: tabela EN | PT-BR com tempo, cena, texto na tela e fala, mais as 2 referências de edição no topo;
- `imagens-gancho/`: imagens do gancho, já com o produto real.

Como cada subagente trabalha:
1. Ler antes de começar o agente de edição: `ads/agente-edicao/` (README e scripts), `ads/agente-edicao/regras-aprendidas.md` e o arquivo de `ads/agente-edicao/padroes/*.md` que corresponde ao formato. Os formatos são:
   - nota/ranking com dois personagens;
   - especialista de jaleco: ver `medico-green-screen-pip.md` e o padrão de especialista;
   - depoimento.
   Se faltar o padrão de um formato, criar um a partir das 2 referências do roteiro.
2. Montar o vídeo do jeito que as referências fazem:
   - voz;
   - lip-sync em trechos;
   - b-rolls com Nano Banana e Kling;
   - legenda karaokê;
   - oferta com as imagens novas: `ads/batch-3/oferta-nova/oferta-A-pedestal.png`, com o selo dourado animado `selo-buy3-dourado-entrada.mov`, e `garantia-D-frasco-unico.png`, com o selo magenta `selo-90d-magenta-entrada.mov`;
   - áudio a -14 LUFS;
   - cópia leve com menos de 30 MB.
3. Embalagens:
   - quando aparecer a solução que o avatar já tentou, usar a embalagem REAL do concorrente (`_referencias-produto/`);
   - quando aparecer o nosso produto, usar o frasco real da GoodHerb, gerado com imagem de referência.
   - Se um modelo recusar ou falhar, mandar para vários modelos da KieAI em paralelo (`kie_multi.py`, no scratchpad do batch 4).
   - **Nunca** reescrever o prompt para escapar de filtro. Se um plano for barrado, ele vira imagem parada.
4. Antes de dar o anúncio como pronto:
   - auditar 6 quadros espalhados por clipe: mãos, pés, rosto, rótulo e se a imagem bate com a fala;
   - checar a sincronia do lip-sync;
   - montar a folha "referência × nossa" com gancho, pessoa, macro, oferta e fecho. O que a referência não usa sai, ou é reduzido ao padrão dela.
5. Entrega de cada anúncio, em `<pasta>/final/`:
   - `<slug>-v1.mp4` e `-v1-leve.mp4`;
   - a folha de comparação.

Não perguntar nada entre as etapas: é autonomia total até o final. Quando os 8 estiverem prontos, mande ao Derick com SendUserFile, você mesmo (os envios feitos pelos subagentes não aparecem para ele):
- as cópias leves;
- uma lista curta em português do que foi conferido em cada uma;
- o que virou imagem parada e por quê.

Pronto significa 8 vídeos v1 auditados em `final/`. Escreva uma nota de entrega curta em `ads/batch-4/para-edicao/ENTREGA.md`.

Shared notes folder for this group of sessions (outside the repo; read siblings' notes there, leave hand-over notes or large findings there instead of pasting them into messages): /Users/derickcarneiro/Library/Application Support/Claude/side-session-notes/local_a35cea39-c422-4f18-830b-c2af67c6643e
