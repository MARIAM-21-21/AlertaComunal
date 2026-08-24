class NodoBST:
    def __init__(self, clave, dato):
        self.clave = clave
        self.dato = dato
        self.izquierda = None
        self.derecha = None


class ArbolBST:
    """Árbol binario de búsqueda para organizar incidencias por clave."""

    def __init__(self):
        self.raiz = None

    def insertar(self, clave, dato):
        self.raiz = self._insertar(self.raiz, clave, dato)

    def _insertar(self, nodo, clave, dato):
        if nodo is None:
            return NodoBST(clave, dato)

        if clave < nodo.clave:
            nodo.izquierda = self._insertar(nodo.izquierda, clave, dato)
        else:
            nodo.derecha = self._insertar(nodo.derecha, clave, dato)

        return nodo

    def buscar(self, clave):
        actual = self.raiz

        while actual is not None:
            if clave == actual.clave:
                return actual.dato
            if clave < actual.clave:
                actual = actual.izquierda
            else:
                actual = actual.derecha

        return None

    def inorden(self):
        resultado = []
        self._inorden(self.raiz, resultado)
        return resultado

    def _inorden(self, nodo, resultado):
        if nodo is not None:
            self._inorden(nodo.izquierda, resultado)
            resultado.append(nodo.dato)
            self._inorden(nodo.derecha, resultado)
