# Serviço de processamento pesado no Railway (o serviço "beatvideo"; Derick, 26/11 e 30/11: "todas essas tarefas que envolvam
# processar em volume e mandar direto pro servidor… a máquina é muito ruim pra isso"). Roda o beat-video do swipe file, os
# quadros e as pranchas do video_pack, o render do HyperFrames, a ficha de estilo e o tratamento de mídia (recorte, rosto,
# estabilização), fora da máquina do Brain.
# Contexto do build: fabrica/ (railway up fabrica --path-as-root -s beatvideo; o serviço tem RAILWAY_DOCKERFILE_PATH=ferramentas/Dockerfile).
# O Node vem da imagem oficial (o HyperFrames pede o 22.19 ou mais novo; o do Debian é velho).
FROM node:22-bookworm-slim AS node

FROM python:3.12-slim
# ffmpeg (beat-video, quadros, render); as bibliotecas e as fontes que o Chrome do HyperFrames usa para renderizar; a libEGL e a
# libGLESv2, que o MediaPipe (o rosto) abre ao carregar (01/12: sem a libEGL.so.1 o build parou).
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ffmpeg ca-certificates \
      libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
      libgbm1 libegl1 libgles2 libasound2 libpango-1.0-0 libcairo2 libx11-xcb1 libxshmfence1 fonts-liberation fonts-dejavu-core fonts-noto-color-emoji \
    && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
# HyperFrames com a versão fixa das máquinas (scripts/preparar-maquina.sh), a telemetria desligada e o Chrome de render baixado no build.
ENV HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 CI=1
RUN npm install -g -s hyperframes@0.10.2 && hyperframes telemetry disable && hyperframes browser ensure
WORKDIR /app
COPY ferramentas/beat-video ./beat-video
RUN pip install -q --no-cache-dir -r beat-video/requirements.lock && pip install -q --no-cache-dir -e beat-video
# O tratamento de mídia (tratar_midia.py, POST /trabalhos/tratar; 01/12, Derick: "Todas as ferramentas possíveis necessárias para
# edição ele tem que ter"): o recorte da pessoa e do fundo (rembg com o onnxruntime, e os modelos u2net_human_seg, isnet-general-use
# e u2netp baixados no build) e o rosto (MediaPipe, com o detector de rosto baixado no build). As versões do beat-video ficam
# travadas (-c). O MediaPipe pede o opencv-contrib-python, que não tem pacote pronto para esta versão e briga com o cv2 do
# beat-video: entra sem as dependências (--no-deps), com as que ele usa instaladas à parte, e o cv2 continua o headless.
# O download dos modelos do recorte é repetido até 5 vezes: o GitHub às vezes devolve um arquivo errado, e a conferência do rembg barra.
ENV REMBG_HOME=/modelos/rembg MEDIAPIPE_MODELO_ROSTO=/modelos/mediapipe/blaze_face_short_range.tflite MPLCONFIGDIR=/tmp/matplotlib
RUN pip install -q --no-cache-dir -c beat-video/requirements.lock "rembg[cpu]==2.0.88" "absl-py~=2.3" "sounddevice~=0.5" "flatbuffers~=25.9" matplotlib \
 && pip install -q --no-cache-dir --no-deps mediapipe==1.2.3 \
 && for m in u2net_human_seg isnet-general-use u2netp; do for t in 1 2 3 4 5; do \
      python -c "import sys; from rembg import new_session; new_session(sys.argv[1])" "$m" && break; \
      if [ "$t" = 5 ]; then exit 1; fi; echo "modelo $m: tentativa $t falhou, de novo"; sleep 10; done; done \
 && mkdir -p /modelos/mediapipe \
 && python -c "import urllib.request; urllib.request.urlretrieve('https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_short_range/float16/1/blaze_face_short_range.tflite', '/modelos/mediapipe/blaze_face_short_range.tflite')" \
 && python -c "import os, cv2, numpy, onnxruntime, rembg, mediapipe; from mediapipe.tasks.python import BaseOptions; from mediapipe.tasks.python.vision import FaceDetector, FaceDetectorOptions; FaceDetector.create_from_options(FaceDetectorOptions(base_options=BaseOptions(model_asset_path=os.environ['MEDIAPIPE_MODELO_ROSTO']))); print('tratar_midia pronto:', cv2.__version__, numpy.__version__, onnxruntime.__version__, mediapipe.__version__)"
COPY pesquisa/tratar_midia.py ./tratar_midia.py
COPY ferramentas/beat-video-servico/servidor.py ./servidor.py
COPY ferramentas/beat-video-servico/render_gpu_cliente.py ./render_gpu_cliente.py
COPY ferramentas/beat-video-servico/render_trechos.py ./render_trechos.py
COPY ferramentas/beat-video-servico/deepseek.toml ./deepseek.toml
# Os quadros do gancho e do corpo e as pranchas saem aqui também, com o mesmo código do pacote do swipe file.
COPY pesquisa/video_pack.py ./video_pack.py
# A ficha de estilo da edição por referência, com as fontes da régua.
COPY pesquisa/estilo_video.py ./estilo_video.py
COPY agente-edicao/fontes /agente-edicao/fontes
# Com vários vídeos ao mesmo tempo, cada beat-video abriria threads para todos os núcleos (numpy, OpenCV) e o contêiner
# fica sem threads ("can't start new thread"). Duas por biblioteca bastam.
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMEXPR_NUM_THREADS=2 OPENCV_FOR_THREADS_NUM=2
CMD ["python", "servidor.py"]
