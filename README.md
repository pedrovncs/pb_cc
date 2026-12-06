# pb_cc

o repositorio possui os projetos das questoes 1 e 2 em suas respectivas pastas: `conecta_brasil` e ``sentinela``.

cada projeto conta com duas formas de execucao:

- `main.py`: sobe um servidor web com flask para uso via requisicoes http ou pelo arquivo `index.html` de cada pasta.
- `main_cli.py`: executa a mesma logica diretamente pelo terminal, sem o servidor

### venv e dependencias

antes de rodar qualquer um dos projetos, crie um ambiente virtual na raiz do repositorio e instale os pacotes listados em `requirements.txt`, ele serve para ambos os projetos.

---

## conecta_brasil

calcula a arvore geradora minima de uma rede de municipios usando o algoritmo de kruskal e permite consultar a conectividade entre dois municipios.

### execuçao via flask (`main.py`)

entre na pasta `conecta_brasil` e inicie o servidor:

```bash
cd conecta_brasil
python main.py
```

com o servidor rodando, abra o arquivo `conecta_brasil/index.html` no navegador ou envie requisicoes para os endpoints:

 `/processar` (enviando o arquivo `.txt` da rede) e 
 
 `/consultar` (enviando `origem` e `destino`).

### execução via terminal (`main_cli.py`)

dentro da pasta `conecta_brasil`, execute passando o caminho do arquivo de rede (caminho padrão é `./redes.txt`):

```bash
cd conecta_brasil
python main_cli.py dados/rede.txt
```

apos processar a rede, o terminal aguarda pares `origem destino` (por exemplo `1 2`) para consultar a conectividade. 

enter vazio para encerrar.

### gerador de arquivos de teste (`dados/gerar_txt.py`)

o script `conecta_brasil/dados/gerar_txt.py` cria arquivos `.txt` simulando redes de municipios para testar o algoritmo (inclusive redes desconexas com `--inviavel`).

exemplo basico:

```bash
cd conecta_brasil/dados
python gerar_txt.py --municipios 100 --arestas 500 --arquivo rede.txt
```

---

## parte 2 - sentinela

realiza verificacao preliminar de identificadores usando filtro de bloom e confirmacao definitiva em banco sqlite.

### execucao via flask (`main.py`)

entre na pasta `sentinela` e inicie o servidor:

```bash
cd sentinela
python main.py
```

com o servidor rodando, abra o arquivo `sentinela/index.html` no navegador para usar os endpoints:

`/carregar` (arquivo historico, quantidade esperada de registros e taxa de falsos positivos em porcentagem)
 
`/consultar-um` (busca individual) 
  
`/consultar-lote` (busca por arquivo `.txt`).

### execucao via terminal (`main_cli.py`)

dentro da pasta `sentinela`, informe o arquivo historico, a quantidade esperada de registros e a taxa de falsos positivos em porcentagem (ex: `5`, `1`, `0.1`):

```bash
cd sentinela
python main_cli.py dados/historico.txt 2000000 1
```

apos o carregamento, digite no terminal:
- um identificador (ex: `usr-1234abcd`) para consulta individual

 ou
- o caminho de um arquivo terminado em `.txt` (ex: `dadoss/consultas.txt`) para consulta em lote.

enter vazio para encerrar.

### gerador de arquivos de teste (`dadoss/gerar_txt.py`)

o script `sentinela/dadoss/gerar_txt.py` cria os arquivos `historico.txt` e `consultas.txt` na mesma pasta em que o script estiver, permitindo definir a quantidade de registros e a proporcao de itens repetidos.

exemplo basico:

```bash
cd sentinela/dadoss
python gerar_txt.py 2000000 --seed 42 --taxa-repetidos 0.2
```
