"""Textos da interface em português do Brasil e em inglês.

Para mudar ou acrescentar um texto, edite as duas línguas com a mesma chave.
"""

IDIOMAS = {"pt": "Português", "en": "English"}

TEXTOS = {
    "pt": {
        # Tipos de erro (as chaves vêm de leitor.TIPOS_ERRO)
        "erro.sinal": "Regra de sinais",
        "erro.procedimento": "Passo errado na resolução",
        "erro.conceito": "Conceito não compreendido",
        "erro.interpretacao": "Interpretação do enunciado",
        "erro.calculo": "Erro de conta",
        "erro.em_branco": "Em branco",

        # Cabeçalho e envio
        "idioma": "Idioma",
        "modo_api": "Leitura com IA",
        "modo_demo": "Modo demonstração",
        "modo_demo_ajuda": "A leitura usa uma turma simulada de 6 alunos, mesmo sem fotos.",
        "intro": "Envie as fotos das provas corrigidas de uma turma e descubra "
                 "**onde os alunos travaram**: os tipos de erro mais comuns, quem errou o quê "
                 "e em quais questões.",
        "passo1": "1. Fotografe", "passo1_texto": "Uma foto por prova, já corrigida.",
        "passo2": "2. Envie", "passo2_texto": "Todas as fotos da turma de uma vez.",
        "passo3": "3. Veja as lacunas", "passo3_texto": "Erros agrupados por tipo e por aluno.",
        "fotos": "Fotos das provas (uma foto por aluno)",
        "fotos_prontas": "{n} foto(s) pronta(s) para leitura.",
        "ler": "Ler provas",
        "lendo": "Lendo as provas... pode levar alguns segundos por foto.",
        "falha_leitura": "Não foi possível ler as provas: {erro}",
        "falha_formato": "A leitura veio num formato inesperado: {erro}",

        # Resultado
        "resultado": "Resultado da turma",
        "aba_geral": "Visão geral", "aba_quadro": "Quadro da turma",
        "aba_questoes": "Questões", "aba_aluno": "Por aluno",
        "provas_lidas": "Provas lidas",
        "media_acertos": "Média de acertos",
        "media_valor": "{media} de {total}",
        "acertos_turma": "Acertos na turma",
        "erros_total": "Erros no total",
        "sem_erros_turma": "Nenhum erro na turma.",
        "maior_lacuna": "**Maior lacuna: {tipo}** — {n} de {total} alunos cometeram esse "
                        "erro pelo menos uma vez.",
        "mapa": "Mapa de lacunas",
        "mapa_legenda": "Quantos alunos cometeram cada tipo de erro pelo menos uma vez.",
        "grupos": "Grupos de reforço",
        "grupos_legenda": "Quem cometeu cada tipo de erro: use para montar grupos de reforço.",
        "col_tipo": "Tipo de erro", "col_alunos": "Alunos", "col_erros": "Erros",
        "col_quem": "Quem",
        "quadro_legenda": "Cada linha é um aluno e cada coluna uma questão. ✓ = acerto; "
                          "nas questões erradas aparece o tipo de erro.",
        "col_aluno": "Aluno",
        "baixar": "Baixar planilha da turma (CSV)",
        "arquivo_csv": "leitura_da_turma.csv",
        "col_questao": "Questão", "col_enunciado": "Enunciado",
        "col_esperada": "Resposta esperada", "col_resposta": "Resposta do aluno",
        "col_correta": "Correta", "col_explicacao": "Explicação",
        "sim": "sim", "nao": "não", "em_branco": "(em branco)",
        "sem_questoes_erradas": "Nenhuma questão errada.",
        "questoes_legenda": "Questões ordenadas da mais errada para a menos errada.",
        "col_erraram": "Erraram", "col_erraram_ajuda": "Parte da turma que errou a questão",
        "col_tipos": "Tipos de erro",
        "n_de_total": "{n} de {total}",
        "aluno": "Aluno",
        "questoes": "Questões", "acertos": "Acertos", "erros": "Erros",
        "progresso": "{acertos} de {total} questões certas",
        "sem_erros_aluno": "Nenhum erro nesta prova.",
        "questao_titulo": "Questão {n} — {tipo}",
        "enunciado": "Enunciado", "esperada": "Resposta esperada", "resposta": "Resposta do aluno",
        "rodape": "Leitor de Provas · as classificações são uma ajuda para o professor e "
                  "podem conter erros: confira sempre a prova original.",
        "aviso_conteudo": "As provas, as respostas e as explicações aparecem na língua em "
                          "que foram lidas.",

        # Erros da leitura (leitor.ErroLeitura)
        "leitura.sem_fotos": "Envie pelo menos uma foto de prova.",
        "leitura.chave_invalida": "chave da API inválida ou ausente: confira o "
                                  "ANTHROPIC_API_KEY no .env.",
        "leitura.pedido_recusado": "a API recusou o pedido (sem crédito, por exemplo): {detalhe}",
        "leitura.limite": "limite de uso atingido. Tente de novo em alguns minutos.",
        "leitura.erro_api": "erro da API ({status}): {detalhe}",
        "leitura.sem_conexao": "sem conexão com a API. Confira a internet.",
        "leitura.recusa_modelo": "o modelo recusou a imagem.",
        "leitura.cortada": "a leitura foi cortada no meio (prova longa demais para uma foto).",
        "leitura.sem_resposta": "a API não devolveu a leitura.",
        "leitura.formato_inesperado": "a leitura veio num formato inesperado: {detalhe}",
        "leitura.arquivo_nao_encontrado": "arquivo não encontrado.",
        "leitura.formato_imagem": "formato não suportado (use {formatos}).",
        "leitura.imagem_invalida": "o arquivo não parece ser uma imagem válida.",
    },
    "en": {
        "erro.sinal": "Sign rules",
        "erro.procedimento": "Wrong solving step",
        "erro.conceito": "Concept not understood",
        "erro.interpretacao": "Misread the question",
        "erro.calculo": "Arithmetic slip",
        "erro.em_branco": "Left blank",

        "idioma": "Language",
        "modo_api": "AI reading",
        "modo_demo": "Demo mode",
        "modo_demo_ajuda": "Reading uses a simulated class of 6 students, even without photos.",
        "intro": "Upload photos of a class's graded tests and find out "
                 "**where students got stuck**: the most common error types, who got what "
                 "wrong and on which questions.",
        "passo1": "1. Take photos", "passo1_texto": "One photo per graded test.",
        "passo2": "2. Upload", "passo2_texto": "All of the class's photos at once.",
        "passo3": "3. See the gaps", "passo3_texto": "Errors grouped by type and by student.",
        "fotos": "Test photos (one photo per student)",
        "fotos_prontas": "{n} photo(s) ready to read.",
        "ler": "Read tests",
        "lendo": "Reading the tests... this can take a few seconds per photo.",
        "falha_leitura": "Could not read the tests: {erro}",
        "falha_formato": "The reading came back in an unexpected format: {erro}",

        "resultado": "Class results",
        "aba_geral": "Overview", "aba_quadro": "Class grid",
        "aba_questoes": "Questions", "aba_aluno": "By student",
        "provas_lidas": "Tests read",
        "media_acertos": "Average correct",
        "media_valor": "{media} of {total}",
        "acertos_turma": "Class correct rate",
        "erros_total": "Total errors",
        "sem_erros_turma": "No errors in this class.",
        "maior_lacuna": "**Biggest gap: {tipo}** — {n} of {total} students made this "
                        "error at least once.",
        "mapa": "Gap map",
        "mapa_legenda": "How many students made each error type at least once.",
        "grupos": "Support groups",
        "grupos_legenda": "Who made each error type: use it to form support groups.",
        "col_tipo": "Error type", "col_alunos": "Students", "col_erros": "Errors",
        "col_quem": "Who",
        "quadro_legenda": "Each row is a student and each column a question. ✓ = correct; "
                          "wrong answers show the error type.",
        "col_aluno": "Student",
        "baixar": "Download class spreadsheet (CSV)",
        "arquivo_csv": "class_reading.csv",
        "col_questao": "Question", "col_enunciado": "Question text",
        "col_esperada": "Expected answer", "col_resposta": "Student's answer",
        "col_correta": "Correct", "col_explicacao": "Explanation",
        "sim": "yes", "nao": "no", "em_branco": "(blank)",
        "sem_questoes_erradas": "No wrong answers.",
        "questoes_legenda": "Questions sorted from most to least missed.",
        "col_erraram": "Missed", "col_erraram_ajuda": "Share of the class that missed it",
        "col_tipos": "Error types",
        "n_de_total": "{n} of {total}",
        "aluno": "Student",
        "questoes": "Questions", "acertos": "Correct", "erros": "Errors",
        "progresso": "{acertos} of {total} questions correct",
        "sem_erros_aluno": "No errors on this test.",
        "questao_titulo": "Question {n} — {tipo}",
        "enunciado": "Question", "esperada": "Expected answer", "resposta": "Student's answer",
        "rodape": "Leitor de Provas · classifications are meant to help the teacher and "
                  "may contain mistakes: always check the original test.",
        "aviso_conteudo": "Tests, answers and explanations appear in the language they "
                          "were read in.",

        "leitura.sem_fotos": "Upload at least one test photo.",
        "leitura.chave_invalida": "invalid or missing API key: check ANTHROPIC_API_KEY "
                                  "in the .env file.",
        "leitura.pedido_recusado": "the API rejected the request (no credit, for example): "
                                   "{detalhe}",
        "leitura.limite": "usage limit reached. Try again in a few minutes.",
        "leitura.erro_api": "API error ({status}): {detalhe}",
        "leitura.sem_conexao": "could not connect to the API. Check your internet.",
        "leitura.recusa_modelo": "the model declined the image.",
        "leitura.cortada": "the reading was cut off (too much test for one photo).",
        "leitura.sem_resposta": "the API did not return a reading.",
        "leitura.formato_inesperado": "the reading came back in an unexpected format: "
                                      "{detalhe}",
        "leitura.arquivo_nao_encontrado": "file not found.",
        "leitura.formato_imagem": "unsupported format (use {formatos}).",
        "leitura.imagem_invalida": "the file does not look like a valid image.",
    },
}


def texto(idioma: str, chave: str, **valores) -> str:
    """Devolve o texto da chave na língua pedida, com os {valores} preenchidos."""
    return TEXTOS[idioma][chave].format(**valores)
