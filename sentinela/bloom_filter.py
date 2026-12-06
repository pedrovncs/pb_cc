import math
from enum import Enum
import mmh3
from bitarray import bitarray

class Identificador(str, Enum):
    POSSIVELMENTE_CONHECIDO = "POSSIVELMENTE_CONHECIDO"
    DEFINITIVAMENTE_DESCONHECIDO = "DEFINITIVAMENTE_DESCONHECIDO"

class BloomFilter:
    def __init__(self, n, p):
        if n <= 0:
            raise Exception("tamanho maximo deve ser maior que 0")
        if not (0 < p < 1):
            raise Exception("taxa de falso positivo deve ser entre 0 e 1")

        self.m = math.ceil(-(n * math.log(p)) / (math.log(2) ** 2))
        self.k = max(1, round(-math.log2(p)))
        self.bits = bitarray(self.m)
        self.bits.setall(0)

    def indices(self, chave):
        h1, h2 = mmh3.hash64(chave, signed=False)
        for i in range(self.k):
            yield (h1 + i * h2) % self.m

    def add(self, chave) -> None:
        for idx in self.indices(chave):
            self.bits[idx] = 1

    def checar(self, chave):
        if all(self.bits[idx] for idx in self.indices(chave)):
            return Identificador.POSSIVELMENTE_CONHECIDO
        return Identificador.DEFINITIVAMENTE_DESCONHECIDO
    
    def hash_count(self):
        return self.k
    
    def memoria_bits(self):
        return self.bits.buffer_info()[1] * 8
    
    def memoria_mbytes(self):
        return self.bits.buffer_info()[1] / 1024 / 1024