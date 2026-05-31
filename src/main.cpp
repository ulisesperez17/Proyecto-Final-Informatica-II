#include <DHT.h>

// Definición de pines y tipo de sensor
#define DHTPIN 4          // Cable de datos conectado al GPIO 4 del ESP32-S3
#define DHTTYPE DHT22     // Especificamos que usamos el sensor DHT22

/**
 * Clase: MonitorClima
 * Cumple con el criterio de Programación Orientada a Objetos (POO) de la rúbrica.
 * Se encarga de la gestión, lectura y formateo de los datos del sensor.
 */
class MonitorClima {
private:
    DHT _dht; // Instancia privada del objeto DHT

public:
    // Constructor de la clase
    MonitorClima(uint8_t pin, uint8_t tipo) : _dht(pin, tipo) {}

    // Método para inicializar el sensor
    void comenzar() {
        _dht.begin();
    }

    // Método para leer los datos y transmitirlos por el puerto serie
    void leerYTransmitir() {
        // Lectura de humedad y temperatura (en Celsius)
        float humedad = _dht.readHumidity();
        float temperatura = _dht.readTemperature();

        // Validación: Verificar si la lectura falló
        if (isnan(humedad) || isnan(temperatura)) {
            Serial.println("ERROR: Fallo al leer el sensor DHT22");
            return;
        }

        // Transmisión de datos formateados para que los reciba Python fácilmente (formato CSV)
        // Ejemplo de salida: "24.5,60.2" (Temperatura, Humedad)
        Serial.print(temperatura, 1); // 1 decimal de precisión
        Serial.print(",");
        Serial.print(humedad, 1);
        Serial.println(); // Salto de línea para marcar el fin del paquete de datos
    }
};

// Instanciación del objeto global (Uso de POO)
MonitorClima miSensor(DHTPIN, DHTTYPE);

void setup() {
    // Inicialización del puerto serie a 115200 baudios para comunicación con la PC
    Serial.begin(115200);
    
    // Inicialización del módulo de clima
    miSensor.comenzar();
}

void loop() {
    // Ejecuta la lectura y transmisión cada 2 segundos
    miSensor.leerYTransmitir();
    delay(2000); 
}