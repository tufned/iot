import logging
import paho.mqtt.client as mqtt
from app.interfaces.hub_gateway import HubGateway
from app.entities.processed_agent_data import ProcessedAgentData


class HubMqttAdapter(HubGateway):
    def __init__(self, broker, port, topic):
        self.broker = broker
        self.port = port
        self.topic = topic
        self.client = mqtt.Client()
        self.client.connect(broker, port)
        self.client.loop_start()

    def save_data(self, processed_data: ProcessedAgentData) -> bool:
        msg = processed_data.model_dump_json()
        result = self.client.publish(self.topic, msg)
        if result[0] == 0:
            logging.info(f"Published to {self.topic}")
            return True
        logging.error(f"Failed to publish to {self.topic}")
        return False
