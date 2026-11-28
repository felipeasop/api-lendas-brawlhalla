import json

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from .models import ARMAS, STATUS_MAX, STATUS_MIN, Lenda

from .models import Lenda

CAMPOS_OBRIGATORIOS = ["nome", "arma1", "arma2", "forca", "destreza", "defesa", "velocidade"]


def lenda_para_dict(lenda):
    return {
        "id": lenda.id,
        "nome": lenda.nome,
        "arma1": lenda.arma1,
        "arma2": lenda.arma2,
        "forca": lenda.forca,
        "destreza": lenda.destreza,
        "defesa": lenda.defesa,
        "velocidade": lenda.velocidade,
        "desbloqueado": lenda.desbloqueado,
    }


@csrf_exempt
def lendas(request):
    if request.method == "GET":
        lista = []
        for lenda in Lenda.objects.all().order_by("nome"):
            lista.append(lenda_para_dict(lenda))
        return JsonResponse({"lendas": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        for campo in CAMPOS_OBRIGATORIOS:
            if dados.get(campo) in (None, ""):
                return JsonResponse({"erro": f"O campo {campo} é obrigatório."}, status=400)

        lenda = Lenda(
            nome=dados["nome"],
            arma1=dados["arma1"],
            arma2=dados["arma2"],
            forca=dados["forca"],
            destreza=dados["destreza"],
            defesa=dados["defesa"],
            velocidade=dados["velocidade"],
            desbloqueado=dados.get("desbloqueado", False),
        )
        erro = validar_lenda(lenda)
        if erro:
            return JsonResponse({"erro": erro}, status=400)
        lenda.save()
        return JsonResponse(lenda_para_dict(lenda), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)

@csrf_exempt
def lenda_detalhe(request, id):
    try:
        lenda = Lenda.objects.get(id=id)
    except Lenda.DoesNotExist:
        return JsonResponse({"erro": "Lenda não encontrada."}, status=404)

    if request.method == "GET":
        return JsonResponse(lenda_para_dict(lenda))

    if request.method == "PUT":
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)

        lenda.nome = dados.get("nome", lenda.nome)
        lenda.arma1 = dados.get("arma1", lenda.arma1)
        lenda.arma2 = dados.get("arma2", lenda.arma2)
        lenda.forca = dados.get("forca", lenda.forca)
        lenda.destreza = dados.get("destreza", lenda.destreza)
        lenda.defesa = dados.get("defesa", lenda.defesa)
        lenda.velocidade = dados.get("velocidade", lenda.velocidade)
        lenda.desbloqueado = dados.get("desbloqueado", lenda.desbloqueado)
        erro = validar_lenda(lenda)
        if erro:
            return JsonResponse({"erro": erro}, status=400)
        lenda.save()
        return JsonResponse(lenda_para_dict(lenda))

    if request.method == "DELETE":
        lenda.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)

def validar_lenda(lenda):
    for arma in (lenda.arma1, lenda.arma2):
        if arma not in ARMAS:
            return f"A arma {arma} não existe. Armas válidas: {', '.join(ARMAS)}."

    for campo in ("forca", "destreza", "defesa", "velocidade"):
        valor = getattr(lenda, campo)
        if not isinstance(valor, int) or isinstance(valor, bool):
            return f"O campo {campo} deve ser um número inteiro."
        if not STATUS_MIN <= valor <= STATUS_MAX:
            return f"O campo {campo} deve estar entre {STATUS_MIN} e {STATUS_MAX}."

    if lenda.arma1 == lenda.arma2:
        return "As duas armas devem ser diferentes"

    if Lenda.objects.filter(nome__iexact=lenda.nome).exclude(id=lenda.id).exists():
            return f"Já existe uma lenda chamada {lenda.nome}."
    status_totais = lenda.forca + lenda.destreza + lenda.defesa + lenda.velocidade

    if status_totais != 22:
        return "A soma dos atributos deve totalizar 22"
    return None


def pagina(request):
    contexto = {"armas": ARMAS, "status_min": STATUS_MIN, "status_max": STATUS_MAX}
    return render(request, "lendas/index.html", contexto)
