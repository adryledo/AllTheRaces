import requests
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race

class CcnorteScrapper(IScrapper):

    baseUrl = "https://ccnorte.com"

    def get_races(self) -> list[Race]:
        url = f"{self.baseUrl}/evento"
        # TODO Iterate over pages
        response = requests.get(f"{url}/index/page/1")
        soup = BeautifulSoup(response.text, 'html.parser')
        races = [Race]

        # Find the race elements in the HTML
        race_elements = soup.find_all('article', class_='evento-sumary')

        for race in race_elements:
            race_title = race.find('span', itemprop='name').text.strip()
            race_date = race.find('span', itemprop='startDate')['content']
            race_link = race.find('a', itemprop='url')['href']
            # race_id = race_link.split('/')[4]
            # race_name = race_link.split('/')[-1]
            if not race_link.startswith('http'):
                race_link = self.baseUrl + race_link
            # race_image = race.find('meta', itemprop='image')['content']
            race_region = race.find('span', itemprop='addressRegion').text

            races.append(Race(
                race_title,
                race_region,
                race_date,
                race_link,
            ))

        return races


    def get_results(self) -> dict:
        # url = f"https://ccnorte.com/evento/detalle/dp/11/id/{race_id}/{race_name}"
        url = f"{self.baseUrl}/resultados"

        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        details = []
        # Add your scraping logic here
        return details



