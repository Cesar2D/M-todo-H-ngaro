import streamlit as st # biblioteca para o front end

from exemplos import obter_exemplos # chamar o arquivo exemplos.py
from hungaro import executar_metodo_hungaro # chamar o arquivo hungaro.py
from validacoes import validar_matriz_completa, validar_tamanho_matriz # chamar o arquivo validacoes.py
from visualizacao import exibir_matriz, formatar_numero # chamar o arquivo visualizacao.py


# carregar lista de exemplos a partir do arquivo exemplos.py
EXEMPLOS = obter_exemplos()

# guardar opcoes dos problemas do Metodo Hungaro
TIPOS_PROBLEMA = ["Minimizacao", "Maximizacao"]


def inicializar_estado():
    # inicializar variaveis principais do Streamlit
    valores_iniciais = {
        "campo_tamanho": "",
        "tamanho_matriz": None,
        "tipo_problema": TIPOS_PROBLEMA[0],
        "resultado": None,
        "mensagens_erro": [],
        "mensagem_sucesso": "",
        "exemplo_escolhido": EXEMPLOS[0]["nome"],
    }

    # inicializar variaveis no st.session_state caso ainda nao existam
    for chave, valor in valores_iniciais.items():
        if chave not in st.session_state:
            st.session_state[chave] = valor

    # corrigir o tipo de problema caso tenha sido salvo com texto antigo
    tipo_atual = str(st.session_state["tipo_problema"]).lower()

    if st.session_state["tipo_problema"] not in TIPOS_PROBLEMA:
        st.session_state["tipo_problema"] = (
            "Maximizacao" if tipo_atual.startswith("max") else "Minimizacao"
        )

    # garantir a selecao de uma opcao para prosseguir
    nomes_exemplos = [exemplo["nome"] for exemplo in EXEMPLOS]

    if st.session_state["exemplo_escolhido"] not in nomes_exemplos:
        st.session_state["exemplo_escolhido"] = nomes_exemplos[0]


def aplicar_estilo_visual():
    # aplicar CSS principal do site
    css = (
        "<style>"
        ".block-container {"
        "padding-top: 2rem;"
        "padding-bottom: 3rem;"
        "max-width: 1180px;"
        "}"
        "div[data-testid='stMetric'] {"
        "background: #10261a !important;"
        "border: 1px solid #2f855a !important;"
        "border-radius: 8px;"
        "padding: 0.75rem 1rem;"
        "}"
        "div[data-testid='stMetric'] * {"
        "color: #f0fff4 !important;"
        "}"
        ".etapa-texto {"
        "border-left: 4px solid #38a169;"
        "padding: 0.35rem 0 0.35rem 0.75rem;"
        "margin: 0.5rem 0 1rem 0;"
        "color: #d8f3dc;"
        "}"
        ".caixa-operacao {"
        "background: #10261a;"
        "border: 1px solid #2f855a;"
        "border-radius: 8px;"
        "color: #f0fff4;"
        "padding: 0.8rem 1rem;"
        "margin: 0.8rem 0;"
        "}"
        "</style>"
    )

    # enviar o CSS para o Streamlit
    st.markdown(
        css,
        unsafe_allow_html=True,
    )


def salvar_erro(mensagens):
    # limpar informacoes que nao devem aparecer depois de um erro

    # aceitar uma mensagem unica ou uma lista de mensagens
    if isinstance(mensagens, str):
        mensagens = [mensagens]

    # guardar os erros e limpar resultados antigos
    st.session_state["mensagens_erro"] = mensagens
    st.session_state["mensagem_sucesso"] = ""
    st.session_state["resultado"] = None


def salvar_sucesso(mensagem):
    # guardar mensagem de sucesso e apagar erros antigos
    st.session_state["mensagens_erro"] = []
    st.session_state["mensagem_sucesso"] = mensagem


def apagar_celulas_da_matriz():
    # remover do session_state todas as chaves dos campos da matriz preenchida
    for chave in list(st.session_state.keys()):
        if chave.startswith("celula_"):
            del st.session_state[chave]


def limpar_estado():
    # limpar os campos e voltar valores principais para o estado inicial
    apagar_celulas_da_matriz()
    st.session_state["campo_tamanho"] = ""
    st.session_state["tamanho_matriz"] = None
    st.session_state["tipo_problema"] = TIPOS_PROBLEMA[0]
    st.session_state["resultado"] = None
    salvar_sucesso("Campos limpos. Informe um novo tamanho para comecar.")


