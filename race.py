class Race:
    def __init__(self, title, region, date, link):
        self.title = title
        self.region = region
        self.date = date
        self.link = link

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t region={self.region},
        \t date={self.date},
        \t link={self.link}
        )'''