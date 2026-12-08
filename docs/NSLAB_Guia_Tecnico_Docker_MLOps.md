# NSLAB — Docker e MLOps

## Guia operacional do serviço de inferência

Projeto: NSLAB Logistics Intelligence Platform

Notebook: 12_docker_mlops_shanghai.ipynb

Escopo: infraestrutura local containerizada.

---

## 1. Objetivo e escopo

Disponibilizar o modelo Random Forest D
por meio de uma API REST executada em Docker.

O modelo permanece armazenado externamente
à imagem e ao container.

Não existe retreinamento durante a inicialização.

O serviço é destinado ao ambiente local
de desenvolvimento e validação.

---

## 2. Arquitetura operacional

```text
CLIENTE HTTP
     |
     v
127.0.0.1:8000
     |
     v
DOCKER CONTAINER
     |
     v
UVICORN / FASTAPI
     |
     v
INFERENCE SERVICE
     |
     v
RANDOM FOREST D
     ^
     |
BIND MOUNT READ-ONLY
     |
MODELO MLFLOW LOCAL
```

O GitHub armazena código, configurações,
notebooks, testes e documentação.

O modelo e os dados permanecem externos
ao versionamento Git.

---

## 3. Pré-requisitos

- Windows com WSL2 e Docker Desktop.
- Docker Engine em execução.
- Ambiente de containers Linux.
- Repositório local disponível.
- Modelo MLflow previamente disponibilizado.
- Porta 8000 disponível.
- Recursos computacionais suficientes.

O ambiente validado utilizou
Python 3.13.16 e containers Linux AMD64.

Comandos de diagnóstico:

```powershell
docker version
docker info
docker context show
```

O cliente Docker e o servidor Docker Engine
devem estar disponíveis.

---

## 4. Organização do repositório

```text
Logistics_Intelligence_Platform/
    Dockerfile
    .dockerignore
    requirements-runtime.txt
    requirements.txt
    src/
        inferencia.py
        api/
            __init__.py
            main.py
    models/
        random_forest_d/
    tests/
        inference_fixture.json
    notebooks/
        11_preparacao_infraestrutura_docker.ipynb
        12_docker_mlops_shanghai.ipynb
    docs/
        NSLAB_Guia_Tecnico_Docker_MLOps.md
```

O diretório do modelo é local.

A obtenção do repositório Git
não disponibiliza automaticamente
o artefato binário do modelo.

---

## 5. Disponibilização do modelo

Algoritmo: Random Forest D.

Model ID:

`m-4272a4f20ffa4b8c86d7acfc423f0ec2`

Run ID:

`726bc94eb0704c3296a920a2c717df8e`

Diretório esperado:

`models/random_forest_d`

O artefato deve ser disponibilizado
por um mecanismo autorizado de transferência
ou recuperação do armazenamento MLflow.

A estrutura nativa do modelo
deve ser preservada.

Não substituir o modelo
por outro artefato sem validação.

Arquivos esperados:

- `MLmodel`
- `conda.yaml`
- `inference_contract.json`
- `metadata.json`
- `model.pkl`
- `python_env.yaml`
- `requirements.txt`
- `validation_metadata.json`


A integridade deve ser conferida
utilizando os hashes do apêndice.

---

## 6. Dependências operacionais

Imagem base utilizada:

`python:3.13.16-slim`

Dependências diretas registradas:

```text
mlflow==3.18.0
cloudpickle==3.1.2
numpy==2.5.4
pandas==2.3.3
psutil==7.2.2
scikit-learn==1.9.1
scipy==1.18.1
fastapi==0.165.0
pydantic==2.14.4
uvicorn==0.54.0
```

O arquivo requirements-runtime.txt
define as dependências diretas
necessárias ao ambiente operacional.

O inventário completo do ambiente validado
está disponível no apêndice.

O inventário não constitui,
isoladamente, um lockfile completo.

---

## 7. Construção da imagem Docker

Executar na raiz do repositório.

Revisar Dockerfile, .dockerignore
e requirements-runtime.txt antes do build.

