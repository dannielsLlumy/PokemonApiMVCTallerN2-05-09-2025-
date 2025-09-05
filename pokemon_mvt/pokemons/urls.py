from django.contrib import admin
from django.urls import path
from pokemons import views

urlpatterns = [
    # ==========================
    # ADMIN
    # ==========================
    path('admin/', admin.site.urls),

    # ==========================
    # LISTA DE POKÉMON
    # ==========================
    path('', views.pokemon_list, name='pokemon_list'),

    # ==========================
    # CRUD LOCAL DE POKÉMON
    # ==========================
    path('pokemons/create/', views.pokemon_create, name='pokemon_create'),
    path('pokemons/<int:pk>/edit/', views.pokemon_edit, name='pokemon_edit'),
    path('pokemons/<int:pk>/delete/', views.pokemon_delete, name='pokemon_delete'),
    path('pokemons/<str:name>/save/', views.pokemon_save, name='pokemon_save'),

    # ==========================
    # DETALLE DE POKÉMON (DINÁMICA)
    # ==========================
    path('pokemons/<str:name>/', views.pokemon_detail, name='pokemon_detail'),

    # ==========================
    # LISTAS DE OTROS MODELOS
    # ==========================
    path('abilities/', views.ability_list, name='ability_list'),
    path('characteristics/', views.characteristic_list, name='characteristic_list'),
    path('forms/', views.form_list, name='form_list'),
    path('habitats/', views.habitat_list, name='habitat_list'),
]
