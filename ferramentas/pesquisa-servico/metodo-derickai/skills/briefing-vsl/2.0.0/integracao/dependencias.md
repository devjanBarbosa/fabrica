# Dependências — Skill09 Briefing (2.0.0)

## Ferramentas registradas

- `consultar_metodo` — as peças do método: a forma da ficha-briefing, a diretriz de escrita, os modelos das seções e os conceitos da
  ontologia. Peça só as do passo em que está.
- `listar_arquivos`, `ler_arquivo` — recuperar decisões das etapas anteriores e fontes.
- `consultar_repertorio`, `ler_do_repertorio`, `ler_secao_repertorio` — as VSLs e os anúncios usados como fonte. Para modelar um bloco,
  leia a ficha da VSL (`secao="dissecacao"`) ou o texto (`secao="transcricao"`) só até a seção citada.
- `listar_skills`, `carregar_skill_v2` — as skills dedicadas da Big Offer, do Close e da lead (`big-offer-vsl`, `close-vsl`,
  `lead-vsl`), quando estão no catálogo.
- `buscar_web` — somente lacunas específicas (um estudo, um fato); não reexecutar pesquisa ampla sem necessidade.
- `salvar_artefato`, `atualizar_tarefa` — persistência e checkpoint.

## Dependência de pesquisa e extração

O briefing consome artefatos produzidos por pesquisa e extração. Ele não substitui as especialistas de qualificação, VSL, orgânico,
público e anúncios quando falta a própria análise especializada.

Para Ads, preferir extrações da skill `extrair-informacoes-anuncios` com gancho, corpo e CTA, visual separado da fala, formato,
speaker, conceito e ângulo quando sustentados, benefícios, provas e microesqueletos verbais completos; mapas funcionais complementam
a extração, não a substituem.

## Audiovisual

A análise audiovisual (`iniciar_analise_audiovisual`, `consultar_analise_audiovisual`) já existe no ambiente, mas o briefing não
precisa chamá-la por padrão. Se o briefing exige evidência visual que ainda não foi extraída, volte à etapa de extração adequada e use
o resultado confirmado depois.

## Integrações novas

Nenhuma integração externa nova é obrigatória para o briefing.
