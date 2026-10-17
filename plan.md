# Plan

- Prior to requesting parts I'm going to test the range of BLE indoors, if it doesn't work I will look into ZigBee and ask Slav and Norbert for advice.

Air quality sensors (VOC, temp., humidity, PM2.5) and an anomoly detection edge AI for the purpose of detecting changes for educational settings.

You would have a set of ESP32s with the sensors connected, that communicate over BLE with MQTT to a Raspberry Pi that runs the edge AI and sends to the server the data.

The server and database will be a self-hosted Java Spring and database (look into IoT DBs), both running through Docker on a PC. The front-end would be a React Native app that recieves updates if an anomoly is detected and can view data visualisations.

<img width="597" height="671" alt="image" src="https://github.com/user-attachments/assets/cd7b4a5c-83be-4fd0-8b71-fc0480bc90a8" />

## Parts

- Raspberry Pi (MQTT broker and edge AI)
- Per ESP32:
    - ESP32 with BLE
    - Temperture sensor
    - Humidity sensor
    - VOC sensor
    - PM2.5 sensor
    - Other sensors?
    - Breadboard
  
