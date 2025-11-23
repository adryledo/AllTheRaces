from ccnorte_scrapper import CcnorteScrapper
from crono4sports_scrapper import Crono4SportsScrapper
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult
from sportmaniacs_scrapper import SportmaniacsScrapper
from scrapper_exception_message import create_exception_message

scrappers: list[IScrapper] = [CcnorteScrapper(), SportmaniacsScrapper(), Crono4SportsScrapper()]

def import_races(producer=None) -> list[Race]:
    races: list[Race] = []
    for scrapper in scrappers:
        try:
            for race in scrapper.get_races(300):
                races.append(race)
                print(race)
            print("\n")
        except Exception as e:
            print(f"Error importing races from {type(scrapper).__name__}: {e}\n")
            if producer:
                try:
                    msg = create_exception_message(e)
                    producer.send(msg.to_json().encode('utf-8'))
                except Exception as pe:
                    print(f"Failed to send exception to Pulsar: {pe}")

    return sorted(races, key=lambda race: race.date)


def import_results(producer=None) -> list[RaceResult]:
    results: list[RaceResult] = []
    for scrapper in scrappers:
        try:
            for result in scrapper.get_results(50):
                results.append(result)
                print(result)
            print('\n')
        except Exception as e:
            print(f"Error importing results from {type(scrapper).__name__}: {e}\n")
            if producer:
                try:
                    msg = create_exception_message(e)
                    producer.send(msg.to_json().encode('utf-8'))
                except Exception as pe:
                    print(f"Failed to send exception to Pulsar: {pe}")

    return sorted(results, key=lambda result: result.date, reverse=True)