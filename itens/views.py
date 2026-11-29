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
        "tipo": item.tipo,
        "descricao": item.descricao,
        "efeito": item.efeito,
    }


def erro_nos_dados(dados):
    if type(dados) is not dict:
        return "O corpo deve ser um objeto JSON."
    for campo in ["raridade", "tipo"]:
        if campo in dados and (
            type(dados[campo]) is not int or dados[campo] not in (1, 2, 3)
        ):
            return f"O campo {campo} deve ser 1, 2 ou 3."
    return None


@csrf_exempt
def itens(request):
    if request.method == "GET":
        filtrados = Item.objects.all()

        nome = request.GET.get("nome", "")
        if nome:
            filtrados = filtrados.filter(nome__icontains=nome)

        for campo in ["id", "raridade", "tipo"]:
            valor = request.GET.get(campo, "")
            if valor:
                if not valor.isdecimal() or len(valor) > 9:
                    return JsonResponse(
                        {"erro": f"O parâmetro {campo} é inválido."}, status=400
                    )
                filtrados = filtrados.filter(**{campo: int(valor)})

        lista = []
        for item in filtrados.order_by("nome"):
            lista.append(item_para_dict(item))
        return JsonResponse({"itens": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido"}, status=400)

        erro = erro_nos_dados(dados)
        if erro:
            return JsonResponse({"erro": erro}, status=400)

        for campo in ["nome", "raridade", "tipo", "descricao", "efeito"]:
            if not dados.get(campo):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatorio."}, status = 400
                )

        item = Item.objects.create(
            nome=dados["nome"],
            raridade=dados["raridade"],
            tipo=dados["tipo"],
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

        erro = erro_nos_dados(dados)
        if erro:
            return JsonResponse({"erro": erro}, status=400)

        item.nome = dados.get("nome", item.nome)
        item.raridade = dados.get("raridade", item.raridade)
        item.tipo = dados.get("tipo", item.tipo)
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
