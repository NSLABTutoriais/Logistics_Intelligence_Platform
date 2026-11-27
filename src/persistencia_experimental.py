"""Módulo auxiliar do Random Forest D — NSLAB Logistics Intelligence Platform.

Objetivo: reconstruir dependências de células sem depender do kernel anterior.
Este arquivo não executa treinamento. A função inicializar devolve um dicionário
com os objetos necessários ao notebook. A persistência dos resultados de cada
etapa continua sob responsabilidade do código da própria etapa.

Conceitos Python:
- Um módulo .py pode ser importado por diferentes células e notebooks.
- BLOCOS é um dicionário de strings contendo código Python reutilizável.
- exec(codigo, ns) executa esse código no namespace (dicionário) fornecido.
  As funções definidas nesse namespace continuam referenciando esse dicionário.
  Execute somente os blocos internos confiáveis; exec não é um sandbox.
- globals().update(ns), no notebook, incorpora as referências ao namespace
  global da célula. Pode substituir nomes existentes e não limpa nomes antigos.
- A inicialização seletiva evita exigir configuração experimental antes de sua
  criação, mas o bloco contrato ainda é obrigatório em todas as chamadas.

Revisão exclusivamente documental: lógica e strings executáveis preservadas.
"""
from pathlib import Path
import json

