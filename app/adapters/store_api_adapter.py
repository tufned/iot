import logging
from typing import List
import requests
from app.entities.processed_agent_data import ProcessedAgentData
from app.interfaces.store_gateway import StoreGateway


class StoreApiAdapter(StoreGateway):
    def __init__(self, api_base_url):
        self.api_base_url = api_base_url

    def save_data(self, processed_agent_data_batch: List[ProcessedAgentData]) -> bool:
        url = f"{self.api_base_url}/processed_agent_data/"
        data = [item.model_dump(mode="json") for item in processed_agent_data_batch]
        try:
            response = requests.post(url, json=data)
            if response.status_code == 200:
                logging.info(f"Saved batch of {len(data)} items to Store")
                return True
            else:
                logging.error(f"Store API returned {response.status_code}: {response.text}")
                return False
        except requests.RequestException as e:
            logging.error(f"Failed to save data to Store API: {e}")
            return False
