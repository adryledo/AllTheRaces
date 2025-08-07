import os
from flask_env import FlaskEnv
from ccnorte_scrapper import CcnorteScrapper
from crono4sports_scrapper import Crono4SportsScrapper
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult
from sportmaniacs_scrapper import SportmaniacsScrapper

scrappers: list[IScrapper] = [CcnorteScrapper(), SportmaniacsScrapper(), Crono4SportsScrapper()]


flask_env = os.environ.get('FLASK_ENV', FlaskEnv.DEVELOPMENT.value)
default_max_races = 300 if flask_env == FlaskEnv.PRODUCTION.value else 30
default_max_results = 50 if flask_env == FlaskEnv.PRODUCTION.value else 30

def import_races() -> list[Race]:
    races: list[Race] = []
    for scrapper in scrappers:
        for race in scrapper.get_races(default_max_races):
            races.append(race)
            print(race)
        print("\n")

    return sorted(races, key=lambda race: race.date)


def import_results() -> list[RaceResult]:
    results: list[RaceResult] = []
    for scrapper in scrappers:
        for result in scrapper.get_results(default_max_results):
            results.append(result)
            print(result)
        print('\n')

    return sorted(results, key=lambda result: result.date, reverse=True)