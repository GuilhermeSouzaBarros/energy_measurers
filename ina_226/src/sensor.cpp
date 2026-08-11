#include "sensor.hpp"

#include <Arduino.h>
#include <Wire.h>
#include <INA226_WE.h>

// Configuração INA226
// Endereço padrão: 0x40 (A0=GND, A1=GND)
// Shunt: 0.010 Ohm (10 mOhm) - adequado para até 7.1A
// Especificações: 19V máx, 7.1A máx, 130W máx
#define I2C_ADDRESS 0x40
#define SHUNT_RESISTOR_OHMS 0.010  // 10 mOhm
#define MAX_CURRENT_AMPS 7.1       // 7.1A máximo
#define MAX_VOLTAGE_VOLTS 19.0     // 19V máximo
#define MAX_POWER_WATTS 130.0      // 130W máximo

INA226_WE INA(I2C_ADDRESS);

void initSensor() {
    Serial.println("Inicializando INA226... ");
    if (!INA.init()) {
        Serial.println("ERRO: INA226 nao encontrado! Verifique conexoes I2C.");
        Serial.println("Verifique:");
        Serial.println("  - Conexoes SDA (GPIO21) e SCL (GPIO22)");
        Serial.println("  - Alimentacao do INA226");
        Serial.println("  - Endereco I2C (padrao: 0x40)");
        while (1) {
            delay(1000);
            Serial.println("Tentando conectar INA226...");
            if (INA.init()) break;
        }
    }
    Serial.println("OK!");
    
    INA.setResistorRange(SHUNT_RESISTOR_OHMS, MAX_CURRENT_AMPS);
    
    // Configura modo de medição: contínuo, medindo tensão do barramento e shunt
    INA.setMeasureMode(INA226_CONTINUOUS);
    
    // Configura tempo de conversão e média
    INA.setConversionTime(INA226_CONV_TIME_140);
    INA.setAverage(INA226_AVERAGE_1);
    
    Serial.println("INA226 configurado\n");
}

void printSensorTitle() {
    Serial.println("\n========================================================");
    Serial.println("Medidor de Energia ( ESP32 / INA226 )\n");
    Serial.println("========================================================\n");
}

int sensorMeasurementIntervalUS() {
    return 280;
}

int sensorMeasurementsPerSecond() {
    return 1000000 / sensorMeasurementIntervalUS();
}

float getMeasurement() {
    return INA.getBusPower() / 10.0f;
}
