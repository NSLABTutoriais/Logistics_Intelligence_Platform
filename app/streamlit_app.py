import streamlit as st
from api_client import request, predict, APIError
from test_source import load_population, sample_collection, source_signature
import math
st.set_page_config(page_title="NSLAB Logistics")
@st.cache_data(show_spinner="Recuperando população de teste...")
def cached_population(signature):
    return load_population()

st.session_state.setdefault("collection_generation", 0)
st.title("NSLAB Logistics — Simulação operacional")
st.caption("Shanghai | Score não calibrado | Decisão simulada")
# Estado da sessão: preserva resultado entre reexecuções do script.
for key in ("coleta", "resultado", "erro", "decisao"):
    st.session_state.setdefault(key, None)
try:
    health = request("/health")
    if health.get("status") != "ok" or health.get("model_loaded") is not True:
        raise APIError("Serviço não está pronto")
    st.json(health)
    with st.expander("Metadados do modelo"):
        model = request("/model/info")
        if model.get("model_id") != "m-4272a4f20ffa4b8c86d7acfc423f0ec2" or model.get("run_id") != "726bc94eb0704c3296a920a2c717df8e" or model.get("score_calibration") != "not_evaluated":
            raise APIError("Identidade ou calibração divergente")
        st.json(model)
except APIError as exc:
    st.error(str(exc))
    st.stop()
if st.button("Receber nova coleta"):
    st.session_state.collection_generation += 1
    for key in ("coleta", "resultado", "erro", "decisao"):
        st.session_state[key] = None
    try:
        coleta = sample_collection(cached_population(source_signature()))
        st.session_state.coleta = coleta
        result = predict(coleta["payload"])
        if not isinstance(result, dict) or set(result) != {"eligible", "model_id", "risk_score", "reason"} or result["model_id"] != model["model_id"]:
            raise APIError("Resposta incompatível com o contrato")
        score = result["risk_score"]
        if result["eligible"] is not True or type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 1 or result["reason"] is not None:
            raise APIError("Resposta inesperada para coleta elegível")
        st.session_state.resultado = result
    except (ImportError, OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        st.session_state.erro = str(exc)
if st.session_state.erro:
    st.error(st.session_state.erro)
if st.session_state.coleta:
    st.write("Coleta", st.session_state.coleta["order_id"])
    st.json(st.session_state.coleta["payload"])
if st.session_state.resultado is not None:
    r = st.session_state.resultado
    st.write("Elegibilidade", r["eligible"])
    st.write("Score de risco", r["risk_score"])
    st.write("Motivo", r["reason"])
    if st.session_state.decisao is None:
        with st.form(f"decisao_{st.session_state.collection_generation}"):
            escolha = st.radio("Decisão", ["Dar continuidade", "Encaminhar para análise"], index=None, key=f"escolha_{st.session_state.collection_generation}")
            if st.form_submit_button("Confirmar"):
                if escolha is not None:
                    st.session_state.decisao = escolha
                else:
                    st.warning("Selecione uma decisão.")
    if st.session_state.decisao is not None:
        st.success("Decisão simulada: " + st.session_state.decisao)
