from django.shortcuts import render, get_object_or_404, redirect
from .models import Pokemon, Ability, Habitat, Characteristic
from .forms import PokemonForm  # Para CRUD local
from .services.pokemon_service import get_pokemon_detail
from django.core.paginator import Paginator
import requests

# ==========================
# LISTA DE POKEMONS (BD LOCAL)
# ==========================
def pokemon_list(request):
    pokemons = Pokemon.objects.all()
    pokemons_with_sprites = []
    for p in pokemons:
        detail = get_pokemon_detail(p.name)  # llama a la API
        p.sprites = detail.get('sprites', {})
        pokemons_with_sprites.append(p)
    
    paginator = Paginator(pokemons_with_sprites, 6)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "pokemons/pokemon_list.html", {"page_obj": page_obj})

# ==========================
# DETALLES DE UN POKEMON (API + BD LOCAL)
# ==========================
def pokemon_detail(request, name):
    # Solo se llama a la API para obtener detalles del Pokémon
    pokemon_api = get_pokemon_detail(name)
    habitat = pokemon_api.get("habitat", {}).get("name") if pokemon_api.get("habitat") else "Desconocido"

    # Verificar si existe en la BD local
    pokemon_db = Pokemon.objects.filter(name__iexact=name).first()

    return render(request, "pokemons/pokemon_detail.html", {
        "pokemon": pokemon_api,
        "habitat": habitat,
        "pokemon_db": pokemon_db,
    })

# ==========================
# CRUD LOCAL (NO LLAMA A LA API)
# ==========================
def pokemon_create(request):
    if request.method == "POST":
        form = PokemonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("pokemon_list")
    else:
        form = PokemonForm()
    return render(request, "pokemons/pokemon_form.html", {"form": form})

def pokemon_edit(request, pk):
    pokemon = get_object_or_404(Pokemon, pk=pk)
    if request.method == "POST":
        form = PokemonForm(request.POST, instance=pokemon)
        if form.is_valid():
            form.save()
            return redirect("pokemon_list")
    else:
        form = PokemonForm(instance=pokemon)
    return render(request, "pokemons/pokemon_form.html", {"form": form})

def pokemon_delete(request, pk):
    pokemon = get_object_or_404(Pokemon, pk=pk)
    if request.method == "POST":
        pokemon.delete()
        return redirect("pokemon_list")
    return render(request, "pokemons/pokemon_confirm_delete.html", {"pokemon": pokemon})

def pokemon_save(request, name):
    # Aquí sí se llama a la API para guardar un Pokémon existente desde la API
    pokemon_data = get_pokemon_detail(name)
    obj, created = Pokemon.objects.get_or_create(
        name=pokemon_data["name"],
        defaults={
            "height": pokemon_data.get("height", 0),
            "weight": pokemon_data.get("weight", 0),
            "base_experience": pokemon_data.get("base_experience", 0),
        },
    )
    return redirect("pokemon_detail", name=pokemon_data["name"])

# ==========================
# LISzTAS DE OTROS MODELOS
# ==========================

# ==========================
# ABILITIES
# ==========================
def ability_list(request):
    abilities = Ability.objects.all()
    enriched = []

    for ability in abilities:
        url = f"https://pokeapi.co/api/v2/ability/{ability.name.lower()}/"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()

            # descripción en español si existe
            description = None
            for entry in data.get("effect_entries", []):
                if entry["language"]["name"] == "en":  # puedes poner "es"
                    description = entry["effect"]
                    break

            # sprite de un Pokémon que tenga esa ability
            sprite_url = None
            pokemon_list = data.get("pokemon", [])
            if pokemon_list:
                pokemon_name = pokemon_list[0]["pokemon"]["name"]
                pokemon_detail = get_pokemon_detail(pokemon_name)
                sprite_url = pokemon_detail.get("sprites", {}).get("front_default")

            ability.image_url = sprite_url
            ability.description = description or "Sin descripción"

        enriched.append(ability)

    return render(request, "pokemons/list_template.html", {
        "items": enriched,
        "title": "Lista de Abilities"
    })


# ==========================
# FORMS
# ==========================
def form_list(request):
    forms = Pokemon.objects.all()
    enriched = []

    for form in forms:
        url = f"https://pokeapi.co/api/v2/pokemon-form/{form.name.lower()}/"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            form.image_url = data.get("sprites", {}).get("front_default")
            form.description = f"Form of {form.name}"
        
        enriched.append(form)

    return render(request, "pokemons/list_template.html", {
        "items": enriched,
        "title": "Lista de Forms"
    })


# ==========================
# HABITATS
# ==========================
def habitat_list(request):
    habitats = Habitat.objects.all()
    enriched = []

    for habitat in habitats:
        url = f"https://pokeapi.co/api/v2/pokemon-habitat/{habitat.name.lower()}/"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()

            description = f"Pokémon habitat: {habitat.name}"
            sprite_url = None

            # buscar un pokémon del hábitat
            pokemon_list = data.get("pokemon_species", [])
            if pokemon_list:
                pokemon_name = pokemon_list[0]["name"]
                pokemon_detail = get_pokemon_detail(pokemon_name)
                sprite_url = pokemon_detail.get("sprites", {}).get("front_default")

            habitat.image_url = sprite_url
            habitat.description = description

        enriched.append(habitat)

    return render(request, "pokemons/list_template.html", {
        "items": enriched,
        "title": "Lista de Habitats"
    })


# ==========================
# CHARACTERISTICS
# ==========================
def characteristic_list(request):
    url = "https://pokeapi.co/api/v2/characteristic?limit=20"
    response = requests.get(url)
    data = response.json()

    characteristics = []
    for item in data["results"]:
        detail = requests.get(item["url"]).json()

        # Buscar descripción en inglés
        description = next(
            (d["description"] for d in detail["descriptions"] if d["language"]["name"] == "en"),
            "Sin descripción"
        )

        stat_name = detail["highest_stat"]["name"]

        # Usar el ID de la característica como ID de Pokémon
        pokemon_id = detail["id"]
        sprite_url = None
        try:
            pokemon_detail = requests.get(f"https://pokeapi.co/api/v2/pokemon/{pokemon_id}/").json()
            sprite_url = pokemon_detail.get("sprites", {}).get("front_default")
            pokemon_name = pokemon_detail.get("name", f"Pokemon {pokemon_id}")
        except Exception:
            pokemon_name = f"Pokemon {pokemon_id}"
            sprite_url = "https://via.placeholder.com/120?text=No+Image"

        characteristics.append({
            "id": detail["id"],
            "description": description,
            "stat": stat_name,
            "image_url": sprite_url,
            "title": f"{pokemon_name.title()} - Stat: {stat_name}",
            "url": item["url"]
        })

    return render(request, "pokemons/list_template.html", {
        "items": characteristics,
        "title": "Lista de Características"
    })