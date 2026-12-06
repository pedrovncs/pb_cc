import argparse
from pathlib import Path
import random

# comando: python3 gerar_txt.py 200022 --seed 666 --taxa-repetidos 0.13

BASE_DIR = Path(__file__).resolve().parent
CHUNK_SIZE = 50_000

def _escrever_arquivo(caminho: str | Path, valores: list[int]) -> None:
    """Grava os inteiros formatados como USR-XXXXXXXX em blocos no arquivo."""
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        for i in range(0, len(valores), CHUNK_SIZE):
            f.writelines(f"USR-{v:08X}\n" for v in valores[i : i + CHUNK_SIZE])


def gerar_arquivos(
    n: int,
    caminho_historico: str | Path = BASE_DIR / "historico.txt",
    caminho_consultas: str | Path = BASE_DIR / "consultas.txt",
    taxa_repetidos: float = 0.2,
    seed: int | None = None,
) -> tuple[int, int, int]:
    """Gera historico.txt (n linhas) e consultas.txt (n // 4 linhas) com mistura de repetidos e novos."""
    if n < 0:
        raise ValueError("n deve ser um inteiro não negativo.")
    if not 0.0 <= taxa_repetidos <= 1.0:
        raise ValueError("taxa_repetidos deve estar entre 0.0 e 1.0.")

    qtd_consultas = n // 4
    qtd_repetidos = round(qtd_consultas * taxa_repetidos)
    qtd_novos = qtd_consultas - qtd_repetidos

    rng = random.Random(seed)
    pool = rng.sample(range(1 << 32), n + qtd_novos)
    historico_vals = pool[:n]
    novos_vals = pool[n:]

    repetidos_vals = rng.sample(historico_vals, qtd_repetidos)
    consultas_vals = repetidos_vals + novos_vals
    rng.shuffle(consultas_vals)

    caminho_historico = BASE_DIR / caminho_historico
    caminho_consultas = BASE_DIR / caminho_consultas

    _escrever_arquivo(caminho_historico, historico_vals)
    _escrever_arquivo(caminho_consultas, consultas_vals)

    return qtd_consultas, qtd_repetidos, qtd_novos


def main() -> None:
    """Analisa argumentos de linha de comando e gera os arquivos de histórico e consultas."""
    parser = argparse.ArgumentParser(
        description="Gera historico.txt e consultas.txt com entradas no formato USR-XXXXXXXX."
    )
    parser.add_argument("n", type=int, help="Número de linhas do histórico")
    parser.add_argument(
        "--historico",
        default="historico.txt",
        help="Caminho do arquivo de histórico (padrão: historico.txt)",
    )
    parser.add_argument(
        "--consultas",
        default="consultas.txt",
        help="Caminho do arquivo de consultas (padrão: consultas.txt)",
    )
    parser.add_argument(
        "--taxa-repetidos",
        type=float,
        default=0.5,
        help="Proporção de entradas repetidas nas consultas entre 0 e 1 (padrão: 0.5)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Semente opcional para reprodutibilidade",
    )
    args = parser.parse_args()

    caminho_historico = BASE_DIR / args.historico
    caminho_consultas = BASE_DIR / args.consultas

    qtd_consultas, qtd_repetidos, qtd_novos = gerar_arquivos(
        args.n,
        caminho_historico,
        caminho_consultas,
        args.taxa_repetidos,
        args.seed,
    )

    pct_rep = (qtd_repetidos / qtd_consultas * 100) if qtd_consultas else 0.0
    pct_novos = (qtd_novos / qtd_consultas * 100) if qtd_consultas else 0.0

    print(f"Arquivo '{caminho_historico}' gerado com {args.n} linhas.")
    print(f"Arquivo '{caminho_consultas}' gerado com {qtd_consultas} linhas:")
    print(f"  - Repetidos (no historico): {qtd_repetidos} ({pct_rep:.2f}%)")
    print(f"  - Novos (fora do historico): {qtd_novos} ({pct_novos:.2f}%)")


if __name__ == "__main__":
    main()
