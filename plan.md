# Plan

Air quality sensors (VOC, temperature, humidity, CO2) and an anomaly detection edge AI for the purpose of detecting changes for educational settings.

You would have a set of ESP32s with the sensors connected, that communicate over ZigBee to a Raspberry Pi that will recieve the data with ZigBee2MQTT. Raw data will be sent to InfluxDB (running in Docker) and the AI will process the data against the model for anomaly detection and send the data to InfluxDB.

For data visualisation, I will use Grafana running in Docker, the InfluxDB will be a data source. I will have a dashboard that displays three time series graph for all three classrooms and three state timelines for the anomalies with a history of them (including when they were resolved).

## Parts

- Raspberry Pi (MQTT broker and edge AI)
- Per ESP32:
    - ESP32-C6
    - DHT22
    - CCS811
    - Breadboard
- PC with Docker
  
