import csv
import json
from datetime import datetime

ARCHIVO = "usuarios.txt"
ARCHIVO_ERRORES = "errores.txt"
ARCHIVO_LIMPIO = "datos_limpios.txt"


def obtener_fecha_hora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def escribir_error(mensaje):
    with open(ARCHIVO_ERRORES, "a", encoding="utf-8") as archivo:
        archivo.write(mensaje + "\n")


def escribir_dato_limpio(mensaje):
    with open(ARCHIVO_LIMPIO, "a", encoding="utf-8") as archivo:
        archivo.write(mensaje + "\n")


def escribir_registro_sin_salto_extra(ruta, texto):
    try:
        try:
            with open(ruta, "r", encoding="utf-8") as archivo:
                contenido = archivo.read()
        except FileNotFoundError:
            contenido = ""

        with open(ruta, "a", encoding="utf-8") as archivo:
            if contenido and not contenido.endswith("\n"):
                archivo.write("\n")
            archivo.write(texto + "\n")

    except Exception as error:
        print(f"Ocurrió un error al escribir en el archivo: {error}")


def validar_nombre(nombre):
    nombre = nombre.strip()
    if nombre == "":
        return False, "el nombre está vacío"
    if any(caracter.isdigit() for caracter in nombre):
        return False, "el nombre tiene números"
    return True, nombre


def validar_edad(edad):
    try:
        edad = int(edad)
        if edad < 0:
            return False, "la edad es negativa"
        return True, edad
    except:
        return False, "la edad no es válida"


def procesar_registro(numero_registro, nombre, edad):
    fecha_hora = obtener_fecha_hora()

    nombre_valido, resultado_nombre = validar_nombre(nombre)
    edad_valida, resultado_edad = validar_edad(edad)

    errores = []

    if not nombre_valido:
        errores.append(resultado_nombre)

    if not edad_valida:
        errores.append(resultado_edad)

    if errores:
        mensaje_error = f"{fecha_hora} - Registro {numero_registro}: " + ", ".join(errores)
        print(mensaje_error)
        escribir_error(mensaje_error)
        return

    dato_limpio = f"{fecha_hora} - Registro {numero_registro}: Nombre: {resultado_nombre}, Edad: {resultado_edad}"
    print(dato_limpio)
    escribir_dato_limpio(dato_limpio)


def leer_archivo_general():
    try:
        ruta = input("Ingrese el nombre del archivo a leer (ej: datos.txt, datos.csv, datos.json): ").strip()

        if ruta == "":
            print("Debe ingresar un nombre de archivo.")
            return

        extension = ruta.lower().split(".")[-1]
        registro = 0

        if extension == "txt":
            with open(ruta, "r", encoding="utf-8") as archivo:
                lineas = archivo.readlines()

            if not lineas:
                print("El archivo TXT está vacío.")
                return

            for linea in lineas:
                linea = linea.strip()
                if not linea:
                    continue

                registro += 1
                partes = [parte.strip() for parte in linea.split(",")]

                if len(partes) < 2:
                    mensaje_error = f"{obtener_fecha_hora()} - Registro {registro}: formato inválido"
                    print(mensaje_error)
                    escribir_error(mensaje_error)
                    continue

                nombre = partes[0]
                edad = partes[1]
                procesar_registro(registro, nombre, edad)

        elif extension == "csv":
            with open(ruta, "r", encoding="utf-8", newline="") as archivo:
                lector = csv.reader(archivo)
                filas = list(lector)

            if not filas:
                print("El archivo CSV está vacío.")
                return

            for fila in filas:
                if not fila:
                    continue

                registro += 1

                if len(fila) < 2:
                    mensaje_error = f"{obtener_fecha_hora()} - Registro {registro}: formato inválido"
                    print(mensaje_error)
                    escribir_error(mensaje_error)
                    continue

                nombre = fila[0].strip()
                edad = fila[1].strip()
                procesar_registro(registro, nombre, edad)

        elif extension == "json":
            with open(ruta, "r", encoding="utf-8") as archivo:
                contenido = json.load(archivo)

            if not isinstance(contenido, list):
                mensaje_error = f"{obtener_fecha_hora()} - El archivo JSON debe contener una lista de registros."
                print(mensaje_error)
                escribir_error(mensaje_error)
                return

            for registro_actual in contenido:
                registro += 1

                if not isinstance(registro_actual, dict):
                    mensaje_error = f"{obtener_fecha_hora()} - Registro {registro}: formato inválido"
                    print(mensaje_error)
                    escribir_error(mensaje_error)
                    continue

                nombre = registro_actual.get("nombre", "")
                edad = registro_actual.get("edad", "")
                procesar_registro(registro, nombre, edad)

        else:
            print("Formato no soportado. Solo se permite TXT, CSV o JSON.")

    except FileNotFoundError:
        print("No se encontró el archivo.")

    except PermissionError:
        print("No se tienen permisos para leer el archivo.")

    except json.JSONDecodeError as error:
        mensaje = f"{obtener_fecha_hora()} - Error al leer el archivo JSON: {error}"
        print(mensaje)
        escribir_error(mensaje)

    except csv.Error as error:
        mensaje = f"{obtener_fecha_hora()} - Error al leer el archivo CSV: {error}"
        print(mensaje)
        escribir_error(mensaje)

    except Exception as error:
        mensaje = f"{obtener_fecha_hora()} - Ocurrió un error inesperado: {error}"
        print(mensaje)
        escribir_error(mensaje)


