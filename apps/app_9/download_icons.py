import os
import requests
from pathlib import Path

def download_weather_icons():
    # Create assets directory if it doesn't exist
    assets_dir = Path(__file__).parent / 'assets'
    assets_dir.mkdir(exist_ok=True)

    # List of weather icons to download
    icons = {
        '01d': 'clear sky',
        '02d': 'few clouds',
        '03d': 'scattered clouds',
        '04d': 'broken clouds',
        '09d': 'shower rain',
        '10d': 'rain',
        '11d': 'thunderstorm',
        '13d': 'snow',
        '50d': 'mist'
    }

    # Base URL for OpenWeatherMap icons
    base_url = 'https://openweathermap.org/img/wn/'

    print("Downloading weather icons...")
    for icon_code, description in icons.items():
        # Download 2x version for better quality
        icon_url = f"{base_url}{icon_code}@2x.png"
        icon_path = assets_dir / f"{icon_code}.png"
        
        try:
            response = requests.get(icon_url)
            response.raise_for_status()  # Raise an exception for bad status codes
            
            with open(icon_path, 'wb') as f:
                f.write(response.content)
            print(f"✓ Downloaded {description} icon ({icon_code})")
        except Exception as e:
            print(f"✗ Failed to download {description} icon: {e}")

    print("\nIcon download complete!")
    print(f"Icons saved in: {assets_dir}")

if __name__ == '__main__':
    download_weather_icons() 