```powershell
docker build --progress=plain -t nslab-logistics-api:logistics09-v1 .
```

Inspecionar a imagem construída:

```powershell
docker image inspect nslab-logistics-api:logistics09-v1
```

Recuperar o identificador:

```powershell
docker image inspect --format '{{.Id}}' nslab-logistics-api:logistics09-v1
```

Image ID observado na execução de referência:

`sha256:4e248cb0b39705c25d6e9050908bacd8eb1c3d8c8e641f2bbdcefe3cbf09c2de`

Uma nova construção pode produzir
um Image ID diferente.

A reconstrução bit a bit da imagem
não foi validada neste projeto.

---

## 8. Criação e execução do container

Confirmar previamente:

- Disponibilidade da imagem.
- Disponibilidade do modelo.
- Ausência de conflito de nomes.
- Disponibilidade da porta.
- Autorização para execução.

Exemplo PowerShell:

```powershell
$imageId = docker image inspect --format '{{.Id}}' nslab-logistics-api:logistics09-v1

if ($LASTEXITCODE -ne 0 -or -not $imageId) {
    throw "Imagem Docker indisponível."
}

$modelPath = (Resolve-Path ".\models\random_forest_d").Path

docker run -d `
    --name nslab-logistics-api `
    -p 127.0.0.1:8000:8000 `
    --mount "type=bind,source=$modelPath,target=/app/models/random_forest_d,readonly" `
    $imageId
```

Para reproduzir especificamente
a instância validada,
confirmar que a imagem selecionada
corresponde ao Image ID de referência.

A publicação de porta está restrita
ao endereço loopback do host.

O modelo é montado somente para leitura.

Não utilizar comandos de limpeza global
para resolver conflitos operacionais.

---

## 9. Endpoints da API REST

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | /health | Disponibilidade e modelo carregado |
| GET | /model/info | Identidade experimental |
| POST | /predict | Inferência |
| GET | /openapi.json | Contrato OpenAPI |
| GET | /docs | Interface Swagger |

Endereço local:

http://127.0.0.1:8000

Swagger:

http://127.0.0.1:8000/docs

---

## 10. Validação funcional

### 10.1. Disponibilidade

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/health"
```

Resultado esperado:

```json
{
    "status": "ok",
    "model_loaded": true
}
```

### 10.2. Identidade do modelo

```powershell
Invoke-RestMethod "http://127.0.0.1:8000/model/info"
```

Confirmar Model ID e Run ID.

### 10.3. Inferência

Utilizar a fixture versionada:

`tests/inference_fixture.json`

```powershell
$fixture = Get-Content ".\tests\inference_fixture.json" -Raw |
    ConvertFrom-Json

$payload = $fixture.case |
    ConvertTo-Json -Depth 20

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/predict" `
    -Method Post `
    -ContentType "application/json" `
    -Body $payload
```

Score observado para a fixture validada:

`0.0026666666666666666`

O score não representa necessariamente
uma probabilidade calibrada.

### 10.4. Elegibilidade

Uma observação aceita após
o limite da janela operacional
deve ser identificada como não elegível.

Resultado esperado:

- eligible: false
- risk_score: null
- reason: accept_after_window

### 10.5. Testes negativos

A suíte funcional do Notebook 12
verificou entradas inválidas
e respostas HTTP 422.

Consultar o notebook
para os cenários específicos.

---

## 11. Healthchecks e diagnóstico

Consultar os containers:

```powershell
docker container ls -a
```

Consultar os logs:

```powershell
docker logs --timestamps --tail 30 nslab-logistics-api
```

Consultar a configuração:

```powershell
docker inspect nslab-logistics-api
```

Consultar o estado do healthcheck:

```powershell
docker inspect --format '{{json .State.Health}}' nslab-logistics-api
```

Distinguir:

- Running: processo do container em execução.
- Readiness: aplicação disponível para requisições.
- Healthy: healthcheck Docker aprovado.

O registro histórico da Etapa 6
corresponde ao container original.

A Etapa 7.1 confirmou a readiness
da nova instância,
mas não consultou explicitamente
seu estado healthy.

---

## 12. Integridade dos artefatos

A integridade foi verificada
utilizando SHA-256.

Exemplo de verificação PowerShell:

```powershell
Get-ChildItem ".\models\random_forest_d" -File -Recurse |
    Get-FileHash -Algorithm SHA256
