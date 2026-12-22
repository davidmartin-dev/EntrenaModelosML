# syntax=docker/dockerfile:1
# Imagen de EntrenaModelosML: la misma sirve para la web (API) y para los trabajadores.
#
#   docker build -f docker/Dockerfile -t entrenamodelosml:cpu .                         # CPU
#   docker build -f docker/Dockerfile --build-arg VARIANTE=gpu -t entrenamodelosml:gpu .  # GPU NVIDIA
#   docker build -f docker/Dockerfile --build-arg VARIANTE=basica -t entrenamodelosml:basica .  # sin TensorFlow
#
# Si la red del centro inspecciona HTTPS con su propio certificado, pásalo al construir:
#   docker build --secret id=ca,src=/ruta/ca.crt ...
ARG BASE=ubuntu:26.04
FROM ${BASE}

# cpu: TensorFlow para CPU · gpu: TensorFlow con CUDA (pip) · basica: solo scikit-learn
ARG VARIANTE=cpu
# si: incluye en la imagen las redes preentrenadas (MobileNet, YAMNet; ~40 MB) para no descargarlas luego
ARG PESOS=si

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    TF_CPP_MIN_LOG_LEVEL=2

RUN apt-get update -qq \
 && apt-get install -y -qq --no-install-recommends python3 python3-venv ffmpeg ca-certificates curl tini \
 && apt-get clean && rm -rf /var/lib/apt/lists/*

# Usuario sin privilegios (uid 1000) con su casa en /home/emml.
RUN (userdel -r ubuntu 2>/dev/null || true) \
 && useradd --uid 1000 --user-group --create-home --home-dir /home/emml --shell /usr/sbin/nologin emml \
 && install -d -o emml -g emml /datos /config

WORKDIR /opt/entrenamodelosml
# El entorno de Python es del usuario del servicio (el panel puede instalar ahí las dependencias de
# los módulos). Se instala ya como «emml» para no duplicar capas con un chown posterior.
RUN install -d -o emml -g emml venv
# Primero solo lo necesario para las dependencias, para aprovechar la caché de Docker.
COPY --chown=emml:emml pyproject.toml LICENSE README.md /tmp/deps/
COPY --chown=emml:emml entrenamodelosml/__init__.py /tmp/deps/entrenamodelosml/
USER emml
RUN --mount=type=secret,id=ca,required=false,uid=1000 \
    if [ -f /run/secrets/ca ]; then export PIP_CERT=/run/secrets/ca; fi; \
    python3 -m venv venv \
 && venv/bin/pip install -q --upgrade pip setuptools wheel \
 && case "$VARIANTE" in cpu) EXTRA="[redes]" ;; gpu) EXTRA="[redes-gpu]" ;; *) EXTRA="" ;; esac \
 && venv/bin/pip install -q "/tmp/deps$EXTRA" \
 && venv/bin/pip uninstall -q -y entrenamodelosml && rm -rf /tmp/deps/* \
 && find venv -name __pycache__ -type d -prune -exec rm -rf {} +
USER root

COPY . .
# Instalación «editable»: el programa se usa desde aquí, donde están también web/ y locales/.
RUN venv/bin/pip install -q --no-deps --no-build-isolation -e . \
 && chown -R emml:emml venv/bin venv/lib/python3*/site-packages/*entrenamodelosml* \
 && ln -s /opt/entrenamodelosml/venv/bin/entrenamodelosml /usr/local/bin/entrenamodelosml

# Redes preentrenadas en la caché de Keras del usuario: al usarlas se copian a /datos sin internet.
RUN --mount=type=secret,id=ca,required=false \
    if [ "$PESOS" = si ] && [ "$VARIANTE" != basica ]; then \
      CA=""; [ -f /run/secrets/ca ] && CA="--cacert /run/secrets/ca"; \
      install -d -o emml -g emml /home/emml/.keras/models; \
      for url in $(venv/bin/python -c "from entrenamodelosml.pesos import PESOS; print(' '.join(p['url'] for p in PESOS.values()))"); do \
        curl -fsSL $CA -o "/home/emml/.keras/models/${url##*/}" "$url"; \
      done; chown -R emml:emml /home/emml/.keras; \
    fi

COPY docker/entrypoint.sh /usr/local/bin/emml-entrypoint
RUN chmod 755 /usr/local/bin/emml-entrypoint

USER emml
ENV HOME=/home/emml \
    ENTRENAMODELOSML_CONFIG=/config/config.toml \
    ENTRENAMODELOSML_DATOS=/datos \
    EMML_VARIANTE=${VARIANTE}
VOLUME ["/datos", "/config"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8000/api/estado >/dev/null || exit 1
ENTRYPOINT ["tini", "--", "emml-entrypoint"]
CMD ["web"]
