class NodoCola:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


class ColaEnlazada:
    """Cola enlazada FIFO para una prioridad específica."""

    def __init__(self):
        self.frente = None
        self.final = None
        self.tamano = 0

    def esta_vacia(self):
        return self.frente is None

    def encolar(self, dato):
        nuevo = NodoCola(dato)
        if self.esta_vacia():
            self.frente = nuevo
        else:
            self.final.siguiente = nuevo
        self.final = nuevo
        self.tamano += 1

    def desencolar(self):
        if self.esta_vacia():
            return None
        dato = self.frente.dato
        self.frente = self.frente.siguiente
        self.tamano -= 1
        if self.frente is None:
            self.final = None
        return dato

    def recorrer(self):
        datos = []
        actual = self.frente
        while actual is not None:
            datos.append(actual.dato)
            actual = actual.siguiente
        return datos


class ColasPorPrioridad:
    """Cuatro colas FIFO atendidas en orden de prioridad."""

    PRIORIDADES = ("Urgente", "Alta", "Media", "Baja")

    def __init__(self):
        self.colas = {prioridad: ColaEnlazada() for prioridad in self.PRIORIDADES}

    def encolar(self, incidencia):
        prioridad = incidencia["prioridad"]
        if prioridad not in self.colas:
            raise ValueError(f"Prioridad no válida: {prioridad}")
        self.colas[prioridad].encolar(incidencia)

    def recorrer(self):
        resultado = []
        for prioridad in self.PRIORIDADES:
            resultado.extend(self.colas[prioridad].recorrer())
        return resultado
