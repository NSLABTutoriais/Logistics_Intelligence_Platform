# Avaliação definitiva do Random Forest D

LOGISTICS-07 \| Notebook 09 \| Shanghai \| 30 de novembro de 2026

## 1. Sumário executivo

Objetivo de negócio: priorizar coletas com risco de ultrapassar o limite
da janela operacional, apoiando uma Torre de Controle Logística. O
modelo foi selecionado exclusivamente na validação e avaliado uma única
vez no teste reservado. A auditoria posterior recalculou métricas a
partir das predições persistidas, sem nova inferência.

  -----------------------------------------------------------------------
  Indicador                           Resultado definitivo
  ----------------------------------- -----------------------------------
  Average Precision (AP)              0,349136

  Prevalência                         2,5502%

  Lift AP                             13,690531

  Retenção da AP de validação         94,70%

  Predições / atrasos reais           213.630 / 5.448

  Auditoria                           14 verificações consolidadas; 8
                                      artefatos locais e 8 no MLflow
  -----------------------------------------------------------------------

Conclusão: o modelo apresenta capacidade de priorização superior à
referência de prevalência, com redução descritiva de AP de 5,30% em
relação à validação. Não foi definida capacidade operacional ótima com
base no teste. Encerramento técnico concluído; documentação e Git
pendentes.

## 2. Escopo e ambiente

LaDe-P Shanghai (coletas, não entregas); Windows 11, VS Code, Python
3.13.16, ambiente .venv, MLflow 3.18.0 e SQLite local em
mlruns/mlflow.db. Repositório
NSLABTutoriais/Logistics_Intelligence_Platform, branch main; referência
inicial 114982b. O arquivo de trabalho é
notebooks/09_avaliacao_final_modelo_shanghai.ipynb.

Fontes: notebook 09 revisado fornecido na conversa e saídas de execução
compartilhadas pelo usuário, incluindo as auditorias das etapas 11 e 12.
O ambiente local não foi acessado diretamente pelo autor deste
relatório.

## 3. Protocolo, população e modelo

A população elegível respeita accept_time ≤ time_window_end. O alvo é
coleta_apos_limite; classe 1 indica atraso. A Silver original possui
1.424.406 registros; 211 ficaram fora da população elegível. O
particionamento original foi preservado, sem novo split.

  Partição          Observações
  ----------------- -------------
  Treino            996.936
  Validação         213.629
  Teste reservado   213.630
  Total elegível    1.424.195

As 11 entradas, na ordem contratual, são region_id, aoi_type, lng, lat,
janela_min, aceite_ate_inicio_janela_min, aceite_ate_fim_janela_min,
hora_aceite, hora_inicio_janela, hora_fim_janela e courier_id. As três
horas são derivadas dos respectivos timestamps. O pipeline ajustado
utiliza codificação categórica OneHotEncoder, escalonamento numérico e
configuração favorável a matrizes esparsas (sparse_threshold=1.0).

  Hiperparâmetro do classificador   Valor
  --------------------------------- -------
  n_estimators                      100
  min_samples_split                 10
  min_samples_leaf                  10
  max_features                      0,5
  max_depth                         None

O pipeline foi recuperado sem fit ou refit; a coluna de predict_proba
foi selecionada pela classe 1. O teste não foi utilizado para selecionar
modelo, hiperparâmetros, limiar ou capacidade.

## 4. Execução das 12 etapas

  Etapa   Evidência principal
  ------- ----------------------------------------------------------
  1       Protocolo e inicialização: ambiente e capacidades fixas.
  2       Recuperação: checkpoint e identificadores do modelo.
  3       Integridade: contrato, partições, backup e versões.
  4       Pipeline: classes \[0, 1\] e parâmetros conferidos.
  5       Partição: índices originais únicos e disjuntos.
  6       Entradas: matriz (213630, 11).
  7       Inferência: 213.630 probabilidades.
  8       Estatística: AP, prevalência e Lift AP.
  9       Operacional: cinco capacidades Top-K.
  10      Comparação: validação versus teste.
  11      Persistência: recuperação integrada sem nova Run.
  12      Auditoria: recuperação autônoma e recálculo.

## 5. Avaliação estatística

AP resume a curva precisão-recall pela soma dos incrementos de recall
ponderados pela precisão. Prevalência = positivos / observações; Lift AP
= AP / prevalência. A prevalência é a referência de desempenho de um
ranking aleatório, não uma medida de acurácia.

  Métrica       Validação    Teste        Delta teste − validação
  ------------- ------------ ------------ -------------------------
  Observações   213.629      213.630      +1
  Atrasos       5.448        5.448        0
  AP            0,368669     0,349136     −0,019532
  Prevalência   0,02550216   0,02550204   −1,193753e-7
  Lift AP       14,456372    13,690531    −0,765841

O delta de AP é o valor calculado com precisão integral e exibido na
etapa 10; a subtração dos valores arredondados pode diferir na última
casa. A redução relativa é aproximadamente 5,30%. Não houve teste de
significância nem margem de aceitação pré-fixada.

Gráfico de AP: referência 0,025502; validação 0,368669; teste 0,349136.

