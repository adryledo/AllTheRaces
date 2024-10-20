import requests
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult

class CcnorteScrapper(IScrapper):

    baseUrl = "https://ccnorte.com"

    def get_races(self) -> list[Race]:
        url = f"{self.baseUrl}/evento"
        # TODO Iterate over pages
        response = requests.get(f"{url}/index/page/1")
        soup = BeautifulSoup(response.text, 'html.parser')
        races = []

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
                title = race_title,
                region = race_region,
                date = race_date,
                link = race_link,
            ))

        return races


    def get_results(self) -> list[RaceResult]:
        # url = f"https://ccnorte.com/evento/detalle/dp/11/id/{race_id}/{race_name}"
        url = f"{self.baseUrl}/resultados"

        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        results = []

        race_elements = soup.find_all('article', class_='row section-margin')

        for race in race_elements:
            header = race.find('header')
            results_title = header.find('h2').text.strip()
            results_date = header.find('span', class_='label label-default').text.strip()
            results_link = ""
            li_elements = race.find_all('li', class_='resultados-carreras__item')

            # Extract href attributes from <a> tags within these <ul> elements
            # TODO Optimize without iterating over all elements
            hrefs = [li.find('a', href=True)['href'] for li in li_elements]
            if hrefs:
                results_link = self.common_prefix(hrefs) # TODO Use array of links instead of taking prefix

            if not results_link.startswith('http'):
                results_link = self.baseUrl + results_link
        
            results.append(RaceResult(
                title = results_title,
                date = results_date,
                link = results_link
            ))

        return results

    # Function to find the common prefix in a list of URLs
    @staticmethod
    def common_prefix(strings: list[str]) -> str:
        if not strings:
            return ""
        prefix = strings[0]
        for string in strings[1:]:
            while not string.startswith(prefix):
                # Compare without the last section '/'
                prefix = prefix.rsplit('/', 1)[0]
                if not prefix:
                    return ""
        return prefix


