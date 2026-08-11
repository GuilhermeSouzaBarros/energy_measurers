#include "sensor.hpp"

#include <Arduino.h>
#include <Wire.h>

#define ADC_PIN 34
const float referenceVoltage = 3.3; // ESP32 logic voltage

void initSensor() {
    Serial.println("Bobina detectada\n");
    analogReadResolution(12);
}

void printSensorTitle() {
    Serial.println("\n========================================================");
    Serial.println("Medidor de Energia ( ESP32 / Bobina )\n");
    Serial.println("========================================================\n");
}

int sensorMeasurementIntervalUS() {
    return 125;
}

int sensorMeasurementsPerSecond() {
    return 1000000 / sensorMeasurementIntervalUS();
}

float getMeasurement() {
    int adcValue = analogRead(ADC_PIN);
    float voltageAtPin = (adcValue / 4095.0f) * referenceVoltage;
    
    // Not placing this here because tension is an unsigned int
    // the offset is made at the processer
    // float inputVoltage = voltageAtPin - 1.65f;
    
    return voltageAtPin * 256;
}
