import html # biblioteca para proteger textos usados no HTML

import numpy as np # biblioteca para trabalhar com matriz numerica
import streamlit as st # biblioteca para mostrar elementos na tela


# guardar tolerancia para tratar valores muito pequenos como zero
TOLERANCIA_ZERO = 1e-9


def formatar_numero(valor):
    # arredondar para evitar numeros com muitas casas decimais
    valor = round(float(valor), 4)

    # mostrar numero inteiro sem ponto zero
    if valor.is_integer():
        return str(int(valor))

    # mostrar apenas as casas decimais necessarias
    return str(valor).rstrip("0").rstrip(".")


def estilo_da_celula(matriz, i, j, destacar_zero, linhas_cobertas, colunas_cobertas, atribuicoes):
    # definir estilo padrao da celula com fundo escuro e texto branco
    fundo = "#0f141c"
    texto = "#ffffff"
    peso = "500"
    decoracao = "none"

    # usar verde escuro quando a celula for zero destacado
    if destacar_zero and abs(matriz[i, j]) < TOLERANCIA_ZERO:
        fundo = "#14532d"
        peso = "700"

    # usar outro verde escuro quando a linha ou coluna estiver coberta
    if i in linhas_cobertas or j in colunas_cobertas:
        fundo = "#1f3d2b"
        decoracao = "line-through"

    # usar verde mais claro quando linha e coluna estiverem cobertas
    if i in linhas_cobertas and j in colunas_cobertas:
        fundo = "#276749"

    # destacar a solucao final acima dos outros estilos
    if (i, j) in atribuicoes:
        fundo = "#2f855a"
        peso = "800"
        decoracao = "none"

    # retornar CSS da celula para manter as cores fixas na tela
    return (
        f"background-color: {fundo};"
        f"color: {texto};"
        f"font-weight: {peso};"
        f"text-decoration: {decoracao};"
        "border: 1px solid #26313d;"
        "padding: 0.65rem 0.75rem;"
        "text-align: right;"
    )


def montar_tabela_html(matriz, destacar_zero=False, linhas_cobertas=None, colunas_cobertas=None, atribuicoes=None):
    # converter a matriz para NumPy para acessar linha e coluna
    matriz = np.array(matriz, dtype=float)

    # transformar listas em conjuntos para facilitar a verificacao
    linhas_cobertas = set(linhas_cobertas or [])
    colunas_cobertas = set(colunas_cobertas or [])
    atribuicoes = set(atribuicoes or [])

    # criar inicio da tabela com estilo principal
    html_tabela = [
        "<table style='width:100%; border-collapse:separate; border-spacing:0; overflow:hidden; border-radius:8px; border:1px solid #26313d;'>"
    ]

    # criar cabecalho da tabela
    html_tabela.append("<thead><tr>")
    html_tabela.append(
        "<th style='background-color:#1a1f29; color:#d1d5db; border:1px solid #26313d; padding:0.65rem 0.75rem;'></th>"
    )

    for j in range(matriz.shape[1]):
        html_tabela.append(
            f"<th style='background-color:#1a1f29; color:#d1d5db; border:1px solid #26313d; padding:0.65rem 0.75rem; text-align:left;'>Coluna {j + 1}</th>"
        )

    html_tabela.append("</tr></thead>")

    # criar corpo da tabela
    html_tabela.append("<tbody>")

    for i in range(matriz.shape[0]):
        html_tabela.append("<tr>")
        html_tabela.append(
            f"<th style='background-color:#111820; color:#d1d5db; border:1px solid #26313d; padding:0.65rem 0.75rem; text-align:left;'>Linha {i + 1}</th>"
        )

        for j in range(matriz.shape[1]):
            valor = html.escape(formatar_numero(matriz[i, j]))
            # buscar o estilo correto da celula atual
            estilo = estilo_da_celula(
                matriz,
                i,
                j,
                destacar_zero,
                linhas_cobertas,
                colunas_cobertas,
                atribuicoes,
            )
            html_tabela.append(f"<td style='{estilo}'>{valor}</td>")

        html_tabela.append("</tr>")

    html_tabela.append("</tbody></table>")

    # juntar todas as partes do HTML em um unico texto
    return "".join(html_tabela)


def exibir_matriz(
    matriz,
    titulo=None,
    descricao=None,
    destacar_zero=False,
    linhas_cobertas=None,
    colunas_cobertas=None,
    atribuicoes=None,
):
    # mostrar o titulo da matriz caso ele exista
    if titulo:
        st.markdown(f"**{titulo}**")

    # mostrar uma descricao curta caso ela exista
    if descricao:
        st.caption(descricao)

    # montar tabela HTML para controlar fundo e cor dos numeros
    tabela = montar_tabela_html(
        matriz,
        destacar_zero=destacar_zero,
        linhas_cobertas=linhas_cobertas,
        colunas_cobertas=colunas_cobertas,
        atribuicoes=atribuicoes,
    )

    # exibir a tabela usando HTML proprio
    st.markdown(tabela, unsafe_allow_html=True)
