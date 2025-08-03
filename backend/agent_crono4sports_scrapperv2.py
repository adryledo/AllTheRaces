import re
import time
from datetime import datetime
from typing import List, Dict, Optional, Set

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

from backend.i_scrapper import IScrapper
from backend.race import Race
from backend.region import Region
from backend.sport import Sport


class Crono4SportsScraper(IScrapper):
    BASE_URL = "https://www.crono4sports.es"

    @staticmethod
    def get_sport_mapping() -> Dict[str, Sport]:
        # Mapping based on obtained sport filters from the site
        # Deportes encontrados en el sitio:
        # - Atletismo => Sport.RUNNING
        # - Ciclismo => Sport.CYCLING
        # - Triatlón => Sport.TRIATHLON
        # - Senderismo => Sport.HIKING (comenta si no existe en enum)
        # - Otros (comentar si no existen en enum)
        return {
            "Atletismo": Sport.RUNNING,
            "Ciclismo": Sport.CYCLING,
            "Triatlón": Sport.TRIATHLON,
            # "Senderismo": Sport.HIKING,  # No Sport.HIKING in Sport Enum; left for documentation
            # Add other mappings if in enum
        }

    def get_races(self, maxRaces: Optional[int] = None) -> List[Race]:
        races: List[Race] = []
        seen_event_ids: Set[str] = set()
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, channel="chromium")
            context = browser.new_context()
            page = context.new_page()
            page.goto(f"{self.BASE_URL}/eventos")

            # --- Get all sport filters
            soup = BeautifulSoup(page.content(), "html.parser")
            sports_map = self.get_sport_mapping()

            # The sports are listed as <li> elements with a tags, under ul#menu-deportes
            sports_filter = soup.select("ul#menu-deportes li a")
            # Build a dict: sport_text -> filter_url (relative)
            available_sports = {}
            for li in sports_filter:
                sport_txt = li.get_text(strip=True)
                href = li.get("href")
                if sport_txt in sports_map and href:
                    available_sports[sport_txt] = href

            # --- Loop per sport
            for sport_text, filter_url in available_sports.items():
                sport_enum = sports_map[sport_text]
                event_list_url = f"{self.BASE_URL}{filter_url}"

                # Pagination is done via ?pagina=[num] in the URL.
                page_num = 1
                fetched_all = False
                while not fetched_all:
                    url = f"{event_list_url}?pagina={page_num}"
                    page.goto(url)
                    time.sleep(1)  # Ensure Javascript loads
                    soup = BeautifulSoup(page.content(), "html.parser")

                    # Each event is a <div class="card evento">
                    event_cards = soup.select('div.card.evento')
                    if not event_cards:
                        break  # No more events

                    for card in event_cards:
                        try:
                            # Event detail link (.card-footer a)
                            a_tag = card.select_one('.card-footer a')
                            if not a_tag or not a_tag.get('href'):
                                continue
                            detail_rel_url = a_tag.get('href')
                            event_id = re.sub(r'\D', '', detail_rel_url)
                            if event_id in seen_event_ids:
                                continue
                            seen_event_ids.add(event_id)
                            detail_url = self.BASE_URL + detail_rel_url
                            page.goto(detail_url)
                            time.sleep(1)
                            detail_soup = BeautifulSoup(page.content(), "html.parser")

                            # Title: <h1 class="evento-titulo">
                            title_tag = detail_soup.select_one('h1.evento-titulo')
                            if not title_tag:
                                continue
                            title = title_tag.get_text(strip=True)

                            # Date: <div class="fecha_evento">20 de Julio de 2024</div>
                            date_tag = detail_soup.select_one('div.fecha_evento')
                            if date_tag:
                                date_str = date_tag.get_text(strip=True)
                            else:
                                # Sometimes date in <p class="texto-destacado">
                                date_tag = detail_soup.select_one('p.texto-destacado')
                                date_str = date_tag.get_text(strip=True) if date_tag else ""
                            # Parse date to datetime
                            date = self._parse_date(date_str)

                            # Location: <div class="datos-evento"><span class="mr-2"><i class="fa fa-map-marker"></i> Localidad: Almondóvar</span>
                            loc_span = detail_soup.select_one('div.datos-evento span:has(i.fa-map-marker)')
                            if loc_span:
                                # Example: "Localidad: Almondóvar"
                                loc_txt = loc_span.get_text(strip=True)
                                loc = loc_txt.split(":", 1)[-1].strip() if ':' in loc_txt else loc_txt
                            else:
                                # Fallback: meta og:locality
                                meta_loc = detail_soup.select_one('meta[property="og:locality"]')
                                loc = meta_loc['content'] if meta_loc else ''
                            region = Region.from_similar_name(loc)

                            # Poster URL: <img class="cartel-evento" src="...">
                            img_tag = detail_soup.select_one('img.cartel-evento')
                            poster_url = (
                                self.BASE_URL + img_tag.get("src") if img_tag and img_tag.get("src") else None
                            )

                            # Rulebook PDF/link: a text containing "Reglamento"
                            rulebook_a = None
                            for a in detail_soup.select('a'):
                                text = a.get_text(strip=True).lower()
                                if "reglamento" in text:
                                    rulebook_a = a
                                    break
                            rulebook_url = (
                                (self.BASE_URL + rulebook_a.get('href')) if rulebook_a and rulebook_a.get('href') and rulebook_a.get('href').startswith('/')
                                else rulebook_a.get('href') if rulebook_a and rulebook_a.get('href') else None
                            )

                            # Ensure all fields are clean
                            race = Race(
                                title=title,
                                date=date.isoformat() + "Z" if date else "",
                                location=loc,
                                region=region,
                                posterUrl=poster_url,
                                rulebookUrl=rulebook_url,
                                sport=sport_enum
                            )

                            races.append(race)
                            if maxRaces is not None and len(races) >= maxRaces:
                                fetched_all = True
                                break
                        except Exception:
                            continue

                    if not fetched_all:
                        # Next page if exists; the page number appears as an <li class="page-item"><a> num </a></li>
                        pag_items = soup.select('ul.pagination li.page-item')
                        last_num = None
                        for li in pag_items:
                            try:
                                num = int(li.get_text(strip=True))
                                if not last_num or num > last_num:
                                    last_num = num
                            except Exception:
                                continue
                        if last_num is None or page_num >= last_num:
                            break  # We're on the last page
                        page_num += 1

            browser.close()
        return races

    @staticmethod
    def _parse_date(date_str: str) -> Optional[datetime]:
        # Example: '20 de Julio de 2024'
        try:
            months = {
                'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6,
                'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
            }
            date_str = date_str.strip().lower()
            match = re.search(r'(\d{1,2}) de ([a-z]+) de (\d{4})', date_str)
            if match:
                day = int(match.group(1))
                month = months.get(match.group(2), 1)
                year = int(match.group(3))
                return datetime(year, month, day)
            # Fallback for other possible formats (e.g., '2023-09-28')
            match = re.search(r'(\d{4})-(\d{2})-(\d{2})', date_str)
            if match:
                return datetime.strptime(date_str, "%Y-%m-%d")
        except Exception:
            pass
        return None