def gerar_matriz_vazia():
    # validar o tamanho digitado antes de criar os campos
    tamanho, erro = validar_tamanho_matriz(st.session_state.get("campo_tamanho"))

    if erro or tamanho is None:
        salvar_erro(erro)
        return

    # guardar o tamanho real da matriz gerada
    apagar_celulas_da_matriz()
    st.session_state["tamanho_matriz"] = tamanho
    st.session_state["resultado"] = None
    salvar_sucesso(f"Matriz {tamanho}x{tamanho} gerada.")

    # criar uma chave vazia para cada celula da matriz
    for i in range(tamanho):
        for j in range(tamanho):
            st.session_state[f"celula_{i}_{j}"] = ""


def carregar_exemplo():
    # descobrir qual exemplo o usuario escolheu
    nome_escolhido = st.session_state.get("exemplo_escolhido")
    exemplo = next(item for item in EXEMPLOS if item["nome"] == nome_escolhido)

    # ler os dados do exemplo
    matriz = exemplo["matriz"]
    tamanho = len(matriz)

    # preencher os controles principais da tela
    apagar_celulas_da_matriz()
    st.session_state["campo_tamanho"] = str(tamanho)
    st.session_state["tamanho_matriz"] = tamanho
    st.session_state["tipo_problema"] = exemplo["tipo"]
    st.session_state["resultado"] = None
    salvar_sucesso(f"{exemplo['nome']} carregado.")

    # copiar os valores do exemplo para as celulas da matriz
    for i in range(tamanho):
        for j in range(tamanho):
            st.session_state[f"celula_{i}_{j}"] = str(matriz[i][j])


def coletar_valores_matriz(tamanho):
    # criar matriz digitada pelo usuario como lista de listas
    valores = []

    for i in range(tamanho):
        linha = []

        for j in range(tamanho):
            linha.append(st.session_state.get(f"celula_{i}_{j}", ""))

        valores.append(linha)

    return valores


def resolver_passo_a_passo():
    # validar primeiro o tamanho digitado
    tamanho_digitado, erro = validar_tamanho_matriz(
        st.session_state.get("campo_tamanho")
    )

    if erro:
        salvar_erro(erro)
        return

    # verificar depois se a matriz ja foi gerada
    tamanho_matriz = st.session_state.get("tamanho_matriz")

    if tamanho_matriz is None:
        salvar_erro("Clique em Gerar matriz antes de resolver.")
        return

    # verificar se o tamanho digitado e igual ao tamanho da matriz na tela
    if tamanho_digitado != tamanho_matriz:
        salvar_erro("O tamanho mudou. Clique em Gerar matriz novamente.")
        return

    # coletar e validar todos os valores preenchidos
    valores_matriz = coletar_valores_matriz(tamanho_matriz)
    matriz_validada, erros = validar_matriz_completa(valores_matriz, tamanho_matriz)

    if erros:
        salvar_erro(erros)
        return

    # executar o Metodo Hungaro com a matriz validada
    try:
        resultado = executar_metodo_hungaro(
            matriz_validada,
            tipo_problema=st.session_state["tipo_problema"],
        )
    except Exception as erro:
        salvar_erro(f"Nao foi possivel resolver a matriz: {erro}")
        return

    # guardar o resultado para mostrar na tela quando tudo der certo
    st.session_state["resultado"] = resultado
    salvar_sucesso("Metodo Hungaro executado com sucesso.")


def mostrar_mensagens():
    # mostrar todos os erros encontrados
    for mensagem in st.session_state.get("mensagens_erro", []):
        st.error(mensagem)

    # mostrar sucesso apenas quando nao houver erro
    mensagem_sucesso = st.session_state.get("mensagem_sucesso")

    if mensagem_sucesso and not st.session_state.get("mensagens_erro"):
        st.success(mensagem_sucesso)


