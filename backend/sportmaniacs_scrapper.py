from bs4 import BeautifulSoup, Tag
from datetime import datetime, timezone
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult
from region import Region
from typing import Optional
import requests

class SportmaniacsScrapper(IScrapper):
    def __init__(self, countryCode: str = "es"):
        self.countryCode = countryCode.lower()
        self.baseUrl = "https://sportmaniacs.com"

    def get_races(self, maxRaces: Optional[int] = None) -> list[Race]:
        # List of Spanish provinces for filtering (can be expanded as needed)
        province_map = {
            "a-coruna": "ES-1",
            "araba-alava": "ES-2",
            "albacete": "ES-3",
            "alicante": "ES-4",
            "almeria": "ES-5",
            "asturias": "ES-6",
            "avila": "ES-7",
            "badajoz": "ES-8",
            "barcelona": "ES-9",
            "burgos": "ES-10",
            "caceres": "ES-11",
            "cadiz": "ES-12",
            "cantabria": "ES-13",
            "castellon": "ES-14",
            "ceuta": "ES-15",
            "ciudad-real": "ES-16",
            "cordoba": "ES-17",
            "cuenca": "ES-18",
            "girona": "ES-19",
            "granada": "ES-20",
            "guadalajara": "ES-21",
            "gipuzkoa": "ES-22",
            "huelva": "ES-23",
            "huesca": "ES-24",
            "baleares-illes": "ES-25",
            "jaen": "ES-26",
            "la-rioja": "ES-27",
            "las-palmas": "ES-28",
            "leon": "ES-29",
            "lleida": "ES-30",
            "lugo": "ES-31",
            "madrid": "ES-32",
            "malaga": "ES-33",
            "melilla": "ES-34",
            "murcia": "ES-35",
            "navarra": "ES-36",
            "ourense": "ES-37",
            "palencia": "ES-38",
            "pontevedra": "ES-39",
            "salamanca": "ES-40",
            "santa-cruz-de-tenerife": "ES-41",
            "segovia": "ES-42",
            "sevilla": "ES-43",
            "soria": "ES-44",
            "tarragona": "ES-45",
            "teruel": "ES-46",
            "toledo": "ES-47",
            "valencia": "ES-48",
            "valladolid": "ES-49",
            "bizkaia": "ES-50",
            "zamora": "ES-51",
            "zaragoza": "ES-52"
        }
        provinces = list(province_map.keys())
        races = []
        for province in provinces:
            page = 1
            while True:
                next_province = False
                url = f"{self.baseUrl}/{self.countryCode}/races/search/{province}?page={page}"
                response = requests.get(url)
                soup = BeautifulSoup(response.text, 'html.parser')
                race_elements = soup.find_all('article', attrs={'data-race-card': True})
                if not race_elements:
                    break
                for race_element in race_elements:
                    race_title = race_element.find('h3', class_='card-title').text.strip()
                    # Map province to Region instance, skip if not valid
                    try:
                        race_region = Region.from_id(province_map[province], self.countryCode.upper())
                    except Exception:
                        continue
                    # Try to get city if available
                    city_spans = race_element.find('div', class_='text-muted u-fz-sm').find_all('span')
                    race_city = city_spans[-1].next_sibling.strip() if city_spans and city_spans[-1].next_sibling else None
                    race_date_str = race_element.find('time')['datetime']
                    race_date = (datetime.fromisoformat(race_date_str) if race_date_str else datetime.min).replace(tzinfo=timezone.utc)
                    race_link = race_element.find('a', class_='card raceCard card--interactive')['href']
                    if not race_link.startswith('http'):
                        race_link = self.baseUrl + race_link
                    # Do not import past races
                    if (race_date and race_date < datetime.today().replace(tzinfo=timezone.utc)):
                        next_province = True
                        break
                    # Try to get posterUrl and rulebookUrl from the detail page
                    poster_url = None
                    # Poster: look for <figure class="imageOverlay"> <img src=...>
                    poster_figure = race_element.find('figure', class_='imageOverlay')
                    if poster_figure:
                        poster_img = poster_figure.find('img')
                        if poster_img and isinstance(poster_img, Tag):
                            poster_src = poster_img.get('data-src')
                            if isinstance(poster_src, str) and not poster_src.__contains__('base64'):
                                poster_url = poster_src if poster_src.startswith('http') else self.baseUrl + poster_src

                    rulebook_url = None
                    try:
                        detail_response = requests.get(race_link)
                        detail_soup = BeautifulSoup(detail_response.text, 'html.parser')
                        # Rulebook: look for <section id="rules" class="section textWrapper u-mb-lg ">
                        #     <h3 class="type-headline">Reglamento</h3>
                        #         <a target="_blank" class="btn btn-dark-outline" href="https://www.carreradelamujer.com/muj-reglamento-a-coruna"><span class="icon icon-download u-mr-sm"></span>Reglamento</a>
                        # </section>
                        rulebook_link_tag = None
                        rules_section = detail_soup.find('section', id='rules')
                        if rules_section:
                            rulebook_link_tag = rules_section.find('a')
                        else:
                            for anchor_tag in detail_soup.find_all('a', href=True):
                                if anchor_tag.text and 'Reglamento' in anchor_tag.text:
                                    rulebook_link_tag = anchor_tag
                                    break

                        if rulebook_link_tag and isinstance(rulebook_link_tag, Tag):
                            rulebook_href = rulebook_link_tag.get('href')
                            if rulebook_href and isinstance(rulebook_href, str):
                                if rulebook_href.startswith('http'):
                                    rulebook_url = rulebook_href
                                elif rulebook_href.startswith('/'):
                                    rulebook_url = self.baseUrl + rulebook_href
                                elif rulebook_href.startswith('#rules'):
                                    rulebook_url = race_link + '#rules'
                                    
                        # If not found, try to find a link with #rules
                        if not rulebook_url:
                            for anchor_tag in detail_soup.find_all('a', href=True):
                                anchor_href = anchor_tag.get('href')
                                if anchor_href and '#rules' in anchor_href:
                                    if anchor_href.startswith('http'):
                                        rulebook_url = anchor_href
                                    elif anchor_href.startswith('/'):
                                        rulebook_url = self.baseUrl + anchor_href
                                    else:
                                        rulebook_url = race_link + '#rules'
                                    break
                    except Exception:
                        pass
                    race = Race(
                        title = race_title,
                        region = race_region,
                        city = race_city,
                        date = race_date,
                        link = race_link,
                        sport = self.get_sport_resolver().resolve(None), # Not available from listing
                        posterUrl = poster_url,
                        rulebookUrl = rulebook_url
                    )
                    if race in races:
                        continue
                    races.append(race)
                    if maxRaces and len(races) >= maxRaces:
                        return races
                    
                if next_province:
                    break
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

    @staticmethod
    def get_sport_mapping() -> dict:
        return { }
