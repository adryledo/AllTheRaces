from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_paginate import get_page_parameter
from race import Race
from race_importer import import_races, import_results
from race_result import RaceResult
import os
import threading
import time
import unicodedata
import json

flask_env = os.environ.get('FLASK_ENV', 'development')

app = Flask(__name__, static_folder=None, template_folder=None)

# Determine config file based on environment
config_dir = os.path.join(os.path.dirname(__file__), "config")
config_path = os.path.join(config_dir, f"config.{flask_env}.json")
with open(config_path) as config_file:
    config = json.load(config_file)

CORS_ORIGINS = config.get("CORS_ORIGINS", "http://127.0.0.1:3000")
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}})


inscriptions: list[Race] = import_races()
results: list[RaceResult] = import_results()

def refresh_data_periodically():
    global inscriptions, results
    while True:
        time.sleep(21600)  # 6 hours in seconds
        inscriptions = import_races()
        results = import_results()

refresh_thread = threading.Thread(target=refresh_data_periodically, daemon=True)
refresh_thread.start()

def region_to_dict(region):
    if region is None:
        return None
    return {
        'regionId': region.regionId,
        'name': region.name,
        'country': region.country
    }

@app.route('/api/inscriptions')
def api_inscriptions():
    page = request.args.get(get_page_parameter(), default=1, type=int)
    per_page = 27  # Adjust as needed
    offset = (page - 1) * per_page
    total = len(inscriptions)
    paginated_inscriptions = inscriptions[offset: offset + per_page]
    # Serialize the races to JSON format
    paginated_inscriptions = [
        {**race.__dict__, 'region': region_to_dict(race.region)} for race in paginated_inscriptions
    ]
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
    filtered_inscriptions = [
        {**race.__dict__, 'region': region_to_dict(race.region)}
        for race in inscriptions if search_string in unicodedata.normalize('NFKD', race.title).lower()
    ]
    return {'inscriptions': filtered_inscriptions}


@app.route('/api/results')
def api_results():
    page = request.args.get(get_page_parameter(), default=1, type=int)
    per_page = 27  # Adjust as needed
    offset = (page - 1) * per_page
    total = len(results)
    paginated_results = results[offset: offset + per_page]
    # Serialize the races to JSON format
    paginated_results = [
        {**race.__dict__, 'region': region_to_dict(getattr(race, 'region', None))} if hasattr(race, 'region') and getattr(race, 'region', None) is not None else race.__dict__
        for race in paginated_results
    ]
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
    filtered_results = [
        {**result.__dict__, 'region': region_to_dict(getattr(result, 'region', None))} if hasattr(result, 'region') and getattr(result, 'region', None) is not None else result.__dict__
        for result in results if search_string in unicodedata.normalize('NFKD', result.title).lower()
    ]
    return {'results': filtered_results}

if __name__ == '__main__':
    app.run(debug=True)