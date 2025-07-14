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
        maxRacesBySport = maxRaces // len(sports) if maxRaces else None
        for sportNumber, sport in enumerate(sports):
            sport_name = sport["name"]
            url = f"{self.baseUrl}/eventos/{sport['id']}/"
            page = 1
            while True:
                response = requests.get(f"{url}?page={page}", headers=self.headers)
                soup = BeautifulSoup(response.text, 'html.parser')
                # Find all event links in div.pricing-title > h5 > a
                # Instead of iterating pricing_titles, iterate over each framed-box-wrap to get date and title together
                for box in soup.find_all('div', class_='framed-box-wrap'):
                    # Get date from div.dia (strip day name)
                    date_from_listing = None
                    dia_div = box.find('div', class_='dia')
                    if dia_div:
                        date_text = dia_div.get_text(separator=' ', strip=True)
                        m = re.search(r'(\d{2}/\d{2}/\d{4})', date_text)
                        if m:
                            try:
                                date_from_listing = datetime.strptime(m.group(1), "%d/%m/%Y").strftime("%Y-%m-%d")
                            except Exception:
                                date_from_listing = m.group(1)
                    # Get event title and link from div.pricing-title > h5 > a
                    pricing_title = box.find('div', class_='pricing-title')
                    if not pricing_title:
                        continue
                    h5 = pricing_title.find('h5')
                    if not h5:
                        continue
                    a = h5.find('a', href=True)
                    if not a:
                        continue
                    href = a['href']
                    if not (href.startswith(f"{self.baseUrl}/info/") or href.startswith(f"{self.baseUrl}/info_fusion.php?Evento=")):
                        continue
                    event_link = href if href.startswith('http') else self.baseUrl + href
                    race_title = a.text.strip()
                    # Fetch event detail page
                    event_resp = requests.get(event_link, headers=self.headers)
                    event_soup = BeautifulSoup(event_resp.text, 'html.parser')
                    # Title: div.title > h1
                    title_tag = event_soup.find('div', class_='title')
                    if title_tag:
                        h1 = title_tag.find('h1')
                        # Overwrite race_title only if h1 content is not None or not empty
                        if h1:
                            h1_content = h1.text.strip() if isinstance(h1, Tag) and hasattr(h1, 'text') else (h1.strip() if isinstance(h1, str) else None)
                            if h1_content:
                                race_title = h1_content
                    # City and Date: div.pricing-text-list, look for strong next to 'Población:' and 'Fecha:'
                    city = None
                    region = None
                    # Initialize date with value from /eventos page (listing)
                    date = date_from_listing
                    if href.startswith(f"{self.baseUrl}/info_fusion.php?Evento="):
                        # Look for <tr> with <strong>Población:</strong> in info_fusion.php pages
                        for tr in event_soup.find_all('tr'):
                            tds = tr.find_all('td')
                            if len(tds) >= 3 and tds[1].find('strong') and 'Población:' in tds[1].get_text():
                                city_region_text = tds[2].get_text(strip=True)
                                # Split city and region if in format 'City (Region)'
                                m = re.match(r'^(.*?)(?:\s*\((.*?)\))?$', city_region_text)
                                if m:
                                    city = m.group(1).strip()
                                    region_name = m.group(2).strip() if m.group(2) else None
                                    if region_name:
                                        region = Region.from_similar_name(region_name, 'ES')
                                break
                    else:
                        for item in event_soup.find_all('div', class_='pricing-text-list'):
                            ul = item.find('ul', class_='list1')
                            if not ul:
                                continue
                            for li in ul.find_all('li'):
                                text = li.get_text(strip=True)
                                if 'Población:' in text:
                                    strong = li.find('strong')
                                    if strong:
                                        city = strong.get_text(strip=True)
                                if 'Fecha:' in text:
                                    strong = li.find('strong')
                                    strong_val = strong.get_text(strip=True) if strong else None
                                    if strong and strong_val:
                                        # Check if strong_val is a date in dd/mm/yyyy format
                                        if re.match(r'^\d{2}/\d{2}/\d{4}$', strong_val) and strong_val != date:
                                            date = strong_val
                                            # Convert dd/mm/yyyy to yyyy-mm-dd if possible, no regex needed
                                            try:
                                                date = datetime.strptime(date, "%d/%m/%Y").strftime("%Y-%m-%d")
                                            except Exception:
                                                pass
                    race = Race(
                        title=race_title,
                        region=region,
                        city=city,
                        date=(datetime.fromisoformat(date) if date else datetime.min).replace(tzinfo=timezone.utc),
                        link=event_link,
                        sport=self.get_sport_resolver().resolve(sport_name) # TODO If title contains OCR, use prefer
                    )
                    if race in races:
                        return races
                    races.append(race)

                    if maxRacesBySport and len(races) >= maxRacesBySport * (sportNumber+1):
                        break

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
