from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator

ARMAS = [
    "Espada", "Martelo", "Pistolas", "Lança", "Lança-foguetes", "Katars",
    "Machado", "Arco", "Luvas", "Foice", "Canhão", "Orbe", "Espadão",
    "Chakram", "Botas",
]
ESCOLHAS_ARMAS = [(arma, arma) for arma in ARMAS]

STATUS_MIN = 2
STATUS_MAX = 9
LIMITES = [MinValueValidator(STATUS_MIN), MaxValueValidator(STATUS_MAX)]

class Lenda(models.Model):
    nome = models.CharField(max_length=20)
    arma1 = models.CharField(max_length=20, choices=ESCOLHAS_ARMAS)
    arma2 = models.CharField(max_length=20, choices=ESCOLHAS_ARMAS)
    forca = models.IntegerField(validators=LIMITES)
    destreza = models.IntegerField(validators=LIMITES)
    defesa = models.IntegerField(validators=LIMITES)
    velocidade = models.IntegerField(validators=LIMITES)
    desbloqueado = models.BooleanField(default=False)

    def __str__(self):
        return self.nome
