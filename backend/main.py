from dataclasses import asdict
from flask import Flask, request
from flask_cors import CORS
from flask_paginate import get_page_parameter
from race import Race
from race_importer import import_races, import_results
from race_result import RaceResult
from sport import Sport
from typing import List, Optional
import json
import os
import threading
import time
import unicodedata
import pulsar

flask_env = os.environ.get('FLASK_ENV', 'development')

app = Flask(__name__, static_folder=None, template_folder=None)

# Determine config file based on environment
config_dir = os.path.join(os.path.dirname(__file__), "config")
config_path = os.path.join(config_dir, f"config.{flask_env}.json")
with open(config_path) as config_file:
    config = json.load(config_file)

CORS_ORIGINS = config.get("CORS_ORIGINS", "http://127.0.0.1:3000")
CORS(app, resources={r"/api/*": {"origins": CORS_ORIGINS}})

# Pulsar setup
pulsar_producer = None
try:
    pulsar_url = config.get("PULSAR_CONNECTION_STRING")
    pulsar_topic = config.get("PULSAR_TOPIC")
    if pulsar_url and pulsar_topic:
        pulsar_client = pulsar.Client(pulsar_url)
        pulsar_producer = pulsar_client.create_producer(pulsar_topic)
except Exception as e:
    print(f"Failed to initialize Pulsar: {e}")

inscriptions: list[Race] = import_races(pulsar_producer)
results: list[RaceResult] = import_results(pulsar_producer)

def refresh_data_periodically():
    global inscriptions, results
    while True:
        time.sleep(21600)  # 6 hours in seconds
        inscriptions = import_races(pulsar_producer)
        results = import_results(pulsar_producer)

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
        asdict(inscription) for inscription in paginated_inscriptions
    ]
    return {
        'inscriptions': paginated_inscriptions,
        'page': page,
        'total_pages': (total + per_page - 1) // per_page,  # Calculate total pages
        'total_items': total
    }

#endpoint to search inscriptions whose title contain a string provided as a query parameter. ignoring case, locale and accents
#example: http://localhost:5000/api/inscriptions/search?title=trail
#example: http://localhost:5000/api/inscriptions/search?regions='ES-1','ES-52'
#example: http://localhost:5000/api/inscriptions/search?sports='1','2'
@app.route('/api/inscriptions/search', methods=['GET'])
def search_inscriptions():
    search_string = request.args.get('title', '').lower()
    if search_string:
        filtered_inscriptions = [
            race for race in inscriptions
            if search_string in unicodedata.normalize('NFKD', race.title).lower()
        ]
        return {'inscriptions': [asdict(inscription) for inscription in filtered_inscriptions]}
    
    regionIds = request.args.get('regions', '').split(',')
    sportIds = request.args.get('sports', '').split(',')
    # convert sportIds to integers if they are not empty
    sportIds = [int(sportId) for sportId in sportIds if sportId.isdigit()]

    if regionIds == [''] and (sportIds == [''] or sportIds == []):
        return api_inscriptions()
    
    filtered_inscriptions = inscriptions
    if regionIds != ['']:
        filtered_inscriptions = [
            inscription for inscription in filtered_inscriptions
            if inscription.region and inscription.region.regionId in regionIds
        ]

    if sportIds.__len__() > 0 and sportIds != ['']:
        filtered_inscriptions = [
            inscription for inscription in filtered_inscriptions
            if inscription.sport and is_sport_in_sport_list(inscription.sport, sportIds)
        ]

    return {'inscriptions': [asdict(inscription) for inscription in filtered_inscriptions]}

def is_sport_in_sport_list(sport: Optional[Sport | List[Sport]], sport_list: List[int]) -> bool:
    if isinstance(sport, Sport):
        return sport.value in sport_list
    elif isinstance(sport, list):
        return any(sport.value in sport_list for sport in sport)
    return False

@app.route('/api/results')
def api_results():
    page = request.args.get(get_page_parameter(), default=1, type=int)
    per_page = 27  # Adjust as needed
    offset = (page - 1) * per_page
    total = len(results)
    paginated_results = results[offset: offset + per_page]
    # Serialize the races to JSON format
    paginated_results = [asdict(race) for race in paginated_results]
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
        asdict(result) for result in results
        if search_string in unicodedata.normalize('NFKD', result.title).lower()
    ]
    return {'results': filtered_results}

if __name__ == '__main__':
    app.run(debug=True)