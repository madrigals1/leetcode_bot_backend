FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV WORKDIR=/app/

WORKDIR ${WORKDIR}

RUN groupadd --system appgroup \
    && useradd --system --gid appgroup --no-create-home appuser

COPY Pipfile Pipfile.lock ${WORKDIR}

RUN pip3 install pipenv --no-cache-dir \
    && pipenv install --system --deploy --ignore-pipfile

COPY --chown=appuser:appgroup . ${WORKDIR}
RUN chmod +x /app/deployment/entrypoint.sh

USER appuser

ENTRYPOINT ["/app/deployment/entrypoint.sh"]
