FROM public.ecr.aws/docker/library/python:3.13-slim-bookworm@sha256:01f42367a0a94ad4bc17111776fd66e3500c1d87c15bbd6055b7371d39c124fb

WORKDIR /app/reactor

# REACTOR_HOME, TZ, and LC_ALL are fixed runtime knobs for reactorctl and the oracle.
ENV REACTOR_HOME=/app/reactor \
    PYTHONPATH=/app/reactor \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONHASHSEED=0 \
    TZ=UTC \
    LC_ALL=C.UTF-8 \
    LANG=C.UTF-8

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tmux=3.3a-3 \
        asciinema=2.2.0-1 \
        bash=5.2.15-2+b13 \
        coreutils=9.1-1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.lock /app/reactor/requirements.lock
RUN pip install --no-cache-dir pytest==8.4.1 pytest-json-ctrf==0.3.5
RUN rm /app/reactor/requirements.lock

COPY app/ /app/reactor/

RUN bash /app/reactor/scripts/init-runtime.sh \
    && chmod 0555 /app/reactor/reactorctl.sh \
    && ln -sf /app/reactor/reactorctl.sh /app/reactor/reactorctl \
    && find /app/reactor/config /app/reactor/docs /app/reactor/notes /app/reactor/seed \
        /app/reactor/reactorctl -type f -exec chmod 0444 {} + \
    && find /app/reactor/config /app/reactor/docs /app/reactor/notes /app/reactor/seed \
        /app/reactor/reactorctl -type d -exec chmod 0555 {} + \
    && chmod 0555 /app/reactor/reactorctl.sh /app/reactor/reactorctl \
    && chmod -R 0777 /app/reactor/runtime /app/reactor/logs \
    && mkdir -p /logs/verifier /logs/agent

CMD ["sleep", "infinity"]
