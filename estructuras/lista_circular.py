class Nodo:
    def __init__(self, dato):
        self.dato = dato
        self.siguiente = None


class ListaCircular:
    """Lista enlazada circular para mantener un recorrido continuo."""

    def __init__(self):
        self.ultimo = None

    def esta_vacia(self):
        return self.ultimo is None

    def insertar(self, dato):
        nuevo = Nodo(dato)

        if self.ultimo is None:
            self.ultimo = nuevo
            nuevo.siguiente = nuevo
        else:
            nuevo.siguiente = self.ultimo.siguiente
            self.ultimo.siguiente = nuevo
            self.ultimo = nuevo

    def recorrer(self):
        datos = []

        if self.ultimo is None:
            return datos

        actual = self.ultimo.siguiente

        while True:
            datos.append(actual.dato)
            actual = actual.siguiente

            if actual == self.ultimo.siguiente:
                break

        return datos
