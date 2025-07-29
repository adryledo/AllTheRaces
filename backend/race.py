from dataclasses import dataclass
from datetime import datetime
from region import Region
from sport import Sport
from typing import List, Optional

@dataclass
class Race:
    title: str
    region: Optional[Region]
    city: str
    date: datetime
    link: str
    sport: Optional[Sport | List[Sport]]
    posterUrl: Optional[str]
    rulebookUrl: Optional[str]

    def __init__(self, title, region: Optional[Region], city, date: datetime, link, sport: Optional[Sport | List[Sport]], posterUrl: Optional[str] = None, rulebookUrl: Optional[str] = None):
        self.title = title
        self.region = region
        self.city = city
        self.date = date
        self.link = link
        self.sport = sport
        self.posterUrl = posterUrl
        self.rulebookUrl = rulebookUrl

    def __eq__(self, other):
        if isinstance(other, Race):
            return (
                self.title == other.title
                and self.region == other.region
                and self.city == other.city
                and self.date == other.date
                # and self.link == other.link
                and self.sport == other.sport
            )
        return False

    def __hash__(self):
        return hash((self.title, self.region, self.city, self.date, self.sport))

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t region={self.region},
        \t city={self.city},
        \t date={self.date},
        \t link={self.link},
        \t sport={self.sport},
        \t posterUrl={self.posterUrl},
        \t rulebookUrl={self.rulebookUrl}
        )'''
