from typing import Optional
from region import Region

class Race:
    def __init__(self, title, region: Optional[Region], city, date, link, sport):
        self.title = title
        self.region = region
        self.city = city
        self.date = date
        self.link = link
        self.sport = sport

    def __eq__(self, other):
        if isinstance(other, Race):
            return (self.title == other.title
                and self.region == other.region
                and self.city == other.city
                and self.date == other.date
                # and self.link == other.link
                and self.sport == other.sport
            )
        return False

    def __hash__(self):
        return hash((self.title, self.region, self.city, self.date, self.link, self.sport))

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t region={self.region},
        \t city={self.city},
        \t date={self.date},
        \t link={self.link},
        \t sport={self.sport}
        )'''
