import os
import unicodedata
from race_result import RaceResult
from race import Race
from flask import Flask, render_template, request
from flask_cors import CORS
from flask_paginate import Pagination, get_page_parameter
from race_importer import import_races, import_results
from datetime import datetime

if os.environ.get('FLASK_ENV') == 'production':
    # app = Flask(__name__, static_folder="dist/assets", template_folder="dist")
    app = Flask(__name__, static_folder="../frontend/dist/assets", template_folder="../frontend/dist")
else:
    app = Flask(__name__, template_folder='./templates')

CORS(app, resources={r"/api/*": {"origins": "http://127.0.0.1:3000"}})


def get_paginated(pageItems: list) -> tuple[list, Pagination]:
    page = request.args.get(get_page_parameter(), type=int, default=1)
    per_page = 27
    offset = (page - 1) * per_page
    total = len(pageItems)
    pagination_inscriptions = pageItems[offset: offset + per_page]
    pagination = Pagination(page=page, total=total, per_page=per_page, css_framework='bootstrap4')
    return pagination_inscriptions,pagination

inscriptions: list[Race] = import_races()
results: list[RaceResult] = import_results()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/inscriptions')
def inscriptions_page():
    pagination_inscriptions, pagination = get_paginated(inscriptions)
    pagination_inscriptions = [race.__dict__ for race in pagination_inscriptions]
    return render_template('inscriptions.html', inscriptions=pagination_inscriptions, pagination=pagination, datetime=datetime)
    
@app.route('/api/inscriptions')
def api_inscriptions():
    page = request.args.get(get_page_parameter(), default=1, type=int)
    per_page = 27  # Adjust as needed
    offset = (page - 1) * per_page
    total = len(inscriptions)
    paginated_inscriptions = inscriptions[offset: offset + per_page]
    
    # Serialize the races to JSON format
    paginated_inscriptions = [race.__dict__ for race in paginated_inscriptions]
    
    return {
        'inscriptions': paginated_inscriptions,
        'page': page,
        'total_pages': (total + per_page - 1) // per_page,  # Calculate total pages
        'total_items': total
    }

#endpoint to search inscriptions whose title contain a string provided as a query parameter. ignoring case, locale and accents
#example: http://localhost:5000/api/inscriptions/search?title=trail
@app.route('/api/inscriptions/search', methods=['GET'])
def search_inscriptions():
    search_string = request.args.get('title', '').lower()
    filtered_inscriptions = [race.__dict__ for race in inscriptions if search_string in unicodedata.normalize('NFKD', race.title).lower()]
    return {'inscriptions': filtered_inscriptions}


@app.route('/results')
def results_page():
    pagination_results, pagination = get_paginated(results)
    return render_template('results.html', results=pagination_results, pagination=pagination, datetime=datetime)

@app.route('/api/results')
def api_results():
    page = request.args.get(get_page_parameter(), default=1, type=int)
    per_page = 27  # Adjust as needed
    offset = (page - 1) * per_page
    total = len(results)
    paginated_results = results[offset: offset + per_page]
    
    # Serialize the races to JSON format
    paginated_results = [race.__dict__ for race in paginated_results]
    
    return {
        'results': paginated_results,
        'page': page,
        'total_pages': (total + per_page - 1) // per_page,  # Calculate total pages
        'total_items': total
    }

#endpoint to search results whose title contain a string provided as a query parameter. ignoring case, locale and accents
#example: http://localhost:5000/api/results/search?title=trail
@app.route('/api/results/search', methods=['GET'])
def search_results():
    search_string = request.args.get('title', '').lower()
    filtered_results = [result.__dict__ for result in results if search_string in unicodedata.normalize('NFKD', result.title).lower()]
    return {'results': filtered_results}

if __name__ == '__main__':
    app.run(debug=True)