def mostrar_campos_matriz():
    # orientar o usuario caso a matriz ainda nao exista
    tamanho = st.session_state.get("tamanho_matriz")

    if tamanho is None:
        st.markdown(
            "<div class='caixa-operacao'>Informe um tamanho valido e clique em Gerar matriz.</div>",
            unsafe_allow_html=True, # permitir que o Streamlit interprete como HTML
        )
        return

    # criar os campos de entrada linha por linha
    st.subheader("Preenchimento da matriz")

    for i in range(tamanho):
        # mostrar na tela o numero da linha atual
        st.markdown(f"**Linha {i + 1}**")
        colunas = st.columns(tamanho) # criar colunas conforme o tamanho da matriz

        for j, coluna in enumerate(colunas):
            chave = f"celula_{i}_{j}" # criar variavel do campo selecionado para direcionar a celula especifica

            # verificar se a celula ainda nao existe no session_state
            if chave not in st.session_state:
                st.session_state[chave] = ""

            with coluna: # colocar o campo na coluna correspondente
                st.text_input(
                    label=f"L{i + 1}, C{j + 1}",
                    key=chave,
                    placeholder=f"Valor {i + 1},{j + 1}",
                )


def mostrar_resultado_resumido(resultado):
    # separar os dados importantes do resultado
    tipo_problema = resultado["tipo_problema"]
    total = resultado["total"]
    atribuicoes = resultado["atribuicoes_finais"]

    # definir o titulo do total conforme o tipo do problema
    if tipo_problema == "Maximizacao":
        rotulo_total = "Valor total maximo"
    else:
        rotulo_total = "Custo total minimo"

    # mostrar os dois indicadores principais
    st.subheader("Resultado final") # criar subtitulo
    coluna_total, coluna_tipo = st.columns(2) # criar duas colunas na interface do Streamlit
    coluna_total.metric(rotulo_total, formatar_numero(total)) # mostrar um card com o valor total formatado
    coluna_tipo.metric("Tipo de problema", tipo_problema) # exibir o tipo do problema

    # listar cada atribuicao escolhida
    st.markdown("**Atribuicoes escolhidas**") # mostrar texto na tela

    for linha, coluna in atribuicoes:
        valor = resultado["matriz_original"][linha, coluna]
        st.write(
            f"Linha {linha + 1} -> Coluna {coluna + 1}: valor = {formatar_numero(valor)}" # formatar para mostrar 1 no lugar de 0
        )

    # exibir a matriz original com a solucao destacada
    exibir_matriz(
        resultado["matriz_original"],
        titulo="Matriz original com a solucao destacada",
        atribuicoes=atribuicoes,
    )


def mostrar_passo(passo, numero):
    # criar uma aba para cada etapa do passo a passo
    with st.expander(f"{numero}. {passo['etapa']}", expanded=numero <= 3):
        # mostrar a explicacao principal da etapa
        st.markdown(
            f"<div class='etapa-texto'>{passo['descricao']}</div>",
            unsafe_allow_html=True,
        )

        # mostrar a conta ou operacao feita na etapa
        if passo.get("operacao"):
            st.markdown(
                f"<div class='caixa-operacao'>{passo['operacao']}</div>",
                unsafe_allow_html=True,
            )

        if passo.get("observacao"): # mostrar uma observacao sobre a etapa
            st.caption(passo["observacao"])

        # mostrar quantos tracos foram usados para cobrir os zeros
        if passo.get("quantidade_tracos") is not None:
            st.metric("Quantidade de tracos", passo["quantidade_tracos"])

        # mostrar o menor valor usado para ajustar a matriz
        if passo.get("menor_nao_coberto") is not None:
            st.metric(
                "Menor valor nao coberto",
                formatar_numero(passo["menor_nao_coberto"]),
            )

        # pegar as informacoes da matriz nesse passo
        matriz_antes = passo.get("matriz_antes")
        matriz_depois = passo.get("matriz_depois")
        atribuicoes = passo.get("atribuicoes")
        linhas_cobertas = passo.get("linhas_cobertas", [])
        colunas_cobertas = passo.get("colunas_cobertas", [])

        # mostrar as duas matrizes caso exista antes e depois
        if matriz_antes is not None and matriz_depois is not None:
            coluna_antes, coluna_depois = st.columns(2)

            # mostrar a matriz antes da etapa
            with coluna_antes:
                exibir_matriz(matriz_antes, titulo="Antes")

            # mostrar a matriz depois da etapa
            with coluna_depois:
                exibir_matriz(
                    matriz_depois,
                    titulo="Depois",
                    destacar_zero=True,
                    linhas_cobertas=linhas_cobertas,
                    colunas_cobertas=colunas_cobertas,
                    atribuicoes=atribuicoes,
                )

        # mostrar apenas uma matriz caso exista somente matriz depois
        elif matriz_depois is not None:
            exibir_matriz(
                matriz_depois,
                titulo="Matriz da etapa",
                destacar_zero=True,
                linhas_cobertas=linhas_cobertas,
                colunas_cobertas=colunas_cobertas,
                atribuicoes=atribuicoes,
            )

        # mostrar as posicoes escolhidas nessa etapa
        if atribuicoes:
            st.markdown("**Posicoes escolhidas**")

            # percorrer cada posicao escolhida
            for linha, coluna in atribuicoes:
                st.write(f"Linha {linha + 1} -> Coluna {coluna + 1}")


