import random
import requests

def get_random_monster_name() -> str:

    url = "https://www.dnd5eapi.co/api/2014/monsters"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        results = data.get("results")
        if not results or not isinstance(results, list):
            raise ValueError("Incorrect reponse from D&D API")
        monster = random.choice(results)
        name = monster.get("name")
        if not name:
            raise ValueError("Monster don't have a name")
        return name
    except requests.RequestException as e:
        raise ConnectionError(f"D&D API недоступен {e}") from e
