from collections import deque # importar fila para percorrer linhas na cobertura dos zeros

import numpy as np # biblioteca para trabalhar com matrizes numericas

# guardar tolerancia para tratar valores muito proximos de zero como zero
TOLERANCIA_ZERO = 1e-9

def copiar_matriz(matriz):
    # retornar None quando nao existir matriz para copiar
    if matriz is None:
        return None

    # criar uma copia em float para salvar no passo a passo
    return np.array(matriz, dtype=float).copy()


def zerar_residuos(matriz):
    # copiar a matriz para nao alterar o objeto original sem querer
    matriz = np.array(matriz, dtype=float).copy()

    # transformar valores muito pequenos em zero
    matriz[np.abs(matriz) < TOLERANCIA_ZERO] = 0.0

    return matriz


def registrar_passo(
    passos,
    etapa,
    descricao,
    matriz_antes=None,
    operacao=None,
    matriz_depois=None,
    observacao=None,
    linhas_cobertas=None,
    colunas_cobertas=None,
    menor_nao_coberto=None,
    **extras,
):
    # guardar cada passo como um dicionario
    passo = {
        "etapa": etapa,
        "descricao": descricao,
        "matriz_antes": copiar_matriz(matriz_antes),
        "operacao": operacao,
        "matriz_depois": copiar_matriz(matriz_depois),
        "observacao": observacao,
        "linhas_cobertas": list(linhas_cobertas or []),
        "colunas_cobertas": list(colunas_cobertas or []),
        "menor_nao_coberto": menor_nao_coberto,
    }

    # guardar informacoes extras de algum passo
    passo.update(extras)

    # adicionar o passo na lista principal
    passos.append(passo)

    return passo


def transformar_maximizacao(matriz_original):
    # transformar a matriz para resolver maximizacao como minimizacao
    matriz_original = np.array(matriz_original, dtype=float)

    # pegar o maior valor da matriz original
    maior_valor = float(np.max(matriz_original))

    # fazer valores altos virarem custos baixos
    matriz_transformada = maior_valor - matriz_original

    return zerar_residuos(matriz_transformada), maior_valor


def reduzir_linhas(matriz):
    # converter a matriz para float antes das contas
    matriz = np.array(matriz, dtype=float)

    # encontrar o menor valor de cada linha
    menores_linhas = np.min(matriz, axis=1)

    # subtrair o menor valor de cada linha dos valores da mesma linha
    matriz_reduzida = matriz - menores_linhas.reshape(-1, 1)

    return zerar_residuos(matriz_reduzida), menores_linhas.tolist()


def reduzir_colunas(matriz):
    # converter a matriz para float antes das contas
    matriz = np.array(matriz, dtype=float)

    # encontrar o menor valor de cada coluna
    menores_colunas = np.min(matriz, axis=0)

    # subtrair o menor valor de cada coluna dos valores da mesma coluna
    matriz_reduzida = matriz - menores_colunas

    return zerar_residuos(matriz_reduzida), menores_colunas.tolist()


def encontrar_zeros(matriz):
    # garantir que a matriz esteja no formato numerico
    matriz = np.array(matriz, dtype=float)
    zeros = []

    # percorrer cada posicao procurando valores iguais ou proximos de zero
    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            if abs(matriz[i, j]) < TOLERANCIA_ZERO:
                zeros.append((i, j))

    return zeros


def montar_grafo_de_zeros(matriz):
    # criar uma lista de colunas com zero para cada linha
    matriz = np.array(matriz, dtype=float)
    quantidade_linhas = matriz.shape[0]
    zeros_por_linha = [[] for _ in range(quantidade_linhas)]

    # guardar a coluna de cada zero na linha correspondente
    for linha, coluna in encontrar_zeros(matriz):
        zeros_por_linha[linha].append(coluna)

    # ordenar para deixar o resultado previsivel
    for colunas in zeros_por_linha:
        colunas.sort()

    return zeros_por_linha


