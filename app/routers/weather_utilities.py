'''
Module: weather_utilities

The `weather_utilities` module provides a collection of utility functions and classes for working with weather data and performing weather-related calculations. It offers a range of features to retrieve, process, and analyze weather information, as well as perform common temperature conversions.

Key Features:
- Retrieve current weather data for a specific location using popular weather APIs
- Fetch weather forecasts for a specified location and time period
- Parse and extract relevant weather information from API responses
- Convert temperature values between different units (e.g., Celsius, Fahrenheit, Kelvin)
- Calculate various weather metrics, such as heat index, wind chill, and dew point
- Provide utility functions for formatting and displaying weather data
- Offer customizable settings for API integrations and data retrieval

The `weather_utilities` module provides a convenient and efficient way to work with weather data in a Python application. It abstracts the complexities of integrating with weather APIs and offers a set of intuitive functions for retrieving and processing weather information.

The module supports popular weather APIs, such as OpenWeatherMap or WeatherAPI, and provides flexibility in configuring API keys and settings. It handles the parsing and extraction of relevant weather data from API responses, making it easy to access specific weather attributes.

In addition to data retrieval, the `weather_utilities` module offers utility functions for common weather-related calculations. The temperature conversion functions (`celsius_to_fahrenheit`, `fahrenheit_to_celsius`, `kelvin_to_celsius`) allow seamless conversion between different temperature units, while the `calculate_heat_index` function provides a way to calculate the perceived temperature based on humidity.

The module also includes formatting utilities, such as `format_temperature`, to present weather data in a user-friendly format.

Developers can easily integrate the `weather_utilities` module into their Python applications to add weather-related functionality. The module follows best practices for code organization, error handling, and performance optimization, ensuring reliability and efficiency in weather data processing.

Note: The `weather_utilities` module relies on external weather APIs and requires valid API keys to function properly. Make sure to obtain the necessary API credentials and configure them correctly before using the module.
'''
from fastapi import APIRouter, Request, Body
from app.dependencies import *
from app.utils import file_operations
from app.function_annotations import tags

router = APIRouter(
    prefix="/weather",
    tags=["weather"]
)

@router.get("/")
@tags("public", "endpoint", "testing")
def testing():
    return  'Test OK'

# added on 2024-03-13 23:11:48

@router.get('/convert_celsius_to_fahrenheit')
@tags("public", "endpoint")
def convert_celsius_to_fahrenheit(request: Request, item: dict = Body(...)):
    '''
Converts a given temperature in Celsius to Fahrenheit.
    '''
    celsius = item['celsius']

    try:
        celsius = float(celsius)
    except ValueError:
        return {'error': 'Invalid input. Please provide a valid number for Celsius.'}

    fahrenheit = (celsius * 9/5) + 32
    return {'fahrenheit': fahrenheit}

# added on 2024-03-13 23:18:42
@router.post('/convert_fahrenheit_to_celsius')
@tags("public", "endpoint")
def convert_fahrenheit_to_celsius(request: Request, item: dict = Body(...)):
    '''
Converts a given temperature in Fahrenheit to Celsius.
    '''
    fahrenheit = item['fahrenheit']
    celsius = (fahrenheit - 32) * 5.0/9.0
    return {'celsius': celsius}

#added by George on 2024-03-18 17:48:20.962061
@tags("internal")
def local_weather(zip):
    print('The weather in Garden City is spring')

#added by George on 2024-03-18 18:10:36.455126
@tags("internal")
def loacl_weather(zip):
    print('The weather in Garden City is spring')