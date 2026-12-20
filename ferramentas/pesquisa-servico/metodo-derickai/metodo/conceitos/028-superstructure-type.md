definition: A categoria de uma superestrutura, ou seja, de uma referência congruente com o nicho a que o público associa credibilidade absoluta ou algo negativo (figuras públicas, instituições, empresas e marcas, soluções dominantes, lugares, mídia e programas). Desde a v0.2.0 (Derick, 10/10/2026), os povos e os grupos de pessoas saem daqui e são comunidade (culture-type community).
properties: []
values:
- id: public-figure
  label: Figuras públicas
  definition: Pessoas conhecidas, congruentes com o nicho (por exemplo, o Dr. Drauzio Varella em saúde).
- id: institution
  label: Instituições
  definition: Organizações de saúde, ciência, governo ou religião (por exemplo, Mayo Clinic, Harvard; o governo, positivo na renda extra e vilão para o público conspiracionista de saúde).
- id: company-brand
  label: Empresas e marcas
  definition: Empresas que o público associa ao nicho (por exemplo, Meta, Google, TikTok e bancos como símbolos de riqueza; a indústria farmacêutica e a Pfizer como vilãs).
- id: dominant-solution
  label: Soluções dominantes
  definition: Medicamentos, cirurgias, procedimentos e produtos que realmente funcionam e que o público sabe que funcionam (por exemplo, Viagra, Mounjaro, cirurgia bariátrica, botox, lifting, retinol). Uma solução popular que só alivia não é dominante.
- id: place
  label: Países e lugares
  definition: Lugares associados a um resultado (por exemplo, Okinawa e a longevidade, a Coreia e a pele, a Floresta Amazônica e a natureza, a França e a pesquisa). Até a v0.1.0 o id era people-place e incluía os povos; desde a v0.2.0 (Derick, 10/10/2026), os povos e os grupos (as japonesas, as coreanas, os povos da Amazônia, os corredores) são comunidade (culture-type community), e não lugar.
- id: media-program
  label: Mídia e programas
  definition: Programas, veículos e matérias com credibilidade, quando ligados ao assunto do nicho (por exemplo, o Fantástico com a entrevista sobre fibromialgia).
rules:
- id: R-SUPERSTRUCTURE-01
  statement: Uma solução só é superestrutura dominante se realmente funciona e é vista assim pelo público. Popular não basta; a pregabalina na fibromialgia é popular, só alivia, e é solução comum, e não superestrutura.
  check: llm
  severity: error

# Tipo de superestrutura

Classifica cada referência de cultura do tipo superestrutura.

| Categoria | O que é | Exemplos positivos | Exemplos negativos (vilões) |
| --- | --- | --- | --- |
| Figuras públicas | Pessoas conhecidas, congruentes com o nicho | Drauzio Varella, Dr. Demian (saúde); grandes empreendedores (dinheiro) | Gurus desacreditados |
| Instituições | Organizações de saúde, ciência, governo, religião | Mayo Clinic, Harvard; o governo na renda extra ("liberou um benefício") | O governo para o público conspiracionista de saúde |
| Empresas e marcas | Empresas que o público associa ao nicho | Meta, Google, TikTok, bancos (símbolos de riqueza) | Indústria farmacêutica, Pfizer (lucra com a doença) |
| Soluções dominantes | Medicamentos, cirurgias, procedimentos e produtos que realmente funcionam e todo mundo sabe | Viagra, Mounjaro, bariátrica, botox, lifting, retinol | (não se aplica: se não funciona, não é dominante) |
| Países e lugares | Lugares associados a um resultado | Okinawa (longevidade), Coreia (pele), Floresta Amazônica (natureza) | (raro) |

Os povos e os grupos de pessoas (as japonesas de Okinawa, as coreanas, os corredores que não sentem dor) são comunidade, desde a v0.2.0.
| Mídia e programas | Programas, veículos e matérias com credibilidade, ligados ao assunto | O *Fantástico* com a entrevista sobre fibromialgia, *Shark Tank* | Veículos vistos como tendenciosos |

## Solução dominante × solução comum

| | Solução dominante (superestrutura) | Solução comum |
| --- | --- | --- |
| O que é | A referência que todo mundo sabe que funciona | O que o público já tentou para o problema dele |
| Exemplo | Mounjaro no emagrecimento, Viagra na ereção | Pregabalina na fibromialgia: alivia, não resolve, e ela já acha ruim |
| Para que serve | Entender o que o público vê como prova de resultado, e pensar abordagens a partir disso | Mostrar onde as alternativas falham e criar contraste |
