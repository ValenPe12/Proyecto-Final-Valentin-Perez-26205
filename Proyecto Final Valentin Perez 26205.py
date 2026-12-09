
# ==========================================
# SISTEMA DE GESTION DE INVENTARIO
# ==========================================

# IMPORTACION DE MODULOS
import sqlite3
import os
from colorama import Fore, init, Style
from datetime import datetime

# Inicializar Colorama
init(autoreset=True)


# ==========================================
# CONFIGURACION
# ==========================================

RUTA_DB = "inventario.db"
CARPETA_LOGS = "logs"
RUTA_LOG = os.path.join(CARPETA_LOGS, "inventario.log")

# Crear carpeta de registros si no existe
os.makedirs(CARPETA_LOGS, exist_ok=True)


# ==========================================
# REGISTRO DE LOGS
# ==========================================

def registrar_log(nivel, mensaje):
    """Registra las operaciones realizadas en un archivo .log."""

    fecha_hora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    linea = f"{fecha_hora} | {nivel} | {mensaje}\n"

    with open(RUTA_LOG, "a", encoding="utf-8") as archivo:
        archivo.write(linea)


# ==========================================
# MENSAJES CON COLORAMA
# ==========================================

def mostrar_exito(texto):
    print(Fore.GREEN + f"✔ {texto}")


def mostrar_error(texto):
    print(Fore.RED + f"✘ {texto}")


def mostrar_aviso(texto):
    print(Fore.YELLOW + f"! {texto}")


def mostrar_titulo(texto):
    print()
    print(Fore.CYAN + Style.BRIGHT + f"=== {texto} ===")


# ==========================================
# BASE DE DATOS
# ==========================================

def ejecutar_consulta(sql, parametros=(), traer_datos=False):
    """Ejecuta consultas SQL y gestiona la conexion."""

    conexion = sqlite3.connect(RUTA_DB)

    try:
        cursor = conexion.cursor()
        cursor.execute(sql, parametros)

        if traer_datos:
            return cursor.fetchall()

        conexion.commit()
        return cursor.rowcount

    except sqlite3.Error as error:

        mostrar_error(f"Error en la base de datos: {error}")

        registrar_log("ERROR", f"Base de datos: {error}")

        return [] if traer_datos else 0

    finally:
        conexion.close()


def crear_tabla():
    """Crea la tabla productos si todavía no existe."""

    sql = """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL,
            categoria TEXT
        )
    """

    ejecutar_consulta(sql)

    registrar_log(
        "INFO",
        "Programa iniciado. Tabla productos verificada."
    )


# ==========================================
# VALIDACIONES
# ==========================================

def pedir_texto(mensaje, obligatorio=True, actual=None):

    while True:

        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()

            if texto == "":
                return actual

        else:
            texto = input(f"{mensaje}: ").strip()

        if texto == "" and obligatorio:

            mostrar_error("Este campo no puede estar vacio.")

            continue

        return texto


def pedir_entero(mensaje, actual=None):

    while True:

        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()

            if texto == "":
                return actual

        else:
            texto = input(f"{mensaje}: ").strip()

        try:

            numero = int(texto)

            if numero < 0:

                mostrar_error("El numero no puede ser negativo.")

                continue

            return numero

        except ValueError:

            mostrar_error("Ingresá un numero entero valido.")


def pedir_decimal(mensaje, actual=None):

    while True:

        if actual is not None:
            texto = input(f"{mensaje} [{actual}]: ").strip()

            if texto == "":
                return actual

        else:
            texto = input(f"{mensaje}: ").strip()

        try:

            numero = float(texto.replace(",", "."))

            if numero < 0:

                mostrar_error("El precio no puede ser negativo.")

                continue

            return numero

        except ValueError:

            mostrar_error("Ingresá un precio valido. Ejemplo: 1500.50")


def confirmar(mensaje):
    """Solicita confirmacion al usuario."""

    respuesta = input(f"{mensaje} (s/n): ").strip().lower()

    return respuesta == "s"


# ==========================================
# LOGICA CRUD
# ==========================================

# READ: MOSTRAR PRODUCTOS

def mostrar_tabla(productos):

    if not productos:

        mostrar_aviso("No hay productos para mostrar.")

        return

    encabezado = (
        f"{'ID':<5}"
        f"{'NOMBRE':<22}"
        f"{'CANT.':<9}"
        f"{'PRECIO':<13}"
        f"{'CATEGORIA':<17}"
        f"DESCRIPCION"
    )

    print(Fore.CYAN + Style.BRIGHT + encabezado)

    print(Fore.CYAN + "-" * 95)

    for producto in productos:

        id_, nombre, descripcion, cantidad, precio, categoria = producto

        print(
            f"{id_:<5}"
            f"{nombre[:20]:<22}"
            f"{cantidad:<9}"
            f"${precio:<12.2f}"
            f"{(categoria or '')[:15]:<17}"
            f"{descripcion or ''}"
        )

    print(Fore.CYAN + "-" * 95)

    print(f"Total: {len(productos)} producto(s)")


def obtener_producto_por_id(id_producto):

    resultado = ejecutar_consulta(
        "SELECT * FROM productos WHERE id = ?",
        (id_producto,),
        traer_datos=True
    )

    return resultado[0] if resultado else None


# CREATE: REGISTRAR PRODUCTO

