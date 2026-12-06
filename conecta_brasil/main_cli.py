import sys
from grafo import Kruskal

rede_processada = None

def ler_arquivo(caminho):
    primeira_linha = True
    quantidade_municipios = 0
    conexoes = []

    with open(caminho, "r", encoding="utf-8") as arquivo:
        for linha in arquivo:
            texto = linha.strip()
            if not texto:
                continue

            partes = texto.split()

            if primeira_linha:
                quantidade_municipios = int(partes[0])
                primeira_linha = False
            else:
                origem = int(partes[0])
                destino = int(partes[1])
                custo = int(partes[2])
                conexoes.append((custo, origem, destino))

    return quantidade_municipios, conexoes

def exibir_saida(resultado):
    linhas = []

    linhas.append("\n=== CONECTA BRASIL ===\n")
    linhas.append(f"Municípios analisados: {resultado['municipios_analisados']}")
    linhas.append(f"Conexões disponíveis: {resultado['conexoes_disponiveis']}\n")
    linhas.append("Conexões selecionadas:\n")

    for conexao in resultado["conexoes_selecionadas"]:
        linhas.append(f"{conexao['origem']} - {conexao['destino']} | Custo: {conexao['custo']}")

    linhas.append("\n----------------------------\n")
    linhas.append(f"Total de conexões: {resultado['total_conexoes_selecionadas']}")
    linhas.append(f"Custo total: {resultado['custo_total']}\n")

    if resultado["viavel"]:
        economia_formatada = f"{resultado['economia_percentual']:.2f}%".replace(".", ",")
        linhas.append(f"Custo de todas as conexões: {resultado['custo_total_conexoes']}")
        linhas.append(f"Economia obtida: {resultado['economia_obtida']}")
        linhas.append(f"Economia percentual: {economia_formatada}\n")
        linhas.append(f"Situação: {resultado['situacao']}")
    else:
        linhas.append("Situação: REDE INVIÁVEL\n")
        linhas.append("Grupos isolados:")
        numero_grupo = 1
        for grupo in resultado["grupos_isolados"]:
            linhas.append(f"Grupo {numero_grupo}: {grupo}")
            numero_grupo = numero_grupo + 1

    texto_final = "\n".join(linhas) + "\n"
    print(texto_final)


def salvar_historico(historico):
    with open("historico.txt", "w", encoding="utf-8") as arquivo:
        total = len(historico)
        for i in range(total):
            item = historico[i]
            arquivo.write(f"Conexão: {item['origem']} - {item['destino']}\n")
            arquivo.write(f"Custo: {item['custo']}\n")
            arquivo.write(f"Grupos independentes restantes: {item['grupos_restantes']}\n")
            if i < total - 1:
                arquivo.write("\n")

def processar(caminho):
    global rede_processada

    try:
        quantidade_municipios, conexoes = ler_arquivo(caminho)

        rede_processada = Kruskal()
        resultado = rede_processada.processar(quantidade_municipios, conexoes)

        exibir_saida(resultado)
        salvar_historico(resultado["historico"])
    except Exception as e:
        print(f"Erro: {e}")

def consultar():
    if rede_processada is None:
        print("nenhuma rede foi processada ainda. execute processar primeiro.")
        return

    while True:
        entrada = input().strip()
        if not entrada:
            break

        try:
            partes = entrada.split()
            origem = int(partes[0])
            destino = int(partes[1])

            consulta = rede_processada.checar_conexao(origem, destino)
            print(consulta)
        except Exception as e:
            print(f"Erro: {e}")


if __name__ == "__main__":
    caminho = sys.argv[1] if len(sys.argv) > 1 else "rede.txt"
    processar(caminho)
    consultar()
