ARG BUILDER_DOCKER_IMAGE=python:3.12-bookworm
FROM ${BUILDER_DOCKER_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8

RUN curl -sL https://github.com/tailwindlabs/tailwindcss/releases/latest/download/tailwindcss-linux-x64 \
    -o /usr/local/bin/tailwindcss && chmod +x /usr/local/bin/tailwindcss

RUN pip install --no-cache-dir pip-tools

COPY environment/python/requirements ./

# If requirements.txt is missing generate it from .in
RUN if [ ! -s ./requirements.txt ]; then \
        echo "⚠️  requirements.txt not found. Locking dependencies via pip-compile..."; \
        pip-compile --output-file=./requirements.txt ./requirements.in; \
    else \
        echo "✅ Found existing requirements.txt. Using locked versions."; \
    fi

RUN pip install --no-cache-dir -r ./requirements.txt

RUN rm -rf /root/.cache/pip && \
    apt-get clean && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*
