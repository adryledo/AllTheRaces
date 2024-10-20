class RaceResult:
    def __init__(self, title, date, link):
        self.title = title
        self.date = date
        self.link = link # TODO Change to array

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t date={self.date},
        \t link={self.link}
        )'''