# Cada entrada abaixo é uma string de código, não uma execução imediata.
# As strings são mantidas exatamente como na versão funcional anterior.
BLOCOS = {
    # BLOCO: CONTRATO
    # Localiza a raiz percorrendo Path.cwd() e seus ancestrais. next() retorna a primeira
    # correspondência ou None. Os asserts interrompem a execução quando os pré-requisitos não
    # são atendidos. hashlib.sha256 calcula a identidade binária da Silver em blocos de 8 MiB,
    # sem carregar o arquivo inteiro. json.loads transforma texto JSON em dicionário;
    # read_parquet recupera os índices. groupby/size valida as contagens;
    # sort_values(kind='stable') restaura a ordem contratada. A função indices usa
    # np.array_equal para conferir a sequência e pd.Index para preservar os identificadores
    # originais. Este bloco é obrigatório, inclusive quando a chamada não solicita dados ou
    # tracking.
    'contrato': (
        'from pathlib import Path\n'
        'import sys\n'
        'import importlib.metadata as im\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 2. IDENTIFICACAO DA RAIZ DO REPOSITORIO\n'
        '# ------------------------------------------------------------\n'
        '# Localizar a raiz Git a partir do diretorio corrente, sem depender\n'
        '# de o kernel iniciar especificamente na raiz ou em notebooks/.\n'
        'root = next((p for p in (Path.cwd().resolve(), *Path.cwd().resolve().parents)\n'
        '             if (p / ".git").exists() and (p / "requirements.txt").is_file()), None)\n'
        'assert root is not None, "Raiz Git do projeto nao localizada."\n'
        '\n'
        '\n'
        'import hashlib, json\n'
        'import pandas as pd\n'
        'import numpy as np\n'
        '\n'
        'def sha(path):\n'
        '    h = hashlib.sha256()\n'
        "    with path.open('rb') as f:\n"
        "        for bloco in iter(lambda: f.read(8*1024*1024), b''):\n"
        '            h.update(bloco)\n'
        '    return h.hexdigest()\n'
        '\n'
        "mlflow_db = root / 'mlruns/mlflow.db'\n"
        'assert mlflow_db.is_file()\n'
        "BASE = root / 'data/ml_results/comparacao_final'\n"
        "ARQUIVO_CONTRATO_RF = BASE / 'compartilhado/contrato_dados.json'\n"
        "ARQUIVO_SPLITS_RF = BASE / 'compartilhado/indices_particoes.parquet'\n"
        "contrato = json.loads(ARQUIVO_CONTRATO_RF.read_text(encoding='utf-8'))\n"
        "silver = root / contrato['arquivo_silver']\n"
        "assert sha(silver) == contrato['silver_sha256']\n"
        "assert contrato['elegibilidade'] == 'accept_time <= time_window_end'\n"
        "assert contrato['alvo'] == 'coleta_apos_limite' and contrato['teste_reservado'] is True\n"
        "assert contrato['quantidades'] == {'treino':996936,'validacao':213629,'teste':213630}\n"
        'particoes = pd.read_parquet(ARQUIVO_SPLITS_RF)\n'
        'assert particoes.indice_silver.is_unique\n'
        "assert particoes.groupby('particao').size().to_dict() == contrato['quantidades']\n"
        'def indices(nome):\n'
        "    p = particoes.loc[particoes.particao == nome].sort_values('ordem',kind='stable')\n"
        '    assert np.array_equal(p.ordem.to_numpy(),np.arange(len(p)))\n'
        '    return pd.Index(p.indice_silver.to_numpy())\n'
        "idx_tr, idx_va, idx_teste = (indices(k) for k in ('treino','validacao','teste'))\n"
        '\n'
    ),

    # BLOCO: DADOS
    # Recupera as onze features na ordem do contrato. dict.fromkeys remove duplicações
    # preservando ordem; read_parquet(columns=...) limita as colunas lidas, mas lê a população
    # inteira dessas colunas. A elegibilidade é conferida pelos timestamps. reconstruir usa
    # loc para selecionar os índices contratados, copy para evitar alterações no DataFrame
    # original, dt.hour para derivar horas e astype(int) para converter o alvo. Os asserts
    # conferem alinhamento, ausência de nulos e classes. conjunto seleciona treino, validação
    # ou ambos; o teste não é avaliado. del libera referências aos objetos intermediários, sem
    # garantir devolução imediata da memória ao sistema.
    'dados': (
        '# Features e fontes temporais conforme notebook 07.\n'
        "features_d = contrato['features_ordenadas']\n"
        "assert features_d == ['region_id','aoi_type','lng','lat','janela_min','aceite_ate_inicio_janela_min','aceite_ate_fim_janela_min','hora_aceite','hora_inicio_janela','hora_fim_janela','courier_id']\n"
        "derivadas = {'hora_aceite':'accept_time','hora_inicio_janela':'time_window_start','hora_fim_janela':'time_window_end'}\n"
        "cols = list(dict.fromkeys([f for f in features_d if f not in derivadas] + list(derivadas.values()) + [contrato['alvo']]))\n"
        'df = pd.read_parquet(silver, columns=cols)\n'
        'assert df.index.is_unique\n'
        '# Conferir elegibilidade usando apenas os timestamps, sem avaliar o teste.\n'
        'elegiveis = df.index[df.accept_time <= df.time_window_end]\n'
        "assert len(elegiveis) == contrato['populacao_elegivel']\n"
        'assert set(elegiveis) == set(particoes.indice_silver)\n'
        'def reconstruir(idx):\n'
        '    dados = df.loc[idx].copy()\n'
        '    for nome, origem in derivadas.items():\n'
        '        dados[nome] = dados[origem].dt.hour\n'
        '    X = dados[features_d].copy()\n'
        "    y = dados[contrato['alvo']].astype(int)\n"
        '    assert X.index.equals(y.index) and X.index.equals(idx)\n'
        '    assert not X.isna().any().any() and set(y.unique()) == {0,1}\n'
        '    return X,y\n'
        "if conjunto in ('treino','ambos'):\n"
        '    X_tr,y_tr = reconstruir(idx_tr)\n'
        "if conjunto in ('validacao','ambos'):\n"
        '    X_va,y_va = reconstruir(idx_va)\n'
        'del df, elegiveis\n'
    ),

    # BLOCO: PIPELINE
    # Separa as três categorias das demais features. ColumnTransformer aplica OneHotEncoder às
    # categorias e StandardScaler às numéricas; handle_unknown='ignore' permite categorias
    # inéditas. sparse_threshold=1.0 favorece saída esparsa, sem garanti-la em todos os casos.
    # clone cria um estimador não ajustado com os mesmos parâmetros. Pipeline reúne pré-
    # processamento e RandomForestClassifier para ajuste conjunto dentro dos folds. n_jobs=4
    # limita o paralelismo do classificador; random_state=42 controla a aleatoriedade. Nenhum
    # fit é chamado.
    'pipeline': (
        '# ============================================================\n'
        '# LOGISTICS-05 — ETAPA 2.5.7.3\n'
        '# Reconstrucao dos pipelines de referencia — cenario D\n'
        '# Objetivo: definir preprocessamento e classificadores sem fit.\n'
        '# Nenhum treinamento sera executado.\n'
        '# ============================================================\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 1. BIBLIOTECAS DE PREPROCESSAMENTO E MODELOS\n'
        '# ------------------------------------------------------------\n'
        'from sklearn.base import clone\n'
        'from sklearn.compose import ColumnTransformer\n'
        'from sklearn.preprocessing import OneHotEncoder, StandardScaler\n'
        'from sklearn.pipeline import Pipeline\n'
        'from sklearn.ensemble import RandomForestClassifier\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 2. SEPARACAO ENTRE FEATURES CATEGORICAS E NUMERICAS\n'
        '# ------------------------------------------------------------\n'
        'categoricas = ["region_id", "aoi_type", "courier_id"]\n'
        'numericas = [coluna for coluna in features_d if coluna not in categoricas]\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 3. PREPROCESSAMENTO DENTRO DO PIPELINE\n'
        '# ------------------------------------------------------------\n'
        'pre = ColumnTransformer(\n'
        '    transformers=[\n'
        '        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=True), categoricas),\n'
        '        ("num", StandardScaler(), numericas),\n'
        '    ],\n'
        '    sparse_threshold=1.0,\n'
        ')\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 4. RANDOM FOREST D — CONFIGURACAO DE REFERENCIA\n'
        '# ------------------------------------------------------------\n'
        'rf = Pipeline(steps=[\n'
        '    ("preprocessamento", clone(pre)),\n'
        '    ("classificador", RandomForestClassifier(\n'
        '        n_estimators=100,\n'
        '        max_depth=12,\n'
        '        min_samples_leaf=20,\n'
        '        max_features="sqrt",\n'
        '        class_weight=None,\n'
        '        n_jobs=4,\n'
        '        random_state=42,\n'
        '    )),\n'
        '])\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '\n'
        'assert not hasattr(rf.named_steps["preprocessamento"], "transformers_")\n'
    ),

    # BLOCO: BUSCA
    # Define cinco dimensões de hiperparâmetros e 192 combinações possíveis. StratifiedKFold
    # preserva aproximadamente a proporção das classes nos três folds; shuffle e seed fixam a
    # divisão. RandomizedSearchCV recebe um clone do pipeline, 12 candidatos,
    # average_precision e refit=True. n_jobs=1 evita paralelismo externo da busca;
    # pre_dispatch=1 limita tarefas despachadas. ParameterSampler reproduz os candidatos e
    # prod multiplica os tamanhos das listas. A construção da busca não executa treinamento.
    'busca': (
        '# ============================================================\n'
        '# LOGISTICS-05 — ETAPA 2.5.7.4\n'
        '# Espacos de busca e validacao estatica do RandomizedSearchCV\n'
        '# Objetivo: preparar 12 configuracoes x 3 folds por modelo.\n'
        '# Nenhum treinamento sera executado.\n'
        '# ============================================================\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 1. BIBLIOTECAS PARA BUSCA E AMOSTRAGEM DE PARAMETROS\n'
        '# ------------------------------------------------------------\n'
        'from math import prod\n'
        'from sklearn.model_selection import (\n'
        '    RandomizedSearchCV,\n'
        '    StratifiedKFold,\n'
        '    ParameterSampler,\n'
        ')\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 2. ESPACO DE BUSCA — RANDOM FOREST D\n'
        '# ------------------------------------------------------------\n'
        'espaco_rf = {\n'
        '    "classificador__n_estimators": [100, 200, 300],\n'
        '    "classificador__max_depth": [8, 12, 20, None],\n'
        '    "classificador__min_samples_leaf": [5, 10, 20, 40],\n'
        '    "classificador__min_samples_split": [2, 10],\n'
        '    "classificador__max_features": ["sqrt", 0.5],\n'
        '}\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 4. METRICA E VALIDACAO CRUZADA ESTRATIFICADA\n'
        '# ------------------------------------------------------------\n'
        'cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)\n'
        'scoring = "average_precision"\n'
        '\n'
        '# ------------------------------------------------------------\n'
        '# 5. FUNCAO REUTILIZAVEL DE PREPARACAO DA BUSCA\n'
        '# ------------------------------------------------------------\n'
        'def preparar_busca(pipeline, espaco):\n'
        '    """Monta a busca, mas nao chama fit nem treina modelos."""\n'
        '    assert set(espaco).issubset(pipeline.get_params(deep=True))\n'
        '\n'
        '    return RandomizedSearchCV(\n'
        '        estimator=clone(pipeline),\n'
        '        param_distributions=espaco,\n'
        '        n_iter=12,\n'
        '        scoring=scoring,\n'
        '        cv=cv,\n'
        '        refit=True,\n'
        '        random_state=42,\n'
        '        n_jobs=1,\n'
        '        pre_dispatch=1,\n'
        '        error_score="raise",\n'
        '        return_train_score=False,\n'
        '        verbose=2,\n'
        '    )\n'
        '\n'
        'busca_rf = preparar_busca(rf, espaco_rf)\n'
        '\n'
        'sorteados = list(ParameterSampler(espaco_rf,n_iter=12,random_state=42))\n'
        'assert len(sorteados)==len({str(sorted(v.items())) for v in sorteados})==12\n'
        'assert prod(map(len,espaco_rf.values()))==192\n'
    ),

    # BLOCO: TRACKING
    # Configura o URI SQLite e recupera o experimento ativo com MlflowClient.
    # mkdir(exist_ok=True) cria a pasta se necessário. salvar_json serializa o dicionário em
    # arquivo temporário, flush e fsync solicitam gravação antes de os.replace substituir o
    # destino. salvar_parquet também usa substituição de arquivo temporário, mas não chama
    # fsync. ler_estado lê o checkpoint; atualizar mescla campos com dict.update e persiste o
    # resultado. sha calcula SHA-256 por blocos. A inicialização do tracking não chama fit,
    # mas pode criar a pasta e alterar a configuração ativa do MLflow no processo.
    'tracking': (
        'import os, json, hashlib, time, shutil, sys, subprocess\n'
        'import numpy as np\n'
        'import mlflow, mlflow.sklearn, cloudpickle\n'
        'from mlflow.tracking import MlflowClient\n'
        'from pathlib import Path\n'
        '\n'
        'BASE = root / "data/ml_results/comparacao_final"\n'
        'PASTA = BASE / "rf_d_reproducibilidade"\n'
        'PASTA.mkdir(parents=True, exist_ok=True)\n'
        'ESTADO = PASTA / "estado_experimento.json"\n'
        'NOME = "NSLAB_Logistics_Shanghai_Optimized_Models_Final"\n'
        'TRACKING = f"sqlite:///{mlflow_db.as_posix()}"\n'
        'mlflow.set_tracking_uri(TRACKING)\n'
        'client = MlflowClient()\n'
        'exp = client.get_experiment_by_name(NOME)\n'
        'assert exp is not None and exp.lifecycle_stage == "active", "Experimento oficial ausente ou inativo"\n'
        'eid = exp.experiment_id\n'
        'mlflow.set_experiment(experiment_id=eid)\n'
        '\n'
        'def salvar_json(path, obj):\n'
        '    tmp = path.with_suffix(path.suffix + ".tmp")\n'
        '    with tmp.open("w", encoding="utf-8") as f:\n'
        '        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)\n'
        '        f.flush(); os.fsync(f.fileno())\n'
        '    os.replace(tmp, path)\n'
        '\n'
        'def salvar_parquet(path, tabela):\n'
        '    tmp = path.with_suffix(path.suffix + ".tmp")\n'
        '    tabela.to_parquet(tmp, index=False)\n'
        '    os.replace(tmp, path)\n'
        '\n'
        'def ler_estado():\n'
        '    return json.loads(ESTADO.read_text(encoding="utf-8"))\n'
        '\n'
        'def atualizar(status, **campos):\n'
        '    estado = ler_estado()\n'
        '    estado.update(campos, status=status)\n'
        '    salvar_json(ESTADO, estado)\n'
        '    return estado\n'
        '\n'
        'def sha(path):\n'
        '    h = hashlib.sha256()\n'
        '    with path.open("rb") as f:\n'
        '        for bloco in iter(lambda: f.read(8*1024*1024), b""):\n'
        '            h.update(bloco)\n'
        '    return h.hexdigest()\n'
        '\n'
    ),

    # BLOCO: CONFIG
    # Constrói o contrato experimental com parâmetros, candidatos, versões de bibliotecas e
    # hashes. Se a configuração já existe, exige igualdade; caso contrário, grava o JSON. Cria
    # checkpoint PREPARADO somente quando ausente. Este bloco está armazenado no dicionário,
    # mas inicializar() não o executa: a etapa 2.7 do notebook realiza a criação;
    # configuracao=True apenas lê e valida a configuração existente.
    'config': (
        'import importlib.metadata as im\n'
        '# Teste sintético RF já concluído no histórico; não repetir fit técnico.\n'
        'config = {"modelo":"RandomForest_D", "experiment_id":eid, "n_iter":12, "folds":3, "seed":42, "scoring":"average_precision", "espaco":espaco_rf, "candidatos":list(ParameterSampler(espaco_rf,n_iter=12,random_state=42)), "contrato_sha256":sha(ARQUIVO_CONTRATO_RF), "particoes_sha256":sha(ARQUIVO_SPLITS_RF), "versoes":{p:im.version(p) for p in ["pandas","pyarrow","scikit-learn","mlflow","cloudpickle"]}}\n'
        'config_path = PASTA / "configuracao_experimento.json"\n'
        'if config_path.exists():\n'
        '    assert json.loads(config_path.read_text(encoding="utf-8")) == config\n'
        'else:\n'
        '    salvar_json(config_path, config)\n'
        'if not ESTADO.exists():\n'
        '    salvar_json(ESTADO, {"versao":2,"modelo":"RandomForest_D","experiment_id":eid,"run_id_ativo":None,"model_id":None,"model_uri":None,"status":"PREPARADO","ultima_etapa_concluida":"PRE_VALIDACAO"})\n'
        'assert ler_estado()["experiment_id"] == eid\n'
        'print(ler_estado())'
    ),

}

