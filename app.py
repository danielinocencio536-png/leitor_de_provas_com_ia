"""Interface do Leitor de Provas, em português do Brasil ou em inglês.

Rodar com:  streamlit run app.py
"""

import base64
from pathlib import Path

import pandas as pd
import streamlit as st

from leitor import ErroLeitura, ler_turma, usar_api
from textos import IDIOMAS, texto

LOGO = Path(__file__).parent / "assets" / "logo.png"

st.set_page_config(page_title="Leitor de Provas", page_icon=str(LOGO), layout="centered")

# ---------------------------------------------------------------- Idioma
with st.container(horizontal=True, horizontal_alignment="right"):
    idioma = st.segmented_control("Idioma / Language", list(IDIOMAS), default="pt",
                                  required=True, format_func=IDIOMAS.get, key="idioma",
                                  label_visibility="collapsed")


def t(chave: str, **valores) -> str:
    """Texto da interface na língua escolhida."""
    return texto(idioma, chave, **valores)


def nome_erro(tipo: str) -> str:
    return t(f"erro.{tipo}")


def numero(valor: float) -> str:
    """1 casa decimal, com vírgula em português e ponto em inglês."""
    escrito = f"{valor:.1f}"
    return escrito.replace(".", ",") if idioma == "pt" else escrito


# ---------------------------------------------------------------- Cabeçalho
logo_b64 = base64.b64encode(LOGO.read_bytes()).decode()
st.markdown(f'# <img src="data:image/png;base64,{logo_b64}" alt="" '
            'style="height:1em; vertical-align:-0.12em; margin-right:0.3em"> '
            'Leitor de Provas', unsafe_allow_html=True)
if usar_api():
    st.badge(t("modo_api"), icon=":material/auto_awesome:", color="green")
else:
    st.badge(t("modo_demo"), icon=":material/science:", color="orange",
             help=t("modo_demo_ajuda"))
st.write(t("intro"))

passos = [
    (":material/photo_camera:", t("passo1"), t("passo1_texto")),
    (":material/upload:", t("passo2"), t("passo2_texto")),
    (":material/insights:", t("passo3"), t("passo3_texto")),
]
for coluna, (icone, titulo, descricao) in zip(st.columns(3), passos):
    with coluna.container(border=True):
        st.markdown(f"**{icone} {titulo}**")
        st.caption(descricao)

with st.container(border=True):
    fotos = st.file_uploader(t("fotos"), type=["jpg", "jpeg", "png", "webp"],
                             accept_multiple_files=True)
    if fotos:
        st.caption(t("fotos_prontas", n=len(fotos)))
    ler = st.button(t("ler"), type="primary", icon=":material/play_arrow:", width="stretch")

if ler:
    try:
        with st.spinner(t("lendo")):
            st.session_state["turma"] = ler_turma(fotos, idioma)
    except ErroLeitura as erro:
        st.session_state.pop("turma", None)
        st.error(t("falha_leitura", erro=erro.mensagem(idioma)), icon=":material/error:")
    except ValueError as erro:
        st.session_state.pop("turma", None)
        st.error(t("falha_formato", erro=erro), icon=":material/error:")

turma = st.session_state.get("turma")
if not turma:
    st.stop()

# ---------------------------------------------------------------- Dados
# Uma linha por questão de cada aluno.
respostas = pd.DataFrame([{"aluno": p["aluno"], **q} for p in turma for q in p["questoes"]])
respostas["tipo"] = respostas["tipo_erro"].map(nome_erro, na_action="ignore")
erros = respostas[~respostas["correta"]]
n_alunos = len(turma)
# Na leitura real, fotos diferentes podem trazer números de questões diferentes.
questoes_por_aluno = {len(p["questoes"]) for p in turma}

st.divider()
st.header(t("resultado"))
for titulo in dict.fromkeys(p["prova"] for p in turma):
    st.caption(f":material/description: {titulo}")
if idioma != "pt":
    st.caption(f":material/translate: {t('aviso_conteudo')}")

aba_geral, aba_quadro, aba_questoes, aba_aluno = st.tabs(
    [f":material/dashboard: {t('aba_geral')}", f":material/grid_on: {t('aba_quadro')}",
     f":material/format_list_numbered: {t('aba_questoes')}",
     f":material/person: {t('aba_aluno')}"])

# ---------------------------------------------------------------- Visão geral
with aba_geral:
    col1, col2, col3 = st.columns(3)
    col1.metric(t("provas_lidas"), n_alunos, border=True, icon=":material/groups:")
    if len(questoes_por_aluno) == 1:
        media = respostas["correta"].sum() / n_alunos
        col2.metric(t("media_acertos"),
                    t("media_valor", media=numero(media), total=next(iter(questoes_por_aluno))),
                    border=True, icon=":material/check_circle:")
    else:
        col2.metric(t("acertos_turma"), f"{respostas['correta'].mean():.0%}",
                    border=True, icon=":material/check_circle:")
    col3.metric(t("erros_total"), len(erros), border=True, icon=":material/cancel:")

    if erros.empty:
        st.success(t("sem_erros_turma"), icon=":material/celebration:")
    else:
        mapa = (erros.groupby("tipo")
                .agg(Alunos=("aluno", "nunique"), Erros=("aluno", "size"),
                     Quem=("aluno", lambda nomes: ", ".join(dict.fromkeys(nomes))))
                .reset_index()
                .sort_values(["Alunos", "Erros"], ascending=False)
                .rename(columns={"tipo": t("col_tipo"), "Alunos": t("col_alunos"),
                                 "Erros": t("col_erros"), "Quem": t("col_quem")}))
        maior = mapa.iloc[0]
        st.info(t("maior_lacuna", tipo=maior[t("col_tipo")], n=maior[t("col_alunos")],
                  total=n_alunos), icon=":material/lightbulb:")

        st.subheader(t("mapa"))
        st.caption(t("mapa_legenda"))
        st.bar_chart(mapa, x=t("col_tipo"), y=t("col_alunos"), horizontal=True,
                     sort=f"-{t('col_alunos')}", x_label=t("col_alunos"), y_label="")

        st.subheader(t("grupos"))
        st.caption(t("grupos_legenda"))
        st.dataframe(mapa, hide_index=True, width="stretch",
                     column_config={t("col_quem"): st.column_config.TextColumn(width="large")})

