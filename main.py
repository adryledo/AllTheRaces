from ccnorte_scrapper import ccnorte_scrapper
from sportmaniacs_scrapper import sportmaniacs_scrapper

ccnorte_races = get_ccnorte_races()
sportmaniacs_races = get_sportmaniacs_races()

for race in ccnorte_races:
    print(race)
    details = get_race_details_ccnorte(race['id'], race['name'])
    # Process details

for race in sportmaniacs_races:
    print(race)
    details = get_race_details_sportmaniacs(race['id'], race['name'])
    # Process details