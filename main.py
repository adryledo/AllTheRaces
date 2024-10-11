from i_scrapper import IScrapper
from ccnorte_scrapper import CcnorteScrapper
from sportmaniacs_scrapper import SportmaniacsScrapper
from race import Race
from flask import Flask, render_template, request
from flask_paginate import Pagination, get_page_parameter
from datetime import datetime

app = Flask(__name__)

scrappers: list[IScrapper] = [CcnorteScrapper(), SportmaniacsScrapper()]
inscriptions: list[Race] = []
results: list[Race] = []

def format_date(date_str):
    date_obj = datetime.fromisoformat(date_str)
    return date_obj.strftime('%d/%m/%Y')

def get_paginated(pageItems: list[Race]):
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 9
    offset = (page - 1) * per_page
    total = len(pageItems)
    pagination_inscriptions = pageItems[offset: offset + per_page]
    pagination = Pagination(page=page, total=total, per_page=per_page, css_framework='bootstrap4')
    return pagination_inscriptions,pagination


for scrapper in scrappers:
    for race in scrapper.get_races():
        race.date = format_date(race.date)
        inscriptions.append(race)
        results.append(race)
        print(race)
    print("\n")

@app.route('/')
def home():
    return render_template('landing.html')

@app.route('/inscriptions')
def inscriptions_page():
    pagination_inscriptions, pagination = get_paginated(inscriptions)
    return render_template('inscriptions.html', inscriptions=pagination_inscriptions, pagination=pagination)

@app.route('/results')
def results_page():
    pagination_results, pagination = get_paginated(results)
    return render_template('results.html', results=pagination_results, pagination=pagination)

if __name__ == '__main__':
    app.run(debug=True)