from sport import Sport
from typing import List, Optional, Union

class ScrapperSportResolver:
    def __init__(self, scrapper_type: type):
        from i_scrapper import IScrapper
        if not issubclass(scrapper_type, IScrapper):
            raise TypeError("scrapper_type must be a subclass of IScrapper")
        self.mapping = scrapper_type.get_sport_mapping()

    def resolve(self, label: Optional[str] = None, prefer: Optional[str] = None) -> Union[Sport, List[Sport], None]:
        
        if label is None:
            return Sport.UNKNOWN
        
        value = self.mapping.get(label)

        if isinstance(value, list):
            if prefer == "running":
                return Sport.RUNNING
            elif prefer == "ocr":
                return Sport.OCR
            return value
        
        return value if value else Sport.UNKNOWN