def inicializar(*, dados=None, pipeline=False, busca=False, tracking=False, configuracao=False):
    """Reconstrói dependências e retorna um namespace novo (dict).

    O asterisco exige argumentos nomeados, evitando confusão entre flags.
    dados: None, 'treino', 'validacao' ou 'ambos'.
    pipeline: constrói o pipeline não ajustado.
    busca: constrói também o pipeline e a busca, sem chamar fit.
    tracking: conecta ao experimento MLflow existente.
    configuracao: implica tracking e lê o JSON já criado na etapa 2.7.
    Não cria a configuração experimental nem treina o modelo.
    """
    # Dicionário novo a cada chamada; conjunto orienta o bloco dados.
    ns = {"__name__": __name__, "conjunto": dados}
    # Dependências obrigatórias: caminhos, contrato, hashes e partições.
    exec(BLOCOS["contrato"], ns)
    ns["features_d"] = ns["contrato"]["features_ordenadas"]
    # Somente reconstruir matrizes quando solicitadas.
    if dados:
        exec(BLOCOS["dados"], ns)
    # A busca depende do pipeline; or expressa essa dependência.
    if pipeline or busca:
        exec(BLOCOS["pipeline"], ns)
    # Preparação da busca, sem treinamento.
    if busca:
        exec(BLOCOS["busca"], ns)
    # Ler configuração requer o contexto do experimento.
    if tracking or configuracao:
        exec(BLOCOS["tracking"], ns)
    # Recuperar JSON existente e conferir identidade do experimento e dados.
    if configuracao:
        ns["config_path"] = ns["PASTA"] / "configuracao_experimento.json"
        ns["config"] = json.loads(ns["config_path"].read_text(encoding="utf-8"))
        assert ns["config"]["experiment_id"] == ns["eid"]
        assert ns["config"]["contrato_sha256"] == ns["sha"](ns["ARQUIVO_CONTRATO_RF"])
        assert ns["config"]["particoes_sha256"] == ns["sha"](ns["ARQUIVO_SPLITS_RF"])
    # Devolver referências aos objetos construídos para uso no notebook.
    return ns
