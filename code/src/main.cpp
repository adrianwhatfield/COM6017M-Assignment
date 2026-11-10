#include <Arduino.h>
#include <dhtnew.h>
#include <Wire.h>
#include "Adafruit_CCS811.h"
#include "Zigbee.h"

// Pins and enpoints
#define I2C_SDA 6
#define I2C_SCL 7
#define DHT_PIN 5
#define TEMP_SENSOR_ENDPOINT_NUMBER 10
#define CARBON_DIOXIDE_SENSOR_ENDPOINT_NUMBER 11
#define TVOC_SENSOR_ENDPOINT_NUMBER 12

// Sensors
DHTNEW dht(DHT_PIN);
Adafruit_CCS811 ccs;
ZigbeeTempSensor zbTempSensor = ZigbeeTempSensor(TEMP_SENSOR_ENDPOINT_NUMBER);
ZigbeeCarbonDioxideSensor zbCarbonDioxideSensor = ZigbeeCarbonDioxideSensor(CARBON_DIOXIDE_SENSOR_ENDPOINT_NUMBER);
ZigbeeAnalog zbTVOCSensor = ZigbeeAnalog(TVOC_SENSOR_ENDPOINT_NUMBER);

// Sensor readings
float temperature;
float humidity;
uint16_t tvoc;
uint16_t eco2;

void setup() {
    Serial.begin(115200);
    delay(3000);

    // CCS811 setup
    Wire.begin(I2C_SDA, I2C_SCL);
    Wire.setClock(100000);

    if (!ccs.begin(0x5A, &Wire)) {
        Serial.println("ERROR: CCS811 NOT FOUND!");
        while (true) {
            delay(1000);
        }
    }

    // DHT setup
    dht.setType(22);

    // Zigbee setup
    zbTempSensor.setMinMaxValue(-40, 80);
    zbTempSensor.addHumiditySensor(0, 100, 1, 0.0);
    Zigbee.addEndpoint(&zbTempSensor);

    zbCarbonDioxideSensor.setMinMaxValue(400, 10000);
    Zigbee.addEndpoint(&zbCarbonDioxideSensor);

    zbTVOCSensor.addAnalogInput();
    zbTVOCSensor.setAnalogInputApplication(0);
    zbTVOCSensor.setAnalogInputDescription("TVOC ppb");
    zbTVOCSensor.setAnalogInputResolution(1);
    zbTVOCSensor.setAnalogInputMinMax(0, 1187);

    Zigbee.addEndpoint(&zbTVOCSensor);

    if (!Zigbee.begin()) {
        Serial.println("Zigbee failed to start!");
        Serial.println("Rebooting...");
        ESP.restart();
    } else {
        Serial.println("Zigbee started successfully!");
    }
    Serial.println("Connecting to network");
    while (!Zigbee.connected()) {
        Serial.print(".");
        delay(100);
    }

    zbTempSensor.setReporting(0, 15, 0);
    zbTempSensor.setHumidityReporting(0, 15, 0);
    zbCarbonDioxideSensor.setReporting(0, 15, 0);
    zbTVOCSensor.setAnalogInputReporting(0, 15, 0);

    Serial.println("--------------------");
}

// Read temp + humi and print to terminal
void readDHT() {
    int chk = dht.read();

    switch (chk) {
        case DHTLIB_OK:
            Serial.println("OK");
            break;
        case DHTLIB_ERROR_CHECKSUM:
            Serial.println("Checksum error");
            break;
        case DHTLIB_ERROR_TIMEOUT_A:
            Serial.println("Time out A error,\t");
            break;
        case DHTLIB_ERROR_TIMEOUT_B:
            Serial.println("Time out B error");
            break;
        case DHTLIB_ERROR_TIMEOUT_C:
            Serial.println("Time out C error");
            break;
        case DHTLIB_ERROR_TIMEOUT_D:
            Serial.println("Time out D error");
            break;
        case DHTLIB_ERROR_SENSOR_NOT_READY:
            Serial.println("Sensor not ready");
            break;
        case DHTLIB_ERROR_BIT_SHIFT:
            Serial.println("Bit shift error");
            break;
        case DHTLIB_WAITING_FOR_READ:
            Serial.println("Waiting for read");
            break;
        default:
            Serial.println("Unknown: ");
            Serial.println(chk);
            break;
    }

    humidity = dht.getHumidity();
    temperature = dht.getTemperature();
    zbTempSensor.setTemperature(temperature);
    zbTempSensor.setHumidity(humidity);

    Serial.print(humidity);
    Serial.println("%");
    Serial.print(temperature);
    Serial.println(" C");
    
}

// Read CO2 and tVOC and print to terminal
void readCSS() {
    if (ccs.available()) {

        if (!ccs.readData()) {
            eco2 = ccs.geteCO2();
            tvoc = ccs.getTVOC();
            zbCarbonDioxideSensor.setCarbonDioxide((float)eco2);
            zbTVOCSensor.setAnalogInput((float)tvoc);

            Serial.print("eCO2: ");
            Serial.print(eco2);
            Serial.println(" ppm");

            Serial.print("TVOC: ");
            Serial.print(tvoc);
            Serial.println(" ppb");

        } else {
            Serial.println("CCS811 READ ERROR");
        }

    } else {
        Serial.println("CCS811 DATA NOT READY");
    }
}

void loop() {
    readDHT();
    readCSS();

    //zbTempSensor.report();
    //zbCarbonDioxideSensor.report();

    Serial.println("--------------------");

    delay(2500);
}