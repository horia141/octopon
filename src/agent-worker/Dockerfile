# syntax=docker/dockerfile:1
# What an agent works in: the tools of the templates, and the worker. It is built from the root of the
# repository, by `run:srv` if agents work in containers, and by `test:worker`.
# This one has git, curl and what packages are compiled with. The agent is not root, so it cannot add any.
FROM buildpack-deps:trixie@sha256:9ee2912b56201d736f585ef31f2ded84cd003b072c500d771d754d02c7f66dcc

SHELL ["/bin/bash", "-o", "pipefail", "-c"]

COPY --from=jdxcode/mise:2026.12.0 /usr/local/bin/mise /usr/local/bin/mise

# Who the agent is, where it works, and where its tools are. It can add others to them.
RUN useradd --create-home --uid 1000 --shell /bin/bash agent && \
    install -d -o agent -g agent /work /opt/mise /opt/octopon
USER agent
ENV MISE_DATA_DIR=/opt/mise \
    MISE_TRUSTED_CONFIG_PATHS=/work \
    PATH="/opt/mise/shims:${PATH}"
COPY src/agent-worker/image.mise.toml /etc/mise/config.toml
COPY src/agent-worker/image.mise.lock /etc/mise/mise.lock
RUN mise install --locked

# The worker, in a place of its own, so that it is not in the way of an app in Python. First only what it
# needs, as that changes less often than the code.
WORKDIR /opt/octopon
COPY --chown=agent:agent uv.lock pyproject.toml ./
COPY --chown=agent:agent --parents itests/pyproject.toml src/**/pyproject.toml ./
RUN UV_PROJECT_ENVIRONMENT=/opt/octopon/venv UV_PYTHON_PREFERENCE=only-system \
    uv sync --no-cache --frozen --no-dev --no-install-workspace --package octopon-agent-worker

COPY --chown=agent:agent src/alib/py/framework src/alib/py/framework
COPY --chown=agent:agent src/core src/core
COPY --chown=agent:agent src/agent-worker src/agent-worker
RUN UV_PROJECT_ENVIRONMENT=/opt/octopon/venv UV_PYTHON_PREFERENCE=only-system \
    uv sync --no-cache --frozen --no-dev --no-editable --package octopon-agent-worker

# It has no network. The only way outside is the socket of the proxy, which the worker puts on this port.
ENV OUTSIDE_SOCKET=/sockets/outside.sock \
    HTTPS_PROXY=http://127.0.0.1:3128 \
    http_proxy=http://127.0.0.1:3128 \
    NO_PROXY=localhost,127.0.0.1 \
    NODE_USE_ENV_PROXY=1 \
    NODE_OPTIONS=--disable-warning=UNDICI-EHPA

WORKDIR /work
CMD ["/opt/octopon/venv/bin/python", "-m", "octopon.agent_worker.main"]
