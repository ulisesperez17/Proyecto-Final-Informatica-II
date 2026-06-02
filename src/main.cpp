// ============================================================================
// Biblioteca necesaria para utilizar el sensor DHT22.
// Esta biblioteca contiene todas las funciones para comunicarse con el sensor.
// ============================================================================
#include <DHT.h>

// ============================================================================
// DEFINICIÓN DE CONSTANTES
// ============================================================================

// GPIO donde está conectado el pin de datos del DHT22.
// En este caso el cable DATA del sensor está conectado al GPIO 4.
#define DHTPIN 4

// Tipo de sensor utilizado.
// La biblioteca soporta distintos sensores (DHT11, DHT22, etc.).
// Aquí indicamos que estamos utilizando un DHT22.
#define DHTTYPE DHT22


// ============================================================================
// CLASE MonitorClima
// ============================================================================
//
// Una clase es una plantilla que permite agrupar variables y funciones
// relacionadas en una sola estructura.
//
// En este caso, la clase se encarga de:
//  - Inicializar el sensor.
//  - Leer temperatura y humedad.
//  - Verificar errores de lectura.
//  - Enviar los datos a la computadora mediante el puerto serie.
//
// ============================================================================

class MonitorClima {

private:

    // ------------------------------------------------------------------------
    // Objeto privado de tipo DHT.
    //
    // Este objeto es el encargado de comunicarse físicamente con el sensor.
    // Al ser privado, solamente puede ser utilizado desde dentro de la clase.
    // ------------------------------------------------------------------------
    DHT _dht;

public:

    // ------------------------------------------------------------------------
    // CONSTRUCTOR
    //
    // Se ejecuta automáticamente cuando se crea un objeto de esta clase.
    //
    // Recibe:
    //  - pin  -> GPIO donde está conectado el sensor.
    //  - tipo -> modelo del sensor (DHT22).
    //
    // Con esos datos se inicializa el objeto _dht.
    // ------------------------------------------------------------------------
    MonitorClima(uint8_t pin, uint8_t tipo) : _dht(pin, tipo) {}



    // ------------------------------------------------------------------------
    // MÉTODO comenzar()
    //
    // Inicializa el sensor DHT22.
    // Debe ejecutarse una sola vez al inicio del programa.
    // ------------------------------------------------------------------------
    void comenzar() {

        // Inicia la comunicación con el sensor.
        _dht.begin();
    }



    // ------------------------------------------------------------------------
    // MÉTODO leerYTransmitir()
    //
    // Realiza una lectura del sensor y envía los datos a la computadora.
    // ------------------------------------------------------------------------
    void leerYTransmitir() {

        // --------------------------------------------------------------------
        // Lectura de humedad relativa (%)
        // Ejemplo de valor obtenido: 58.3
        // --------------------------------------------------------------------
        float humedad = _dht.readHumidity();

        // --------------------------------------------------------------------
        // Lectura de temperatura en grados Celsius.
        // Ejemplo de valor obtenido: 24.7
        // --------------------------------------------------------------------
        float temperatura = _dht.readTemperature();



        // --------------------------------------------------------------------
        // VERIFICACIÓN DE ERRORES
        //
        // Si el sensor falla durante la lectura,
        // la biblioteca devuelve NaN (Not a Number).
        //
        // isnan() devuelve true cuando el valor no es válido.
        // --------------------------------------------------------------------
        if (isnan(humedad) || isnan(temperatura)) {

            // Se informa el error por el monitor serie.
            Serial.println("ERROR: No fue posible obtener datos del DHT22");

            // Se abandona la función para evitar transmitir datos inválidos.
            return;
        }



        // --------------------------------------------------------------------
        // ENVÍO DE DATOS POR PUERTO SERIE
        //
        // Los datos se envían en formato CSV:
        //
        // temperatura,humedad
        //
        // Ejemplo:
        // 24.7,58.3
        //
        // Este formato es fácil de procesar desde Python.
        // --------------------------------------------------------------------

        // Envía la temperatura con un decimal.
        Serial.print(temperatura, 1);

        // Separador CSV.
        Serial.print(",");

        // Envía la humedad con un decimal.
        Serial.print(humedad, 1);

        // Fin de línea.
        // Indica que terminó el envío de un registro completo.
        Serial.println();
    }
};


// ============================================================================
// CREACIÓN DEL OBJETO GLOBAL
// ============================================================================
//
// Se crea un objeto llamado "miSensor" utilizando la clase MonitorClima.
//
// Parámetros enviados:
//  - GPIO 4
//  - Sensor DHT22
//
// Gracias a esto podremos acceder a todos los métodos de la clase.
// ============================================================================
MonitorClima miSensor(DHTPIN, DHTTYPE);


// ============================================================================
// FUNCIÓN setup()
// ============================================================================
//
// Se ejecuta una sola vez cuando el ESP32 se enciende o reinicia.
//
// Aquí se realizan todas las configuraciones iniciales.
// ============================================================================
void setup() {

    // ------------------------------------------------------------------------
    // Inicialización del puerto serie.
    //
    // Velocidad: 115200 bits por segundo.
    //
    // Este canal se utiliza para enviar los datos a la computadora,
    // donde posteriormente serán recibidos por el programa en Python.
    // ------------------------------------------------------------------------
    Serial.begin(115200);



    // ------------------------------------------------------------------------
    // Inicializa el sensor DHT22.
    // ------------------------------------------------------------------------
    miSensor.comenzar();
}


// ============================================================================
// FUNCIÓN loop()
// ============================================================================
//
// Se ejecuta continuamente mientras el ESP32 esté encendido.
//
// Cuando llega al final de la función vuelve automáticamente al inicio,
// formando un ciclo infinito.
// ============================================================================
void loop() {

    // ------------------------------------------------------------------------
    // Realiza una lectura del sensor y transmite los datos por serie.
    // ------------------------------------------------------------------------
    miSensor.leerYTransmitir();



    // ------------------------------------------------------------------------
    // Espera 2000 milisegundos (2 segundos).
    //
    // Esto evita realizar lecturas demasiado rápidas.
    // Además, el DHT22 recomienda un intervalo mínimo cercano a 2 segundos
    // entre mediciones para obtener resultados confiables.
    // ------------------------------------------------------------------------
    delay(2000);
}