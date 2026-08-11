#include "sensor.hpp"

#include <Arduino.h>
#include <Wire.h>

#include "INA228.h"

// Configuração INA228
// Endereço padrão: 0x40 (A0=GND, A1=GND)
// Shunt: 0.010 Ohm (10 mOhm) - adequado para até 7.1A
// Especificações: 19V máx, 7.1A máx, 130W máx
#define I2C_ADDRESS 0x40
#define SHUNT_RESISTOR_OHMS 0.010  // 10 mOhm
#define MAX_CURRENT_AMPS 7.1       // 7.1A máximo
#define MAX_VOLTAGE_VOLTS 19.0     // 19V máximo
#define MAX_POWER_WATTS 130.0      // 130W máximo

// Instância do INA228
INA228 ina(I2C_ADDRESS);

void initSensor() {
    Serial.println("Inicializando INA228... ");
    if (!ina.begin()) {
        Serial.println("ERRO: INA228 nao encontrado! Verifique conexoes I2C.");
        Serial.println("Verifique:");
        Serial.println("  - Conexoes SDA (GPIO21) e SCL (GPIO22)");
        Serial.println("  - Alimentacao do INA228");
        Serial.println("  - Endereco I2C (padrao: 0x40)");
        while (1) {
            delay(1000);
            Serial.println("Tentando conectar INA228...");
            if (ina.begin()) break;
        }
    }
    Serial.println("OK!");
    
    // Configura calibração para 10A máximo com shunt de 0.015 Ohms
    ina.setMaxCurrentShunt(10.0, 0.015);

    // Configura modo de conversão contínua de BUS e SHUNT
    ina.setMode(INA228_MODE_CONT_BUS_SHUNT);

    // Configura tempos de conversão para velocidade
    ina.setBusVoltageConversionTime(INA228_150_us);
    ina.setShuntVoltageConversionTime(INA228_150_us);
    ina.setAverage(INA228_1_SAMPLE);
    
    // Configura ADCRange para resolução máxima
    ina.setADCRange(false);

    Serial.println("INA228 configurado\n");
}

void printSensorTitle() {
    Serial.println("\n========================================================");
    Serial.println("Medidor de Energia ( ESP32 / INA22* )\n");
    Serial.println("========================================================\n");
}

int sensorMeasurementIntervalUS() {
    return 300;
}

int sensorMeasurementsPerSecond() {
    return 1000000 / sensorMeasurementIntervalUS();
}

float getMeasurement() {
    return ina.getPower() * 100.0f;
}
