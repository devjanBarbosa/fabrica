"""Lista de planos da montagem (fonte única). Gera planos.json com os tempos da narração.
Uso: python3 scripts-locais/planos_fonte.py  (rodar dentro da pasta do criativo)"""
import json
from pathlib import Path

UGC = ("Vertical amateur smartphone video frame, handheld, mild phone-camera grain, slightly crushed blacks, "
       "natural colors, no color grading. Looks like a real home video posted on TikTok, not an ad. Photorealistic. "
       "No text overlay, no captions, no logos, no watermark, no visible face unless described.")
STOCK = ("Vertical 9:16 realistic stock-footage style photo, natural soft light, shallow depth of field, "
         "real skin texture, candid, photorealistic. No text overlay, no captions, no logos, no watermark.")
D3 = ("Vertical 9:16 dark 3D anatomical medical animation still, black background with faint blue haze, "
      "a translucent glassy human foot and lower leg with the nerve network glowing electric blue inside, "
      "cinematic, high detail, shallow depth of field. No people, no face, no text, no labels, no captions, no watermark.")
FRASCO = ("the GoodHerb supplement bottle exactly as in the product reference image (same cream bottle and cap, "
          "same dark green GoodHerb logo and label layout)")

# (id, inicio_palavra, tipo, prompt, refs, movimento, obs)
P = [
 (1, 0, "video", None, "gancho-a-limpo", "Static handheld phone camera, the foot stays completely still. Only the hand slowly drags the black marker across the skin above the ankle bone, drawing the fourth line. Slight natural hand shake.", "frame do gancho sem rótulo; STAGE 1/2/3 aplicados na edição"),
 (2, 10, "video", None, "gancho-b", "Both hands keep slowly rolling the dark sock down the ankle, revealing a bit more of the red elastic mark. Handheld phone, slight shake. The leg stays in place.", "gancho-b aprovado (rótulos STAGE 2/3 já na imagem)"),
 (3, 17, "video", f"{UGC} Close-up of the bare feet of a man around 58 standing on a fluffy grey rug on a honey wooden living room floor, his toes curling and wiggling, one hand reaching down to scratch the top of his toes. Afternoon window light. Only feet, ankles and one hand visible.", "", "The toes wiggle and curl, the hand scratches the top of the foot twice and pulls away. Handheld phone, slight shake.", ""),
 (4, 25, "still", None, "gancho-a-rotulado-dedos", "", "recorte dos dedos do frame rotulado (STAGE 1 em Arial)"),
 (5, 29, "still", None, "variacao-3", "", "variação 3:07 aprovada; relógio digital → imagem parada (regra)"),
 (6, 39, "video", f"{UGC} Dark bedroom at night, point-of-view of a person lying in bed looking down at their own bare feet pushed out from under a grey comforter onto the sheet, one foot rubbing the top of the other foot restlessly. Lit only by a dim bluish phone screen glow, heavy noise, slightly blurry.", "", "One foot rubs the top of the other foot restlessly, the feet shift on the sheet. Handheld, slight shake.", ""),
 (7, 42, "video", f"{UGC} Low angle close-up from the side of a bed: the bare feet of a man around 60 lowering onto a cold light grey tile bedroom floor in the morning, the toes touching the floor first, one of his hands gripping the edge of the mattress tightly. Cool morning window light. Only legs, feet and one hand visible.", "", "The feet press down onto the floor and the hand squeezes the mattress edge hard, knuckles tensing. Handheld phone.", ""),
 (8, 51, "video", f"{UGC} Extreme close-up of bare feet of a man around 60 standing on a cold grey tile floor, the toes curling up and lifting off the floor in pain, the foot flinching. Cool morning light.", "", "The toes curl and the foot flinches up off the cold tile, then slowly sets down again. Handheld phone.", ""),
 (9, 54, "video", f"{UGC} Shot from above: a bare right foot of a man in his late 50s resting on a rumpled light grey bed sheet, with thin black ballpoint marker lines across the toes, mid-foot and below the ankle, no letters on the skin. Another person's index finger presses hard into the big toe, the foot completely relaxed, not reacting.", "gancho-a-limpo", "The finger presses hard into the big toe several times, the foot stays completely limp and does not react at all. Static handheld phone.", "dedo aperta o dedão e o pé não reage"),
 (10, 65, "video", f"{D3} The full foot and ankle seen from the side, nerves glowing calm blue, a few tiny black spiky particles starting to drift in from the darkness above.", "", "Slow orbit around the foot, a few black spiky particles drift down toward the glowing blue nerves.", ""),
 (11, 68, "video", f"{D3} Black spiky free-radical particles like tiny sea urchins raining down onto the glowing blue nerves of the toes and the sole, some already sticking to the nerve fibers.", "3D", "Many black spiky particles rain down and stick to the blue nerves of the toes, slow push in.", ""),
 (12, 81, "video", f"{D3} Macro close-up inside the toes: the glowing blue nerve fibers are covered in clusters of black spiky particles piling up on them, the blue light dimming where they stick.", "3D", "More black spiky particles pile up on the nerve fibers, the blue glow dims under them. Slow push in.", ""),
 (13, 91, "video", f"{D3} Extreme macro of a single thin glowing blue nerve fiber running through the translucent foot, bare and exposed, with only a very thin fragile sheath around it, black spiky particles floating close to it.", "3D", "Slow camera glide along the thin fragile nerve fiber, particles float around it.", ""),
 (14, 102, "video", f"{D3} The nerves of the sole and toes flickering, sparking bright red and orange in loose erratic electric sparks, black spiky particles stuck all over them.", "3D", "The nerves misfire: erratic red sparks flicker and jump along the fibers, flashing on and off.", ""),
 (15, 106, "video", f"{STOCK} A man around 60 in a grey t-shirt sitting on the edge of his bed at night, bent over, holding his bare right foot with both hands, face in pain partly in shadow, dim bedside lamp, dark bedroom.", "", "He squeezes and rubs his foot with both hands, wincing, rocking slightly. Slow push in.", ""),
 (16, 112, "video", f"{UGC} Dark bedroom at night, close-up of a bare foot hanging off the edge of the bed in the air, touching nothing, the toes twitching on their own. Dim lamp light.", "", "The toes twitch and curl on their own, the foot hangs in the air touching nothing. Static handheld.", ""),
 (17, 117, "video", None, "gancho-a-limpo-4linhas", "Static handheld phone camera, the leg stays completely still. Only the hand slowly finishes drawing the black line on the shin above the ankle and lifts the marker away.", "pé do gancho; 4ª linha acima do tornozelo; STAGE 4 em Arial na edição"),
 (18, 127, "still", None, "gancho-a-rotulado-dedos", "", "recorte dos dedos (sobe: dedos)"),
 (19, 130, "still", None, "gancho-a-rotulado-tornozelo", "", "recorte do tornozelo"),
 (20, 133, "still", f"{UGC} Shot from above, close-up of the hairy calf and shin of a man in his late 50s lying on a rumpled light grey bed sheet, a thin black ballpoint marker line drawn across the mid-calf, no letters on the skin, a hand with an uncapped black marker just lifted away.", "gancho-a-limpo", "", "panturrilha (imagem parada com zoom, plano curto)"),
 (21, 136, "still", f"{UGC} Bathroom medicine shelf, a hand reaching to grab a generic amber prescription pill bottle with a plain white pharmacy label that reads 'GABAPENTIN 300 MG'. Other generic bottles and a toothbrush cup on the shelf, bathroom mirror light.", "", "", "texto legível no rótulo → imagem parada"),
 (22, 139, "video", f"{UGC} Looking down into an open bathroom drawer full of half-used squeezed tubes of foot and nerve pain cream and roll-on bottles, generic plain packaging with no brand names, a hand rummaging through them.", "", "The hand rummages through the tubes and pushes them aside. Handheld phone.", ""),
 (23, 146, "video", f"{D3} The glowing nerves of the sole: the angry red glow fades back to dim blue, but the black spiky particles are still stuck all over the nerve fibers and more keep drifting in.", "3D", "The red glow fades down to dim blue while the black spiky particles stay stuck and more drift in.", ""),
 (24, 152, "still", f"{STOCK} A bright clean kitchen with a white countertop, a smiling woman around 60 with short silver hair in a soft blue sweater holds up {FRASCO} toward the camera at chest height, label facing the camera, morning window light.", "frasco", "", "rótulo do produto → imagem parada (Kling deforma rótulo)"),
 (25, 159, "still", f"{STOCK} Close-up of {FRASCO} standing on a bright white kitchen counter in morning light, a whole fresh red-magenta prickly pear fruit next to it, label facing the camera.", "frasco", "", "rótulo → imagem parada"),
 (26, 166, "video", f"{D3} Tiny bright golden particles flowing into the glowing blue nerve fibers of the foot, entering inside the nerve.", "3D", "Bright golden particles stream into the nerve fibers and travel inside them. Slow push in.", ""),
 (27, 174, "video", f"{UGC} A man around 65 in a cardigan dropping a generic white drugstore supplement bottle with a plain label into a kitchen trash can with the lid open, seen from his chest down, his face not visible.", "", "His hand drops the bottle into the trash can and lets the lid close. Handheld phone.", ""),
 (28, 183, "video", f"{D3} Inside the nerve of the toe: bright golden particles hitting the black spiky particles one by one and dissolving them into sparks of light, the nerve fiber returning to a calm clean blue glow.", "3D", "The golden particles hit the black spiky particles one by one and they dissolve into light, the nerve turns calm blue.", ""),
 (29, 194, "still", f"{STOCK} Bright white kitchen counter, a halved ripe prickly pear fruit with magenta flesh and a whole one next to {FRASCO}, label facing the camera, soft morning light.", "frasco", "", "rótulo → imagem parada"),
 (30, 202, "video", f"{STOCK} A modern research laboratory, a scientist in a white lab coat and blue gloves looking into a microscope, another researcher in the background with a tablet, cool white light. Faces partly turned away.", "", "The scientist adjusts the microscope focus knob, the other researcher walks slowly. Slow push in.", ""),
 (31, 216, "video", f"{STOCK} Close-up of a researcher in a white lab coat and blue gloves holding a pipette over a row of small sample tubes in a rack, laboratory bench, cool white light, no face visible.", "", "The pipette releases a drop into a tube and moves to the next one. Slow push in.", ""),
 (32, 218, "video", f"{STOCK} Close-up of the open palm of an older man's hand holding exactly two amber transparent softgel capsules, next to a white dinner plate with grilled chicken and vegetables on a wooden table, warm home light.", "", "The hand tilts slightly and the two softgels catch the light. Very slow push in.", ""),
 (33, 224, "video", f"{UGC} Early morning soft light in a bedroom with a grey comforter, point-of-view of a person lying in bed looking down at their own bare feet resting still and relaxed on the sheet, sleeping peacefully, calm.", "", "The feet rest still and relaxed, a slow gentle breath movement, soft morning light. Static handheld.", ""),
 (34, 234, "video", f"{STOCK} A smiling woman around 60 standing barefoot on a cool light stone kitchen floor in the morning, seen from the knees down with her feet in focus, wiggling her toes on the floor, soft sunlight.", "", "She wiggles her toes on the floor and shifts her weight happily. Handheld.", ""),
 (35, 238, "video", f"{STOCK} A man around 65 in a light blue shirt and khakis walking down the wooden stairs of his home in the morning without holding the handrail, relaxed and confident, sunlight from a window, seen from the bottom of the stairs.", "", "He walks down the stairs steadily without touching the handrail. Camera static.", ""),
 (36, 245, "still", None, "pagina-4.8", "", "print da página montado em Pillow (Arial): estrelas, 4.8, 28,000+ clientes"),
 (37, 252, "still", f"{STOCK} Five identical {FRASCO} lined up side by side on a bright white kitchen counter, labels facing the camera, clean bright morning light, empty space above the bottles.", "frasco", "", "5 frascos + selos (Pillow) → imagem parada"),
 (38, 260, "still", None, "oferta-garantia", "", "mesmos 5 frascos com o selo de 90 dias"),
 (39, 276, "still", None, "oferta-cta", "", "5 frascos + LINK BELOW e seta (Pillow)"),
]