# ---------------------------------------------------------------- Quadro
with aba_quadro:
    st.caption(t("quadro_legenda"))
    respostas["celula"] = respostas["tipo"].where(~respostas["correta"], "✓")
    quadro = (respostas.pivot_table(index="aluno", columns="numero", values="celula",
                                    aggfunc="first", sort=False)
              .reindex(columns=sorted(respostas["numero"].unique()))
              .fillna("—"))
    quadro.columns = [f"Q{n}" for n in quadro.columns]
    quadro.index.name = t("col_aluno")
    destaque = quadro.style.map(
        lambda v: "" if v in ("✓", "—") else "background-color: #fde8e4; color: #5c1a0f")
    st.dataframe(destaque, width="stretch")

    # Planilha com todas as respostas. Em português, ";" e BOM para o Excel abrir direito.
    planilha = pd.DataFrame({
        t("col_aluno"): respostas["aluno"],
        t("col_questao"): respostas["numero"],
        t("col_enunciado"): respostas["enunciado"],
        t("col_esperada"): respostas["resposta_esperada"],
        t("col_resposta"): respostas["resposta_aluno"].fillna(t("em_branco")),
        t("col_correta"): respostas["correta"].map({True: t("sim"), False: t("nao")}),
        t("col_tipo"): respostas["tipo"].fillna(""),
        t("col_explicacao"): respostas["explicacao"].fillna(""),
    })
    csv = planilha.to_csv(index=False, sep=";" if idioma == "pt" else ",")
    st.download_button(t("baixar"), csv.encode("utf-8-sig"), file_name=t("arquivo_csv"),
                       mime="text/csv", icon=":material/download:")

# ---------------------------------------------------------------- Questões
with aba_questoes:
    if erros.empty:
        st.success(t("sem_questoes_erradas"), icon=":material/celebration:")
    else:
        st.caption(t("questoes_legenda"))
        por_questao = []
        for num, grupo in erros.groupby("numero"):
            tipos = grupo["tipo"].value_counts()
            por_questao.append({
                t("col_questao"): num,
                t("col_enunciado"): grupo["enunciado"].iloc[0],
                t("col_erraram"): len(grupo) / n_alunos,
                t("col_alunos"): t("n_de_total", n=len(grupo), total=n_alunos),
                t("col_tipos"): ", ".join(f"{tipo} ({n})" for tipo, n in tipos.items()),
            })
        tabela = (pd.DataFrame(por_questao)
                  .sort_values([t("col_erraram"), t("col_questao")], ascending=[False, True]))
        st.dataframe(tabela, hide_index=True, width="stretch", column_config={
            t("col_questao"): st.column_config.NumberColumn(format="Q%d", width="small"),
            t("col_erraram"): st.column_config.ProgressColumn(
                format="percent", min_value=0, max_value=1, help=t("col_erraram_ajuda")),
        })

# ---------------------------------------------------------------- Por aluno
with aba_aluno:
    indice = st.selectbox(t("aluno"), range(len(turma)), format_func=lambda i: turma[i]["aluno"])
    prova = turma[indice]
    questoes = prova["questoes"]
    erradas = [q for q in questoes if not q["correta"]]
    acertos = len(questoes) - len(erradas)

    col1, col2, col3 = st.columns(3)
    col1.metric(t("questoes"), len(questoes), border=True)
    col2.metric(t("acertos"), acertos, border=True)
    col3.metric(t("erros"), len(erradas), border=True)
    st.progress(acertos / len(questoes) if questoes else 0,
                text=t("progresso", acertos=acertos, total=len(questoes)))

    if not erradas:
        st.success(t("sem_erros_aluno"), icon=":material/celebration:")
    else:
        tipos_do_aluno = pd.Series([nome_erro(q["tipo_erro"]) for q in erradas]).value_counts()
        with st.container(horizontal=True):
            for tipo, n in tipos_do_aluno.items():
                st.badge(f"{tipo} ({n})", color="red")
        for q in erradas:
            with st.expander(t("questao_titulo", n=q["numero"], tipo=nome_erro(q["tipo_erro"])),
                             icon=":material/close:"):
                st.write(f"**{t('enunciado')}:** {q['enunciado']}")
                col1, col2 = st.columns(2)
                col1.write(f"**{t('esperada')}:** {q['resposta_esperada']}")
                col2.write(f"**{t('resposta')}:** {q['resposta_aluno'] or t('em_branco')}")
                st.info(q["explicacao"], icon=":material/lightbulb:")

st.divider()
st.caption(t("rodape"))
