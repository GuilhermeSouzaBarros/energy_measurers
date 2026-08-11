#ifndef SENSOR
#define SENSOR

void initSensor();
void printSensorTitle();

int sensorMeasurementsPerSecond();
int sensorMeasurementIntervalUS();

float getMeasurement();

#endif
