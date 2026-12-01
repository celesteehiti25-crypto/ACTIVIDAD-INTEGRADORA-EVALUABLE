"""Inventario didáctico con un árbol binario de búsqueda. Python 3.10+."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass


DATOS_INICIALES = (
    (65, "Laptop"), (35, "Teclado mecánico"), (85, "Monitor"),
    (20, "Mouse inalámbrico"), (45, "Memoria RAM"), (75, "Disco SSD"),
    (95, "Impresora"), (10, "Cable HDMI"), (25, "Adaptador USB"),
    (40, "Webcam"), (55, "Audífonos"), (70, "Router"),
    (80, "Switch de red"), (90, "Tablet"), (100, "Smartphone"),
)


@dataclass
class Nodo:
    id_producto: int
    nombre: str
    izquierdo: Nodo | None = None
    derecho: Nodo | None = None


class InventarioABB:
    """Las claves son únicas. No realiza balanceo automático."""

    def __init__(self):
        self.raiz = None
        self.cantidad = 0

    @staticmethod
    def validar_id(id_producto):
        if type(id_producto) is not int or id_producto <= 0:
            raise ValueError("El ID debe ser un entero positivo.")

    def insertar(self, id_producto, nombre):
        self.validar_id(id_producto)
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("Escriba un nombre de producto.")
        nuevo = Nodo(id_producto, nombre.strip())
        if self.raiz is None:
            self.raiz = nuevo
        else:
            actual = self.raiz
            while True:
                if id_producto == actual.id_producto:
                    return False  # Conserva el registro original.
                lado = ("izquierdo" if id_producto < actual.id_producto
                        else "derecho")
                hijo = getattr(actual, lado)
                if hijo is None:
                    setattr(actual, lado, nuevo)
                    break
                actual = hijo
        self.cantidad += 1
        return True

    def buscar(self, id_producto):
        """Retorna (nodo o None, IDs visitados). Una visita cuenta como
        una comparación conceptual de claves, no como un operador Python.
        """
        self.validar_id(id_producto)
        actual, camino = self.raiz, []
        while actual is not None:
            camino.append(actual.id_producto)
            if id_producto == actual.id_producto:
                return actual, camino
            actual = (actual.izquierdo if id_producto < actual.id_producto
                      else actual.derecho)
        return None, camino

    def eliminar(self, id_producto):
        self.validar_id(id_producto)
        self.raiz, eliminado = self._eliminar(self.raiz, id_producto)
        if eliminado:
            self.cantidad -= 1
        return eliminado

    def _eliminar(self, nodo, clave):
        if nodo is None:
            return None, False
        if clave < nodo.id_producto:
            nodo.izquierdo, ok = self._eliminar(nodo.izquierdo, clave)
        elif clave > nodo.id_producto:
            nodo.derecho, ok = self._eliminar(nodo.derecho, clave)
        else:
            if nodo.izquierdo is None:
                return nodo.derecho, True
            if nodo.derecho is None:
                return nodo.izquierdo, True
            # Dos hijos: mínimo del subárbol derecho (sucesor inorden).
            sucesor = nodo.derecho
            while sucesor.izquierdo is not None:
                sucesor = sucesor.izquierdo
            # Copiar ID y nombre evita asociar una clave al producto erróneo.
            nodo.id_producto, nodo.nombre = (sucesor.id_producto,
                                             sucesor.nombre)
            nodo.derecho, _ = self._eliminar(nodo.derecho,
                                            sucesor.id_producto)
            return nodo, True
        return nodo, ok

    def _recorrer(self, nodo, orden):
        if nodo is None:
            return
        if orden == "preorden":
            yield nodo
        yield from self._recorrer(nodo.izquierdo, orden)
        if orden == "inorden":
            yield nodo
        yield from self._recorrer(nodo.derecho, orden)
        if orden == "postorden":
            yield nodo

    def preorden(self):
        return [n.id_producto for n in self._recorrer(self.raiz, "preorden")]

    def inorden(self):
        return [n.id_producto for n in self._recorrer(self.raiz, "inorden")]

    def postorden(self):
        return [n.id_producto for n in self._recorrer(self.raiz, "postorden")]

    def por_niveles(self):
        resultado = []
        cola = deque([self.raiz]) if self.raiz is not None else deque()
        while cola:
            actual = cola.popleft()
            resultado.append(actual.id_producto)
            if actual.izquierdo is not None:
                cola.append(actual.izquierdo)
            if actual.derecho is not None:
                cola.append(actual.derecho)
        return resultado

    def minimo(self):
        actual = self.raiz
        while actual is not None and actual.izquierdo is not None:
            actual = actual.izquierdo
        return actual

    def maximo(self):
        actual = self.raiz
        while actual is not None and actual.derecho is not None:
            actual = actual.derecho
        return actual

    def productos_ordenados(self):
        return [(n.id_producto, n.nombre)
                for n in self._recorrer(self.raiz, "inorden")]


def crear_inventario():
    inventario = InventarioABB()
    for clave, nombre in DATOS_INICIALES:  # Respetar exactamente este orden.
        inventario.insertar(clave, nombre)
    return inventario


def leer_id():
    while True:
        try:
            clave = int(input("ID del producto: "))
            InventarioABB.validar_id(clave)
            return clave
        except ValueError:
            print("Entrada inválida. Use un número entero mayor que cero.")


def mostrar_secuencia(nombre, valores):
    print(nombre + ": " + (", ".join(map(str, valores)) or "Árbol vacío"))


def main():
    inventario = crear_inventario()
    print("Se cargaron los 15 productos en el orden indicado.")
    while True:
        print("\nTECHINVENTORY v1.0 | Administración de identificadores")
        print("Productos registrados:", inventario.cantidad)
        print("[1] Insertar producto\n[2] Buscar producto\n[3] Eliminar producto")
        print("[4] Mostrar preorden\n[5] Mostrar inorden\n[6] Mostrar postorden")
        print("[7] Mostrar recorrido por niveles\n[8] Mostrar ID mínimo y máximo")
        print("[9] Salir")
        opcion = input("Seleccione una opción: ").strip()
        if opcion == "1":
            clave = leer_id()
            if inventario.buscar(clave)[0] is not None:
                print("ID duplicado. El producto original se conserva.")
                continue
            nombre = input("Nombre del producto: ")
            try:
                inventario.insertar(clave, nombre)
                print("Producto insertado correctamente.")
            except ValueError as error:
                print(error)
        elif opcion == "2":
            nodo, camino = inventario.buscar(leer_id())
            print(f"Encontrado: {nodo.id_producto} - {nodo.nombre}"
                  if nodo else "Producto no encontrado.")
            print("Ruta:", " -> ".join(map(str, camino)) or "Árbol vacío")
            print("Comparaciones conceptuales de claves:", len(camino))
        elif opcion == "3":
            ok = inventario.eliminar(leer_id())
            print("Producto eliminado." if ok else "El ID no existe.")
        elif opcion in ("4", "5", "6", "7"):
            metodos = {"4": ("Preorden", inventario.preorden),
                       "5": ("Inorden", inventario.inorden),
                       "6": ("Postorden", inventario.postorden),
                       "7": ("Por niveles", inventario.por_niveles)}
            titulo, metodo = metodos[opcion]
            mostrar_secuencia(titulo, metodo())
            if opcion == "5":
                for clave, nombre in inventario.productos_ordenados():
                    print(f"{clave:>3} | {nombre}")
        elif opcion == "8":
            menor, mayor = inventario.minimo(), inventario.maximo()
            if menor is None:
                print("Árbol vacío. No hay mínimo ni máximo.")
            else:
                print(f"Mínimo: {menor.id_producto} - {menor.nombre}")
                print(f"Máximo: {mayor.id_producto} - {mayor.nombre}")
        elif opcion == "9":
            print("Programa finalizado.")
            return
        else:
            print("Opción inválida. Seleccione un número del 1 al 9.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nPrograma finalizado.")
