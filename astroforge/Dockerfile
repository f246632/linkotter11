FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV LANG=C.UTF-8

ENV NVM_DIR=/home/appuser/.nvm
ENV NODE_VERSION=20.10.0
ENV PNPM_HOME=/home/appuser/.local/share/pnpm
ENV PATH="${NVM_DIR}/versions/node/v${NODE_VERSION}/bin:${PNPM_HOME}:${PATH}"

RUN apt-get update && \
  apt-get install -y --no-install-recommends \
  curl \
  ca-certificates \
  git \
  && rm -rf /var/lib/apt/lists/*

RUN groupadd -r appgroup && useradd -r -g appgroup -ms /bin/bash -d /home/appuser appuser
ENV HOME=/home/appuser

USER appuser
WORKDIR /home/appuser

RUN curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash && \
  . "${NVM_DIR}/nvm.sh" && \
  nvm install "${NODE_VERSION}" && \
  nvm alias default "${NODE_VERSION}" && \
  npm install -g pnpm && \
  npm install -g astro@latest && \
  mkdir -p "${PNPM_HOME}" && \
  nvm cache clear && \
  npm cache clean --force

RUN echo "\n# NVM and PNPM configuration" >> /home/appuser/.bashrc && \
  echo "export NVM_DIR=\"${HOME}/.nvm\"" >> /home/appuser/.bashrc && \
  echo "[ -s \"${NVM_DIR}/nvm.sh\" ] && \. \"${NVM_DIR}/nvm.sh\"" >> /home/appuser/.bashrc && \
  echo "[ -s \"${NVM_DIR}/bash_completion\" ] && \. \"${NVM_DIR}/bash_completion\"" >> /home/appuser/.bashrc && \
  echo "export PNPM_HOME=\"${HOME}/.local/share/pnpm\"" >> /home/appuser/.bashrc && \
  echo "export PATH=\"${PNPM_HOME}:${PATH}\"" >> /home/appuser/.bashrc

WORKDIR /app

COPY --chown=appuser:appgroup requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appgroup . .

RUN echo "Verifying installations..." && \
  bash -i -c "python --version" && \
  bash -i -c ". \"${NVM_DIR}/nvm.sh\" && node --version" && \
  bash -i -c ". \"${NVM_DIR}/nvm.sh\" && npm --version" && \
  bash -i -c ". \"${NVM_DIR}/nvm.sh\" && pnpm --version" && \
  bash -i -c ". \"${NVM_DIR}/nvm.sh\" && astro --version"

CMD ["python3", "-m", "src_py.generator.main"]