ARQ = {1: "planos-videos/plano-01-rotulos.mp4", 4: "planos-imagens/plano-04.png",
       5: "variacao-3-pes-cama-3am-9x16.jpg", 17: "planos-videos/plano-17-rotulos.mp4",
       18: "planos-imagens/plano-18.png", 19: "planos-imagens/plano-19.png", 36: "planos-imagens/plano-36.png",
       37: "planos-imagens/plano-37-oferta.png", 38: "planos-imagens/plano-38-garantia.png",
       39: "planos-imagens/plano-39-cta.png", 2: "planos-videos/plano-02.mp4"}

if __name__ == "__main__":
    w = json.loads(Path("narracao/narracao-v2.palavras.json").read_text())["palavras"]
    out = []
    for i, (pid, iw, tipo, prompt, refs, mov, obs) in enumerate(P):
        arq = ARQ.get(pid) or (f"planos-videos/plano-{pid:02d}.mp4" if tipo == "video" else f"planos-imagens/plano-{pid:02d}.png")
        fim_w = P[i + 1][1] if i + 1 < len(P) else len(w)
        out.append({"id": pid, "inicio_palavra": iw, "inicio_s": 0.0 if i == 0 else w[iw]["inicio"],
                    "fala": " ".join(x["palavra"] for x in w[iw:fim_w]), "tipo_plano": tipo,
                    "imagem_prompt": prompt or "", "refs": refs, "movimento": mov, "obs": obs,
                    "fonte": {"tipo": "video" if tipo == "video" else "imagem", "arquivo": arq,
                              "modelo": "kling3_0 pro, sem som" if tipo == "video" else "nano_banana_pro 2k / Pillow"}})
    Path("planos.json").write_text(json.dumps({
        "anuncio": "np-video-montagem-voz-off-01",
        "narracao": "narracao/narracao-v2.wav", "palavras": "narracao/narracao-v2.palavras.json",
        "voz": {"modelo": "Higgsfield text2speech_v2/elevenlabs", "voz": "Mark (27c04473-84a9-4b60-a41f-c8e8458bd4f1)",
                "motivo": "voz masculina firme e rápida, já aprovada na simulação do batch 2; o roteiro pede voz off masculina firme (194173656)"},
        "ritmo": "pausas > 0,3 s encurtadas e voz acelerada 1,05x: 89,7 s (roteiro: ~89 s, 17,2 car/s)",
        "planos": out}, indent=1, ensure_ascii=False))
    print(len(out), "planos")
