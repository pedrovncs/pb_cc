import time
import tracemalloc

class DisjointSet:
    def __init__(self, quantidade_municipios):
        self.quantidade = quantidade_municipios
        self.grupos_independentes = quantidade_municipios

        self.pai = []
        self.tamanho = []

        for i in range(quantidade_municipios + 1):
            self.pai.append(i)
            self.tamanho.append(1)
            
    def find(self, municipio):
        raiz = municipio
        while self.pai[raiz] != raiz:
            raiz = self.pai[raiz]

        atual = municipio
        while self.pai[atual] != raiz:
            proximo = self.pai[atual]
            self.pai[atual] = raiz
            atual = proximo

        return raiz

    def union(self, municipio_x, municipio_y):
        raiz_x = self.find(municipio_x)
        raiz_y = self.find(municipio_y)

        if raiz_x == raiz_y:
            return False

        if self.tamanho[raiz_x] < self.tamanho[raiz_y]:
            self.pai[raiz_x] = raiz_y
            self.tamanho[raiz_y] = self.tamanho[raiz_y] + self.tamanho[raiz_x]
        else:
            self.pai[raiz_y] = raiz_x
            self.tamanho[raiz_x] = self.tamanho[raiz_x] + self.tamanho[raiz_y]

        self.grupos_independentes = self.grupos_independentes - 1
        return True

    def is_conectado(self, municipio_x, municipio_y):
        raiz_x = self.find(municipio_x)
        raiz_y = self.find(municipio_y)
        return raiz_x == raiz_y

    def listar(self):
        grupos_por_raiz = {}

        for municipio in range(1, self.quantidade + 1):
            raiz = self.find(municipio)
            if raiz not in grupos_por_raiz:
                grupos_por_raiz[raiz] = []
                
            grupos_por_raiz[raiz].append(municipio)

        return list(grupos_por_raiz.values())

class Kruskal:
    def __init__(self):
        self.quantidade_municipios = 0
        self.disjoint_set = None
        self.adjacencias = {}
        self.resultado = None

    def processar(self, quantidade_municipios, conexoes, medir_memoria=True):
        if medir_memoria:
            tracemalloc.start()

        tempo_inicio = time.perf_counter()

        self.quantidade_municipios = quantidade_municipios
        self.disjoint_set = DisjointSet(quantidade_municipios)

        custo_total_conexoes = 0
        for conexao in conexoes:
            custo_total_conexoes = custo_total_conexoes + conexao[0]

        conexoes_ordenadas = conexoes.copy()
        conexoes_ordenadas.sort()

        conexoes_selecionadas = []
        historico = []
        custo_total = 0
        limite_conexoes = quantidade_municipios - 1

        for conexao in conexoes_ordenadas:
            if len(conexoes_selecionadas) == limite_conexoes:
                break

            custo = conexao[0]
            origem = conexao[1]
            destino = conexao[2]

            if origem == destino:
                continue

            grupo_origem = self.disjoint_set.find(origem)
            grupo_destino = self.disjoint_set.find(destino)

            if grupo_origem != grupo_destino:
                self.disjoint_set.union(origem, destino)

                custo_total = custo_total + custo

                conexoes_selecionadas.append({
                    "origem": origem,
                    "destino": destino,
                    "custo": custo
                })

                self.add_adjacencia(origem, destino, custo)

                historico.append({
                    "origem": origem,
                    "destino": destino,
                    "custo": custo,
                    "grupo_origem": grupo_origem,
                    "grupo_destino": grupo_destino,
                    "grupos_restantes": self.disjoint_set.grupos_independentes
                })

        total_disponiveis = len(conexoes)
        total_selecionadas = len(conexoes_selecionadas)
        total_descartadas = total_disponiveis - total_selecionadas

        eh_viavel = self.disjoint_set.grupos_independentes == 1

        if eh_viavel:
            situacao = "REDE COMPLETAMENTE CONECTADA"
            grupos_isolados = []
            economia_obtida = custo_total_conexoes - custo_total

            if custo_total_conexoes > 0:
                economia_percentual = (economia_obtida / custo_total_conexoes) * 100
            else:
                economia_percentual = 0.0
        else:
            situacao = "REDE INVIAVEL"
            grupos_isolados = self.disjoint_set.listar()
            economia_obtida = None
            economia_percentual = None

        tempo_fim = time.perf_counter()
        tempo_segundos = tempo_fim - tempo_inicio

        memoria_atual_mb = None
        memoria_pico_mb = None
        if medir_memoria:
            atual_bytes, pico_bytes = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            memoria_atual_mb = round(atual_bytes / (1024 * 1024), 4)
            memoria_pico_mb = round(pico_bytes / (1024 * 1024), 4)

        self.resultado = {
            "municipios_analisados": quantidade_municipios,
            "conexoes_disponiveis": total_disponiveis,
            "conexoes_selecionadas": conexoes_selecionadas,
            "total_conexoes_selecionadas": total_selecionadas,
            "conexoes_descartadas": total_descartadas,
            "custo_total": custo_total,
            "custo_total_conexoes": custo_total_conexoes,
            "economia_obtida": economia_obtida,
            "economia_percentual": round(economia_percentual, 2) if economia_percentual is not None else None,
            "viavel": eh_viavel,
            "situacao": situacao,
            "grupos_isolados": grupos_isolados,
            "historico": historico,
            "tempo_segundos": round(tempo_segundos, 6),
            "memoria_atual_mb": memoria_atual_mb,
            "memoria_pico_mb": memoria_pico_mb
        }

        return self.resultado

    def add_adjacencia(self, origem, destino, custo):
        if origem not in self.adjacencias:
            self.adjacencias[origem] = {}
            
        if destino not in self.adjacencias:
            self.adjacencias[destino] = {}

        self.adjacencias[destino][origem] = custo
        self.adjacencias[origem][destino] = custo


    def checar_conexao(self, municipio_a, municipio_b):
        conectados = self.disjoint_set.is_conectado(municipio_a, municipio_b)

        conexao_direta = False
        custo_direto = None

        if municipio_a in self.adjacencias:
            if municipio_b in self.adjacencias[municipio_a]:
                conexao_direta = True
                custo_direto = self.adjacencias[municipio_a][municipio_b]

        return {
            "municipio_a": municipio_a,
            "municipio_b": municipio_b,
            "conectados": conectados,
            "conexao_direta": conexao_direta,
            "custo_direto": custo_direto
        }
