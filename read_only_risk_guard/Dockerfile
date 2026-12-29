# Crypto Blacklight — Clean Non-Custodial Read-Only Risk Guard Container
# Zero third-party packages, non-root execution, read-only root filesystem ready.
FROM python:3.12-alpine

RUN adduser -D -u 10001 blacklight
WORKDIR /app
COPY risk_guard.py /app/risk_guard.py

USER blacklight
ENTRYPOINT ["python3", "/app/risk_guard.py"]
CMD ["--self-test"]
