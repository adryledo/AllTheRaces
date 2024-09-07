from ccnorte_scrapper import CcnorteScrapper
from sportmaniacs_scrapper import SportmaniacsScrapper

# scrappers = [CcnorteScrapper(), SportmaniacsScrapper()]
scrappers = [CcnorteScrapper()]

for scrapper in scrappers:
    for race in scrapper.get_races():
        print(race)
    print("\n")

