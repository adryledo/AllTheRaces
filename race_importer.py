from i_scrapper import IScrapper
from ccnorte_scrapper import CcnorteScrapper
from sportmaniacs_scrapper import SportmaniacsScrapper
from race import Race

scrappers: list[IScrapper] = [CcnorteScrapper(), SportmaniacsScrapper()]

def import_races() -> list[Race]:
    races: list[Race] = []
    for scrapper in scrappers:
        for race in scrapper.get_races():
            races.append(race)
            print(race)
        print("\n")

    return races