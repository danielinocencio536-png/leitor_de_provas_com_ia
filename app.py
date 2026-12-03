"""Interface do Leitor de Provas.

Rodar com:  streamlit run app.py
"""

import pandas as pd
import streamlit as st

from leitor import TIPOS_ERRO, ler_prova

st.set_page_config(page_title="Leitor de Provas", page_icon="📝", layout="centered")

st.title("Leitor de Provas")
st.write("Envie a foto de uma prova corrigida para ver onde o aluno travou.")

foto = st.file_uploader("Foto da prova", type=["jpg", "jpeg", "png"])
st.caption("Modo demonstração: por enquanto a leitura usa uma prova simulada, "
           "mesmo que nenhuma foto seja enviada.")

if st.button("Ler prova", type="primary"):
    try:
        st.session_state["prova"] = ler_prova(foto)
    except ValueError as erro:
        st.error(f"A leitura veio num formato inesperado: {erro}")

prova = st.session_state.get("prova")
if prova is None:
    st.stop()

questoes = prova["questoes"]
erradas = [q for q in questoes if not q["correta"]]
acertos = len(questoes) - len(erradas)

st.divider()
st.subheader(prova["prova"])
st.write(prova["aluno"])

col1, col2, col3 = st.columns(3)
col1.metric("Questões", len(questoes))
col2.metric("Acertos", acertos)
col3.metric("Erros", len(erradas))

# Mapa de lacunas: quantos erros de cada tipo, do mais frequente ao menos.
st.subheader("Mapa de lacunas")
if not erradas:
    st.success("Nenhum erro nesta prova.")
else:
    contagem = pd.Series([TIPOS_ERRO[q["tipo_erro"]] for q in erradas]).value_counts()
    mapa = pd.DataFrame({"Tipo de erro": contagem.index, "Erros": contagem.values})
    st.bar_chart(mapa, x="Tipo de erro", y="Erros", horizontal=True, sort="-Erros")

    st.subheader("Questões erradas")
    for q in erradas:
        with st.expander(f"Questão {q['numero']} — {TIPOS_ERRO[q['tipo_erro']]}"):
            st.write(f"**Enunciado:** {q['enunciado']}")
            st.write(f"**Resposta esperada:** {q['resposta_esperada']}")
            st.write(f"**Resposta do aluno:** {q['resposta_aluno'] or '(em branco)'}")
            st.write(f"**Por quê:** {q['explicacao']}")