def encontrar_emparelhamento_maximo(zeros_por_linha, quantidade_colunas, ordem_linhas=None):
    # guardar qual coluna foi escolhida para cada linha
    quantidade_linhas = len(zeros_por_linha)
    linha_para_coluna = [-1] * quantidade_linhas

    # guardar qual linha esta usando cada coluna
    coluna_para_linha = [-1] * quantidade_colunas

    # usar a ordem normal caso nenhuma ordem seja passada
    if ordem_linhas is None:
        ordem_linhas = list(range(quantidade_linhas))

    def tentar_ligar(linha, colunas_visitadas):
        # tentar escolher uma coluna zerada para a linha atual
        for coluna in zeros_por_linha[linha]:
            if colunas_visitadas[coluna]:
                continue

            # marcar a coluna como visitada nesta tentativa
            colunas_visitadas[coluna] = True

            # descobrir se a coluna esta livre ou ocupada
            linha_que_ocupa_coluna = coluna_para_linha[coluna]

            # verificar se a coluna esta livre
            coluna_livre = linha_que_ocupa_coluna == -1

            # tentar realocar a linha antiga caso a coluna esteja ocupada
            pode_realocar = (
                not coluna_livre
                and tentar_ligar(linha_que_ocupa_coluna, colunas_visitadas)
            )

            if coluna_livre or pode_realocar:
                linha_para_coluna[linha] = coluna
                coluna_para_linha[coluna] = linha
                return True

        return False

    # contar quantos pares linha-coluna foram formados
    tamanho_emparelhamento = 0

    for linha in ordem_linhas:
        colunas_visitadas = [False] * quantidade_colunas

        if tentar_ligar(linha, colunas_visitadas):
            tamanho_emparelhamento += 1

    return linha_para_coluna, coluna_para_linha, tamanho_emparelhamento


def encontrar_cobertura_minima_zeros(matriz):
    # encontrar linhas e colunas que cobrem todos os zeros
    matriz = np.array(matriz, dtype=float)
    quantidade_linhas, quantidade_colunas = matriz.shape
    zeros_por_linha = montar_grafo_de_zeros(matriz)

    # encontrar primeiro o maior conjunto de zeros independentes
    linha_para_coluna, coluna_para_linha, tamanho_emparelhamento = (
        encontrar_emparelhamento_maximo(zeros_por_linha, quantidade_colunas)
    )

    # comecar pelas linhas que nao conseguiram par
    linhas_sem_par = [
        linha
        for linha in range(quantidade_linhas)
        if linha_para_coluna[linha] == -1
    ]

    # marcar linhas e colunas visitadas no grafo de zeros
    linhas_visitadas = set(linhas_sem_par)
    colunas_visitadas = set()
    fila = deque(linhas_sem_par)

    # caminhar alternando zeros usados e zeros nao usados
    while fila:
        linha = fila.popleft()

        for coluna in zeros_por_linha[linha]:
            zero_nao_usado = linha_para_coluna[linha] != coluna

            if zero_nao_usado and coluna not in colunas_visitadas:
                colunas_visitadas.add(coluna)
                linha_emparelhada = coluna_para_linha[coluna]

                if linha_emparelhada != -1 and linha_emparelhada not in linhas_visitadas:
                    linhas_visitadas.add(linha_emparelhada)
                    fila.append(linha_emparelhada)

    # montar cobertura com linhas nao visitadas e colunas visitadas
    linhas_cobertas = sorted(set(range(quantidade_linhas)) - linhas_visitadas)
    colunas_cobertas = sorted(colunas_visitadas)
    quantidade_tracos = len(linhas_cobertas) + len(colunas_cobertas)

    # guardar os pares encontrados para mostrar no passo a passo
    emparelhamento = [
        (linha, coluna)
        for linha, coluna in enumerate(linha_para_coluna)
        if coluna != -1
    ]

    return {
        "linhas_cobertas": linhas_cobertas,
        "colunas_cobertas": colunas_cobertas,
        "quantidade_tracos": quantidade_tracos,
        "zeros": encontrar_zeros(matriz),
        "emparelhamento": emparelhamento,
        "tamanho_emparelhamento": tamanho_emparelhamento,
    }


def ajustar_matriz(matriz, linhas_cobertas, colunas_cobertas):
    # preparar os dados para verificacoes mais simples
    matriz = np.array(matriz, dtype=float)
    linhas_cobertas = set(linhas_cobertas)
    colunas_cobertas = set(colunas_cobertas)
    valores_nao_cobertos = []

    # procurar elementos que nao estao cobertos por linha ou coluna
    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            if i not in linhas_cobertas and j not in colunas_cobertas:
                valores_nao_cobertos.append(matriz[i, j])

    if not valores_nao_cobertos:
        raise ValueError("Nao ha elementos nao cobertos para ajustar.")

    # guardar o menor valor nao coberto para ajustar a matriz
    menor_nao_coberto = float(np.min(valores_nao_cobertos))
    matriz_ajustada = matriz.copy()

    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            nao_coberto = i not in linhas_cobertas and j not in colunas_cobertas
            cruzamento = i in linhas_cobertas and j in colunas_cobertas

            # subtrair o menor valor dos elementos nao cobertos
            if nao_coberto:
                matriz_ajustada[i, j] -= menor_nao_coberto

            # somar o menor valor nos cruzamentos dos tracos
            elif cruzamento:
                matriz_ajustada[i, j] += menor_nao_coberto

    return zerar_residuos(matriz_ajustada), menor_nao_coberto


