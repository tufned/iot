import logging
import json
from app.interfaces.agent_gateway import AgentGateway
from app.interfaces.hub_gateway import HubGateway
from app.entities.agent_data import AgentData
from app.usecases.data_processing import process_agent_data
import paho.mqtt.client as mqtt


class AgentMQTTAdapter(AgentGateway):
    def __init__(self, broker_host, broker_port, topic, hub_gateway: HubGateway):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.topic = topic
        self.hub_gateway = hub_gateway
        self.client = mqtt.Client()

    def on_message(self, client, userdata, msg):
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
            agent_data = AgentData.model_validate(payload)
            processed_data = process_agent_data(agent_data)
            self.hub_gateway.save_data(processed_data)
            logging.info(f"Processed: {processed_data.road_state}")
        except Exception as e:
            logging.error(f"Error processing message: {e}")

    def connect(self):
        self.client.on_message = self.on_message
        self.client.on_connect = self._on_connect
        self.client.connect(self.broker_host, self.broker_port)

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logging.info(f"Connected to MQTT broker, subscribing to {self.topic}")
            client.subscribe(self.topic)
        else:
            logging.error(f"Failed to connect to MQTT broker: {rc}")

    def start(self):
        self.client.loop_start()

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()
