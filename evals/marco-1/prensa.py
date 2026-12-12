"""Comparação de regras e movimento da prensa, em ticks e sem dependências."""

import json
from random import Random


SEED = 617
USOS = (1, 10, 30)
COBRE, FERRO = 10, 5
CICLO = 80
PREPARO, CURSO, RETORNO = 6, 8, 12


def economia(pedidos, destinos):
    cobre, ferro = COBRE, FERRO
    polpa = porcoes = encomendas = 0
    amostras = {}
    for uso, pedido in enumerate(pedidos, start=1):
        polpa += 1
        if not destinos or pedido == "comida":
            polpa -= 1
            porcoes += 1 if destinos else 2
        elif cobre >= 2 and ferro >= 1:
            polpa -= 1
            cobre -= 2
            ferro -= 1
            encomendas += 1
        if uso in USOS:
            amostras[uso] = {
                "espigas": USOS[-1] - uso, "cobre": cobre, "ferro": ferro,
                "polpa": polpa, "porcoes": porcoes, "encomendas": encomendas,
                "bronzes": 2 * encomendas, "ticks_prensa": uso * CICLO,
            }
    return amostras


def curva(inicio, fim, fase):
    fase = min(1, max(0, fase))
    return inicio + (fim - inicio) * fase**2 * (3 - 2 * fase)


def pose(tick, contato, polida):
    """Curso normalizado do êmbolo e do manípulo."""
    if not polida:
        return (1, 1) if tick == contato else (0, 0)
    if tick < contato - CURSO:
        recuo = curva(0, -0.08, (tick - (contato - CICLO)) / PREPARO)
        return recuo, recuo
    if tick <= contato:
        curso = curva(-0.08, 1, (tick - contato + CURSO) / CURSO)
        return curso, curso
    depois = tick - contato
    embolo = curva(1, 0, depois / CURSO)
    manipulo = curva(1, 1.10, depois / 4) if depois <= 4 else curva(1.10, 0, (depois - 4) / (RETORNO - 4))
    return embolo, manipulo


def timeline(confirmacao, polida, espigas=1, saida=0):
    eventos = {"input": 0}
    if polida:
        eventos["pendente"] = 0
    if espigas == 0 or saida == 64:
        eventos["rejeicao"] = confirmacao
        return eventos, (espigas, saida)
    contato = confirmacao + CICLO
    eventos.update(
        aceite=confirmacao, contato=contato, transformacao=contato,
        som=contato, vfx=contato, novo_ciclo=contato,
        repouso=contato + (RETORNO if polida else 1),
    )
    return eventos, (espigas - 1, saida + 1)


def comparar_movimento(confirmacao):
    perfis = {}
    for nome, polida in (("degrau", False), ("polida", True)):
        eventos, estoque = timeline(confirmacao, polida)
        contato = eventos["contato"]
        assert eventos["aceite"] == confirmacao
        assert all(eventos[fase] == contato for fase in ("transformacao", "som", "vfx", "novo_ciclo"))
        assert estoque == (0, 1)
        assert pose(confirmacao - 1, contato, polida) == (0, 0)
        assert pose(contato, contato, polida) == (1, 1)
        assert pose(eventos["repouso"], contato, polida) == (0, 0)
        amostras = {
            tick: tuple(round(posicao, 4) for posicao in pose(tick, contato, polida))
            for tick in range(confirmacao - 1, contato + RETORNO + 1)
        }
        saltos = [
            abs(amostras[tick + 1][0] - amostras[tick][0])
            for tick in range(contato - CURSO, contato)
        ]
        if polida:
            assert eventos["pendente"] == 0
            assert 0 < saltos[0] <= 0.10 and saltos[0] < max(saltos)
            assert amostras[contato + 4][1] > 1
        else:
            assert max(saltos) == 1
        rejeicoes = {}
        for caso, (espigas, saida) in {"sem_entrada": (0, 0), "saida_cheia": (1, 64)}.items():
            rejeicao, preservado = timeline(confirmacao, polida, espigas, saida)
            assert rejeicao["rejeicao"] == confirmacao and preservado == (espigas, saida)
            assert rejeicao.keys() <= {"input", "pendente", "rejeicao"}
            rejeicoes[caso] = {"eventos": rejeicao, "estoque": preservado}
        perfis[nome] = {
            "eventos": eventos, "maior_passo_avanco": round(max(saltos), 4),
            "poses": amostras, "rejeicoes": rejeicoes,
        }
    return perfis


def main():
    rng = Random(SEED)
    pedidos = ["comida", "liga"] + rng.choices(["comida", "liga"], k=USOS[-1] - 2)
    rendimento = economia(pedidos, destinos=False)
    destinos = economia(pedidos, destinos=True)
    for uso in USOS:
        a, b = rendimento[uso], destinos[uso]
        assert a["ticks_prensa"] == b["ticks_prensa"] == uso * CICLO
        assert a["espigas"] == b["espigas"] == USOS[-1] - uso
        assert a["porcoes"] == 2 * uso and a["encomendas"] == 0
        assert b["porcoes"] == pedidos[:uso].count("comida")
        assert b["encomendas"] == min(uso - b["porcoes"], COBRE // 2, FERRO)
        assert b["polpa"] == uso - b["porcoes"] - b["encomendas"]
        assert b["cobre"] == COBRE - 2 * b["encomendas"] and b["ferro"] == FERRO - b["encomendas"]
    assert destinos[10]["encomendas"] > 0 and destinos[30]["polpa"] > 0

    print(json.dumps({
        "seed": SEED, "pedidos": pedidos, "rendimento": rendimento,
        "destinos": destinos, "movimento": {atraso: comparar_movimento(atraso) for atraso in (0, 3)},
    }, indent=2))


if __name__ == "__main__":
    main()
