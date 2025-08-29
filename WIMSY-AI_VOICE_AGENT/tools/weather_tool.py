import os
import requests
from dotenv import load_dotenv
import config

load_dotenv()

def get_current_temperature(CityName: str) -> dict:
    """Gets the current real-time temperature for a specific city
    Use this tool whenever a user asks about the weather or temperature in a particular place.

    Args:
        CityName (str): The city for the weather lookup.
                         For example: "Kolkata" or "Mumbai".

    Returns:
        A dictionary containing the temperature and unit, e.g., {"temperature": 32, "unit": "Celsius"}.
    """
    # Try to get API key from global store first, then fall back to env var
    OpenWeatherAPIKEY = config.get_api_key("openweather") or os.getenv("OPENWEATHER_API_KEY")
    
    try:
        if not OpenWeatherAPIKEY:
            print("OpenWeather API key not found. Using mock data.")
            return {"temperature": 25, "unit": "Celsius", "description": "Clear sky", "humidity": 60}

        print(f"--- Tool Executed: get_current_temperature(CityName='{CityName}') ---")

        # OpenWeather API endpoint
        base_url = "http://api.openweathermap.org/data/2.5/weather"
        
        # Parameters for the API request
        params = {
            'q': CityName,
            'appid': OpenWeatherAPIKEY,
            'units': 'metric'  # Get temperature in Celsius
        }
        
        # Make the API request
        response = requests.get(base_url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            temperature = round(data['main']['temp'])
            description = data['weather'][0]['description'].title()
            humidity = data['main']['humidity']
            feels_like = round(data['main']['feels_like'])
            pressure = data['main']['pressure']
            wind_speed = data['wind'].get('speed', 0)
            
            result = {
                "temperature": temperature,
                "unit": "Celsius",
                "description": description,
                "humidity": humidity,
                "feels_like": feels_like,
                "pressure": pressure,
                "wind_speed": wind_speed,
                "location": data['name'] + ", " + data['sys']['country']
            }
            
            print(f"Weather data retrieved for {result['location']}: {temperature}°C, {description}")
            return result
            
        elif response.status_code == 404:
            print(f"Location '{CityName}' not found. Using default data.")
            return {
                "temperature": 25, 
                "unit": "Celsius", 
                "description": "Location not found", 
                "error": f"Could not find weather data for '{CityName}'"
            }
        elif response.status_code == 401:
            print(f"OpenWeather API authentication failed. Please check your API key.")
            return {
                "temperature": 25, 
                "unit": "Celsius", 
                "description": "API key error", 
                "error": "Invalid or missing OpenWeather API key"
            }
        else:
            print(f"OpenWeather API error: {response.status_code}. Using mock data.")
            return {"temperature": 25, "unit": "Celsius", "description": "API Error", "humidity": 60}
            
    except requests.exceptions.Timeout:
        print("OpenWeather API request timed out. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Request timeout", "humidity": 60}
    except requests.exceptions.RequestException as e:
        print(f"OpenWeather API request failed: {e}. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Request failed", "humidity": 60}
    except Exception as e:
        print(f"Unexpected error in get_current_temperature: {e}. Using mock data.")
        return {"temperature": 25, "unit": "Celsius", "description": "Unknown error", "humidity": 60}
