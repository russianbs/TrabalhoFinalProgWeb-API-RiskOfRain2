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


def valores_validos(opcoes):
    return [valor for valor, texto in opcoes]


def validar(dados, completo):
    """Devolve uma mensagem de erro, ou None se os dados estiverem certos."""
    if type(dados) is not dict:
        return "O corpo deve ser um objeto JSON."

    if completo:
        for campo in ["nome", "raridade", "tipo", "descricao", "efeito"]:
            if campo not in dados or dados[campo] in ("", None):
                return f"O campo {campo} é obrigatório."

    for campo in ["nome", "descricao", "efeito"]:
        if campo in dados and (
            type(dados[campo]) is not str or not dados[campo].strip()
        ):
            return f"O campo {campo} deve ser um texto não vazio."

    if "raridade" in dados:
        if type(dados["raridade"]) is not int or dados["raridade"] not in valores_validos(Item.raridades):
            return "O campo raridade deve ser 1, 2 ou 3."

    if "tipo" in dados:
        if type(dados["tipo"]) is not int or dados["tipo"] not in valores_validos(Item.tipos):
            return "O campo tipo deve ser 1, 2 ou 3."

    return None


@csrf_exempt
def itens(request):
    if request.method == "GET":
        filtrados = Item.objects.all()

        id_busca = request.GET.get("id", "").strip()
        if id_busca:
            if not id_busca.isdecimal() or len(id_busca) > 9:
                return JsonResponse({"erro": "O parâmetro id é inválido."}, status=400)
            filtrados = filtrados.filter(id=int(id_busca))

        for parametro in ("nome", "descricao", "efeito"):
            valor = request.GET.get(parametro, "").strip()
            if valor:
                filtrados = filtrados.filter(**{parametro + "__icontains": valor})

        for parametro, opcoes in (("raridade", Item.raridades), ("tipo", Item.tipos)):
            valor = request.GET.get(parametro, "").strip()
            if valor:
                if not valor.isdecimal() or int(valor) not in valores_validos(opcoes):
                    return JsonResponse(
                        {"erro": f"O parâmetro {parametro} é inválido."}, status=400
                    )
                filtrados = filtrados.filter(**{parametro: int(valor)})

        lista = []
        for item in filtrados.order_by("nome"):
            lista.append(item_para_dict(item))
        return JsonResponse({"itens": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        erro = validar(dados, completo=True)
        if erro:
            return JsonResponse({"erro": erro}, status=400)

        item = Item.objects.create(
            nome=dados["nome"],
            raridade=dados["raridade"],
            tipo=dados["tipo"],
            descricao=dados["descricao"],
            efeito=dados["efeito"],
        )
        return JsonResponse(item_para_dict(item), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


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

        erro = validar(dados, completo=False)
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
