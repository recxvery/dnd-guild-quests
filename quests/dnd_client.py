import random
import requests #for HTTP requests

def get_random_monster_name() -> str:
    """
    Ходит к D&D API, выбирает случайного монстра и возвращает его имя.
    Если что-то пошло не так — поднимает исключение.
    """
    url = "https://www.dnd5eapi.co/api/2014/monsters"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status() #http statuscode checking выбросит исключение если статус код ошибочный 4xx 5xx
        data = response.json() #преобразуем JSON объект в объекты питона.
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
        #для цепочки ошибок в TraceBack'e