# Serviço de pesquisa do ScaleBrain (Etapas A, B e C, 30/11): as ferramentas do método do DerickAI como servidor MCP por HTTP, falado só
# pelo central (rede interna do Railway). Python 3.12, com o ffmpeg e o yt-dlp (a VSL e os quadros, Etapa B) e o Chromium do Playwright
# (o headless, que é o que o navegador de pesquisa e a visibilidade usam, Etapa C), com as bibliotecas e as fontes do sistema que ele
# pede (--with-deps), numa pasta que o usuário "pesquisa" lê. Sem tela: tudo roda headless.
# Contexto do build: fabrica/ (railway up fabrica --path-as-root -s pesquisa; o serviço tem
# RAILWAY_DOCKERFILE_PATH=ferramentas/pesquisa-servico/Dockerfile), como o beatvideo.
FROM python:3.12-slim
WORKDIR /app
# Etapa B: o ffmpeg (com o ffprobe) para o áudio da VSL, os quadros e os cortes de cena. Correções de 04/12 (A1): o tini, que fica
# como PID 1 e recolhe os processos órfãos (os do Chromium viravam zumbis com o Python no PID 1, até o teto de processos).
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg tini && rm -rf /var/lib/apt/lists/*
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
COPY ferramentas/pesquisa-servico/requirements.lock ./requirements.lock
RUN pip install -q --no-cache-dir -r requirements.lock && useradd --create-home --uid 10001 pesquisa
RUN python -m playwright install --with-deps --only-shell chromium && rm -rf /var/lib/apt/lists/* && chmod -R a+rX /ms-playwright
COPY ferramentas/pesquisa-servico/ ./
RUN rm -rf testes __pycache__ */__pycache__ */*/__pycache__
# Etapa B: as skills do método (as cópias de fabrica/skills/, com a pasta _comum dentro de cada skill que a cita), em /app/skills.
# Correções de 30/11: junto, as outras skills do DerickAI copiadas como estão (metodo-derickai/skills/, que veio no COPY acima); as
# peças do método ficam em /app/metodo-derickai/metodo/.
COPY skills/ /tmp/skills/
RUN python skills_do_servico.py /tmp/skills /app /app/metodo-derickai/skills && rm -rf /tmp/skills
# Os dados de cada conta e conversa ficam no volume montado em /data.
ENV PYTHONUNBUFFERED=1 PYTHONUTF8=1 PESQUISA_DADOS=/data PORT=8080
# Roda com o usuário comum "pesquisa", como o central roda com o "node" (T-089). O tini é o PID 1 (correções de 04/12, A1): ele repassa os
# sinais ao serviço e recolhe os órfãos; a entrada.sh e o setpriv fazem exec, então o Python é filho direto dele.
ENTRYPOINT ["/usr/bin/tini", "-s", "--", "sh", "/app/entrada.sh"]
CMD ["python", "servidor.py"]
