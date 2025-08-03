import re
import time
import datetime
from typing import List, Dict, Optional

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from bs4 import BeautifulSoup

from backend.i_scrapper import IScrapper
from backend.race import Race
from backend.region import Region
from backend.sport import Sport

class Crono4SportsScraper(IScrapper):
    BASE_URL = "https://www.crono4sports.es"
    CALENDAR_URL = BASE_URL + "/eventos"
    SPORT_FILTERS = {
        # Mapping from discovered sport filter slug/text to Sport Enum
        # These are the main filters seen on the calendar page.
        # Be sure to update these if the website structure changes.
        "atletismo": Sport.RUNNING,
        "ciclismo": Sport.CYCLING,
        "mtb": Sport.MOUNTAIN_BIKE,
        "triatlon": Sport.TRIATHLON,
        "multi-deporte": Sport.MULTISPORT,
        "ruta": Sport.RUNNING,
        "trail": Sport.TRAIL_RUNNING,
        "senderismo": Sport.HIKING,
        # "duatlon": Sport.DUATHLON, # No direct Duathlon enum? Add if available
        # "otros": None, # Not mapped
    }

    @staticmethod
    def get_sport_mapping() -> Dict[str, Sport]:
        # Key = slug/label as used in filter (lowercase, web value)
        # Value = Sport enum
        return Crono4SportsScraper.SPORT_FILTERS.copy()

    def get_races(self, maxRaces: int = 500) -> List[Race]:
        races: List[Race] = []
        seen_detail_urls = set()
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, channel="chromium")
            page = browser.new_page()
            page.goto(self.CALENDAR_URL, timeout=60000)  # Load main calendar page

            # --- Discover all sport filters (identified in get_sport_mapping) ---
            soup = BeautifulSoup(page.content(), "html.parser")
            filter_nav = soup.find("nav", {"id": "event-filters"})
            sport_filters = []
            if filter_nav:
                for a in filter_nav.find_all("a"):
                    text = a.get_text(strip=True).lower()
                    href = a.get("href", "")
                    # Get the unique identifier from the href
                    sport_match = re.search(r'/eventos/([^?/]+)', href)
                    if sport_match:
                        slug = sport_match.group(1)
                        if slug in self.SPORT_FILTERS:
                            sport_filters.append((slug, self.SPORT_FILTERS[slug], self.BASE_URL + "/eventos/" + slug))
            # Fallback: if no filter nav found, use all discovered in get_sport_mapping
            if not sport_filters:
                for slug in self.SPORT_FILTERS.keys():
                    sport_filters.append((slug, self.SPORT_FILTERS[slug], self.BASE_URL + "/eventos/" + slug))

            # --- For each discovered (mapped) sport ---
            for slug, sport_enum, sport_url in sport_filters:
                if len(races) >= maxRaces:
                    break

                try:
                    page.goto(sport_url, timeout=60000)
                except PlaywrightTimeoutError:
                    continue

                total_pages = 1
                curr_page = 1

                # Find total number of pages
                list_soup = BeautifulSoup(page.content(), "html.parser")
                pagination = list_soup.find("ul", class_="pagination")
                if pagination:
                    page_links = pagination.find_all("a", href=True)
                    page_numbers = set()
                    for link in page_links:
                        m = re.search(r"page=(\d+)", link['href'])
                        if m:
                            page_numbers.add(int(m.group(1)))
                    if page_numbers:
                        total_pages = max(page_numbers)
                # --- For each pagination page ---
                while curr_page <= total_pages:
                    if curr_page > 1:
                        page_query = f"?page={curr_page}"
                        page.goto(f"{sport_url}{page_query}", timeout=60000)
                        list_soup = BeautifulSoup(page.content(), "html.parser")
                    # Find all race/event entries
                    event_list = list_soup.find("div", class_="row eventos")
                    if not event_list:
                        break
                    event_cards = event_list.find_all("div", class_="col-md-4 col-lg-3 evento")
                    if not event_cards:
                        break

                    for card in event_cards:
                        try:
                            # Extract detail link
                            card_link = card.find("a", href=True)
                            if not card_link:
                                continue
                            detail_url = card_link["href"]
                            if not detail_url.startswith("http"):
                                detail_url = self.BASE_URL + detail_url
                            if detail_url in seen_detail_urls:
                                continue
                            seen_detail_urls.add(detail_url)

                            # Navigate to detail page
                            try:
                                page.goto(detail_url, timeout=60000)
                            except PlaywrightTimeoutError:
                                continue
                            detail_html = page.content()
                            detail_soup = BeautifulSoup(detail_html, "html.parser")

                            # Title
                            title_tag = detail_soup.find("h1", class_="titulo-evento") or \
                                        detail_soup.find("h1", itemprop="name")
                            title = title_tag.get_text(strip=True) if title_tag else ""

                            # Date
                            date_tag = detail_soup.find("span", class_="fecha-evento") or \
                                       detail_soup.find("span", itemprop="startDate")
                            date_str = ""
                            if date_tag:
                                date_str = date_tag.get_text(strip=True)
                            # Parse date string to UTC isoformat
                            # Expected format: "01/10/2024", sometimes with time: "01/10/2024 09:30"
                            race_dt = None
                            date_match = re.search(r'(\d{2}/\d{2}/\d{4})(?:\s+(\d{2}:\d{2}))?', date_str)
                            if date_match:
                                dt_str = date_match.group(1)
                                time_str = date_match.group(2)
                                if time_str:
                                    dt_obj = datetime.datetime.strptime(f"{dt_str} {time_str}", "%d/%m/%Y %H:%M")
                                else:
                                    dt_obj = datetime.datetime.strptime(dt_str, "%d/%m/%Y")
                                race_dt = dt_obj.replace(tzinfo=datetime.timezone.utc).isoformat()
                            else:
                                race_dt = None

                            # Location
                            loc_tag = detail_soup.find("span", class_="lugar-evento") or \
                                      detail_soup.find("span", itemprop="location")
                            location = loc_tag.get_text(strip=True) if loc_tag else ""
                            region_obj: Optional[Region] = None
                            if location:
                                region_obj = Region.from_similar_name(location)

                            # Poster URL
                            poster_url = ""
                            poster_tag = detail_soup.find("img", class_="img-fluid poster-evento")
                            if not poster_tag:
                                # fallback: look for first <img> inside principal-evento
                                principal_evt = detail_soup.find("div", class_="principal-evento")
                                if principal_evt:
                                    poster_tag = principal_evt.find("img")
                            if poster_tag:
                                poster_url = poster_tag.get("src", "")
                                if poster_url and not poster_url.startswith("http"):
                                    poster_url = self.BASE_URL + poster_url
                            poster_url = poster_url.strip()

                            # Rulebook URL (look for "Reglamento" or "Reglamento PDF")
                            rulebook_url = ""
                            reglamento_links = detail_soup.find_all("a", href=True)
                            for lnk in reglamento_links:
                                label = lnk.get_text(strip=True).lower()
                                if "reglamento" in label:
                                    rulebook_url = lnk["href"]
                                    if rulebook_url and not rulebook_url.startswith("http"):
                                        rulebook_url = self.BASE_URL + rulebook_url
                                    break
                            rulebook_url = rulebook_url.strip()

                            # Add race
                            race = Race(
                                name=title,
                                date=race_dt,
                                posterUrl=poster_url,
                                region=region_obj,
                                rulebookUrl=rulebook_url,
                                sport=sport_enum,
                                registrationUrl=detail_url,
                                provider="Crono4Sports"
                            )
                            races.append(race)
                            if len(races) >= maxRaces:
                                break
                        except Exception as e:
                            # skip this race, log if needed
                            continue
                    if len(races) >= maxRaces:
                        break
                    curr_page += 1
            browser.close()
        return races