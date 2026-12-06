"""Padrão dos códigos de localização."""

PRATELEIRAS = ["1", "2", "3"]
COLUNAS = list("ABCDEFGHIJKLMNOPQR")


def gerar_codigos_lote(
    prateleira: str, coluna_inicial: str, coluna_final: str
) -> list[str]:
    """Gera etiquetas da prateleira escolhida, por coluna e andar."""
    try:
        numero_prateleira = int(prateleira)
    except ValueError as erro:
        raise ValueError("a prateleira deve ser 1, 2 ou 3") from erro
    if numero_prateleira not in range(1, 4):
        raise ValueError("a prateleira deve ser 1, 2 ou 3")
    inicio = ord(coluna_inicial.upper()) - ord("A")
    fim = ord(coluna_final.upper()) - ord("A")
    if not 0 <= inicio <= fim <= ord("R") - ord("A"):
        raise ValueError("as colunas devem estar entre A e R, em ordem")
    return [
        f"{numero_prateleira:02d}-{andar}-{chr(ord('A') + coluna)}{andar}"
        for coluna in range(inicio, fim + 1)
        for andar in range(1, 6)
    ]
