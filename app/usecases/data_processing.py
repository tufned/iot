from app.entities.agent_data import AgentData
from app.entities.processed_agent_data import ProcessedAgentData


def process_agent_data(agent_data: AgentData) -> ProcessedAgentData:
    z = agent_data.accelerometer.z
    if z > 18000:
        road_state = "severely damaged"
    elif z > 16000:
        road_state = "large pits"
    elif z > 14000:
        road_state = "small pits"
    else:
        road_state = "good"
    return ProcessedAgentData(
        road_state=road_state,
        agent_data=agent_data,
    )
