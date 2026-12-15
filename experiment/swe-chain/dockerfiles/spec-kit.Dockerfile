FROM python:3.11-slim

RUN apt-get update -qq && \
    apt-get install -y -qq --no-install-recommends git && \
    rm -rf /var/lib/apt/lists/*

RUN pip install uv -q

WORKDIR /app/code
COPY . .

RUN uv pip install -e ".[test]" --system -q && \
    uv pip install pytest-json-report pytest-timeout --system -q

RUN python -c "import specify_cli"
