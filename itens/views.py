import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import Item


def item_para_dict(item):
    return {
        "id": item.id,
        "nome": item.nome,
        "raridade": item.raridade,
        "descricao": item.descricao,
        "efeito": item.efeito,
    }

@csrf_exempt
def itens(request):
    if request.method == "GET":
        lista = []
        for item in Item.objects.all().order_by("nome"):
            lista.append(item_para_dict(item))
        return JsonResponse({"itens": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido"}, status=400)

        for campo in ["nome", "raridade", "descricao", "efeito"]:
            if not dados.get(campo):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatorio."}, status = 400
                )

        item = Item.objects.create(
            nome=dados["nome"],
            raridade=dados["raridade"],
            descricao=dados["descricao"],
            efeito=dados["efeito"],
        )
        return JsonResponse(item_para_dict(item), status = 201)

    return JsonResponse({"erro": "Método não permitido"}, status=405)

@csrf_exempt
def item_detalhe(request, id):
    try:
        item = Item.objects.get(id=id)
    except Item.DoesNotExist:
        return JsonResponse({"erro": "Item não encontrado."}, status=404)

    if request.method == "GET":
        return JsonResponse(item_para_dict(item))

    if request.method == "PUT":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        item.nome = dados.get("nome", item.nome)
        item.raridade = dados.get("raridade", item.raridade)
        item.descricao = dados.get("descricao", item.descricao)
        item.efeito = dados.get("efeito", item.efeito)
        item.save()
        return JsonResponse(item_para_dict(item))

    if request.method == "DELETE":
        item.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    return render(request, "itens/index.html")
