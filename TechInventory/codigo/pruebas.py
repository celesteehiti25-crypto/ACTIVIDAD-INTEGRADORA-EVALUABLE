"""Nueve pruebas consecutivas de la consigna con resultados verificables."""
import argparse
import contextlib
import io
import json
from pathlib import Path

from techinventory import crear_inventario


INORDEN_FINAL = [25, 35, 40, 45, 50, 55, 65, 70, 75, 80, 90, 95, 100]


def validar(condicion, mensaje):
    if not condicion:
        raise AssertionError(mensaje)


def realizar_prueba(arbol, numero):
    print(f"TECHINVENTORY | PRUEBA {numero} DE 9")
    print("Estado acumulado: las pruebas anteriores se conservan.")
    print()
    if numero in (1, 2):
        clave = 75 if numero == 1 else 99
        nodo, camino = arbol.buscar(clave)
        print(f"Operación: buscar el ID {clave}")
        print("Ruta:", " -> ".join(map(str, camino)))
        print("Comparaciones conceptuales de claves:", len(camino))
        if numero == 1:
            print(f"Resultado: encontrado {nodo.id_producto} - {nodo.nombre}")
            validar(nodo.nombre == "Disco SSD" and camino == [65, 85, 75],
                    "La búsqueda del 75 no coincide.")
        else:
            print("Resultado: ID 99 no encontrado.")
            validar(nodo is None and camino == [65, 85, 95, 100],
                    "La búsqueda del 99 no coincide.")
    elif numero == 3:
        print("Operación: insertar el ID 50")
        print("Nombre de prueba: Producto de prueba")
        ok = arbol.insertar(50, "Producto de prueba")
        print("Resultado: insertado como hijo izquierdo del ID 55.")
        validar(ok and arbol.buscar(50)[1] == [65, 35, 45, 55, 50],
                "La inserción de 50 no coincide.")
    elif numero == 4:
        print("Operación: insertar nuevamente el ID 65")
        ok = arbol.insertar(65, "Nombre que debe rechazarse")
        print("Resultado: duplicado rechazado; se conserva 65 - Laptop.")
        validar(not ok and arbol.buscar(65)[0].nombre == "Laptop",
                "El duplicado modificó el producto.")
    elif numero == 5:
        print("Operación: eliminar el ID 10")
        ok = arbol.eliminar(10)
        print("Caso: nodo hoja; el hijo izquierdo de 20 queda vacío.")
        validar(ok and arbol.buscar(20)[0].izquierdo is None,
                "No se eliminó correctamente la hoja 10.")
    elif numero == 6:
        print("Operación: eliminar el ID 20")
        ok = arbol.eliminar(20)
        print("Caso: un hijo; 25 ocupa el enlace izquierdo del nodo 35.")
        validar(ok and arbol.buscar(35)[0].izquierdo.id_producto == 25,
                "No se reconectó el hijo 25.")
    elif numero == 7:
        print("Operación: eliminar el ID 85")
        ok = arbol.eliminar(85)
        print("Caso: dos hijos; se usa el sucesor inorden 90 - Tablet.")
        print("El ID 90 conserva el nombre Tablet; 95 pierde su hijo izquierdo.")
        validar(ok and arbol.raiz.derecho.id_producto == 90
                and arbol.raiz.derecho.nombre == "Tablet"
                and arbol.buscar(95)[0].izquierdo is None,
                "El reemplazo por el sucesor no coincide.")
    elif numero == 8:
        print("Operación: mostrar el recorrido inorden final")
        print("Resultado:", ", ".join(map(str, arbol.inorden())))
        validar(arbol.inorden() == INORDEN_FINAL,
                "El inorden final no coincide.")
    elif numero == 9:
        print("Operación: obtener los identificadores mínimo y máximo")
        menor, mayor = arbol.minimo(), arbol.maximo()
        print(f"Mínimo: {menor.id_producto} - {menor.nombre}")
        print(f"Máximo: {mayor.id_producto} - {mayor.nombre}")
        validar((menor.id_producto, mayor.id_producto) == (25, 100),
                "Los extremos no coinciden.")
    esperados = (15, 15, 16, 16, 15, 14, 13, 13, 13)
    validar(arbol.cantidad == esperados[numero - 1], "Cantidad incorrecta.")
    validar(len(arbol.inorden()) == len(set(arbol.inorden())),
            "Se detectaron identificadores duplicados.")
    print()
    print("Total de productos:", arbol.cantidad)
    print("Verificación: resultado obtenido = resultado esperado [CORRECTO]")


def ejecutar(carpeta=None, paso_a_paso=False):
    arbol = crear_inventario()  # Una sola carga, antes de las nueve pruebas.
    resultados = []
    for numero in range(1, 10):
        if paso_a_paso:
            print("\033[2J\033[H", end="", flush=True)
        captura = io.StringIO()
        with contextlib.redirect_stdout(captura):
            realizar_prueba(arbol, numero)
        salida = captura.getvalue()
        print(salida, flush=True)
        resultados.append({"prueba": numero, "salida": salida,
                           "inorden": arbol.inorden(),
                           "productos": arbol.productos_ordenados()})
        if paso_a_paso:
            input("Pulse Enter para continuar...")
    if carpeta:
        carpeta = Path(carpeta)
        carpeta.mkdir(parents=True, exist_ok=True)
        texto = "\n".join(r["salida"] for r in resultados)
        (carpeta / "salida_pruebas.txt").write_text(texto, encoding="utf-8")
        (carpeta / "resultados.json").write_text(
            json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Resumen: 9 de 9 pruebas de la consigna correctas.")
    return resultados


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guardar", help="Carpeta para guardar TXT y JSON")
    parser.add_argument("--paso-a-paso", action="store_true")
    args = parser.parse_args()
    ejecutar(args.guardar, args.paso_a_paso)