```

Comparar os resultados
com os hashes de referência do apêndice.

Arquivos do modelo verificados: 8.

Arquivos de código e configuração verificados:
6.

Os hashes do código foram registrados
após o build.

Não constituem comprovação retrospectiva
independente de todos os insumos da imagem.

---

## 13. Rastreabilidade

| Identificador | Referência |
|---|---|
| Baseline commit | `23e6586d2257b943bb075770699b31feb82367e2` |
| Model ID | `m-4272a4f20ffa4b8c86d7acfc423f0ec2` |
| Run ID | `726bc94eb0704c3296a920a2c717df8e` |
| Image ID | `sha256:4e248cb0b39705c25d6e9050908bacd8eb1c3d8c8e641f2bbdcefe3cbf09c2de` |
| Image Tag | `nslab-logistics-api:logistics09-v1` |
| Container original | `0c96659ddfa5361e0b0dcb52a94b3c493327509bf5dd6d966a1f53a89c800046` |
| Container recriado | `cfc1dd7e312b226dd326b094803beb371af1cf3ae4c22ae786fff152ecc31848` |

O baseline commit identifica
o estado Git anterior ao build.

O commit definitivo será registrado
no checkpoint da Etapa 8.

O container original foi removido.

O container recriado foi preservado
ao final da Etapa 7.1.

Essas informações são evidências históricas,
não uma consulta em tempo real.

---

## 14. Recriação controlada

Fluxo operacional:

```text
IDENTIFICAR CONTAINER
          |
          v
CONFIRMAR IMAGEM E MODELO
          |
          v
AUTORIZAR INTERVENÇÃO
          |
          v
DOCKER STOP
          |
          v
DOCKER RM
          |
          v
CONFIRMAR REMOÇÃO
          |
          v
RECRIAR COM A MESMA CONFIGURAÇÃO
          |
          v
READINESS
          |
          v
TESTES DE REGRESSÃO
          |
          v
