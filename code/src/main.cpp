#include <Arduino.h>
#include <DHT.h>
#include <Wire.h>
#include "Adafruit_CCS811.h"

#define I2C_SDA 6
#define I2C_SCL 7

#define DHT_PIN 5
#define DHT_TYPE DHT22

DHT dht(DHT_PIN, DHT_TYPE);
Adafruit_CCS811 ccs;

void setup() {
    Serial.begin(115200);
    delay(3000);

    Serial.println("FireBeetle ESP32-C6 STARTED");

    dht.begin();
    Serial.println("DHT22 STARTED");

    Wire.begin(I2C_SDA, I2C_SCL);
    Wire.setClock(100000);

    Serial.println("Starting CCS811...");

    // Start CCS811
    if (!ccs.begin(0x5A, &Wire)) {
        Serial.println("ERROR: CCS811 NOT FOUND!");
        while (true) {
            delay(1000);
        }
    }

    Serial.println("--------------------");
}

void loop() {
    float humidity = dht.readHumidity();
    float temperature = dht.readTemperature();

    if (isnan(humidity) || isnan(temperature)) {
        Serial.println("FAILED TO READ DHT22");
    } else {
        Serial.printf("Humidity: %.2f%%\n", humidity);
        Serial.printf("Temperature: %.2f C\n", temperature);
    }

if (ccs.available()) {

        if (!ccs.readData()) {

            uint16_t eco2 = ccs.geteCO2();
            uint16_t tvoc = ccs.getTVOC();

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

    Serial.println("--------------------");

    delay(2500);
}