import sys
import sqlite3
import time
from enum import Enum
from bloom_filter import BloomFilter, Identificador

# comando:
# python main_cli.py historico.txt 2000000 1
# consulta: *.txt = lote / texto = individual

DB_PATH = "historico_sentinela.db"
bloom = None

class EstadoVerificacao(Enum):
    ENCONTRADO = "ENCONTRADO"
    NAO_ENCONTRADO = "NAO_ENCONTRADO"
    DISPENSADA = "DISPENSADA"

def inserir_db(caminho, bloom):
    inicio_bloom = time.perf_counter()
    lote = []
    with open(caminho, "r", encoding="utf-8") as stream:
        for linha in stream:
            item = linha.strip()
            if item:
                lote.append((item,))
                bloom.add(item)
    tempo_bloom = time.perf_counter() - inicio_bloom

    inicio_sql = time.perf_counter()
    conn = sqlite3.connect(DB_PATH)
    with conn:
        conn.execute("DROP TABLE IF EXISTS historico;")
        conn.execute("CREATE TABLE historico (id TEXT);")
        conn.executemany("INSERT INTO historico (id) VALUES (?);", lote)
        conn.execute("CREATE INDEX idx_historico_id ON historico (id);")
    conn.close()
    tempo_sql = time.perf_counter() - inicio_sql

    return tempo_sql, tempo_bloom

def consultar_db_lote(conn, itens, tamanho_lote=1000):
    encontrados = set()
    for i in range(0, len(itens), tamanho_lote):
        bloco = itens[i : i + tamanho_lote]
        placeholders = ",".join(["?"] * len(bloco))
        busca = conn.execute(
            f"SELECT id FROM historico WHERE id IN ({placeholders});",
            bloco,
        )
        for linha in busca:
            encontrados.add(linha[0])
    return encontrados

def consultar_db(conn, item):
    busca = conn.execute("SELECT 1 FROM historico WHERE id = ?;", (item,))
    return EstadoVerificacao.ENCONTRADO if busca.fetchone() is not None else EstadoVerificacao.NAO_ENCONTRADO

def carregar():
    global bloom

    try:
        caminho = sys.argv[1]
        num_registros = int(sys.argv[2])
        taxa_fp = float(sys.argv[3])

        inicio = time.perf_counter()
        bloom = BloomFilter(num_registros, taxa_fp / 100)
        tempo_init_bloom = time.perf_counter() - inicio

        tempo_sql, tempo_add_bloom = inserir_db(caminho, bloom)
        tempo_bloom = tempo_init_bloom + tempo_add_bloom
        duracao = time.perf_counter() - inicio

        tam_bits = bloom.memoria_bits()
        tam_mbytes = bloom.memoria_mbytes()
        hash_count = bloom.hash_count()

        print(f"num_registros enviado: {num_registros} / taxa_fp enviada {taxa_fp}%")

        print(f"tempo de exaecucao total: {duracao:.4f}s")
        print(f"tempo de exaecucao do SQL: {tempo_sql:.4f}s")
        print(f"tempo de exaecucao do BloomFilter: {tempo_bloom:.4f}s")

        print(f"Tamanho M do filtro: {tam_bits} bits")
        print(f"tamanho do filtro em Mb: {tam_mbytes:.2f} Mb")
    except Exception as e:
        print(f"Erro: {e}")

def consultar_um(item):
    if bloom is None:
        print("nenhum historico foi carregado ainda. execute carregar primeiro.")
        return

    try:
        item = item.strip()
        status = None

        inicio = time.perf_counter()
        t0 = time.perf_counter()
        classficacao = bloom.checar(item)
        tempo_bloom = time.perf_counter() - t0
        tempo_sql = 0.0

        if classficacao == Identificador.POSSIVELMENTE_CONHECIDO:
            conn = sqlite3.connect(DB_PATH)
            try:
                t0 = time.perf_counter()
                status = consultar_db(conn, item)
                tempo_sql = time.perf_counter() - t0
            finally:
                conn.close()
        else:
            status = EstadoVerificacao.DISPENSADA

        tempo_total = time.perf_counter() - inicio
        print(item)
        print(f"Classificação: {classficacao.value}")
        print(f"Verificação Definitiva: {status.value}")
        print(f"tempo_bloom: {tempo_bloom:.6f}s")
        print(f"tempo_sql: {tempo_sql:.6f}s")
        print(f"tempo_total: {tempo_total:.6f}s\n")
    except Exception as e:
        print(f"erro: {e}")

def consultar_lote(caminho):
    if bloom is None:
        print("nenhum historico foi carregado ainda. execute carregar primeiro.")
        return

    conn = None
    try:
        descartados = 0
        verificacoes_db = 0
        confirmados = 0
        falsos_positivos = 0
        status = None
        conn = sqlite3.connect(DB_PATH)
        tempo_bloom = 0.0
        tempo_sql = 0.0
        inicio = time.perf_counter()

        itens_classificados = []
        itens_pendentes_verificacao = []

        inicio_bloom = time.perf_counter()
        with open(caminho, "r", encoding="utf-8") as arquivo:
            for linha in arquivo:
                item = linha.strip()
                if not item:
                    continue

                classificacao = bloom.checar(item)
                itens_classificados.append((item, classificacao))
                if classificacao == Identificador.DEFINITIVAMENTE_DESCONHECIDO:
                    descartados += 1
                else:
                    verificacoes_db += 1
                    itens_pendentes_verificacao.append(item)
        tempo_bloom = time.perf_counter() - inicio_bloom

        inicio_sql = time.perf_counter()
        encontrados = consultar_db_lote(conn, itens_pendentes_verificacao)
        tempo_sql = time.perf_counter() - inicio_sql

        with open("log_consulta_lote.txt", "w", encoding="utf-8") as log_file:
            for item, classificacao in itens_classificados:
                if classificacao == Identificador.DEFINITIVAMENTE_DESCONHECIDO:
                    status = EstadoVerificacao.DISPENSADA
                elif item in encontrados:
                    confirmados += 1
                    status = EstadoVerificacao.ENCONTRADO
                else:
                    falsos_positivos += 1
                    status = EstadoVerificacao.NAO_ENCONTRADO

                log_file.write(f"{item}\nClassificação: {classificacao.value}\nVerificação definitiva: {status.value}\n\n")
    except Exception as e:
        print(f"erro: {e}")
        return
    finally:
        if conn:
            conn.close()

    # with open("log_consulta_lote.txt", "r", encoding="utf-8") as log_file:
    #     print(log_file.read())

    total_desconhecidos = descartados + falsos_positivos
    taxa_fp_real = (falsos_positivos / total_desconhecidos) if total_desconhecidos > 0 else 0.0
    tempo_total = time.perf_counter() - inicio

    print(f"""
        definitivamente_desconhecido: {descartados}
        possivelmente_conhecido: {verificacoes_db}
        confirmados no db: {confirmados}
        falsos positivos: {falsos_positivos}
        taxa_falsos_positivos_observada: {taxa_fp_real * 100:.4f}%
        tempo_bloom: {tempo_bloom:.4f}s
        tempo_sql: {tempo_sql:.4f}s
        tempo_total: {tempo_total:.4f}s
        """)
if __name__ == "__main__":
    carregar()

    while bloom is not None:
        entrada = input("\n").strip()
        if not entrada:
            break

        if entrada.endswith(".txt"):
            consultar_lote(entrada)
        else:
            consultar_um(entrada)
