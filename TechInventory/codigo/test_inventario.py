"""Verificaciones adicionales con la biblioteca estándar unittest."""
import random
import unittest
from techinventory import DATOS_INICIALES, InventarioABB, crear_inventario
from pruebas import INORDEN_FINAL, realizar_prueba
from contextlib import redirect_stdout
from io import StringIO


class PruebasInventario(unittest.TestCase):
    def test_recorridos_originales(self):
        a = crear_inventario()
        self.assertEqual(a.preorden(),
                         [65,35,20,10,25,45,40,55,85,75,70,80,95,90,100])
        self.assertEqual(a.inorden(),
                         [10,20,25,35,40,45,55,65,70,75,80,85,90,95,100])
        self.assertEqual(a.postorden(),
                         [10,25,20,40,55,45,35,70,80,75,90,100,95,85,65])
        self.assertEqual(a.por_niveles(), [x[0] for x in DATOS_INICIALES])

    def test_nueve_operaciones_consecutivas(self):
        a = crear_inventario()
        with redirect_stdout(StringIO()):
            for numero in range(1, 10):
                realizar_prueba(a, numero)
        self.assertEqual(a.inorden(), INORDEN_FINAL)
        self.assertEqual(a.cantidad, 13)

    def test_arbol_vacio(self):
        a = InventarioABB()
        for metodo in (a.preorden, a.inorden, a.postorden, a.por_niveles):
            self.assertEqual(metodo(), [])
        self.assertEqual(a.buscar(1), (None, []))
        self.assertIsNone(a.minimo())
        self.assertIsNone(a.maximo())
        self.assertFalse(a.eliminar(1))

    def test_eliminar_raiz_sola_y_con_un_hijo(self):
        for claves in ([65], [65, 35], [65, 85]):
            a = InventarioABB()
            for k in claves:
                a.insertar(k, str(k))
            self.assertTrue(a.eliminar(65))
            self.assertEqual(a.inorden(), sorted(set(claves) - {65}))

    def test_sucesor_con_hijo_derecho(self):
        a = InventarioABB()
        for k in (65,35,85,75,95,70,80,72):
            a.insertar(k, f"Producto {k}")
        self.assertTrue(a.eliminar(65))
        self.assertEqual(a.raiz.id_producto, 70)
        self.assertEqual(a.buscar(72)[0].nombre, "Producto 72")
        self.assertEqual(a.raiz.nombre, "Producto 70")
        self.assertEqual(a.inorden(), [35,70,72,75,80,85,95])

    def test_entradas_invalidas_y_duplicados(self):
        a = crear_inventario()
        for k in (-1, 0, 2.5, "65", True):
            for metodo in (a.buscar, a.eliminar):
                with self.assertRaises(ValueError):
                    metodo(k)
            with self.assertRaises(ValueError):
                a.insertar(k, "Producto")
        with self.assertRaises(ValueError):
            a.insertar(50, "   ")
        self.assertFalse(a.insertar(65, "Reemplazo"))
        self.assertEqual(a.buscar(65)[0].nombre, "Laptop")
        self.assertEqual(a.cantidad, 15)

    def test_operaciones_contra_modelo_independiente(self):
        a, modelo = InventarioABB(), {}
        rng = random.Random(65)
        for _ in range(500):
            k = rng.randint(1, 120)
            if rng.choice((True, False)):
                self.assertEqual(a.insertar(k, f"P{k}"), k not in modelo)
                modelo.setdefault(k, f"P{k}")
            else:
                self.assertEqual(a.eliminar(k), k in modelo)
                modelo.pop(k, None)
            self.assertEqual(a.productos_ordenados(), sorted(modelo.items()))
            self.assertEqual(a.cantidad, len(modelo))


if __name__ == "__main__":
    unittest.main(verbosity=2)
