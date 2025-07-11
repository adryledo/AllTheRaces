from dataclasses import dataclass

@dataclass
class RaceResult:
    title: str
    date: str
    link: str

    def __init__(self, title, date, link):
        self.title = title
        self.date = date
        self.link = link

    def __repr__(self):
        return f'''{__name__}(
        \t title={self.title},
        \t date={self.date},
        \t link={self.link}
        )'''