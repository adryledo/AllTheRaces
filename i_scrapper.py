from abc import ABC, abstractmethod
from race import Race

class IScrapper(ABC):
    
    @abstractmethod
    def get_races(self) -> list[Race]:
        pass

    @abstractmethod
    def get_results(self) -> list[dict]:
        pass