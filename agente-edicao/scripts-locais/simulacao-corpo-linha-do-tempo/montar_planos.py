import json
w=json.load(open("narracao/narracao-v2.palavras.json"))["palavras"]
V="video";S="still"
# id, palavra inicial, tipo, arquivo, bloco, motivo se parado
L=[(1,0,V,"planos-videos/plano-01.mp4","Gancho",""),
(2,8,V,"planos-videos/plano-02.mp4","Gancho",""),
(3,13,V,"planos-videos/plano-03.mp4","Gancho",""),
(4,19,V,"planos-videos/plano-04.mp4","Gancho",""),
(5,22,V,"planos-videos/plano-05.mp4","WEEK 1","v2: refeito; trecho 0-1,5 s, antes do rótulo deformar"),
(44,27,V,"planos-videos/plano-44.mp4","WEEK 1","v2: novo plano de apoio (softgels ao lado do sanduíche), para não usar o fim do plano 5"),
(6,29,V,"planos-videos/plano-06.mp4","WEEK 1",""),
(7,37,V,"planos-videos/plano-07.mp4","WEEK 1",""),
(8,42,V,"planos-videos/plano-08.mp4","WEEK 1",""),
(9,52,V,"planos-videos/plano-09.mp4","WEEK 1",""),
(10,56,V,"planos-videos/plano-10.mp4","WEEK 1",""),
(11,62,V,"planos-videos/plano-11.mp4","WEEK 2",""),
(12,73,S,"planos-imagens/plano-12.png","WEEK 2","relógio 4:40 legível (Kling deforma números)"),
(13,76,V,"planos-videos/plano-13.mp4","WEEK 2",""),
(14,78,V,"planos-videos/plano-14.mp4","WEEK 2",""),
(15,85,V,"planos-videos/plano-15.mp4","WEEK 2",""),
(16,91,V,"planos-videos/plano-16.mp4","WEEK 2",""),
(17,101,V,"planos-videos/plano-17.mp4","WEEK 5",""),
(18,110,V,"planos-videos/plano-18.mp4","WEEK 5",""),
(19,117,V,"planos-videos/plano-19.mp4","WEEK 5",""),
(20,123,V,"planos-videos/plano-20.mp4","WEEK 5","v4: macro do nervo sendo refeito pela gosma (como a Nuvel); números só na legenda"),
(21,134,V,"planos-videos/plano-20.mp4","WEEK 5","v4: continuação do mesmo clipe (trecho 3,2-5,9 s)"),
(22,137,V,"planos-videos/plano-22.mp4","MONTH 2",""),
(23,146,V,"planos-videos/plano-23.mp4","MONTH 2",""),
(24,157,V,"planos-videos/plano-24.mp4","MONTH 2",""),
(25,165,V,"planos-videos/plano-25.mp4","MONTH 2",""),
(26,171,V,"planos-videos/plano-26.mp4","MONTH 2",""),
(27,180,V,"planos-videos/plano-27.mp4","MONTH 2",""),
(28,186,V,"planos-videos/plano-28.mp4","DAY 90",""),
(29,195,V,"planos-videos/plano-29.mp4","DAY 90",""),
(30,202,S,"planos-imagens/plano-30-sem-faixa.png","DAY 90","split DAY 1 / DAY 90 (variação 3 do gancho), rótulos na edição"),
(31,207,V,"planos-videos/plano-31.mp4","DAY 90",""),
(32,210,V,"planos-videos/plano-32.mp4","Produto",""),
(33,216,S,"planos-imagens/plano-33.png","Produto","rótulo do frasco legível (packshot do batch 2)"),
(34,222,V,"planos-videos/plano-34.mp4","Critérios","molécula R reaproveitada do batch 2"),
(35,229,S,"planos-imagens/plano-35.png","Critérios","texto 50/50 no frasco (batch 2)"),
(36,235,V,"planos-videos/plano-36.mp4","Critérios",""),
(37,243,S,"planos-imagens/plano-37.png","Critérios","rótulo do frasco + figo (batch 2)"),
(38,248,V,"planos-videos/plano-38.mp4","Prova social","grupo de pessoas reaproveitado do batch 2"),
(39,255,V,"planos-videos/plano-39.mp4","Ressalva",""),
(40,261,S,"planos-imagens/plano-40.png","Oferta","v4: 5 frascos com selo pequeno e discreto no canto"),
(41,269,S,"planos-imagens/plano-41.png","Garantia","v4: 5 frascos com selo de garantia pequeno no canto"),
(42,282,V,"planos-videos/plano-42.mp4","CTA","v2: a imagem nova foi bloqueada (nsfw); ficou o clipe antigo recortado no rosto, sem os pés brilhando"),
(43,292,S,"planos-imagens/plano-43.png","CTA","v4: homem sorrindo com o frasco na mão, rótulo legível (fecho da Olvexa)"),
]
planos=[]
for k,(i,a,t,arq,b,obs) in enumerate(L):
    fim = L[k+1][1] if k+1<len(L) else len(w)
    planos.append({"id":i,"bloco":b,"inicio_palavra":a,"tipo_plano":t,
      "fonte":{"tipo":"video" if t==V else "imagem","arquivo":arq,"modelo":"kling3_0 pro, sem som, 3 s" if t==V else "nano_banana_pro"},
      "obs":obs,"inicio_s":round(w[a]["inicio"],3) if k else 0.0,
      "fala":" ".join(x["palavra"] for x in w[a:fim])})
for k,p in enumerate(planos):
    p["fim_s"]=planos[k+1]["inicio_s"] if k+1<len(planos) else 87.82
    p["duracao_s"]=round(p["fim_s"]-p["inicio_s"],2)
d={"anuncio":"np-video-simulacao-corpo-01","narracao":"narracao/narracao-v2.wav","palavras":"narracao/narracao-v2.palavras.json",
 "voz":{"modelo":"Higgsfield text2speech_v2/elevenlabs","voz":"Mark (27c04473-84a9-4b60-a41f-c8e8458bd4f1)","motivo":"mesma voz aprovada na simulação do batch 2; roteiro pede voz off masculina calma e explicativa"},
 "ritmo":"21 pausas >0,3 s encurtadas (encurtar_pausas.py) e voz acelerada 1,1x: 100,1 s -> 87,8 s, 18,2 car/s (o ritmo do roteiro)",
 "referencias_ids":{"gancho_a (estilo dos macros)":"e43a6bf4-52b5-43c9-87cd-f44e24c3c296","gancho_b (personagem)":"f31625d5-f7ba-4f5e-9fa2-a8b9bf6d04c6","variacao_3":"1c3a8065-cb79-4af9-b142-da73f17fafe0","frasco_real":"8f916560-558c-4542-82c2-fd55cb80baf5"},
 "observacao":"Prompts das imagens em planos-imagens/prompts-planos.json; jobs em planos-imagens/jobs-*.json e planos-videos/jobs-*.json.",
 "planos":planos}
json.dump(d,open("planos.json","w"),indent=1,ensure_ascii=False)
for p in planos: print(p["id"],p["tipo_plano"],p["duracao_s"],p["fala"])
import statistics; print(len(planos), statistics.median(p["duracao_s"] for p in planos))
