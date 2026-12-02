# NSLAB — Guia técnico de inferência e API

Modelo local: m-4272a4f20ffa4b8c86d7acfc423f0ec2

Run: 726bc94eb0704c3296a920a2c717df8e

Inferência individual sob demanda, sem limiar; decisão do operador. Calibração não avaliada. RAG futuro poderá recuperar regras aprovadas.

## Execução local

Na raiz, com .venv ativa: `python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8000`. Swagger: http://127.0.0.1:8000/docs. Endpoints: /health, /model/info, /predict.

## Contrato

```json
{
  "features": [
    "region_id",
    "aoi_type",
    "lng",
    "lat",
    "janela_min",
    "aceite_ate_inicio_janela_min",
    "aceite_ate_fim_janela_min",
    "hora_aceite",
    "hora_inicio_janela",
    "hora_fim_janela",
    "courier_id"
  ],
  "input_fields": [
    "region_id",
    "aoi_type",
    "courier_id",
    "lng",
    "lat",
    "accept_time",
    "time_window_start",
    "time_window_end"
  ],
  "positive_class": 1,
  "score_calibration": "not_evaluated",
  "output_fields": [
    "eligible",
    "model_id",
    "risk_score",
    "reason"
  ],
  "eligibility_rule": "accept_time <= time_window_end",
  "category_types": {
    "region_id": "int",
    "aoi_type": "int",
    "courier_id": "int"
  },
  "hour_mode": "integer",
  "start_sign": 1,
  "end_sign": 1,
  "allow_zero_window": true,
  "timezone_policy": "local_naive",
  "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
  "run_id": "726bc94eb0704c3296a920a2c717df8e",
  "decision_rationale": "Inferência individual sob demanda; decisão do operador; sem limiar obrigatório. Aprovado em 02/12/2026. Regras e limiares operacionais poderão integrar futuramente a base de conhecimento do RAG.",
  "original_rules_reference": "01_aed_shanghai.ipynb; 02_etl_shanghai.ipynb; 03_ml_shanghai.ipynb; 06_otimizacao_rf_mlflow_shanghai.ipynb; LOGISTICS-07 — Planejamento aprovado."
}
```

## Caso sintético e resultado real

```json
{
  "entrada": {
    "region_id": 1,
    "aoi_type": 1,
    "courier_id": 100,
    "lng": 121.4737,
    "lat": 31.2304,
    "accept_time": "2026-12-02T08:30:00",
    "time_window_start": "2026-12-02T09:00:00",
    "time_window_end": "2026-12-02T11:00:00"
  },
  "saida": {
    "eligible": true,
    "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
    "risk_score": 0.0026666666666666666,
    "reason": null
  }
}
```

## Testes e tempos locais

```text
Carga e startup (s): 1.1699754999717698
[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0m[32m.[0mInferÃªncia mÃ©dia (s): 0.02587527499999851
[32m.[0m
[33m============================== warnings summary ===============================[0m
.venv\Lib\site-packages\fastapi\testclient.py:1
  c:\Users\nslab\Documents\labs\Logistics_Intelligence_Platform\.venv\Lib\site-packages\fastapi\testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
    from starlette.testclient import TestClient as TestClient  # noqa

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
[33m[32m12 passed[0m, [33m[1m1 warning[0m[33m in 4.09s[0m[0m

```

## Dependências

- mlflow: 3.18.0
- scikit-learn: 1.9.1
- fastapi: 0.165.0
- pydantic: 2.14.4
- uvicorn: 0.54.0
- pytest: 9.2.0
- httpx: 0.29.0

Modelo e dados históricos não são publicados no GitHub. Não houve retreinamento.