def calcular_total_original(matriz_original, atribuicoes):
    # calcular o total usando sempre a matriz original digitada pelo usuario
    matriz_original = np.array(matriz_original, dtype=float)
    total = 0.0

    for linha, coluna in atribuicoes:
        total += matriz_original[linha, coluna]

    return float(total)


def encontrar_atribuicao_otima(matriz):
    # escolher zeros sem repetir linha nem coluna
    matriz = np.array(matriz, dtype=float)
    quantidade_linhas, quantidade_colunas = matriz.shape
    zeros_por_linha = montar_grafo_de_zeros(matriz)

    # comecar pelas linhas com menos opcoes de zero
    ordem_linhas = sorted(
        range(quantidade_linhas),
        key=lambda linha: (len(zeros_por_linha[linha]), linha),
    )

    # usar o mesmo emparelhamento para escolher os zeros finais
    linha_para_coluna, _, tamanho_emparelhamento = encontrar_emparelhamento_maximo(
        zeros_por_linha,
        quantidade_colunas,
        ordem_linhas=ordem_linhas,
    )

    if tamanho_emparelhamento < quantidade_linhas:
        raise ValueError("Nao foi possivel encontrar uma atribuicao completa.")

    # transformar a lista em pares de linha e coluna
    atribuicoes = [
        (linha, coluna)
        for linha, coluna in enumerate(linha_para_coluna)
    ]

    return sorted(atribuicoes)




