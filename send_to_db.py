from paho.mqtt import client as mqtt_client
import json
from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import OneHotEncoder
import datetime
import time

broker = 'localhost'
port = 1883
base_topic = 'zigbee2mqtt/classroom_'
num_rooms = 2

influx_url = 'http://192.168.1.106:8086'
influx_token = 'e3a7739b9929fbf2b5b33f581cbe50e09b98bea61b9e65cfe97574d724119088'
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

def create_time_features(df):
	df['dayofmonth'] = df['_time'].dt.day
	df['dayofweek'] = df['_time'].dt.day_of_week
	df['month'] = df['_time'].dt.month
	df['dayofyear'] = df['_time'].dt.day_of_year
	df['hour'] = df['_time'].dt.hour
	df['minute'] = df['_time'].dt.minute
	df['second'] = df['_time'].dt.second
	return df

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
	
	with open('model.pkl', 'rb') as f:
		model = pickle.load(f)
		
	print(data)
	df = pd.DataFrame([data])
	df['_time'] = datetime.datetime.now()
	if room == 'classroom_1':
		df['room_classroom_1'] = 1.0
		df['room_classroom_2'] = 0.0
	else:
		df['room_classroom_1'] = 0.0
		df['room_classroom_2'] = 1.0
		
	
	df.drop(labels=['linkquality'], axis=1, inplace=True)
	df = df.melt(
		id_vars=['_time', 'room_classroom_1', 'room_classroom_2'],
		var_name='_field',
		value_name='_value'
	)
	#create_time_features(df)
	#df.drop(labels=['_time'], axis=1, inplace=True)
	print(df.head())
	
	cat_cols = df.select_dtypes(include=['str']).columns
	encoder = OneHotEncoder(sparse_output=False)
	encoded_data = encoder.fit_transform(df[cat_cols])
	encoded_df = pd.DataFrame(
		encoded_data,
		columns=encoder.get_feature_names_out(cat_cols)
	)
	final_df = pd.concat(
		[df.drop(columns=cat_cols), encoded_df],
		axis=1
	)
	
	final_df = final_df[['_value', '_field_co2', '_field_humidity', '_field_temperature', '_field_voc', 'room_classroom_1', 'room_classroom_2']]
	
	scores = final_df.copy()
	scores['anomaly'] = model.predict(final_df)
	scores['anomaly_score'] = model.decision_function(final_df)
	
	data.update({
		'anomaly_co2': scores.loc[scores['_field_co2'] == 1, 'anomaly'].iloc[0].item(),
		'anomaly_score_co2': scores.loc[scores['_field_co2'] == 1, 'anomaly_score'].iloc[0].item(),
	})
	data.update({
		'anomaly_voc': scores.loc[scores['_field_voc'] == 1, 'anomaly'].iloc[0].item(),
		'anomaly_score_voc': scores.loc[scores['_field_voc'] == 1, 'anomaly_score'].iloc[0].item(),
	})
	data.update({
		'anomaly_humidity': scores.loc[scores['_field_humidity'] == 1, 'anomaly'].iloc[0].item(),
		'anomaly_score_humidity': scores.loc[scores['_field_humidity'] == 1, 'anomaly_score'].iloc[0].item(),
	})
	data.update({
		'anomaly_temperature': scores.loc[scores['_field_temperature'] == 1, 'anomaly'].iloc[0].item(),
		'anomaly_score_temperature': scores.loc[scores['_field_temperature'] == 1, 'anomaly_score'].iloc[0].item(),
	})
	
	
	print(f'data: {data} END')
	
	for key, value in data.items():
		if isinstance(value, (int, float)) and not isinstance(value, bool):
			point.field(key, float(value))
			
	write_api.write(
		bucket=influx_bucket,
		org=influx_org,
		record=point
	)
	
	print(final_df.describe())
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
