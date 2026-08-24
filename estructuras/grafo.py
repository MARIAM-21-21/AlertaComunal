from collections import deque


class GrafoZonas:
    """Grafo no dirigido de las zonas comunales con recorrido BFS."""

    ZONAS = (
        "Caseta",
        "Entrada principal",
        "Torres",
        "Parqueo",
        "Área común",
        "Cuarto de bombas",
        "Zona de residuos",
    )

    CONEXIONES = (
        ("Caseta", "Entrada principal"),
        ("Caseta", "Parqueo"),
        ("Entrada principal", "Torres"),
        ("Entrada principal", "Área común"),
        ("Parqueo", "Área común"),
        ("Área común", "Cuarto de bombas"),
        ("Área común", "Zona de residuos"),
    )

    def __init__(self):
        self.adyacencia = {zona: [] for zona in self.ZONAS}
        for origen, destino in self.CONEXIONES:
            self.agregar_conexion(origen, destino)

    def agregar_conexion(self, origen, destino):
        if origen not in self.adyacencia or destino not in self.adyacencia:
            raise ValueError("La zona no existe en el grafo")
        if destino not in self.adyacencia[origen]:
            self.adyacencia[origen].append(destino)
        if origen not in self.adyacencia[destino]:
            self.adyacencia[destino].append(origen)

    def bfs(self, origen, destino):
        if origen not in self.adyacencia or destino not in self.adyacencia:
            return []
        pendientes = deque([(origen, [origen])])
        visitadas = {origen}
        while pendientes:
            zona, ruta = pendientes.popleft()
            if zona == destino:
                return ruta
            for vecina in self.adyacencia[zona]:
                if vecina not in visitadas:
                    visitadas.add(vecina)
                    pendientes.append((vecina, ruta + [vecina]))
        return []
