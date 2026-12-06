import argparse
import random

# comandos
#  python gerar_txt.py --municipios 100 --arestas 500 --arquivo A.txt
#   python gerar_txt.py --municipios 5000 --arestas 25000 --arquivo B.txt
#   python gerar_txt.py --municipios 50000 --arestas 250000 --arquivo C.txt
#   python gerar_txt.py --municipios 100 --arestas 300 --inviavel --arquivo desconexo.txt
#   python gerar_txt.py --municipios 100000 --arestas 550000 --arquivo gigante.txt

#tambem funciona:
#--peso-min x --peso-max x --seed x
def criar_arvore_conectada(inicio, fim, limite_arestas, peso_min, peso_max):
    # Cria conexoes suficientes para garantir que todos os municipios
    # entre 'inicio' e 'fim' fiquem ligados entre si.
    municipios = list(range(inicio, fim + 1))
    random.shuffle(municipios)

    arestas = []
    for i in range(1, len(municipios)):
        if len(arestas) >= limite_arestas:
            break

        indice_anterior = random.randint(0, i - 1)
        origem = municipios[indice_anterior]
        destino = municipios[i]
        custo = random.randint(peso_min, peso_max)
        arestas.append((origem, destino, custo))

    return arestas


def criar_aresta_aleatoria(inicio, fim, peso_min, peso_max):
    origem = random.randint(inicio, fim)
    destino = random.randint(inicio, fim)

    while destino == origem:
        destino = random.randint(inicio, fim)

    custo = random.randint(peso_min, peso_max)
    return (origem, destino, custo)


def gerar_arquivo_rede(
    nome_arquivo,
    quantidade_municipios,
    quantidade_arestas,
    viavel=True,
    peso_min=1,
    peso_max=100,
    seed=42
):
    random.seed(seed)
    arestas = []

    if viavel:
        if quantidade_arestas < quantidade_municipios - 1:
            raise ValueError(
                "Para gerar uma rede viavel, a quantidade de arestas deve ser "
                "pelo menos (quantidade_municipios - 1)."
            )

        # 1. Garante que todos os municipios fiquem conectados (N - 1 arestas).
        arestas = criar_arvore_conectada(
            1, quantidade_municipios, quantidade_arestas, peso_min, peso_max
        )

        # 2. Preenche o restante com conexoes aleatorias (podendo gerar ciclos e paralelas).
        while len(arestas) < quantidade_arestas:
            nova_aresta = criar_aresta_aleatoria(1, quantidade_municipios, peso_min, peso_max)
            arestas.append(nova_aresta)
    else:
        if quantidade_municipios < 2:
            raise ValueError("Para gerar uma rede inviavel, sao necessarios pelo menos 2 municipios.")

        # Divide os municipios em dois blocos separados que nunca terao ligacao entre si.
        meio = quantidade_municipios // 2
        grupo1_inicio = 1
        grupo1_fim = meio
        grupo2_inicio = meio + 1
        grupo2_fim = quantidade_municipios

        # Conecta cada bloco internamente (respeitando o limite total de arestas).
        arestas_grupo1 = criar_arvore_conectada(
            grupo1_inicio, grupo1_fim, quantidade_arestas, peso_min, peso_max
        )
        arestas.extend(arestas_grupo1)

        restantes = quantidade_arestas - len(arestas)
        if restantes > 0:
            arestas_grupo2 = criar_arvore_conectada(
                grupo2_inicio, grupo2_fim, restantes, peso_min, peso_max
            )
            arestas.extend(arestas_grupo2)

        # Descobre quais blocos tem pelo menos 2 municipios para receber arestas extras.
        blocos_validos = []
        if grupo1_fim > grupo1_inicio:
            blocos_validos.append((grupo1_inicio, grupo1_fim))
        if grupo2_fim > grupo2_inicio:
            blocos_validos.append((grupo2_inicio, grupo2_fim))

        # Preenche o restante mantendo cada conexao estritamente dentro do mesmo bloco.
        if len(blocos_validos) > 0:
            while len(arestas) < quantidade_arestas:
                bloco = random.choice(blocos_validos)
                nova_aresta = criar_aresta_aleatoria(bloco[0], bloco[1], peso_min, peso_max)
                arestas.append(nova_aresta)

    # Embaralha a ordem das linhas no arquivo para nao deixar a arvore inicial toda no topo.
    random.shuffle(arestas)

    with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"{quantidade_municipios} {len(arestas)}\n")
        for aresta in arestas:
            origem = aresta[0]
            destino = aresta[1]
            custo = aresta[2]
            arquivo.write(f"{origem} {destino} {custo}\n")

    print(f"Arquivo '{nome_arquivo}' gerado com sucesso!")
    print(f"Municipios: {quantidade_municipios} | Arestas: {len(arestas)} | Viavel: {viavel}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gerador de arquivos de rede para o projeto Conecta Brasil.")

    parser.add_argument("--municipios", type=int, required=True, help="Quantidade de municipios (N).")
    parser.add_argument("--arestas", type=int, required=True, help="Quantidade de conexoes (M).")
    parser.add_argument("--arquivo", default="rede.txt", help="Nome do arquivo de saida (padrao: rede.txt).")
    parser.add_argument("--inviavel", action="store_true", help="Se informado, gera uma rede desconectada.")
    parser.add_argument("--peso-min", type=int, default=1, help="Custo minimo das conexoes (padrao: 1).")
    parser.add_argument("--peso-max", type=int, default=100, help="Custo maximo das conexoes (padrao: 100).")
    parser.add_argument("--seed", type=int, default=42, help="Seed de aleatoriedade (padrao: 42).")

    args = parser.parse_args()

    rede_viavel = not args.inviavel

    gerar_arquivo_rede(
        nome_arquivo=args.arquivo,
        quantidade_municipios=args.municipios,
        quantidade_arestas=args.arestas,
        viavel=rede_viavel,
        peso_min=args.peso_min,
        peso_max=args.peso_max,
        seed=args.seed
    )