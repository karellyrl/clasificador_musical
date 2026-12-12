#Referencia: https://docs.python.org/3/library/collections.html#collections.OrderedDict

from collections import OrderedDict
from time import perf_counter


class Cache:
    def __init__(self, capacidad, politica):
        if capacidad <= 0 or politica not in ['FIFO', 'LRU']:
            raise ValueError('Capacidad o politica no valida')
        self.capacidad = capacidad
        self.politica = politica
        self.datos = OrderedDict()
        self.hits = 0
        self.misses = 0
        self.reemplazos = 0
        self.escrituras = 0
        self.lectura = 0
        self.escritura = 0

    #Buscar las caracteristicas
    def buscar(self, clave):
        inicio = perf_counter()
        valor = self.datos.get(clave)
        if valor is None:
            self.misses += 1
        else:
            self.hits += 1
            #Actualizar el orden solo para LRU
            if self.politica == 'LRU':
                self.datos.move_to_end(clave)
        self.lectura += perf_counter() - inicio
        return valor

    #Guardar las caracteristicas
    def guardar(self, clave, valor):
        inicio = perf_counter()
        if clave not in self.datos and len(self.datos) >= self.capacidad:
            #Eliminar el primer elemento
            self.datos.popitem(last=False)
            self.reemplazos += 1
        self.datos[clave] = valor
        if self.politica == 'LRU':
            self.datos.move_to_end(clave)
        self.escrituras += 1
        self.escritura += perf_counter() - inicio

    #Calcular las estadisticas
    def estadisticas(self):
        n = self.hits + self.misses
        hit_rate = 0
        lectura_ms = 0
        escritura_ms = 0
        if n > 0:
            hit_rate = 100 * self.hits / n
            lectura_ms = 1000 * self.lectura / n
        if self.escrituras > 0:
            escritura_ms = 1000 * self.escritura / self.escrituras
        return {'hits': self.hits, 'misses': self.misses,
                'reemplazos': self.reemplazos,
                'hit_rate': hit_rate,
                'lectura_ms': lectura_ms,
                'escritura_ms': escritura_ms}
