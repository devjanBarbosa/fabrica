# A imagem do render com GPU, no RunPod (01/12/2026, Derick: "Vai direto pra GPU"). Serviço por uso (load balancing ou fila), chamado só pelo
# turbo. A base, o HyperFrames, o Chrome e as fontes são os mesmos do serviço de processamento (fabrica/ferramentas/Dockerfile): fonte
# diferente muda a legenda. As bibliotecas da placa (Vulkan, EGL) vêm da NVIDIA do RunPod, pela NVIDIA_DRIVER_CAPABILITIES.
FROM node:22-bookworm-slim AS node

FROM python:3.12-slim
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends ffmpeg ca-certificates \
      libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
      libgbm1 libegl1 libgles2 libvulkan1 libasound2 libpango-1.0-0 libcairo2 libx11-xcb1 libxshmfence1 fonts-liberation fonts-dejavu-core fonts-noto-color-emoji \
    && rm -rf /var/lib/apt/lists/*
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx
ENV HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1 CI=1
RUN npm install -g -s hyperframes@0.10.2 && hyperframes telemetry disable && hyperframes browser ensure
# O modo fila (RENDER_GPU_MODO=fila, os trechos em paralelo) usa o pacote do RunPod; o de pedidos não.
RUN pip install --no-cache-dir -q runpod==2.4.1
ENV NVIDIA_DRIVER_CAPABILITIES=all PYTHONUNBUFFERED=1 PYTHONUTF8=1 PORT=80
WORKDIR /app
COPY render_gpu.py ./render_gpu.py
EXPOSE 80
CMD ["python", "render_gpu.py"]
