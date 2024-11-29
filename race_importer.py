from i_scrapper import IScrapper
from ccnorte_scrapper import CcnorteScrapper
from race_result import RaceResult
from sportmaniacs_scrapper import SportmaniacsScrapper
from race import Race

scrappers: list[IScrapper] = [CcnorteScrapper(), SportmaniacsScrapper()]

def import_races() -> list[Race]:
    races: list[Race] = []
    for scrapper in scrappers:
        for race in scrapper.get_races(50):
            races.append(race)
            print(race)
        print("\n")

    return sorted(races, key=lambda race: race.date)


def import_results() -> list[RaceResult]:
    results: list[RaceResult] = []
    for scrapper in scrappers:
        for result in scrapper.get_results():
            results.append(result)
            print(result)
        print('\n')

    return sorted(results, key=lambda result: result.date, reverse=True)