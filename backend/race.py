class Race:
    def __init__(self, title, region, date, link):
        self.title = title
        self.region = region
        self.date = date
        self.link = link

    def __eq__(self, other):
        if isinstance(other, Race):
            return (self.title == other.title
                and self.region == other.region
                and self.date == other.date
                # and self.link == other.link
            )
        return False

    def __hash__(self):
        return hash((self.title, self.region, self.date, self.link))

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t region={self.region},
        \t date={self.date},
        \t link={self.link}
        )'''
