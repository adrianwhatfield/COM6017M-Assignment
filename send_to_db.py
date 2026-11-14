from paho.mqtt import client as mqtt_client
import time
import json
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
import os
from dotenv import load_dotenv

broker = 'localhost'
port = 1883
base_topic = 'zigbee2mqtt/classroom_'
num_rooms = 2

load_dotenv()

influx_url = 'http://192.168.1.108:8086'
influx_token = os.getenv(DB_KEY)
influx_org = 'school'
influx_bucket = 'air_quality'

influx_client = InfluxDBClient(
	url=influx_url,
	token=influx_token,
	org=influx_org
)

rename_keys = {
	'analog_in_temperature_12': 'voc',
	'co2_11': 'co2'
}

write_api = influx_client.write_api(write_options=SYNCHRONOUS)

def on_connect(client, userdata, flags, reason_code, properties):
	if reason_code == 0:
		print("Connected to broker")
		for room in range(1, num_rooms + 1):
			client.subscribe(base_topic + str(room))
	else:
		print(f"Connection failed: {reason_code}")

def on_message(client, userdata, message):
	data = json.loads(message.payload.decode('utf-8'))
	room = message.topic.split('/')[-1]
	
	for old_name, new_name in rename_keys.items():
		if old_name in data:
			data[new_name] = data.pop(old_name)
	
	print(f"Received data from {room}: {data}")
	
	point = Point("classroom_env").tag('room', room)
	
	for key, value in data.items():
		if isinstance(value, (int, float)) and not isinstance(value, bool):
			point.field(key, float(value))
			
	write_api.write(
		bucket=influx_bucket,
		org=influx_org,
		record=point
	)
	print(f"Successfully sent classroom {room} data to InfluxDB")

client = mqtt_client.Client(
	client_id='Python',
	callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2
)
client.on_connect = on_connect
client.on_message = on_message
client.connect(broker, port=port)
client.loop_start()

try:
	while True:
		time.sleep(1)

except KeyboardInterrupt:
	print("exiting")
finally:
	client.disconnect()
	client.loop_stop()
	write_api.close()
	influx_client.close()
