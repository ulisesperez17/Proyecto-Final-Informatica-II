# =============================================================================
# IMPORTACIÓN DE BIBLIOTECAS
# =============================================================================

# Tkinter permite crear interfaces gráficas (ventanas, botones, etiquetas, etc.)
import tkinter as tk

# ttk contiene widgets con una apariencia más moderna que los de Tkinter clásico
from tkinter import ttk

# Biblioteca para comunicarse mediante puertos serie (USB, COM, etc.)
import serial

# Permite ejecutar tareas en paralelo mediante hilos (threads)
import threading

# Biblioteca para trabajar con archivos CSV
import csv

# Permite obtener la fecha y hora actual del sistema
from datetime import datetime


# =============================================================================
# CLASE PRINCIPAL DE LA APLICACIÓN
# =============================================================================
#
# Esta clase controla:
#   - La interfaz gráfica.
#   - La comunicación con el ESP32.
#   - La actualización de los datos en pantalla.
#   - El almacenamiento histórico de mediciones.
#
# =============================================================================

class AppMonitoreoClima:

    """
    Clase principal del sistema de monitoreo climático.

    Utiliza Programación Orientada a Objetos (POO) para organizar
    todas las funcionalidades relacionadas con la aplicación.
    """

    # =========================================================================
    # CONSTRUCTOR
    # =========================================================================
    #
    # Se ejecuta automáticamente cuando se crea el objeto.
    # Aquí se inicializan las variables y se prepara la interfaz.
    #
    # =========================================================================

    def __init__(self, root):

        # ---------------------------------------------------------------------
        # Guarda la ventana principal recibida desde main()
        # ---------------------------------------------------------------------
        self.root = root

        # Título que aparecerá en la barra superior de la ventana
        self.root.title("Estación Meteorológica - Panel de Control")

        # Tamaño inicial de la ventana
        self.root.geometry("500x400")

        # Tamaño mínimo permitido
        self.root.minsize(400, 300)



        # ---------------------------------------------------------------------
        # CONFIGURACIÓN DEL PUERTO SERIE
        # ---------------------------------------------------------------------
        #
        # COM5 es el puerto donde Windows detecta el ESP32.
        # Puede variar según la computadora utilizada.
        #
        # ---------------------------------------------------------------------

        self.puerto_serial = "COM5"

        # Debe coincidir con la velocidad configurada en el ESP32
        self.baudios = 115200

        # Variable de control para saber si el programa sigue ejecutándose
        self.corriendo = False



        # Crear todos los elementos visuales de la interfaz
        self.crear_interfaz()

        # Iniciar la lectura de datos desde el ESP32
        self.iniciar_lectura()



    # =========================================================================
    # CREACIÓN DE LA INTERFAZ GRÁFICA
    # =========================================================================

    def crear_interfaz(self):

        # ---------------------------------------------------------------------
        # Frame principal
        #
        # Funciona como un contenedor donde se colocarán todos los elementos.
        # ---------------------------------------------------------------------
        ejex = ttk.Frame(self.root, padding="20")

        # fill=tk.BOTH permite ocupar todo el espacio disponible.
        # expand=True permite crecer cuando la ventana se agranda.
        ejex.pack(fill=tk.BOTH, expand=True)



        # ---------------------------------------------------------------------
        # TÍTULO PRINCIPAL
        # ---------------------------------------------------------------------
        titulo = ttk.Label(
            ejex,
            text="MONITOREO EN TIEMPO REAL",
            font=("Arial", 16, "bold")
        )

        titulo.pack(pady=10)



        # ---------------------------------------------------------------------
        # SECCIÓN DE TEMPERATURA
        # ---------------------------------------------------------------------

        self.frame_temp = ttk.LabelFrame(
            ejex,
            text=" Temperatura ",
            padding="10"
        )

        self.frame_temp.pack(
            fill=tk.X,
            expand=True,
            pady=5
        )

        # Etiqueta donde se mostrará el valor de temperatura
        self.lbl_temp = ttk.Label(
            self.frame_temp,
            text="--.- °C",
            font=("Arial", 24, "bold"),
            foreground="red"
        )

        self.lbl_temp.pack()



        # ---------------------------------------------------------------------
        # SECCIÓN DE HUMEDAD
        # ---------------------------------------------------------------------

        self.frame_hum = ttk.LabelFrame(
            ejex,
            text=" Humedad Ambiente ",
            padding="10"
        )

        self.frame_hum.pack(
            fill=tk.X,
            expand=True,
            pady=5
        )

        # Etiqueta donde se mostrará la humedad recibida
        self.lbl_hum = ttk.Label(
            self.frame_hum,
            text="--.- %",
            font=("Arial", 24, "bold"),
            foreground="blue"
        )

        self.lbl_hum.pack()



        # ---------------------------------------------------------------------
        # BARRA DE ESTADO
        #
        # Informa si existe conexión con el ESP32.
        # ---------------------------------------------------------------------
        self.lbl_estado = ttk.Label(
            ejex,
            text="Estado: Desconectado",
            font=("Arial", 10, "italic")
        )

        self.lbl_estado.pack(
            side=tk.BOTTOM,
            fill=tk.X
        )



    # =========================================================================
    # INICIO DE LA LECTURA SERIAL
    # =========================================================================

    def iniciar_lectura(self):

        # Indica que el sistema comienza a ejecutarse
        self.corriendo = True

        # ---------------------------------------------------------------------
        # CREACIÓN DEL HILO SECUNDARIO
        #
        # Si la lectura serial se ejecutara en el hilo principal,
        # la interfaz se congelaría mientras espera datos.
        #
        # Por eso se utiliza threading.
        # ---------------------------------------------------------------------
        self.hilo_serial = threading.Thread(

            # Función que ejecutará el hilo
            target=self.leer_puerto_serie,

            # El hilo finalizará automáticamente cuando cierre la aplicación
            daemon=True
        )

        # Inicia el hilo
        self.hilo_serial.start()



    # =========================================================================
    # LECTURA DEL PUERTO SERIE
    # =========================================================================

    def leer_puerto_serie(self):

        try:

            # -----------------------------------------------------------------
            # Apertura del puerto COM
            # -----------------------------------------------------------------
            ser = serial.Serial(
                self.puerto_serial,
                self.baudios,
                timeout=1
            )

            # Actualiza el estado de conexión
            self.lbl_estado.config(
                text=f"Conectado en {self.puerto_serial}"
            )



            # -----------------------------------------------------------------
            # Bucle principal de lectura
            # -----------------------------------------------------------------
            while self.corriendo:

                # Lee una línea completa enviada por el ESP32
                linea = ser.readline().decode('utf-8').strip()

                # Si llegó información válida
                if linea:

                    # El ESP32 envía:
                    # temperatura,humedad
                    #
                    # Ejemplo:
                    # 24.8,58.2
                    datos = linea.split(',')

                    # Verifica que existan exactamente dos datos
                    if len(datos) == 2:

                        temp = datos[0]
                        hum = datos[1]



                        # -----------------------------------------------------
                        # ACTUALIZACIÓN DE LA INTERFAZ
                        # -----------------------------------------------------

                        self.lbl_temp.config(
                            text=f"{temp} °C"
                        )

                        self.lbl_hum.config(
                            text=f"{hum} %"
                        )



                        # -----------------------------------------------------
                        # ALMACENAMIENTO DE DATOS
                        # -----------------------------------------------------
                        self.guardar_en_csv(temp, hum)



        except Exception as e:

            # Si ocurre algún error (por ejemplo puerto inexistente)
            self.lbl_estado.config(
                text="Error de conexión o puerto no encontrado."
            )



    # =========================================================================
    # GUARDADO DE DATOS EN ARCHIVO CSV
    # =========================================================================

    def guardar_en_csv(self, temp, hum):

        # ---------------------------------------------------------------------
        # Obtiene fecha y hora actual
        # ---------------------------------------------------------------------
        fecha_hora = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )



        # ---------------------------------------------------------------------
        # APERTURA DEL ARCHIVO CSV
        #
        # mode="a" significa Append:
        # agrega datos al final sin borrar los anteriores.
        # ---------------------------------------------------------------------
        with open(
            "historial_clima.csv",
            mode="a",
            newline="",
            encoding="utf-8"
        ) as archivo:



            # Crea un objeto escritor CSV
            escritor = csv.writer(archivo)



            # Guarda una fila con:
            # Fecha y hora
            # Temperatura
            # Humedad
            escritor.writerow([
                fecha_hora,
                temp,
                hum
            ])



# =============================================================================
# PROGRAMA PRINCIPAL
# =============================================================================
#
# Este bloque solamente se ejecuta cuando este archivo se ejecuta directamente.
#
# =============================================================================

if __name__ == "__main__":

    # Crea la ventana principal de Tkinter
    root = tk.Tk()

    # Crea el objeto de la aplicación
    app = AppMonitoreoClima(root)

    # Inicia el bucle principal de la interfaz gráfica
    # Mantiene la ventana abierta y esperando eventos.
    root.mainloop()