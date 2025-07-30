from urllib.parse import parse_qs, urlparse
from bs4 import BeautifulSoup, Tag
from datetime import datetime, timezone
from sport import Crono4SportsSportEnum, Sport
from i_scrapper import IScrapper
from race import Race
from race_result import RaceResult
from region import Region
from typing import Optional
import re
import requests

class Crono4SportsScrapper(IScrapper):
    baseUrl = "https://www.crono4sports.es"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

    def get_races(self, maxRaces: Optional[int] = None) -> list[Race]:
        
        sports = [
            {"name": Crono4SportsSportEnum.RUNNING_OCR, "id": 1},
            {"name": Crono4SportsSportEnum.NATACION, "id": 2},
            {"name": Crono4SportsSportEnum.CICLISMO, "id": 4},
            {"name": Crono4SportsSportEnum.TRIATLON_DUATLON, "id": 5},
            {"name": Crono4SportsSportEnum.PADDLE_SURF, "id": 6}
        ]
        races = []
        for sport in sports:
            sport_name = sport["name"]
            url = f"{self.baseUrl}/eventos/{sport['id']}/"
            page = 1
            while True:
                response = requests.get(f"{url}?page={page}", headers=self.headers)
                soup = BeautifulSoup(response.text, 'html.parser')
                # Find all event links in div.pricing-title > h5 > a
                # Instead of iterating pricing_titles, iterate over each framed-box-wrap to get date and title together
                for event_box in soup.find_all('div', class_='framed-box-wrap'):
                    # Get date from div.dia (strip day name)
                    event_date_iso = None
                    date_div = event_box.find('div', class_='dia')
                    if date_div:
                        date_text = date_div.get_text(separator=' ', strip=True)
                        date_match = re.search(r'(\d{2}/\d{2}/\d{4})', date_text)
                        if date_match:
                            try:
                                event_date_iso = datetime.strptime(date_match.group(1), "%d/%m/%Y").strftime("%Y-%m-%d")
                            except Exception:
                                event_date_iso = date_match.group(1)
                    # Get event title and link from div.pricing-title > h5 > a
                    pricing_title_div = event_box.find('div', class_='pricing-title')
                    if not pricing_title_div:
                        continue
                    h5_tag = pricing_title_div.find('h5')
                    if not h5_tag:
                        continue
                    event_link_tag = h5_tag.find('a', href=True)
                    if not event_link_tag:
                        continue
                    event_link_href = event_link_tag['href']
                    if not (event_link_href.startswith(f"{self.baseUrl}/info/") or event_link_href.startswith(f"{self.baseUrl}/info_fusion.php?Evento=")):
                        continue
                    event_detail_url = event_link_href if event_link_href.startswith('http') else self.baseUrl + event_link_href
                    race_title = event_link_tag.text.strip()
                    # Rulebook: look for <a href="./reglamentos/{id}-reglamento.pdf"> or similar
                    rulebook_url = None
                    pricing_text_list_div = event_box.find('div', class_='pricing-text-list')
                    if pricing_text_list_div:
                        for rulebook_link_tag in pricing_text_list_div.find_all('a', href=True):
                            rulebook_link_text = rulebook_link_tag.get_text(strip=True)
                            rulebook_href = rulebook_link_tag['href']
                            if ('reglamento' in rulebook_link_text.lower()):
                                rulebook_url = rulebook_href if rulebook_href.startswith('http') else self.baseUrl + '/' + rulebook_href.lstrip('./')
                                break

                    # Fetch event detail page
                    event_detail_resp = requests.get(event_detail_url, headers=self.headers)
                    event_detail_soup = BeautifulSoup(event_detail_resp.text, 'html.parser')
                    # Title: div.title > h1
                    title_div = event_detail_soup.find('div', class_='title')
                    if title_div:
                        h1_tag = title_div.find('h1')
                        # Overwrite race_title only if h1 content is not None or not empty
                        if h1_tag:
                            h1_content = h1_tag.text.strip() if isinstance(h1_tag, Tag) and hasattr(h1_tag, 'text') else (h1_tag.strip() if isinstance(h1_tag, str) else None)
                            if h1_content:
                                race_title = h1_content
                    # Poster: look for <div class="address_info two">
                    #   <img src="creathumb.php?ancho=470&amp;alto=530&amp;ruta=carteles/2189-cartel.jpg">
                    #  </div>
                    poster_url = None
                    poster_div = event_detail_soup.find('div', class_='address_info two')
                    if poster_div:
                        poster_img_tag = poster_div.find('img')
                        if poster_img_tag and isinstance(poster_img_tag, Tag):
                            poster_src = poster_img_tag.get('src')
                            if isinstance(poster_src, str) and 'carteles' in poster_src:
                                # Use the actual src from the event page, not a hardcoded example
                                clean_src = poster_src.replace('&amp;', '&')
                                query = urlparse('?' + clean_src.split('?', 1)[1]).query
                                params = parse_qs(query)
                                ruta_value = params.get('ruta', [None])[0]
                                poster_url = self.baseUrl + '/' + ruta_value.lstrip('/') if ruta_value else None

                    # City and Date: div.pricing-text-list, look for strong next to 'Población:' and 'Fecha:'
                    city = None
                    region = None
                    # Initialize date with value from /eventos page (listing)
                    date = event_date_iso
                    if event_link_href.startswith(f"{self.baseUrl}/info_fusion.php?Evento="):
                        # Look for <tr> with <strong>Población:</strong> in info_fusion.php pages
                        for tr in event_detail_soup.find_all('tr'):
                            tds = tr.find_all('td')
                            if len(tds) >= 3 and tds[1].find('strong') and 'Población:' in tds[1].get_text():
                                city_region_text = tds[2].get_text(strip=True)
                                # Split city and region if in format 'City (Region)'
                                city_region_match = re.match(r'^(.*?)(?:\s*\((.*?)\))?$', city_region_text)
                                if city_region_match:
                                    city = city_region_match.group(1).strip()
                                    region_name = city_region_match.group(2).strip() if city_region_match.group(2) else None
                                    if region_name:
                                        region = Region.from_similar_name(region_name, 'ES')
                                break
                    else:
                        for pricing_text_item in event_detail_soup.find_all('div', class_='pricing-text-list'):
                            ul_tag = pricing_text_item.find('ul', class_='list1')
                            if not ul_tag:
                                continue
                            for li_tag in ul_tag.find_all('li'):
                                li_text = li_tag.get_text(strip=True)
                                if 'Población:' in li_text:
                                    strong_tag = li_tag.find('strong')
                                    if strong_tag:
                                        city = strong_tag.get_text(strip=True)
                                if 'Fecha:' in li_text:
                                    strong_tag = li_tag.find('strong')
                                    strong_val = strong_tag.get_text(strip=True) if strong_tag else None
                                    if strong_tag and strong_val:
                                        # Check if strong_val is a date in dd/mm/yyyy format
                                        if re.match(r'^\d{2}/\d{2}/\d{4}$', strong_val) and strong_val != date:
                                            date = strong_val
                                            # Convert dd/mm/yyyy to yyyy-mm-dd if possible
                                            try:
                                                date = datetime.strptime(date, "%d/%m/%Y").strftime("%Y-%m-%d")
                                            except Exception:
                                                pass
                    race = Race(
                        title=race_title,
                        region=region,
                        city=city,
                        date=(datetime.fromisoformat(date) if date else datetime.min).replace(tzinfo=timezone.utc),
                        link=event_detail_url,
                        sport=self.get_sport_resolver().resolve(sport_name, prefer='OCR' if race_title.lower().__contains__('ocr') else None),
                        posterUrl=poster_url,
                        rulebookUrl=rulebook_url
                    )
                    if race in races:
                        return races
                    races.append(race)
                    if maxRaces and len(races) >= maxRaces:
                        return races
                # Check if there are more pages (simple heuristic: if no events found, break)
                if not soup.find_all('div', class_='framed-box-wrap'):
                    break
                page += 1
        return races

    def get_results(self, maxRaces: Optional[int] = None) -> list[RaceResult]:
        url = f"{self.baseUrl}/resultados.php"
        results = []
        response = requests.get(url, headers=self.headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        # Each result is inside div.framed-box-wrap
        for box in soup.find_all('div', class_='framed-box-wrap'):
            # Get date from div.dia
            date = None
            dia_div = box.find('div', class_='dia')
            if dia_div:
                date_text = dia_div.get_text(separator=' ', strip=True)
                m = re.search(r'(\d{2}/\d{2}/\d{4})', date_text)
                if m:
                    # Convert dd/mm/yyyy to yyyy-mm-dd
                    try:
                        date_obj = datetime.strptime(m.group(1), "%d/%m/%Y")
                        date = date_obj.strftime("%Y-%m-%d")
                    except Exception:
                        date = m.group(1)
            # Get title from div.pricing-title > h5 > a
            title = None
            pricing_title = box.find('div', class_='pricing-title')
            if pricing_title:
                h5 = pricing_title.find('h5')
                if h5:
                    a = h5.find('a', href=True)
                    if a:
                        title = a.get_text(strip=True)
            # Get link from div.pricing-text-list > a with 'Clasificaciones'
            link = None
            pricing_text = box.find('div', class_='pricing-text-list')
            if pricing_text:
                for a in pricing_text.find_all('a', href=True):
                    if 'Clasificaciones' in a.get_text():
                        href = a['href']
                        link = href if href.startswith('http') else self.baseUrl + href.lstrip('.')
                        break
            if title and date and link:
                result = RaceResult(
                    title=title,
                    date=date,
                    link=link
                )
                if result in results:
                    return results
                results.append(result)
                if maxRaces and len(results) >= maxRaces:
                    return results
        return results
    
    @staticmethod
    def get_sport_mapping():
        return {
            Crono4SportsSportEnum.RUNNING_OCR: [Sport.RUNNING, Sport.OCR],
            Crono4SportsSportEnum.NATACION: Sport.SWIMMING,
            Crono4SportsSportEnum.CICLISMO: Sport.CYCLING,
            Crono4SportsSportEnum.TRIATLON_DUATLON: Sport.TRIATHLON_DUATHLON,
            Crono4SportsSportEnum.PADDLE_SURF: Sport.PADDLE_SURF
        }
