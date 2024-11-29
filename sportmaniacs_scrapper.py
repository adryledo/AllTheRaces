import requests
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult

class SportmaniacsScrapper(IScrapper):

    baseUrl = "https://sportmaniacs.com"

    def get_races(self) -> list[Race]:
        url = f"{self.baseUrl}/races?page=1"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        races = []

        # Find the race elements in the HTML
        race_elements = soup.find_all('article', attrs={'data-race-card': True})

        for race in race_elements:

            title = race.find('h3', class_='card-title').text.strip()
            region = race.find('div', class_='text-muted u-fz-sm').find_all('span')[-1].next_sibling.strip()
            date = race.find('time')['datetime']
            link = race.find('a', class_='card raceCard card--interactive')['href']
            if not link.startswith('http'):
                link = self.baseUrl + link
            
            races.append(Race(
                title, 
                region, 
                date, 
                link,
            ))

        return races


    def get_results(self) -> list[dict]:
        url = f"{self.baseUrl}/results"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        details = []
        
        race_elements = soup.find_all('article', attrs={'data-race-card': True})

        for race in race_elements:
            title = race.find('h3', class_='card-title').text.strip()
            date = race.find('time')['datetime']
            # region = race.find('div', class_='text-muted u-fz-sm').find_all('span')[-1].next_sibling.strip()
            link = race.find('a', class_='card raceCard card--interactive')['href']
            if not link.startswith('http'):
                link = self.baseUrl + link

            details.append(RaceResult(
                title = title,
                date = date,
                link = link
            ))

        return details
