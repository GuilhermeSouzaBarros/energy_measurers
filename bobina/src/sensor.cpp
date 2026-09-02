#include "sensor.hpp"

#include <Arduino.h>
#include <Wire.h>

#include <soc/sens_reg.h>
#include <soc/sens_struct.h>

#include "driver/adc.h"
#include "hal/adc_types.h"
#include "soc/adc_channel.h"

#define ADC_PIN 34 // Pin 34 -> ADC1_CHANNEL_6
#define ADC_CHANNEL ADC1_CHANNEL_6

const float referenceVoltage = 3.3; // ESP32 logic voltage

void initSensor() {
    int unused = adc1_get_raw(ADC_CHANNEL); // used to configure adc
    Serial.println("Bobina detectada\n");
    analogReadResolution(12);
}

void printSensorTitle() {
    Serial.println("\n========================================================");
    Serial.println("Medidor de Energia ( ESP32 / Bobina )\n");
    Serial.println("========================================================\n");
}

int sensorMeasurementIntervalUS() {
    return 14;
}

int sensorMeasurementsPerSecond() {
    return 1000000 / sensorMeasurementIntervalUS();
}

float getMeasurement() {
    // Based in: https://www.toptal.com/developers/embedded/esp32-audio-sampling
    // By Iran Voras

    uint16_t adc_value;
    SENS.sar_meas_start1.sar1_en_pad = (1 << ADC_CHANNEL);
    while (SENS.sar_slave_addr1.meas_status != 0);
    SENS.sar_meas_start1.meas1_start_sar = 0;
    SENS.sar_meas_start1.meas1_start_sar = 1;
    while (SENS.sar_meas_start1.meas1_done_sar == 0);
    adc_value = SENS.sar_meas_start1.meas1_data_sar;
    return adc_value >> 4;
}
