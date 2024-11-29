from abc import ABC, abstractmethod
from race import Race

class IScrapper(ABC):
    
    @abstractmethod
    def get_races(self, maxRaces: int = None) -> list[Race]:
        pass

    # TODO
    # @abstractmethod
    # def get_races(self, filter) -> list[Race]:
    #     pass

    @abstractmethod
    def get_results(self) -> list[dict]:
        pass