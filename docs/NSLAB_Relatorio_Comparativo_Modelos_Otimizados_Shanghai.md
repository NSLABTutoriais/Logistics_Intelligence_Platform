# NSLAB — Relatório comparativo dos modelos otimizados Shanghai
LOGISTICS-06 | Notebook 08 | 29/11/2026

## 1. Objetivo e decisão

Identificar antecipadamente coletas com risco de atraso na janela operacional do LaDe-P Shanghai. A seleção conjunta aprovou o Random Forest D, com AP de 0,368669, 44,11% superior ao XGBoost D. A avaliação definitiva permanece pendente.

## 2. Metodologia e rastreabilidade

Experimento NSLAB_Logistics_Shanghai_Optimized_Models_Final (ID 4), backend SQLite mlruns/mlflow.db. Run RF: 726bc94eb0704c3296a920a2c717df8e. Run XGB: d04a4f272a584b74bcf54a82666db0d7. Ambos FINISHED. Contrato e índices compartilhados conferidos por SHA-256; 11 variáveis originais, elegibilidade accept_time <= time_window_end, alvo coleta_apos_limite. Treino: 996.936; validação: 213.629; teste reservado: 213.630. RandomizedSearchCV: 12 candidatos, 3 folds, StratifiedKFold com shuffle e seed 42, AP como scoring. Cenário D: configuração favorece saída esparsa; tipo efetivo da matriz não auditado. Espaços específicos: RF 192 combinações, XGB 1.944; mesmo orçamento, cobertura distinta.

## 3. Desempenho preditivo

A validação contém 5.448 atrasos (prevalência 2,5502%). AP é o critério principal; Lift AP = AP/prevalência, não evidência independente. Diferença absoluta de AP: 0,112844. Não foram calculados intervalos de confiança ou significância.

| Modelo | AP | Prevalência | Lift AP |
| --- | --- | --- | --- |
| RF D | 0,368669 | 0,025502 | 14,456372 |
| XGB D | 0,255825 | 0,025502 | 10,031504 |

Gráficos originais: consultar as saídas correspondentes do Notebook 08 (etapas 5–8).

## 4. Eficiência operacional

K = teto(N × capacidade); ranking decrescente com ordenação estável. Precision@K = TP/K; Recall@K = TP/5.448. RF supera XGB em todas as capacidades acumuladas. A 5%, identifica 430 atrasos adicionais e gera 430 falsos alertas a menos, com 10.682 alertas. Identificar não implica evitar atrasos. Não foi escolhida capacidade ótima.

| Cap. | K | TP RF / XGB | Precision RF / XGB | Recall RF / XGB | Ganho RF |
| --- | --- | --- | --- | --- | --- |
| 1% | 2137 | 1295 / 952 | 60.60% / 44.55% | 23.77% / 17.47% | 343 |
| 5% | 10682 | 2920 / 2490 | 27.34% / 23.31% | 53.60% / 45.70% | 430 |
| 10% | 21363 | 3577 / 3254 | 16.74% / 15.23% | 65.66% / 59.73% | 323 |
| 20% | 42726 | 4212 / 3938 | 9.86% / 9.22% | 77.31% / 72.28% | 274 |
| 30% | 64089 | 4579 / 4376 | 7.14% / 6.83% | 84.05% / 80.32% | 203 |

Gráficos originais: consultar as saídas correspondentes do Notebook 08 (etapas 5–8).

## 5. Custo computacional

XGB é aproximadamente 134,63 vezes mais rápido na busca, 1.112 vezes no refit e tem backup cerca de 400 vezes menor. Tempos não somados: possível sobreposição do refit na busca. Não há medições de inferência ou memória de pico. Tamanho em disco não equivale a RAM; não se trata de benchmark controlado.

| Indicador | RF D | XGB D |
| --- | --- | --- |
| Busca (s) | 28059,700293 | 208,414273 |
| Refit (s) | 10777,955582 | 9,689781 |
| Backup (MiB) | 171,065344 | 0,427219 |
| Inferência / memória | Não disponível | Não disponível |

Gráficos originais: consultar as saídas correspondentes do Notebook 08 (etapas 5–8).

## 6. Seleção e limitações

RF foi aprovado pela AP e eficiência operacional; o custo registrado não é restrição impeditiva estabelecida para o laboratório. XGB permanece preservado. Não há garantia de produção, calibração, generalização temporal/geográfica ou efeito causal. Sem retreinamento, reotimização ou MLOps contínuo no escopo atual.

## 7. Protocolo aprovado para o Notebook 09

Recuperar exclusivamente o RF aprovado e validar checkpoint, run, model ID, URI, hashes do contrato, índices e backup quando usado. Confirmar identidade da Silver, ordem das 11 features, alvo e elegibilidade; recuperar os 213.630 índices de teste originais, únicos e sem sobreposição. Interromper em qualquer divergência. Reutilizar src/persistencia_experimental.py. Não executar fit ou fit_transform. Usar predict_proba e confirmar a classe positiva em classes_; verificar alinhamento, finitude e intervalo [0,1]. Calcular AP, prevalência, Lift AP, Precision@K, Recall@K, TP, falsos alertas, atrasos não identificados e alertas por atraso (indefinido se TP=0). Capacidades fixas 1%, 5%, 10%, 20%, 30%; K previstos 2.137, 10.682, 21.363, 42.726, 64.089. Comparar com métricas persistidas de validação, diferenças absolutas e relativas, sem margem arbitrária de aprovação. Não selecionar modelo, capacidade, limiar ou hiperparâmetros pelo teste. Persistir previsões e métricas separadamente; proposta de run de avaliação vinculada à original, implementação a aprovar. Medição de inferência opcional, sujeita a aprovação. Não sobrescrever artefatos. A avaliação ainda não foi iniciada.

**Fluxo:** recuperar modelo → validar integridade → recuperar teste → inferência → métricas → comparação → persistência.

## 8. Encerramento

Etapas 1–11 concluídas conforme resultados e aprovação conjunta. Relatório da Etapa 12 elaborado; aceite e publicação pendentes. Notebook 09: ambiente, recuperação, integridade, pipeline, teste, features/alvo, inferência, métricas, comparação, interpretação, persistência, relatório e versionamento. Fonte: Notebook 08 final revisado, etapas 3–10, e protocolo da Etapa 11 aprovado na conversa. Não houve nova execução experimental para este relatório.
