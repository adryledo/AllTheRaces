import requests
from bs4 import BeautifulSoup

class sportmaniacs_scrapper:

    def get_sportmaniacs_races():
        url = "https://sportmaniacs.com/es/races"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        races = []

        # Find the race elements in the HTML
        race_elements = soup.find_all('div', class_='race-class')  # Adjust the class name based on the actual HTML

        for race in race_elements:
            race_name = race.find('h2').text.strip()
            race_id = race['data-id']  # Adjust based on the actual HTML
            race_link = f"https://sportmaniacs.com/es/races/{race_name.replace(' ', '-').lower()}-{race_id}"
            races.append({
                'name': race_name,
                'id': race_id,
                'link': race_link
            })

        return races


    def get_race_details_sportmaniacs(race_id, race_name):
        url = f"https://sportmaniacs.com/es/races/{race_name}-{race_id}"
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Add your scraping logic here
        return details
