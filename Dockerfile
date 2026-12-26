FROM eclipse-temurin:8-jdk-jammy AS jdk
FROM python:3.12-slim-bookworm
COPY --from=jdk /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk PATH=/opt/java/openjdk/bin:$PATH PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ZAKAT_DB=/data/zakat.sqlite3
WORKDIR /srv/mizan
COPY requirements.txt constraints.txt ./
RUN pip install --no-cache-dir -r requirements.txt && pip check
COPY engine/ engine/
COPY scripts/prepare.py scripts/prepare.py
RUN python scripts/prepare.py && rm -rf engine/build/archives
COPY ontology/zakat-integrated.owl ontology/
COPY baseline/ baseline/
COPY zakat/ zakat/
COPY web/dist/ web/dist/
COPY evaluation/fixtures/ evaluation/fixtures/
RUN useradd -r -u 10001 mizan && install -d -o mizan /data
USER mizan
VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --start-period=40s --interval=30s CMD python -c "import urllib.request as u;u.urlopen('http://localhost:8000/v1/health',timeout=6)"
CMD ["python","-m","uvicorn","zakat.api:APP","--host","0.0.0.0","--port","8000"]
