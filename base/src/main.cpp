#include <stdlib.h>

#include <Arduino.h>
#include <Wire.h>

#include "pin_state.hpp"
#include "sensor.hpp"

// Configurações de Pinos
#define LED_PIN 2
#define I2C_SDA 21
#define I2C_SCL 22

// Diretiva de compilacao para que o tamanho das struct seja a soma das suas partes
#pragma pack(push, 1)
typedef struct outputData {
    u_short time;
    u_short power;
} outputData;
#pragma pack(pop)

#define TX_BUFFER_SIZE 1024 * 32
#define OUTPUT_DATA_SIZE TX_BUFFER_SIZE / sizeof(outputData)
// sizeof returns 8 during runtime with unsigned long as well

typedef struct outputBuffer {
    outputData data[OUTPUT_DATA_SIZE];
} outputBuffer;

outputBuffer output[2];
bool output_can_write[2] = {1, 1}; // writable buffers
bool output_can_flush[2] = {0, 0}; // flushable buffers
int output_to_flush[2] = {0, 0};   // size to flush per buffer
int output_next_flush = 0;

bool task_writer_ready = 0;
void taskWriter(void *parameter) {
    Serial.println("\tTarefa taskWriter iniciada");
    Serial.flush();
    task_writer_ready = 1;
    while (true) {
        if (output_can_flush[output_next_flush]) {
            unsigned int to_flush = sizeof(outputData) * output_to_flush[output_next_flush];
            if (to_flush > 0) {     
                digitalWrite(LED_PIN, HIGH);
                // Serial.printf("Would flush %d\n", to_flush);
                Serial.write((char *)(&output[output_next_flush]), to_flush);
                Serial.flush();
                digitalWrite(LED_PIN, LOW);
            }
            output_can_flush[output_next_flush] = 0;
            output_to_flush[output_next_flush] = 0;
            output_can_write[output_next_flush] = 1;
            output_next_flush = !output_next_flush;
        }
        vTaskDelay(1); //  / portTICK_PERIOD_MS
    }
}

int measurements_num, states_num;
int measurements_per_second, measurement_interval_us;

void setup() {
    // Inicializa Serial
    Serial.setTxBufferSize(TX_BUFFER_SIZE);
    Serial.begin(460800);
    delay(2000);
    
    printSensorTitle();

    // Configura LED como saída
    pinMode(LED_PIN, OUTPUT);
    digitalWrite(LED_PIN, LOW);

    // Inicia barramento I2C
    Wire.begin(I2C_SDA, I2C_SCL);
    Wire.setClock(400000); // 400kHz

    Serial.printf("I2C configurado (SDA: GPIO %d, SCL: GPIO %d)\n", I2C_SDA, I2C_SCL);

    initSensor();
    measurements_per_second = sensorMeasurementsPerSecond();
    measurement_interval_us = sensorMeasurementIntervalUS();

    initPin();

    Serial.println("\tIniciando taskWriter...");
    xTaskCreatePinnedToCore(taskWriter, "Writer", TX_BUFFER_SIZE * 2, NULL, 1, NULL, 0);
    while (!task_writer_ready)
        delay(1);

    while (Serial.available() == 0) {
        Serial.printf("Esperando número de medições...\n");
        delay(1000);
    }
    Serial.printf("Lendo número de medições\n");
    measurements_num = Serial.parseInt();
    states_num = Serial.parseInt();

    if (measurements_num == 0 || states_num == 0) {
        Serial.printf(
            "Número de medições (%d) ou estados inválidos (%d)\n",
            measurements_num,
            states_num
        );
        while (1) delay(10000);
    }

    Serial.printf("Medições: %d\n", measurements_num);
    Serial.printf("Estados: %d\n", states_num);
    Serial.printf("Medições por segundo: %d\n", measurements_per_second);
    Serial.printf("Intervalo entre medições: %d us\n", measurement_interval_us);
    Serial.println("Setup terminou com sucesso.\n\n");
    Serial.println("setup_finished");
    Serial.flush();

    // Aguarda conversões iniciais
    delay(500);
}


// Variáveis para controle de medição
int output_buffer_index = 0;
int output_buffer_data_index = 0;

void output_buffer_increment() {
    output_buffer_data_index++;
    output_to_flush[output_buffer_index]++;
    if (output_buffer_data_index < OUTPUT_DATA_SIZE)
        return;

    output_buffer_data_index = 0;
    output_can_write[output_buffer_index] = 0;
    output_can_flush[output_buffer_index] = 1;
    output_buffer_index = !output_buffer_index;
    while (!output_can_write[output_buffer_index]) {
        delayMicroseconds(500);
    }
}

unsigned int measurement_count = 0;
unsigned int state = 0;
unsigned long next_measurement = 0;

void send_state_swap() {
    memcpy(
        &(output[output_buffer_index].data[output_buffer_data_index]),
        "swp", 4
    );
    output_buffer_increment();
    
    state++;
    
    if (state == 1) next_measurement = micros();
    if (state > states_num) {
        measurement_count++;
        state = 0;
    }
}


void loop() {
    if (measurement_count >= measurements_num) {
        output_can_flush[output_buffer_index] = 1;
        delay(1500);
        Serial.printf("Finished\n");
        return;
    }

    int swaps = checkStateSwap();
    for (int i = 0; i < swaps; i++) send_state_swap();

    // Se está medindo, faz leituras contínuas
    if (state) {
        int time_now = micros();
        if (time_now < next_measurement) return;

        // Faz leitura (máxima velocidade possível)
        outputData *output_current = &(output[output_buffer_index].data[output_buffer_data_index]);
        
        output_current->time = time_now & 0xFFFF;
        if (
            (*((char*)&output_current->time)       == 's' &&
             *(((char*)&output_current->time) + 1) == 'w') ||
            (*((char*)&output_current->time)       == 'e' &&
             *(((char*)&output_current->time) + 1) == 'n')
        ) {
            output_current->time++;
        }

        output_current->power = getMeasurement();
        next_measurement += measurement_interval_us;
        
        output_buffer_increment();
    }
}
