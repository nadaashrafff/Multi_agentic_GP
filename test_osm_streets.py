"""Test streets that exist in OSM file"""
import requests

base_url = 'http://127.0.0.1:5000'

# Test with streets that ARE in the OSM file
test_cases = [
    ('شارع الاشجار', 'طريق السادات'),    # الاشجار works!, السادات should work
    ('شارع عفيفي', 'طريق السادات'),     # Both should be in map
    ('شارع الامل', 'شارع الكوثر'),      # These worked before
]

for origin, destination in test_cases:
    print(f'Testing: {origin} → {destination}')
    try:
        response = requests.get(f'{base_url}/map/get-trip-estimate', params={
            'x': origin,
            'y': destination,
            'mode': 'drive'
        }, timeout=120)
        if response.status_code == 200:
            print(f'  ✅ {response.text}')
        else:
            print(f'  ❌ {response.text[:100]}')
    except Exception as e:
        print(f'  ❌ Error: {e}')
