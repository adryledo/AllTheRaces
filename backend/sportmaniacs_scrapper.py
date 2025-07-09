from typing import Optional
import requests
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult

class SportmaniacsScrapper(IScrapper):

    baseUrl = "https://sportmaniacs.com"

    def get_races(self, maxRaces: Optional[int] = None) -> list[Race]:
        page = 1
        races = list[Race]()

        while True:
            url = f"{self.baseUrl}/races?page={page}"
            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            # Find the race elements in the HTML
            race_elements = soup.find_all('article', attrs={'data-race-card': True})

            # Break if no more races found
            if not race_elements:
                break

            for race_element in race_elements:
                race_title = race_element.find('h3', class_='card-title').text.strip()
                race_region = race_element.find('div', class_='text-muted u-fz-sm').find_all('span')[-1].next_sibling.strip()
                race_date = race_element.find('time')['datetime']
                race_link = race_element.find('a', class_='card raceCard card--interactive')['href']
                if not race_link.startswith('http'):
                    race_link = self.baseUrl + race_link
            
                race = Race(
                    title = race_title,
                    region = race_region,
                    date = race_date,
                    link = race_link,
                    sport = 'Unknown'
                )

                if race in races:
                    return races
                
                races.append(race)

                # Break if maxRaces reached
                if maxRaces and len(races) >= maxRaces:
                    return races

            page += 1

        return races


    def get_results(self, maxRaces: Optional[int] = None) -> list[RaceResult]:
        page = 1
        results = list[RaceResult]()

        while True:
            url = f"{self.baseUrl}/results?page={page}"
            response = requests.get(url)
            soup = BeautifulSoup(response.text, 'html.parser')

            race_elements = soup.find_all('article', attrs={'data-race-card': True})

            # Break if no more races found
            if not race_elements:
                break

            for race in race_elements:
                title = race.find('h3', class_='card-title').text.strip()
                date = race.find('time')['datetime']
                # region = race.find('div', class_='text-muted u-fz-sm').find_all('span')[-1].next_sibling.strip()
                link = race.find('a', class_='card raceCard card--interactive')['href']
                if not link.startswith('http'):
                    link = self.baseUrl + link

                result = RaceResult(
                    title = title,
                    date = date,
                    link = link
                )

                if result in results:
                    return results

                results.append(result)

                # Break if maxRaces reached
                if maxRaces and len(results) >= maxRaces:
                    return results

            page += 1

        return results
