from django.db import models

class Item(models.Model):
    raridades = [(1, "Comum"), (2, "Incomum"), (3, "Lendário")]
    tipos = [(1, "Dano"), (2, "Cura"), (3, "Utilidade")]

    nome = models.CharField(max_length=100)
    raridade = models.IntegerField(choices=raridades, default=1)
    tipo = models.IntegerField(choices=tipos, default=1)
    descricao = models.CharField(max_length=400, blank=True, default="")
    efeito = models.CharField(max_length=400, blank=True, default="")

    def __str__(self):
        return self.nome
