from flask import Flask, request
from grafo import Kruskal

app = Flask(__name__)
rede_processada = None

def ler_arquivo(stream):
    primeira_linha = True
    quantidade_municipios = 0
    conexoes = []

    for linha in stream:
        texto = linha.decode("utf-8").strip()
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

@app.post("/processar")
def processar():
    global rede_processada

    try:
        arquivo = request.files["arquivo"]
        quantidade_municipios, conexoes = ler_arquivo(arquivo.stream)

        rede_processada = Kruskal()
        resultado = rede_processada.processar(quantidade_municipios, conexoes)

        exibir_saida(resultado)
        salvar_historico(resultado["historico"])
    except Exception as e:
        return {"error": str(e)}, 500

    return {
        "municipios_analisados": resultado["municipios_analisados"],
        "conexoes_disponiveis": resultado["conexoes_disponiveis"],
        #"conexoes_selecionadas": resultado["conexoes_selecionadas"],
        "total_conexoes_selecionadas": resultado["total_conexoes_selecionadas"],
        "conexoes_descartadas": resultado["conexoes_descartadas"],
        "custo_total": resultado["custo_total"],
        "custo_total_conexoes": resultado["custo_total_conexoes"],
        "economia_obtida": resultado["economia_obtida"],
        "economia_percentual": resultado["economia_percentual"],
        "situacao": resultado["situacao"],
        "grupos_isolados": resultado["grupos_isolados"],
        "tempo_processamento": f"{resultado['tempo_segundos']:.6f}s",
        "memoria_atual_mb": f"{resultado['memoria_atual_mb']:.4f} Mb",
        "memoria_pico_mb": f"{resultado['memoria_pico_mb']:.4f} Mb"
    }, 200

@app.post("/consultar")
def consultar():
    if rede_processada is None:
        return {"erro": "nenhuma rede foi processada ainda. envie uma requisicao em /processar primeiro."}, 400

    try:
        origem = int(request.form["origem"])
        destino = int(request.form["destino"])

        consulta = rede_processada.checar_conexao(origem, destino)
    except Exception as e:
        return {"error": str(e)}, 500

    return consulta, 200


if __name__ == "__main__":
    app.run()