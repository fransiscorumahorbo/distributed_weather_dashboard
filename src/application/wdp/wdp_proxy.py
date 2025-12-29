from abc import ABC, abstractmethod
from typing import Optional
from src.contracts.dto import WeatherDataDTO, WeatherRequestDTO

class IWDPProxy(ABC):
    @abstractmethod
    def fetch_from_api(self, api_id: int, request: WeatherRequestDTO, request_id: str) -> Optional[WeatherDataDTO]:
        pass