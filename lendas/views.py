import json

from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import ARMAS, STATUS_MAX, STATUS_MIN, Lenda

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

STATUS = ("forca", "destreza", "defesa", "velocidade")
SOMA_STATUS = 22


# Cada regra recebe a lenda e devolve a mensagem de erro, ou None se estiver tudo certo.

def validar_armas_existem(lenda):
    for arma in (lenda.arma1, lenda.arma2):
        if arma not in ARMAS:
            return f"A arma {arma} não existe. Armas válidas: {', '.join(ARMAS)}."
    return None

# Toda lenda deve ter 2 armas diferentes entre si
def validar_armas_diferentes(lenda):
    if lenda.arma1 == lenda.arma2:
        return "As duas armas devem ser diferentes"
    return None

# O jogo só deixa cada status individual chegar até 2 (min) e 9 (max)
def validar_status_limites(lenda):
    for campo in STATUS:
        valor = getattr(lenda, campo)
        if not isinstance(valor, int) or isinstance(valor, bool):
            return f"O campo {campo} deve ser um número inteiro."
        if not STATUS_MIN <= valor <= STATUS_MAX:
            return f"O campo {campo} deve estar entre {STATUS_MIN} e {STATUS_MAX}."
    return None

# Toda lenda tem um conjunto de status que soma 22
def validar_soma_status(lenda):
    if sum(getattr(lenda, campo) for campo in STATUS) != SOMA_STATUS:
        return f"A soma dos atributos deve totalizar {SOMA_STATUS}"
    return None


def outras_lendas(lenda):
    return Lenda.objects.exclude(id=lenda.id)

# Nenhuma lenda pode ter nome repetido
def validar_nome_unico(lenda):
    if outras_lendas(lenda).filter(nome__iexact=lenda.nome).exists():
        return f"Já existe uma lenda chamada {lenda.nome}."
    return None

# Nenhuma lenda tem combinação de armas iguais
def validar_armas_unicas(lenda):
    # A ordem das armas não importa,, Espada + Arco é a mesma combinação que Arco + Espada.
    armas_iguais = outras_lendas(lenda).filter(
        Q(arma1=lenda.arma1, arma2=lenda.arma2) | Q(arma1=lenda.arma2, arma2=lenda.arma1)
    ).first()
    if armas_iguais:
        return f"A lenda {armas_iguais.nome} já usa a combinação {lenda.arma1} + {lenda.arma2}."
    return None

# Toda lenda deve ter uma combinação de status única
def validar_status_unicos(lenda):
    # Só é repetido se os quatro valores forem idênticos.
    mesmos_status = outras_lendas(lenda).filter(
        **{campo: getattr(lenda, campo) for campo in STATUS}
    ).first()
    if mesmos_status:
        return f"A lenda {mesmos_status.nome} já tem exatamente esses status."
    return None


# As regras de formato vêm antes das que somam ou consultam o banco.
REGRAS = [
    validar_armas_existem,
    validar_status_limites,
    validar_armas_diferentes,
    validar_soma_status,
    validar_nome_unico,
    validar_armas_unicas,
    validar_status_unicos,
]

# Percorre todos erros em ordem
def validar_lenda(lenda):
    for regra in REGRAS:
        erro = regra(lenda)
        if erro:
            return erro
    return None

def pagina(request):
    contexto = {"armas": ARMAS, "status_min": STATUS_MIN, "status_max": STATUS_MAX}
    return render(request, "lendas/index.html", contexto)