def executar_metodo_hungaro(matriz_original, tipo_problema="Minimizacao"):
    # converter a entrada para matriz numerica
    matriz_original = np.array(matriz_original, dtype=float)

    # verificar se a matriz e quadrada
    matriz_nao_quadrada = (
        matriz_original.ndim != 2
        or matriz_original.shape[0] != matriz_original.shape[1]
    )

    if matriz_nao_quadrada:
        raise ValueError("A matriz precisa ser quadrada.")

    # guardar informacoes iniciais do algoritmo
    tamanho = matriz_original.shape[0]
    tipo_normalizado = str(tipo_problema).strip().lower()
    problema_eh_maximizacao = tipo_normalizado.startswith("max")
    passos = []

    registrar_passo(
        passos,
        etapa="Matriz original",
        descricao="Comecamos com a matriz informada pelo usuario.",
        matriz_depois=matriz_original,
        observacao="O total final sera calculado usando estes valores originais.",
    )

    # transformar maximizacao em minimizacao quando necessario
    if problema_eh_maximizacao:
        matriz_trabalho, maior_valor = transformar_maximizacao(matriz_original)

        registrar_passo(
            passos,
            etapa="Transformacao da maximizacao",
            descricao="Transformamos ganhos em custos para aplicar o metodo.",
            matriz_antes=matriz_original,
            operacao=f"Cada valor virou {maior_valor} - valor_original.",
            matriz_depois=matriz_trabalho,
            observacao="Assim, os maiores ganhos viram os menores custos.",
            maior_valor=maior_valor,
        )
    else:
        matriz_trabalho = matriz_original.copy()

    # fazer primeira etapa reduzindo as linhas
    matriz_antes = matriz_trabalho.copy()
    matriz_trabalho, menores_linhas = reduzir_linhas(matriz_trabalho)

    registrar_passo(
        passos,
        etapa="Reducao das linhas",
        descricao="Subtraimos o menor valor de cada linha.",
        matriz_antes=matriz_antes,
        operacao="Menores das linhas: " + ", ".join(map(str, menores_linhas)),
        matriz_depois=matriz_trabalho,
        menores_linhas=menores_linhas,
        observacao="Essa etapa cria pelo menos um zero em cada linha.",
    )

    # fazer segunda etapa reduzindo as colunas
    matriz_antes = matriz_trabalho.copy()
    matriz_trabalho, menores_colunas = reduzir_colunas(matriz_trabalho)

    registrar_passo(
        passos,
        etapa="Reducao das colunas",
        descricao="Subtraimos o menor valor de cada coluna.",
        matriz_antes=matriz_antes,
        operacao="Menores das colunas: " + ", ".join(map(str, menores_colunas)),
        matriz_depois=matriz_trabalho,
        menores_colunas=menores_colunas,
        observacao="Essa etapa cria mais zeros para a escolha final.",
    )

    # definir limite simples para evitar loop infinito
    limite_iteracoes = tamanho * tamanho + 10

    for numero_iteracao in range(1, limite_iteracoes + 1):
        # cobrir todos os zeros com o menor numero de linhas e colunas
        cobertura = encontrar_cobertura_minima_zeros(matriz_trabalho)
        quantidade_tracos = cobertura["quantidade_tracos"]

        registrar_passo(
            passos,
            etapa=f"Cobertura dos zeros - Iteracao {numero_iteracao}",
            descricao="Cobrimos todos os zeros usando a menor quantidade de tracos.",
            matriz_depois=matriz_trabalho,
            linhas_cobertas=cobertura["linhas_cobertas"],
            colunas_cobertas=cobertura["colunas_cobertas"],
            zeros=cobertura["zeros"],
            emparelhamento=cobertura["emparelhamento"],
            quantidade_tracos=quantidade_tracos,
            observacao=f"Foram usados {quantidade_tracos} traco(s).",
        )

        # verificar se a quantidade de tracos ja indica solucao otima
        if quantidade_tracos == tamanho:
            registrar_passo(
                passos,
                etapa="Teste de otimalidade",
                descricao="A quantidade de tracos e igual ao tamanho da matriz.",
                matriz_depois=matriz_trabalho,
                observacao="Ja existe uma solucao otima entre os zeros.",
                quantidade_tracos=quantidade_tracos,
            )
            break

        # ajustar a matriz caso a solucao ainda nao seja otima
        registrar_passo(
            passos,
            etapa="Teste de otimalidade",
            descricao="A quantidade de tracos ainda e menor que o tamanho da matriz.",
            matriz_depois=matriz_trabalho,
            linhas_cobertas=cobertura["linhas_cobertas"],
            colunas_cobertas=cobertura["colunas_cobertas"],
            observacao="Ainda faltam zeros independentes. Vamos ajustar a matriz.",
            quantidade_tracos=quantidade_tracos,
        )

        matriz_antes = matriz_trabalho.copy()
        matriz_trabalho, menor_nao_coberto = ajustar_matriz(
            matriz_trabalho,
            cobertura["linhas_cobertas"],
            cobertura["colunas_cobertas"],
        )

        registrar_passo(
            passos,
            etapa=f"Ajuste da matriz - Iteracao {numero_iteracao}",
            descricao="Usamos o menor valor nao coberto para criar novos zeros.",
            matriz_antes=matriz_antes,
            matriz_depois=matriz_trabalho,
            linhas_cobertas=cobertura["linhas_cobertas"],
            colunas_cobertas=cobertura["colunas_cobertas"],
            menor_nao_coberto=menor_nao_coberto,
            observacao="Depois do ajuste, repetimos a cobertura dos zeros.",
        )
    else:
        raise RuntimeError("O algoritmo atingiu o limite de iteracoes.")

    # escolher as posicoes finais usando zeros independentes
    atribuicoes_finais = encontrar_atribuicao_otima(matriz_trabalho)

    # calcular o total com os valores originais
    total_original = calcular_total_original(matriz_original, atribuicoes_finais)

    registrar_passo(
        passos,
        etapa="Escolha final das atribuicoes",
        descricao="Escolhemos zeros sem repetir linhas nem colunas.",
        matriz_depois=matriz_trabalho,
        atribuicoes=atribuicoes_finais,
        observacao="Cada linha foi ligada a exatamente uma coluna.",
    )

    registrar_passo(
        passos,
        etapa="Resultado final",
        descricao="Calculamos o total usando a matriz original.",
        matriz_depois=matriz_original,
        atribuicoes=atribuicoes_finais,
        total=total_original,
        observacao=(
            "Valor total maximo encontrado."
            if problema_eh_maximizacao
            else "Custo total minimo encontrado."
        ),
    )

    # devolver tudo que a interface precisa para mostrar o resultado
    return {
        "tipo_problema": "Maximizacao" if problema_eh_maximizacao else "Minimizacao",
        "matriz_original": matriz_original,
        "matriz_final_algoritmo": matriz_trabalho,
        "passos": passos,
        "atribuicoes_finais": atribuicoes_finais,
        "total": total_original,
    }





