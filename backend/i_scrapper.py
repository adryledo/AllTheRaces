from abc import ABC, abstractmethod
from typing import Optional
from race_result import RaceResult
from race import Race
from sport_resolver import ScrapperSportResolver

class IScrapper(ABC):
    
    @abstractmethod
    def get_races(self, maxRaces: Optional[int] = None) -> list[Race]:
        pass

    # TODO
    # @abstractmethod
    # def get_races(self, filter) -> list[Race]:
    #     pass

    @abstractmethod
    def get_results(self, maxRaces: Optional[int] = None) -> list[RaceResult]:
        pass

    @staticmethod
    @abstractmethod
    def get_sport_mapping() -> dict:
        pass

    @classmethod
    def get_sport_resolver(cls):
        return ScrapperSportResolver(cls)