def registrar_producto():

    mostrar_titulo("REGISTRAR PRODUCTO")

    nombre = pedir_texto("Nombre")

    descripcion = pedir_texto(
        "Descripcion (opcional)",
        obligatorio=False
    )

    cantidad = pedir_entero("Cantidad")

    precio = pedir_decimal("Precio")

    categoria = pedir_texto(
        "Categoria (opcional)",
        obligatorio=False
    )

    sql = """
        INSERT INTO productos
        (nombre, descripcion, cantidad, precio, categoria)
        VALUES (?, ?, ?, ?, ?)
    """

    filas = ejecutar_consulta(
        sql,
        (nombre, descripcion, cantidad, precio, categoria)
    )

    if filas > 0:

        mostrar_exito(
            f"Producto '{nombre}' registrado correctamente."
        )

        registrar_log(
            "INFO",
            f"Producto registrado: {nombre}, cantidad: {cantidad}, precio: {precio}"
        )


# READ: VER PRODUCTOS

def ver_productos():

    mostrar_titulo("LISTADO DE PRODUCTOS")

    productos = ejecutar_consulta(
        "SELECT * FROM productos ORDER BY id",
        traer_datos=True
    )

    mostrar_tabla(productos)

    registrar_log("INFO", "Se consulto el listado de productos.")


# UPDATE: ACTUALIZAR PRODUCTO

def actualizar_producto():

    mostrar_titulo("ACTUALIZAR PRODUCTO")

    id_producto = pedir_entero("ID del producto a actualizar")

    producto = obtener_producto_por_id(id_producto)

    if producto is None:

        mostrar_error(
            f"No existe un producto con ID {id_producto}."
        )

        return

    _, nombre, descripcion, cantidad, precio, categoria = producto

    mostrar_aviso(
        "Presioná Enter para mantener el valor actual."
    )

    nuevo_nombre = pedir_texto("Nombre", actual=nombre)

    nueva_descripcion = pedir_texto(
        "Descripcion",
        actual=descripcion or ""
    )

    nueva_cantidad = pedir_entero(
        "Cantidad",
        actual=cantidad
    )

    nuevo_precio = pedir_decimal(
        "Precio",
        actual=precio
    )

    nueva_categoria = pedir_texto(
        "Categoria",
        actual=categoria or ""
    )

    sql = """
        UPDATE productos
        SET nombre = ?,
            descripcion = ?,
            cantidad = ?,
            precio = ?,
            categoria = ?
        WHERE id = ?
    """

    filas = ejecutar_consulta(
        sql,
        (
            nuevo_nombre,
            nueva_descripcion,
            nueva_cantidad,
            nuevo_precio,
            nueva_categoria,
            id_producto
        )
    )

    if filas > 0:

        mostrar_exito("Producto actualizado correctamente.")

        registrar_log(
            "INFO",
            f"Producto actualizado: ID {id_producto} ({nuevo_nombre})"
        )

    else:

        mostrar_aviso("No se realizaron cambios.")


# DELETE: ELIMINAR PRODUCTO

def eliminar_producto():

    mostrar_titulo("ELIMINAR PRODUCTO")

    id_producto = pedir_entero("ID del producto a eliminar")

    producto = obtener_producto_por_id(id_producto)

    if producto is None:

        mostrar_error(
            f"No existe un producto con ID {id_producto}."
        )

        return

    mostrar_tabla([producto])

    if not confirmar("¿Seguro que querés eliminar este producto?"):

        mostrar_aviso("Eliminacion cancelada.")

        return

    filas = ejecutar_consulta(
        "DELETE FROM productos WHERE id = ?",
        (id_producto,)
    )

    if filas > 0:

        mostrar_exito("Producto eliminado correctamente.")

        registrar_log(
            "WARNING",
            f"Producto eliminado: ID {id_producto} ({producto[1]})"
        )


# ==========================================
# MENU PRINCIPAL
# ==========================================

def mostrar_menu():

    print()

    print(Fore.MAGENTA + Style.BRIGHT + "╔══════════════════════════════════╗")
    print(Fore.MAGENTA + Style.BRIGHT + "║       SISTEMA DE INVENTARIO      ║")
    print(Fore.MAGENTA + Style.BRIGHT + "╚══════════════════════════════════╝")

    print(Fore.WHITE + "1. Registrar producto")
    print(Fore.WHITE + "2. Ver productos")
    print(Fore.WHITE + "3. Actualizar producto")
    print(Fore.WHITE + "4. Eliminar producto")

    print(Fore.YELLOW + "0. Salir")


# ==========================================
# FUNCION PRINCIPAL
# ==========================================

def main():

    # Verificar y crear la base de datos
    crear_tabla()

    # Diccionario de opciones y funciones
    acciones = {

        "1": registrar_producto,

        "2": ver_productos,

        "3": actualizar_producto,

        "4": eliminar_producto

    }

    while True:

        mostrar_menu()

        opcion = input("Elegí una opcion: ").strip()

        if opcion == "0":

            registrar_log("INFO", "Programa finalizado.")

            print(Fore.CYAN + "¡Cuidate, pibe!")

            break

        elif opcion in acciones:

            acciones[opcion]()

        else:

            mostrar_error(
                "Opcion invalida. Intentá nuevamente."
            )


# ==========================================
# EJECUCION DEL PROGRAMA
# ==========================================

if __name__ == "__main__":

    main()
