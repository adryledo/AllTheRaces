from datetime import datetime, timezone
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult
from region import Region
from sport import CcNorteSportEnum, Sport
from typing import Optional
import dateparser
import requests

class CcnorteScrapper(IScrapper):

    baseUrl = "https://ccnorte.com"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

    def get_races(self, maxRaces: Optional[int] = None) -> list[Race]:
        
        sports = [
            {"name": CcNorteSportEnum.ATLETISMO, "filter": 1},
            {"name": CcNorteSportEnum.NATACION, "filter": 4},
            {"name": CcNorteSportEnum.BTT, "filter": 25},
            {"name": CcNorteSportEnum.ANDAINA, "filter": 7},
            {"name": CcNorteSportEnum.OBSTACULOS, "filter": 11},
            {"name": CcNorteSportEnum.TRAIL_RUNNING, "filter": 9},
            {"name": CcNorteSportEnum.OTROS, "filter": 27},
            {"name": CcNorteSportEnum.TRIATLON_DUATLON, "filter": 3},
            {"name": CcNorteSportEnum.HIBRIDAS, "filter": 33}
        ]
        races = []
        maxRacesBySport = maxRaces // len(sports) if maxRaces else None
        for sportNumber, sport in enumerate(sports):
            sport_name = sport["name"]
            filter_id = sport["filter"]
            page = 1
            while True:
                next_sport = False
                url = f"{self.baseUrl}/evento/index/dp/{filter_id}/page/{page}"
                response = requests.get(url, headers=self.headers)
                soup = BeautifulSoup(response.text, 'html.parser')
                race_elements = soup.find_all('article', class_='evento-sumary')
                if not race_elements:
                    break
                for race_element in race_elements:
                    race_title = race_element.find('span', itemprop='name').text.strip()
                    race_date_str = race_element.find('span', itemprop='startDate')['content']
                    race_date = (datetime.fromisoformat(race_date_str) if race_date_str else datetime.min).replace(tzinfo=timezone.utc)
                    race_link = race_element.find('a', itemprop='url')['href']
                    if not race_link.startswith('http'):
                        race_link = self.baseUrl + race_link
                    race_region = race_element.find('span', itemprop='addressRegion').text.replace('(', '').replace(')', '')
                    race_city = race_element.find('span', itemprop='addressLocality').text

                    race = Race(
                        title = race_title,
                        region = Region.from_similar_name(race_region),
                        city = race_city,
                        date = race_date,
                        link = race_link,
                        sport = self.get_sport_resolver().resolve(sport_name)
                    )
                    if race in races:
                        next_sport = True
                        break
                    races.append(race)

                    if maxRacesBySport and len(races) >= maxRacesBySport * (sportNumber+1):
                        break

                    if maxRaces and len(races) >= maxRaces:
                        return races
                    
                if next_sport:
                    break
                page += 1
        return races


    def get_results(self, maxRaces: Optional[int] = None) -> list[RaceResult]:
        # url = f"https://ccnorte.com/evento/detalle/dp/11/id/{race_id}/{race_name}"
        results = list[RaceResult]()
        page = 1

        while True:
            url = f"{self.baseUrl}/resultados/{page}"
            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')
            race_elements = soup.find_all('article', class_='row section-margin')

            if not race_elements:
                break

            for race in race_elements:
                header = race.find('header')
                results_title = header.find('h2').text.strip()
                date_string = header.find('span', class_='label label-default').text.strip()
                parsed_date = dateparser.parse(date_string, languages=['es'])
                if parsed_date:
                    results_date = parsed_date.date().isoformat()
                else:
                    results_date = date_string
                results_link = ""
                li_elements = race.find_all('li', class_='resultados-carreras__item')

                results_link = li_elements[0].find('a', href=True)['href']

                if not results_link.startswith('http'):
                    results_link = self.baseUrl + results_link
                
                result = RaceResult(
                    title = results_title,
                    date = results_date,
                    link = results_link
                )

                if result in results:
                    return results
                
                results.append(result)

                if maxRaces and len(results) >= maxRaces:
                    return results
                
            page += 1

        return results

    @staticmethod
    def get_sport_mapping():
        return {
            CcNorteSportEnum.ATLETISMO: Sport.RUNNING,
            CcNorteSportEnum.NATACION: Sport.SWIMMING,
            CcNorteSportEnum.BTT: Sport.CYCLING,
            CcNorteSportEnum.ANDAINA: Sport.WALKING,
            CcNorteSportEnum.OBSTACULOS: Sport.OCR,
            CcNorteSportEnum.TRAIL_RUNNING: Sport.TRAIL_RUNNING,
            CcNorteSportEnum.OTROS: Sport.UNKNOWN,
            CcNorteSportEnum.TRIATLON_DUATLON: Sport.TRIATHLON_DUATHLON,
            CcNorteSportEnum.HIBRIDAS: Sport.HYBRID
        }