def usuario_ya_existe(nombre_buscar):
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            for linea in archivo:
                partes = [parte.strip() for parte in linea.strip().split(",")]
                if len(partes) >= 1:
                    nombre = partes[0].lower()
                    if nombre == nombre_buscar.strip().lower():
                        return True
        return False

    except FileNotFoundError:
        return False

    except Exception:
        return False


def registrar_usuario():
    try:
        nombre = input("Ingrese el nombre del Usuario: ").strip()
        if nombre == "":
            print("El nombre no puede estar vacío")
            return

        nombre_valido, mensaje_nombre = validar_nombre(nombre)
        if not nombre_valido:
            print(mensaje_nombre)
            return

        if usuario_ya_existe(nombre):
            print("El usuario ya existe. No se puede registrar duplicado.")
            return

        edad = int(input("Ingrese la edad del usuario: "))
        if edad < 0:
            print("La edad no puede ser negativa")
            return

        fecha_hora = obtener_fecha_hora()
        registro = f"{nombre}, {edad}, {fecha_hora}"

        escribir_registro_sin_salto_extra(ARCHIVO, registro)

        print(f"Usuario registrado exitosamente. Fecha y hora: {fecha_hora}")

    except ValueError:
        print("La edad debe ser numérica.")

    except PermissionError:
        print("No se tienen permisos para escribir en el archivo.")

    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


def mostrar_usuarios():
    try:
        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            lineas = archivo.readlines()

        if not lineas:
            print("No hay usuarios registrados.")
            return

        print("\nUsuarios Registrados:")

        for numero_registro, linea in enumerate(lineas, start=1):
            partes = [parte.strip() for parte in linea.strip().split(",")]
            if len(partes) >= 3:
                nombre = partes[0]
                edad = partes[1]
                fecha_hora = ", ".join(partes[2:])
                print(f"Registro {numero_registro} -> Nombre: {nombre}, Edad: {edad}, Fecha y hora: {fecha_hora}")
            else:
                print(f"Registro {numero_registro} inválido: {linea.strip()}")

    except FileNotFoundError:
        print("No se encontró el archivo de usuarios")

    except PermissionError:
        print("No se tienen permisos para leer el archivo.")

    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


def buscar_usuario():
    try:
        buscar = input("Ingrese el nombre del usuario a buscar: ").strip().lower()
        if buscar == "":
            print("Debe ingresar un nombre para buscar.")
            return

        encontrado = False

        with open(ARCHIVO, "r", encoding="utf-8") as archivo:
            lineas = archivo.readlines()

        for numero_registro, linea in enumerate(lineas, start=1):
            partes = [parte.strip() for parte in linea.strip().split(",")]
            if len(partes) >= 3:
                nombre = partes[0].strip().lower()
                edad = partes[1].strip()
                fecha_hora = ", ".join(partes[2:]).strip()

                if buscar in nombre:
                    print(f"Registro {numero_registro} -> Nombre: {nombre}, Edad: {edad}, Fecha y hora: {fecha_hora}")
                    encontrado = True

        if not encontrado:
            print("No se encontró ningún usuario con ese nombre.")

    except FileNotFoundError:
        print("No se encontró el archivo de usuarios")

    except PermissionError:
        print("No se tienen permisos para leer el archivo.")

    except Exception as error:
        print(f"Ocurrió un error inesperado: {error}")


def menu():
    opcion = ""

    while opcion != "5":
        print("\n ==== USUARIOS ====")
        print("1. Registrar Usuario")
        print("2. Mostrar Usuarios")
        print("3. Buscar Usuario")
        print("4. Leer archivo TXT/CSV/JSON")
        print("5. Salir")

        opcion = input("\nSeleccione una Opcion: ")

        if opcion == "1":
            registrar_usuario()
        elif opcion == "2":
            mostrar_usuarios()
        elif opcion == "3":
            buscar_usuario()
        elif opcion == "4":
            leer_archivo_general()
        elif opcion == "5":
            print("Programa Finalizado.")
        else:
            print("Opcion no valida. Intente de nuevo.")


menu()
