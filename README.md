# Alerta Comunal

Primera etapa funcional del proyecto de Estructura de Datos.

## Tecnologías
- Python
- Flask
- Jinja2
- HTML
- CSS
- SQLite

## Estructuras de datos
- Cuatro colas enlazadas FIFO por prioridad: Urgente, Alta, Media y Baja.
- Pila enlazada LIFO para el historial de cambios.
- Grafo de zonas y algoritmo BFS para rutas mínimas.
- Lista enlazada circular
- Árbol binario de búsqueda (BST)
- Quicksort

## Funciones implementadas
- Inicio de sesión por rol.
- Panel de residente.
- Panel de administrador.
- Registro de incidencias.
- Consulta de incidencias.
- Actualización de estados por administrador.
- Estados: Pendiente, En atención, Resuelta y Cerrada.
- Reconstrucción de las colas pendientes desde SQLite al iniciar.
- Consulta de rutas BFS y visualización del grafo.
- Integración de lista circular, BST y Quicksort en la preparación del listado.

## Usuarios
Para crear una cuenta, usa la opción "Crear usuario" en el inicio de sesión.

- Administrador: `nombre@alertacomunal.admin` / contraseña elegida.
- Residente: `nombre@alertacomunal.resid` / contraseña elegida.

## Ejecución
1. Crear un entorno virtual.
2. Instalar dependencias:
   pip install -r requirements.txt
3. Ejecutar:
   python app.py
4. Abrir la dirección local que indique Flask.
