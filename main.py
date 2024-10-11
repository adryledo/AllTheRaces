from ccnorte_scrapper import CcnorteScrapper
from sportmaniacs_scrapper import SportmaniacsScrapper
from flask import Flask, render_template

app = Flask(__name__)

scrappers = [CcnorteScrapper(), SportmaniacsScrapper()]
inscriptions = []
results = []

for scrapper in scrappers:
    for race in scrapper.get_races():
        inscriptions.append(race)
        results.append(race)
        print(race)
    print("\n")

@app.route('/')
def home():
    return render_template('landing.html')

@app.route('/inscriptions')
def inscriptions_page():
    return render_template('inscriptions.html', inscriptions=inscriptions)

@app.route('/results')
def results_page():
    return render_template('results.html', results=results)

if __name__ == '__main__':
    app.run(debug=True)