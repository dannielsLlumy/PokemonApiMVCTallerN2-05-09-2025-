import requests
from ..models import Pokemon, Ability, Habitat, Characteristic  # Solo los modelos existentes
# from ..models import PokemonForm  

BASE_URL = "https://pokeapi.co/api/v2/"

# ==========================
# FUNCIONES GENERALES DE API
# ==========================
def fetch_data(endpoint, limit=20):
    """
    Devuelve la lista de resultados de un endpoint de la API
    """
    url = f"{BASE_URL}{endpoint}?limit={limit}"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json().get("results", [])

def get_list(resource, offset=0, limit=20):
    """
    Devuelve un diccionario con la lista de resultados y el total
    """
    url = f"{BASE_URL}{resource}?offset={offset}&limit={limit}"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json()

def get_pokemon_detail(name):
    """
    Obtiene la información completa de un Pokémon por nombre
    """
    url = f"{BASE_URL}pokemon/{name}"
    resp = requests.get(url)
    resp.raise_for_status()
    return resp.json()

# ==========================
# FUNCIONES DE CARGA EN BD
# ==========================
def load_pokemons(limit=20):
    if Pokemon.objects.exists():
        return "Pokemons ya cargados"
    pokemons = fetch_data("pokemon", limit)
    for p in pokemons:
        Pokemon.objects.create(name=p["name"], url=p["url"])
    return f"{len(pokemons)} pokemons cargados"

def load_abilities(limit=20):
    if Ability.objects.exists():
        return "Abilities ya cargadas"
    abilities = fetch_data("ability", limit)
    for a in abilities:
        Ability.objects.create(name=a["name"], url=a["url"])
    return f"{len(abilities)} abilities cargadas"

def load_habitats(limit=20):
    if Habitat.objects.exists():
        return "Habitats ya cargados"
    habitats = fetch_data("pokemon-habitat", limit)
    for h in habitats:
        Habitat.objects.create(name=h["name"], url=h["url"])
    return f"{len(habitats)} habitats cargados"

def load_characteristics(limit=20):
    if Characteristic.objects.exists():
        return "Characteristics ya cargadas"
    characteristics = fetch_data("characteristic", limit)
    for c in characteristics:
        description = ""
        for d in c.get("descriptions", []):
            if d.get("language", {}).get("name") == "en":
                description = d.get("description", "")
                break
        Characteristic.objects.create(description=description, url=c.get("url", ""))
    return f"{len(characteristics)} characteristics cargadas"

# 🔹 Si tienes un modelo PokemonForm, agrega también su carga
# def load_forms(limit=20):
#     if PokemonForm.objects.exists():
#         return "Forms ya cargadas"
#     forms = fetch_data("pokemon-form", limit)
#     for f in forms:
#         PokemonForm.objects.create(name=f["name"], url=f["url"])
#     return f"{len(forms)} forms cargadas"