A classe positiva é rara: 5.448 atrasos e 208.182 não atrasos no teste.
A AP é apropriada para avaliar o ranking nessa população desbalanceada.
Lift AP não equivale a Lift@K nem a uma multiplicação da taxa de
prevenção de atrasos.

## 6. Avaliação operacional

Ranking decrescente das probabilidades, com ordenação estável em
empates. K = teto(N × capacidade); Precision@K = TP/K; Recall@K =
TP/5.448. As capacidades foram fixadas antes do teste.

  Capacidade   Alertas   TP      Precision@K   Recall@K
  ------------ --------- ------- ------------- ----------
  1%           2.137     1.227   57.42%        22.52%
  5%           10.682    2.812   26.32%        51.62%
  10%          21.363    3.543   16.58%        65.03%
  20%          42.726    4.192   9.81%         76.95%
  30%          64.089    4.567   7.13%         83.83%

Gráfico correspondente incorporado na versão DOCX; os valores estão na
tabela acima.

Gráfico correspondente incorporado na versão DOCX; os valores estão na
tabela acima.

A ampliação da capacidade aumenta a cobertura dos atrasos, mas reduz a
precisão observada. A capacidade de 30% identifica 4.567 atrasos e deixa
881 fora do ranking selecionado. O ranking é global sobre a população de
teste, não uma simulação diária de operação.

## 7. Persistência e rastreabilidade

  Identificador      Valor
  ------------------ -------------------------------------------------
  Experimento        NSLAB_Logistics_Shanghai_Optimized_Models_Final
  Experiment ID      4
  Run original       726bc94eb0704c3296a920a2c717df8e
  Model ID           m-4272a4f20ffa4b8c86d7acfc423f0ec2
  Model URI          models:/m-4272a4f20ffa4b8c86d7acfc423f0ec2
  Run de avaliação   6098e9df633a42b6ac50feddbcb78d3b

A chave determinística SHA-256 identifica a configuração experimental:
f81a1a2c8332114915f2facd7db66f8173bd9480e165dac2a9de90554bdf4d9d. O
diretório fica em data/ml_results/avaliacao_final_shanghai/. A chave
considera modelo, contrato, partições, hash registrado da Silver,
capacidades, desempate e versões.

  Artefato                     Finalidade
  ---------------------------- --------------------------------------------
  previsoes_teste.parquet      Índice Silver, classe real e probabilidade
  metricas_operacionais.csv    Resultados Top-K
  comparacao_global.csv        Comparação estatística
  comparacao_operacional.csv   Comparação operacional
  metricas.json                Métricas globais
  precision_at_k.png           Gráfico de precisão
  recall_at_k.png              Gráfico de recall
  manifesto.json               Identidade e hashes dos sete arquivos

### Arquitetura

Pipeline congelado → inferência no teste → predições e métricas →
arquivos locais + MLflow Tracking (SQLite para metadados; disco para
artefatos) → recuperação integrada → reinicialização do kernel →
auditoria independente.

A primeira execução persistiu os resultados; a versão revisada recuperou
a Run existente sem nova gravação oficial. A idempotência demonstrada é
a da recuperação sequencial, não a de criação concorrente.

## 8. Auditoria independente e critérios de aceitação

As etapas 11 e 12 reportaram os mesmos 14 indicadores. A etapa 12 foi
planejada para execução exclusiva após reinicialização do kernel; a
saída fornecida confirma inicialização, identidade e auditoria sem
erros. A reinicialização em si não é registrada na saída e é assumida
conforme o procedimento combinado.

  Verificação                          Resultado nas etapas 11 e 12
  ------------------------------------ ----------------------------------
  Run avaliação                        6098e9df633a42b6ac50feddbcb78d3b
  Experimento / Runs correspondentes   4 / 1
  Estado                               FINISHED
  Predições / atrasos                  213.630 / 5.448
  AP / prevalência / Lift AP           0,349136 / 0,025502 / 13,690531
  Capacidades                          5
  Artefatos locais / MLflow            8 / 8 com hashes conferidos
  Identidade e comparações             OK
  Checkpoint, configuração e backup    OK

O código conferiu índices ordenados, classes binárias, probabilidades
finitas entre zero e um, métricas reconstruídas, CSVs comparativos, tags
e inventário. A comparação numérica principal utiliza rtol=1e-10 e
atol=1e-12. Os arquivos recuperados do MLflow foram comparados por
SHA-256 em diretório temporário.

## 9. Limitações e conclusão

A auditoria demonstra consistência dos resultados persistidos, não
reprodução integral de treinamento ou inferência. Não comprova
recuperação após perda de arquivos, concorrência, calibração,
generalização temporal/geográfica, desempenho em produção ou prevenção
causal de atrasos. A igualdade de hashes não comprova autoria. Não foi
selecionada capacidade operacional pelo teste.

As 12 etapas técnicas estão concluídas. Próximos passos: salvar notebook
e relatórios, validar JSON e sintaxe, conferir regras de exclusão de
dados e MLflow, revisar diff, preparar somente os arquivos aprovados,
commit, push e confirmar sincronização. Nenhuma nova dependência é
necessária.
