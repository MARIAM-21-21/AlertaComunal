def quicksort(lista, clave=lambda x: x):
    """Ordenamiento Quicksort implementado para el proyecto."""

    if len(lista) <= 1:
        return lista[:]

    pivote = clave(lista[len(lista) // 2])

    menores = [elemento for elemento in lista if clave(elemento) < pivote]
    iguales = [elemento for elemento in lista if clave(elemento) == pivote]
    mayores = [elemento for elemento in lista if clave(elemento) > pivote]

    return (
        quicksort(menores, clave)
        + iguales
        + quicksort(mayores, clave)
    )
