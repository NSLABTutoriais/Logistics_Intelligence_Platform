FROM python:3.13.16-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
COPY requirements-runtime.txt ./
RUN python -m pip install -r requirements-runtime.txt && python -m pip check
COPY src/inferencia.py src/inferencia.py
COPY src/api/__init__.py src/api/__init__.py
COPY src/api/main.py src/api/main.py
RUN mkdir -p /app/models/random_forest_d
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=5s --start-period=60s --retries=3 CMD python -c "import urllib.request,json; assert json.load(urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3))['model_loaded']"
CMD ["python", "-m", "uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
