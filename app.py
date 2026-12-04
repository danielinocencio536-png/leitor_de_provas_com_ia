"""Interface do Leitor de Provas.

Rodar com:  streamlit run app.py
"""

import pandas as pd
import streamlit as st

from leitor import TIPOS_ERRO, ler_turma

st.set_page_config(page_title="Leitor de Provas", page_icon="📝", layout="centered")

st.title("Leitor de Provas")
st.write("Envie as fotos das provas corrigidas de uma turma para ver onde os alunos travaram.")

fotos = st.file_uploader("Fotos das provas", type=["jpg", "jpeg", "png"],
                         accept_multiple_files=True)
st.caption("Modo demonstração: por enquanto a leitura usa uma turma simulada de 6 alunos, "
           "mesmo que nenhuma foto seja enviada.")

if st.button("Ler provas", type="primary"):
    try:
        st.session_state["turma"] = ler_turma(fotos)
    except ValueError as erro:
        st.session_state.pop("turma", None)
        st.error(f"A leitura veio num formato inesperado: {erro}")

turma = st.session_state.get("turma")
if not turma:
    st.stop()

# Uma linha por questão de cada aluno.
respostas = pd.DataFrame([{"aluno": p["aluno"], **q} for p in turma for q in p["questoes"]])
erros = respostas[~respostas["correta"]].copy()
erros["tipo"] = erros["tipo_erro"].map(TIPOS_ERRO)
n_alunos = len(turma)
n_questoes = len(turma[0]["questoes"])

# ---------------------------------------------------------------- Turma
st.divider()
st.header("Turma")
st.write(turma[0]["prova"])

col1, col2, col3 = st.columns(3)
col1.metric("Provas lidas", n_alunos)
media = respostas["correta"].sum() / n_alunos
col2.metric("Média de acertos", f"{media:.1f} de {n_questoes}".replace(".", ","))
col3.metric("Erros no total", len(erros))

st.subheader("Mapa de lacunas da turma")
if erros.empty:
    st.success("Nenhum erro na turma.")
else:
    mapa = (erros.groupby("tipo")
            .agg(Alunos=("aluno", "nunique"), Erros=("aluno", "size"))
            .reset_index()
            .rename(columns={"tipo": "Tipo de erro"})
            .sort_values(["Alunos", "Erros"], ascending=False))
    st.caption("Quantos alunos cometeram cada tipo de erro pelo menos uma vez.")
    st.bar_chart(mapa, x="Tipo de erro", y="Alunos", horizontal=True, sort="-Alunos")
    st.dataframe(mapa, hide_index=True, width="stretch")

    st.subheader("Questões em que a turma mais errou")
    por_questao = []
    for numero, grupo in erros.groupby("numero"):
        tipos = grupo["tipo"].value_counts()
        por_questao.append({
            "Questão": numero,
            "Enunciado": grupo["enunciado"].iloc[0],
            "Alunos que erraram": f"{len(grupo)} de {n_alunos}",
            "Tipos de erro": ", ".join(f"{t} ({n})" for t, n in tipos.items()),
            "_erros": len(grupo),
        })
    tabela = (pd.DataFrame(por_questao)
              .sort_values(["_erros", "Questão"], ascending=[False, True])
              .drop(columns="_erros"))
    st.dataframe(tabela, hide_index=True, width="stretch")

# ---------------------------------------------------------------- Aluno
st.divider()
st.header("Prova de um aluno")
indice = st.selectbox("Aluno", range(len(turma)), format_func=lambda i: turma[i]["aluno"])
prova = turma[indice]

questoes = prova["questoes"]
erradas = [q for q in questoes if not q["correta"]]

col1, col2, col3 = st.columns(3)
col1.metric("Questões", len(questoes))
col2.metric("Acertos", len(questoes) - len(erradas))
col3.metric("Erros", len(erradas))

if not erradas:
    st.success("Nenhum erro nesta prova.")
else:
    for q in erradas:
        with st.expander(f"Questão {q['numero']} — {TIPOS_ERRO[q['tipo_erro']]}"):
            st.write(f"**Enunciado:** {q['enunciado']}")
            st.write(f"**Resposta esperada:** {q['resposta_esperada']}")
            st.write(f"**Resposta do aluno:** {q['resposta_aluno'] or '(em branco)'}")
            st.write(f"**Por quê:** {q['explicacao']}")
