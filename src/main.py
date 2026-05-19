from paho.mqtt import client as mqtt_client
import json
import time
from schema.aggregated_data_schema import AggregatedDataSchema
from schema.parking_schema import ParkingSchema
from file_datasource import FileDatasource
import config


def connect_mqtt(broker, port):
    """Create MQTT client"""
    print(f"CONNECT TO {broker}:{port}")

    def on_connect(client, userdata, flags, rc):
        if rc == 0:
            print(f"Connected to MQTT Broker ({broker}:{port})!")
        else:
            print("Failed to connect {broker}:{port}, return code %d\n", rc)
            exit(rc)

    client = mqtt_client.Client()
    client.on_connect = on_connect
    client.connect(broker, port)
    client.loop_start()
    return client


def publish(client, topic, parking_topic, datasource, delay):
    datasource.startReading()
    while True:
        time.sleep(delay)

        # Публікуємо дані акселерометра + GPS
        data = datasource.read()
        msg = AggregatedDataSchema().dumps(data)
        result = client.publish(topic, msg)
        status = result[0]
        if status != 0:
            print(f"Failed to send message to topic {topic}")

        # Публікуємо дані паркінгу
        parking_data = datasource.read_parking()
        parking_msg = ParkingSchema().dumps(parking_data)
        result = client.publish(parking_topic, parking_msg)
        status = result[0]
        if status != 0:
            print(f"Failed to send message to topic {parking_topic}")


def run():
    client = connect_mqtt(config.MQTT_BROKER_HOST, config.MQTT_BROKER_PORT)
    datasource = FileDatasource(
        "data/accelerometer.csv",
        "data/gps.csv",
        "data/parking.csv",
    )
    publish(client, config.MQTT_TOPIC, config.PARKING_MQTT_TOPIC, datasource, config.DELAY)


if __name__ == '__main__':
    run()
