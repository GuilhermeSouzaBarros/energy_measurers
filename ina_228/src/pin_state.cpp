#include "pin_state.hpp"

#include <Arduino.h>
#include <Wire.h>

#define TRIGGER_PIN_RASPBERRYPI 32
#define TRIGGER_PIN_DEBIAN 33

int trigger_state_raspberry_last;
int trigger_state_raspberry_now;

int trigger_state_debian_last;
int trigger_state_debian_now;

void initPin() {
    // Configura entradas com pull-down interno
    pinMode(TRIGGER_PIN_RASPBERRYPI, INPUT_PULLDOWN);
    pinMode(TRIGGER_PIN_DEBIAN, INPUT_PULLDOWN);

    trigger_state_raspberry_last = digitalRead(TRIGGER_PIN_RASPBERRYPI);
    trigger_state_debian_last = digitalRead(TRIGGER_PIN_DEBIAN);

    while (trigger_state_raspberry_last != 0) {
        Serial.printf("Esperando pino raspberry %d: %d\n", TRIGGER_PIN_RASPBERRYPI, trigger_state_raspberry_last);
        delay(1000);
        trigger_state_debian_last = digitalRead(TRIGGER_PIN_RASPBERRYPI);
    }
    while (trigger_state_debian_last != 0) {
        Serial.printf("Esperando pino debian %d: %d\n", TRIGGER_PIN_DEBIAN, trigger_state_debian_last);
        delay(1000);
        trigger_state_debian_last = digitalRead(TRIGGER_PIN_DEBIAN);
    }
    Serial.printf("Pinos configurados.\n");
}

int checkStateSwap() {
    // Atualiza os estados de trigger
    trigger_state_raspberry_now = digitalRead(TRIGGER_PIN_RASPBERRYPI);
    trigger_state_debian_now = digitalRead(TRIGGER_PIN_DEBIAN);
    
    int swap_raspberry  = trigger_state_raspberry_last  != trigger_state_raspberry_now;
    int swap_debian     = trigger_state_debian_last     != trigger_state_debian_now;

    trigger_state_raspberry_last = trigger_state_raspberry_now;
    trigger_state_debian_last    = trigger_state_debian_now;
    
    if (swap_debian && swap_raspberry) {
        Serial.printf("Double swap detected\n");
    }
    
    return swap_raspberry || swap_debian;
}
