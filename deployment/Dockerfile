FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1
ENV WORKDIR /app/

WORKDIR ${WORKDIR}

COPY Pipfile Pipfile.lock ${WORKDIR}

RUN pip3 install pipenv --no-cache-dir

RUN pipenv install --system --deploy --ignore-pipfile

COPY . $WORKDIR
RUN chmod +x /app/deployment/entrypoint.sh

ENTRYPOINT ["/app/deployment/entrypoint.sh"]
