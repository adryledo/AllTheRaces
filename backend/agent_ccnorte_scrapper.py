from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
from i_scrapper import IScrapper
from race import Race
from region import Region
from sport import Sport
import logging

class CCNorteScraper(IScrapper):
    @staticmethod
    def get_sport_mapping():
        return {
            "Trail": Sport.RUNNING,
            "BTT": Sport.CYCLING,
            # Add more mappings as needed based on the structure of the site
        }

    def get_races(self):
        races = []
        sport_mapping = self.get_sport_mapping()

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            context = browser.new_context()
            page = context.new_page()

            for sport_name, sport_enum in sport_mapping.items():
                # Navigate to the sport-specific calendar page
                list_url = f"https://ccnorte.com/eventos/{sport_name.lower()}/"
                page.goto(list_url)

                while True:
                    try:
                        # Extract the HTML content and parse with BeautifulSoup
                        content = page.content()
                        soup = BeautifulSoup(content, "html.parser")

                        # Find all race entries on the current page
                        race_cards = soup.select(".race-card")  # Adjust selector based on site HTML structure
                        for card in race_cards:
                            try:
                                # Extract race detail link
                                detail_link = card.select_one("a.detail-link")["href"]
                                if not detail_link.startswith("http"):
                                    detail_link = f"https://ccnorte.com{detail_link}"

                                # Navigate to the detail page
                                page.goto(detail_link)
                                detail_content = page.content()
                                detail_soup = BeautifulSoup(detail_content, "html.parser")

                                # Scrape race details
                                name = detail_soup.select_one(".race-name").get_text(strip=True)
                                date = detail_soup.select_one(".race-date").get_text(strip=True)
                                location = detail_soup.select_one(".race-location").get_text(strip=True)
                                poster_url = detail_soup.select_one(".race-poster img")["src"]
                                if not poster_url.startswith("http"):
                                    poster_url = f"https://ccnorte.com{poster_url}"
                                rulebook_url_elem = detail_soup.select_one(".race-rulebook a")
                                rulebook_url = (
                                    rulebook_url_elem["href"] if rulebook_url_elem else None
                                )
                                if rulebook_url and not rulebook_url.startswith("http"):
                                    rulebook_url = f"https://ccnorte.com{rulebook_url}"

                                # Use Region.from_similar_name() to resolve accurate region
                                region = Region.from_similar_name(location)

                                # Create Race object
                                race = Race(
                                    name=name,
                                    date=date,
                                    location=region,
                                    posterUrl=poster_url,
                                    rulebookUrl=rulebook_url,
                                    sport=sport_enum,
                                )
                                races.append(race)
                            except Exception as e:
                                logging.warning(f"Failed to parse race entry: {e}")

                        # Check for pagination and navigate to the next page
                        next_button = soup.select_one("a.next")
                        if next_button:
                            next_page_url = next_button["href"]
                            if not next_page_url.startswith("http"):
                                next_page_url = f"https://ccnorte.com{next_page_url}"
                            page.goto(next_page_url)
                        else:
                            break
                    except Exception as e:
                        logging.error(f"Error during scraping: {e}")
                        break

            # Close browser context
            context.close()
            browser.close()

        return races

    def get_results(self):
        raise NotImplementedError("This method is not implemented yet.")