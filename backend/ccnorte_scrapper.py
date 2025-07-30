from datetime import datetime, timezone
from bs4 import BeautifulSoup, Tag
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
        for sport in sports:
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

                    # Try to get posterUrl and rulebookUrl from the detail page
                    poster_url = None
                    rulebook_url = None
                    is_not_custom_page = race_link.startswith(f'{self.baseUrl}/evento/detalle/')
                    try:
                        detail_response = requests.get(race_link, headers=self.headers)
                        detail_soup = BeautifulSoup(detail_response.text, 'html.parser')
                        
                        if is_not_custom_page:
                            # Poster: look for <a class="fancy thumbnail" href="/uploads/images/cartel-...jpg" />
                            poster_anchor = detail_soup.find('a', class_='fancy thumbnail')
                            if poster_anchor and poster_anchor.name == 'a':
                                poster_href = poster_anchor.get('href')
                                if isinstance(poster_href, str):
                                    poster_url = poster_href if poster_href.startswith('http') else self.baseUrl + poster_href

                            # Rulebook: look for <a href> with text containing 'Reglamento'
                            rulebook_anchor = None
                            evento_summary_buttons_div = detail_soup.find('div', class_='evento-sumary-buttons')
                            if evento_summary_buttons_div and isinstance(evento_summary_buttons_div, Tag):
                                rulebook_button_anchors = evento_summary_buttons_div.find_all('a', href=True)
                                for rulebook_button_anchor in rulebook_button_anchors:
                                    if rulebook_button_anchor and isinstance(rulebook_button_anchor, Tag) and rulebook_button_anchor.name == 'a' and 'Reglamento' in rulebook_button_anchor.text:
                                        rulebook_anchor = rulebook_button_anchor
                            if rulebook_anchor:
                                rulebook_href = rulebook_anchor.get('href')
                                if isinstance(rulebook_href, str):
                                    rulebook_url = rulebook_href if rulebook_href.startswith('http') else self.baseUrl + rulebook_href
                        
                        else:
                            evento_detail_divs = detail_soup.find_all('div', class_='container evento-detail')
                            evento_detail_div = evento_detail_divs[1] if len(evento_detail_divs) > 1 else None
                            # Poster: look for <img class="img-responsive img-fluid" src="https://ccnorte.com/thumb/...image/cartel-xxx.jpg">
                            if evento_detail_div and isinstance(evento_detail_div, Tag):
                                poster_img = evento_detail_div.find('img', class_='img-responsive img-fluid')
                                if poster_img and isinstance(poster_img, Tag) and poster_img.name == 'img':
                                    poster_src = poster_img.get('src')
                                    if isinstance(poster_src, str):
                                        poster_url = poster_src if poster_src.startswith('http') else self.baseUrl + poster_src

                            # If not found, try to find <li data-tooltip="Reglamento"> or similar
                            li_reglamento = detail_soup.find('li', attrs={'data-tooltip': 'Reglamento'})
                            if li_reglamento:
                                li_anchor = li_reglamento.find('a')
                                if li_anchor and isinstance(li_anchor, Tag) and li_anchor.name == 'a':
                                    li_href = li_anchor.get('href')
                                    if isinstance(li_href, str):
                                        rulebook_url = li_href if li_href.startswith('http') else self.baseUrl + li_href
                    except Exception:
                        pass

                    race = Race(
                        title = race_title,
                        region = Region.from_similar_name(race_region),
                        city = race_city,
                        date = race_date,
                        link = race_link,
                        sport = self.get_sport_resolver().resolve(sport_name),
                        posterUrl = poster_url,
                        rulebookUrl = rulebook_url
                    )
                    if race in races:
                        next_sport = True
                        break
                    races.append(race)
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
