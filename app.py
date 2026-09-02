import os
import googlemaps
from datetime import datetime
from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/favicon.ico')
def favicon():
    return ''

api_key = os.environ.get('GOOGLE_MAPS_API_KEY')
if not api_key:
    raise RuntimeError('Set GOOGLE_MAPS_API_KEY before starting the app.')

gmaps = googlemaps.Client(key=api_key)

@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')

@app.route('/calculate_commute', methods=['POST'])
def calculate_commute():
    destination_postcode = request.form['destination_postcode']
    people = request.form['people']
    travel_type = request.form['travel_type']

    people_list = [address.strip() for address in people.split('\n') if address.strip()]

    date_str = request.form['date']
    time_str = request.form['time']

    commute_datetime = datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")

    commute_times = {}
    for person in people_list:
        result = gmaps.distance_matrix(origins=person, destinations=destination_postcode, mode=travel_type, departure_time=commute_datetime)
        status = result['rows'][0]['elements'][0]['status']
        
        if status == 'OK':
            commute_seconds = result['rows'][0]['elements'][0]['duration']['value']
            commute_minutes = int(commute_seconds / 60)
            commute_times[person] = commute_minutes
        else:
            commute_times[person] = 'Invalid postcode'
    
    return render_template('result.html', commute_times=commute_times)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
