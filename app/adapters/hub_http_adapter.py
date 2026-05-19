import logging
import requests
from app.interfaces.hub_gateway import HubGateway
from app.entities.processed_agent_data import ProcessedAgentData


class HubHttpAdapter(HubGateway):
    def __init__(self, api_base_url):
        self.api_base_url = api_base_url

    def save_data(self, processed_data: ProcessedAgentData) -> bool:
        url = f"{self.api_base_url}/processed_agent_data/"
        try:
            response = requests.post(url, json=processed_data.model_dump(mode="json"))
            if response.status_code == 200:
                return True
            logging.error(f"Hub API returned {response.status_code}: {response.text}")
            return False
        except requests.RequestException as e:
            logging.error(f"Failed to send data to Hub: {e}")
            return False
