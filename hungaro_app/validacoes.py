import math # biblioteca para validar numeros especiais
import re # biblioteca para validar o formato do texto digitado

import numpy as np # biblioteca para trabalhar com matriz numerica


def validar_tamanho_matriz(valor_tamanho):
    # verificar se o usuario informou algum valor
    if valor_tamanho is None or str(valor_tamanho).strip() == "":
        return None, "Informe o tamanho da matriz."

    # tentar transformar o valor digitado em numero inteiro
    try:
        tamanho = int(str(valor_tamanho).strip())
    except ValueError:
        return None, "O tamanho precisa ser um numero inteiro."

    # garantir que a matriz tenha pelo menos tamanho 2
    if tamanho < 2:
        return None, "O tamanho da matriz deve ser maior ou igual a 2."

    return tamanho, None


def validar_valor_numerico(valor_digitado):
    # verificar se a celula foi preenchida
    if valor_digitado is None or str(valor_digitado).strip() == "":
        return None, "O campo nao pode ficar vazio."

    # aceitar virgula ou ponto como separador decimal
    texto_original = str(valor_digitado).strip()

    # aceitar apenas numero comum sem letra e sem notacao cientifica
    if not re.fullmatch(r"[+-]?(\d+([,.]\d+)?|[,.]\d+)", texto_original):
        return None, "Digite apenas numeros comuns como 10 ou 2,5."

    # trocar virgula por ponto para o Python conseguir converter
    texto = texto_original.replace(",", ".")

    # tentar transformar o texto digitado em numero decimal
    try:
        valor = float(texto)
    except ValueError:
        return None, "Digite apenas numeros."

    # evitar valores que nao servem para calculo
    if not math.isfinite(valor):
        return None, "Digite um numero finito."

    return valor, None


def validar_matriz_completa(valores_matriz, tamanho_esperado):
    # criar lista para guardar todos os erros encontrados
    erros = []
    matriz_convertida = []

    # verificar se existe alguma matriz para validar
    if not valores_matriz:
        return None, ["A matriz ainda nao foi preenchida."]

    # verificar se a quantidade de linhas esta correta
    if len(valores_matriz) != tamanho_esperado:
        erros.append(f"A matriz deve ter {tamanho_esperado} linhas.")

    # percorrer cada linha e cada coluna da matriz
    for i, linha in enumerate(valores_matriz):
        linha_convertida = []

        # verificar se a linha tem a quantidade correta de colunas
        if len(linha) != tamanho_esperado:
            erros.append(f"A linha {i + 1} deve ter {tamanho_esperado} valores.")

        for j, valor_digitado in enumerate(linha):
            valor, erro = validar_valor_numerico(valor_digitado)

            # guardar a posicao caso a celula tenha erro
            if erro:
                erros.append(f"Linha {i + 1}, coluna {j + 1}: {erro}")
                linha_convertida.append(np.nan)
            else:
                linha_convertida.append(valor)

        matriz_convertida.append(linha_convertida)

    # parar a validacao caso exista algum erro
    if erros:
        return None, erros

    # converter a matriz validada para NumPy
    matriz = np.array(matriz_convertida, dtype=float)

    # garantir que a matriz seja quadrada
    if matriz.shape != (tamanho_esperado, tamanho_esperado):
        return None, ["A matriz precisa ser quadrada."]

    return matriz, []
