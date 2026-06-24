# guardar exemplos prontos para testar a aplicacao

EXEMPLO_MINIMIZACAO = {
    "nome": "Exemplo 4x4 de minimizacao",
    "tipo": "Minimizacao",
    "matriz": [
        [82, 83, 69, 92],
        [77, 37, 49, 92],
        [11, 69, 5, 86],
        [8, 9, 98, 23],
    ],
}

EXEMPLO_MAXIMIZACAO = {
    "nome": "Exemplo 4x4 de maximizacao",
    "tipo": "Maximizacao",
    "matriz": [
        [62, 75, 80, 93],
        [80, 78, 85, 97],
        [72, 86, 87, 88],
        [75, 90, 78, 91],
    ],
}


def obter_exemplos():
    # devolver a lista usada pelo selectbox do Streamlit
    return [EXEMPLO_MINIMIZACAO, EXEMPLO_MAXIMIZACAO]
