from bs4 import BeautifulSoup
import requests

def get_monthly_listeners(artist_id):
    """Obtiene los oyentes mensuales de un artista desde Spotify Web."""
    url = f'https://open.spotify.com/artist/{artist_id}'
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        div_tag = soup.find('div', {'data-testid': 'monthly-listeners-label'})
        if div_tag:
            monthly_listeners_text = div_tag.text.strip().split(" ")[0].replace(",", "").replace(".", "")
            return int(monthly_listeners_text)
        return 0
    except Exception as e:
        print(f"Error al obtener monthly listeners: {e}")
        return 0

