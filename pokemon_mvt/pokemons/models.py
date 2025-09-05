from django.db import models

class Pokemon(models.Model):
    name = models.CharField(max_length=100, unique=True)
    url = models.URLField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    height = models.IntegerField(default=0)
    weight = models.IntegerField(default=0)
    base_experience = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class Ability(models.Model):
    name = models.CharField(max_length=100, unique=True)
    url = models.URLField()

    def __str__(self):
        return self.name


class Habitat(models.Model):
    name = models.CharField(max_length=100, unique=True)
    url = models.URLField()

    def __str__(self):
        return self.name


class Characteristic(models.Model):
    name = models.CharField(max_length=100, blank=True)  # Nuevo campo para título
    description = models.TextField()
    url = models.URLField(max_length=200, blank=True)

    def __str__(self):
        return self.name or self.description[:20]