INTEGRIDADE
```

Antes da intervenção,
confirmar o Container ID exato
e a disponibilidade da imagem.

A remoção deve ser restrita
à instância autorizada.

Não remover a imagem
ou o diretório externo do modelo.

A recriação deve utilizar
os argumentos aprovados da Seção 8.

Resultados observados:

| Indicador | Resultado |
|---|---|
| Nova identidade operacional | Confirmada |
| Equivalência funcional | Aprovada |
| Integridade do modelo | Aprovada |
| Integridade do código | Aprovada |
| Inicialização original | 11.8327 s |
| Inicialização recriada | 6.9582 s |
| Intervenção até validação inicial | 12.8534 s |

O tempo de intervenção
não corresponde ao downtime exato.

---

## 15. Encerramento da aplicação

Consultar a identidade da instância:

```powershell
docker inspect --format '{{.Id}}' nslab-logistics-api
```

Após confirmação e autorização,
encerrar utilizando o Container ID exato.

```powershell
docker stop <CONTAINER_ID_CONFIRMADO>
```

A expressão entre sinais de menor e maior
é um marcador que deve ser substituído
pelo identificador real antes da execução.

A remoção, quando autorizada,
deverá utilizar:

```powershell
docker rm <CONTAINER_ID_CONFIRMADO>
```

Não executar os comandos acima
automaticamente durante a leitura do guia.

A imagem e o modelo externo
deverão permanecer preservados.

---

## 16. Limitações e segurança

- Infraestrutura exclusivamente local.
- API publicada no loopback.
- Sem autenticação de produção implementada.
- Sem TLS de produção implementado.
- Sem testes de carga ou concorrência.
- Sem avaliação de calibração do score.
- Sem monitoramento preditivo contínuo.
- Sem garantia de disponibilidade ou SLA.
- Sem recuperação automática.
- Sem validação de portabilidade entre máquinas.
- Sem reconstrução bit a bit da imagem.
- Dependências transitivas inventariadas,
  mas não integralmente travadas.
- Métricas de memória nativa e Docker
  não diretamente comparáveis.
- Tempos de inicialização descritivos.
- Modelo e dados não publicados no GitHub.

A equivalência funcional está restrita
aos cenários avaliados.

---

## 17. Apêndice — Evidências operacionais

As evidências abaixo foram recuperadas
das estruturas produzidas pelo Notebook 12.

Não foram realizadas novas medições
durante a geração deste documento.

```json
{
    "project": "NSLAB Logistics Intelligence Platform",
    "notebook": "12_docker_mlops_shanghai.ipynb",
    "scope": "local_containerized_inference",
    "baseline_commit": "23e6586d2257b943bb075770699b31feb82367e2",
    "final_commit": "pending_git_checkpoint",
    "model": {
        "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
        "run_id": "726bc94eb0704c3296a920a2c717df8e",
        "algorithm": "Random Forest D",
        "score_calibration": "not_evaluated",
        "relative_path": "models/random_forest_d"
    },
    "image": {
        "base_image": "python:3.13.16-slim",
        "image_id": "sha256:4e248cb0b39705c25d6e9050908bacd8eb1c3d8c8e641f2bbdcefe3cbf09c2de",
        "image_tag": "nslab-logistics-api:logistics09-v1"
    },
    "trace_original": {
        "baseline_commit": "23e6586d2257b943bb075770699b31feb82367e2",
        "image_id": "sha256:4e248cb0b39705c25d6e9050908bacd8eb1c3d8c8e641f2bbdcefe3cbf09c2de",
        "image_tag": "nslab-logistics-api:logistics09-v1",
        "container_id": "0c96659ddfa5361e0b0dcb52a94b3c493327509bf5dd6d966a1f53a89c800046",
        "container_name": "nslab-logistics-api",
        "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
        "run_id": "726bc94eb0704c3296a920a2c717df8e",
        "mount_target": "/app/models/random_forest_d",
        "mount_type": "bind",
        "mount_readonly": true,
        "port": 8000,
        "health_status_observed": "healthy",
        "health_failing_streak": 0,
        "recorded_at_utc": "2026-12-07T21:11:36.219870+00:00",
        "status_context": "Registro histórico do container original, posteriormente removido na Etapa 7.1."
    },
    "recreation": {
        "original_container_id": "0c96659ddfa5361e0b0dcb52a94b3c493327509bf5dd6d966a1f53a89c800046",
        "new_container_id": "cfc1dd7e312b226dd326b094803beb371af1cf3ae4c22ae786fff152ecc31848",
        "container_name": "nslab-logistics-api",
        "image_id": "sha256:4e248cb0b39705c25d6e9050908bacd8eb1c3d8c8e641f2bbdcefe3cbf09c2de",
        "image_tag": "nslab-logistics-api:logistics09-v1",
        "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
        "run_id": "726bc94eb0704c3296a920a2c717df8e",
        "original_container_removed": true,
        "new_container_created": true,
        "container_id_changed": true,
        "image_preserved": true,
        "port_bindings_preserved": true,
        "bind_mount_preserved": true,
        "mount_read_only": true,
        "readiness_confirmed": true,
        "functional_tests_passed": true,
        "native_equivalence": true,
        "original_container_equivalence": true,
        "native_score": 0.0026666666666666666,
        "original_container_score": 0.0026666666666666666,
        "recreated_container_score": 0.0026666666666666666,
        "native_score_difference": 0.0,
        "original_score_difference": 0.0,
        "absolute_tolerance": 1e-09,
        "model_integrity": true,
        "model_files_verified": 8,
        "source_integrity": true,
        "source_files_verified": 6,
        "original_startup_s": 11.83269609999843,
        "recreated_startup_s": 6.9581799999577925,
        "recreation_until_initial_validation_s": 12.853411299991421
    },
    "functional_results": {
        "native": {
            "health": {
                "status": "ok",
                "model_loaded": true
            },
            "info": {
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "run_id": "726bc94eb0704c3296a920a2c717df8e",
                "score_calibration": "not_evaluated"
            },
            "predict": {
                "eligible": true,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": 0.0026666666666666666,
                "reason": null
            },
            "ineligible": {
                "eligible": false,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": null,
                "reason": "accept_after_window"
            }
        },
        "docker_original": {
            "health": {
                "status": "ok",
                "model_loaded": true
            },
            "info": {
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "run_id": "726bc94eb0704c3296a920a2c717df8e",
                "score_calibration": "not_evaluated"
            },
            "predict": {
                "eligible": true,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": 0.0026666666666666666,
                "reason": null
            },
            "ineligible": {
                "eligible": false,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": null,
                "reason": "accept_after_window"
            }
        },
        "docker_recreated": {
            "health": {
                "status": "ok",
                "model_loaded": true
            },
            "info": {
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "run_id": "726bc94eb0704c3296a920a2c717df8e",
                "score_calibration": "not_evaluated"
            },
            "predict": {
                "eligible": true,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": 0.0026666666666666666,
                "reason": null
            },
            "ineligible": {
                "eligible": false,
                "model_id": "m-4272a4f20ffa4b8c86d7acfc423f0ec2",
                "risk_score": null,
                "reason": "accept_after_window"
            }
        }
    },
    "http_latency": {
        "native": {
            "n": 20,
            "mean_ms": 44.9320099898614,
            "median_ms": 38.98979997029528
        },
        "docker_original": {
            "n": 20,
            "mean_ms": 46.48775999667123,
            "median_ms": 46.51039995951578
        },
        "unit": "milliseconds",
        "recreated_container_measured": false
    },
    "startup": {
        "native_s": 16.70365939999465,
        "docker_original_s": 11.83269609999843,
        "docker_recreated_s": 6.9581799999577925,
        "intervention_until_initial_validation_s": 12.853411299991421
    },
    "resource_observations": {
        "native_memory": {
            "process_count": 2,
            "server_rss_mib": 387.3671875,
            "server_private_mib": 1057.51953125,
            "tree_rss_sum_mib": 391.5390625,
            "tree_private_sum_mib": 1058.31640625,
            "tree_cpu_total_s": 3.078125,
            "tree_threads": 33
        },
        "docker_original_stats": "CONTAINER ID   NAME                  CPU %     MEM USAGE / LIMIT     MEM %     NET I/O           BLOCK I/O       PIDS\n0c96659ddfa5   nslab-logistics-api   0.21%     531.7MiB / 7.612GiB   6.82%     30.6kB / 30.7kB   380MB / 4.1kB   25\n",
        "recreated_container_measured": false
    },
    "integrity": {
        "algorithm": "SHA-256",
        "model_hashes": {
            "conda.yaml": "0448ee77aecd35f4ed6bf9515d01b9b8fcd7bd31c37b63d983c60b3b31cd2a7c",
            "inference_contract.json": "ce1f8960b8a7f33162d730182a5b658871ab79da0894548158e6aec5290137e0",
            "metadata.json": "c005af844f2e66d2443965ad33ab486a24bb88be45756480e89dcf9737a36e5e",
            "MLmodel": "be2e643cd48c97a6625f8507515a1b70e30f1d207e499ceae23ea1caa070afee",
            "model.pkl": "51e579aa3b667aa09e0b55bdee99a0dfcd416fa4c74e6102e62b375c032c7cf7",
            "python_env.yaml": "6fc48f24435180b352296257b25645f58be630e9f3e92a5dd78bd42feed6a97c",
            "requirements.txt": "eed8908aaa3d4980c55055dfcd96ff559adf7d3514e001ff1987d66383f916b5",
            "validation_metadata.json": "e66d1d94ca25afb0df8b1af3308f3a024961e7205fadb65ecd8e1d00c665b695"
        },
        "source_hashes": {
            "src/inferencia.py": "6e74121f8b0281b5845c5d58cb2270eab22f810b7c7ba68051eec8cdc0536409",
            "src/api/main.py": "710d5735ce2adab31c3761b853b9ba21c007971e915bcd09d899d4947f12147a",
            "src/api/__init__.py": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            "Dockerfile": "de8f71a16011d7794a5ef05bd4653b2a678e030b2dc345b760a0fa374908ec73",
            ".dockerignore": "3ce9f1ac0af30e4cdafceea7d8d9a84cd65c2945fdb6277a7b55327cf9b24792",
            "requirements-runtime.txt": "279e3e9a19dbc761c40a6c7246302fb7cac556b03eb17fa3c27c617735b21d2d"
        },
        "source_reference_scope": "current_local_files_post_build"
    },
    "runtime_inventory": [
        "aiohappyeyeballs==2.7.1",
        "aiohttp==3.14.5",
        "aiosignal==1.4.0",
        "alembic==1.20.1",
        "annotated-doc==0.0.7",
        "annotated-types==0.8.0",
        "anyio==4.16.0",
        "attrs==26.1.0",
        "blinker==1.9.0",
        "cachetools==7.3.6",
        "certifi==2026.11.20",
        "cffi==2.1.1",
        "charset-normalizer==3.5.3",
        "click==8.5.1",
        "cloudpickle==3.1.2",
        "contourpy==1.4.0",
        "cryptography==50.0.2",
        "cycler==0.12.1",
        "databricks-sdk==0.173.0",
        "docker==7.2.0",
        "fastapi==0.165.0",
        "Flask==3.1.3",
        "flask-cors==6.0.5",
        "fonttools==4.69.1",
        "frozenlist==1.8.0",
        "gitdb==4.0.12",
        "GitPython==3.2.1",
        "google-auth==2.63.3",
        "graphene==3.4.3",
        "graphql-core==3.2.14",
        "graphql-relay==3.2.0",
        "gunicorn==26.2.0",
        "h11==0.16.0",
        "huey==3.5.4",
        "idna==3.21",
        "importlib_metadata==10.2.0",
        "itsdangerous==2.2.0",
        "Jinja2==3.1.6",
        "joblib==1.6.0",
        "kiwisolver==1.5.1",
        "lazy-importer==0.1.0",
        "Mako==1.4.3",
        "MarkupSafe==3.0.4",
        "matplotlib==3.11.2",
        "mlflow==3.18.0",
        "mlflow-skinny==3.18.0",
        "mlflow-tracing==3.18.0",
        "multidict==7.2.1",
        "narwhals==2.30.0",
        "numpy==2.5.4",
        "opentelemetry-api==1.46.1",
        "opentelemetry-proto==1.46.1",
        "opentelemetry-sdk==1.46.1",
        "opentelemetry-semantic-conventions==0.67b1",
        "packaging==26.4",
        "pandas==2.3.3",
        "pillow==13.0.0",
        "prettytable==3.19.0",
        "propcache==0.5.4",
        "protobuf==7.36.2",
        "psutil==7.2.2",
        "pyarrow==26.0.1",
        "pyasn1==0.6.5",
        "pyasn1_modules==0.4.2",
        "pycparser==3.12",
        "pydantic==2.14.4",
        "pydantic_core==2.50.5",
        "pyparsing==3.3.3",
        "python-dateutil==2.9.0.post0",
        "python-dotenv==1.2.4",
        "python-multipart==0.0.34",
        "pytz==2026.6",
        "PyYAML==6.0.4",
        "requests==2.34.2",
        "scikit-learn==1.9.1",
        "scipy==1.18.1",
        "six==1.17.0",
        "skops==0.16.0",
        "smmap==5.0.3",
        "SQLAlchemy==2.1.10",
        "sqlparse==0.6.1",
        "starlette==1.10.0",
        "threadpoolctl==3.8.0",
        "typing-inspection==0.4.5",
        "typing_extensions==4.16.0",
        "tzdata==2026.6",
        "urllib3==2.8.0",
        "uvicorn==0.54.0",
        "wcwidth==0.9.6",
        "Werkzeug==3.1.9",
        "yarl==1.25.1",
        "zipp==4.1.2"
    ],
    "absolute_tolerance": 1e-09,
    "recreation_approved": true
}
```