def mostrar_passo_a_passo(resultado):
    # mostrar a funcao passo a passo
    st.subheader("Passo a passo")

    for numero, passo in enumerate(resultado["passos"], start=1):
        mostrar_passo(passo, numero)


# ----- MAIN ----- #
def main():
    # configurar as informacoes principais da pagina
    st.set_page_config(
        page_title="Metodo Hungaro",
        page_icon="H",
        layout="wide",
    )

    # criar os valores iniciais e aplicar o estilo visual
    inicializar_estado()
    aplicar_estilo_visual()

    st.title("Metodo Hungaro passo a passo")  # mostrar o titulo principal da aplicacao

    # mostrar uma pequena explicacao sobre o objetivo da aplicacao
    st.write(
        "Resolva problemas de alocacao por minimizacao ou maximizacao "
        "acompanhando cada transformacao da matriz."
    )

    st.divider() # adicionar uma linha para separar as partes da tela

    st.subheader("1. Tamanho da matriz") # mostrar a primeira parte onde o usuario informa o tamanho da matriz

    # criar campo onde o usuario digita o tamanho da matriz
    st.text_input(
        "Digite o tamanho n da matriz quadrada n x n",
        key="campo_tamanho",
        placeholder="Exemplo: 4",
    )

    coluna_gerar, coluna_limpar = st.columns(2) # dividir a tela em duas colunas para os botoes

    # criar botao que gera os campos da matriz
    with coluna_gerar:
        st.button("Gerar matriz", on_click=gerar_matriz_vazia, use_container_width=True)

    # criar botao que limpa os campos e resultados
    with coluna_limpar:
        st.button("Limpar", on_click=limpar_estado, use_container_width=True)

    st.subheader("2. Exemplo pronto") # mostrar a segunda parte onde o usuario pode carregar um exemplo pronto
    nomes_exemplos = [exemplo["nome"] for exemplo in EXEMPLOS] # criar uma lista apenas com os nomes dos exemplos

    # criar caixa de selecao para escolher um exemplo
    st.selectbox(
        "Escolha um exemplo para preencher automaticamente",
        options=nomes_exemplos,
        key="exemplo_escolhido",
    )

    # criar botao que carrega os dados do exemplo escolhido
    st.button("Carregar exemplo", on_click=carregar_exemplo, use_container_width=True)
    mostrar_mensagens() # mostrar mensagens de erro ou sucesso

    st.divider() # adicionar uma separacao antes da proxima parte

    # mostrar a terceira parte onde o usuario escolhe o tipo do problema
    st.subheader("3. Tipo de problema")
    st.radio(
        "Escolha o objetivo",
        options=TIPOS_PROBLEMA,
        horizontal=True,
        key="tipo_problema",
    ) # escolher entre problema de minimizacao ou maximizacao

    mostrar_campos_matriz() # mostrar os campos da matriz para preenchimento
    st.divider() # adicionar uma separacao antes do botao de resolver

    # criar botao que valida os dados e executa o Metodo Hungaro
    st.button(
        "Resolver passo a passo",
        on_click=resolver_passo_a_passo,
        type="primary",
        use_container_width=True,
    )

    resultado = st.session_state.get("resultado") # buscar o resultado salvo depois da resolucao

    # mostrar o resumo e o passo a passo caso exista resultado
    if resultado:
        st.divider()
        mostrar_resultado_resumido(resultado)
        st.divider()
        mostrar_passo_a_passo(resultado)


if __name__ == "__main__":
    main()