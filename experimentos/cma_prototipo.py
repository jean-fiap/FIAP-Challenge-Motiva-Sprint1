"""
Experimento da Sprint 1: cálculo do índice de saúde, classificação, prioridade
e tendência dos ativos simulados do CMA.

Não é o sistema final. Serve para conferir as fórmulas e as regras descritas
no README com os dados de dados/ativos_simulados.csv.

Execução (a partir da raiz do repositório): python3 experimentos/cma_prototipo.py
Usa apenas a biblioteca padrão do Python.
"""

import csv
import os

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ANO_REF, MES_REF = 2026, 12            # data de referência da simulação

# Pesos do índice de saúde (somam 1)
PESOS = {"D": 0.35, "A": 0.20, "F": 0.20, "M": 0.15, "V": 0.10}
# Limite de indisponibilidade contínua (horas), baseado na Tabela 1 do PER da
# BR-381 (ANTT). Formato: (trecho crítico, demais trechos).
LIMITE_INDISP = {"CFTV": (24, 72), "PMV": (48, 72), "SAT": (72, 72),
                 "SCA": (72, 72), "CALLBOX": (24, 24)}
NIVEIS = ["Monitorar", "Inspecionar", "Programar manutenção", "Priorizar atendimento"]


def carregar_ativos(caminho):
    """Lê o CSV e devolve um dicionário {id: registro} (busca direta por ID)."""
    ativos = {}
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            for campo in ("km", "criticidade", "vida_util_anos", "alarmes_baixo", "alarmes_medio",
                          "alarmes_alto", "falhas_90d", "dias_desde_preventiva",
                          "intervalo_preventiva", "horas_indisp_atual"):
                linha[campo] = int(linha[campo])
            linha["disp_30d"] = float(linha["disp_30d"])
            ativos[linha["id"]] = linha
    return ativos


def limitar(valor, minimo=0.0, maximo=1.0):
    return max(minimo, min(maximo, valor))


def componentes(a):
    """Calcula os cinco componentes do índice, cada um entre 0 (ruim) e 1 (bom)."""
    ano, mes = a["instalacao"].split("-")
    idade = (ANO_REF - int(ano)) + (MES_REF - int(mes)) / 12
    alarmes_pond = a["alarmes_baixo"] * 1 + a["alarmes_medio"] * 2 + a["alarmes_alto"] * 4
    atraso = a["dias_desde_preventiva"] / a["intervalo_preventiva"]
    return {
        "D": limitar((a["disp_30d"] - 90) / 10),          # disponibilidade
        "A": 1 - limitar(alarmes_pond / 20),              # alarmes ponderados
        "F": 1 - limitar(a["falhas_90d"] / 4),            # falhas corretivas
        "M": 1 - limitar(atraso - 1),                     # preventiva em dia
        "V": 1 - limitar(idade / a["vida_util_anos"]),    # vida útil restante
        "alarmes_pond": alarmes_pond, "idade": idade, "atraso": atraso,
    }


def indice_saude(a):
    """Índice de saúde de 0 a 100: soma ponderada dos componentes."""
    c = componentes(a)
    return 100 * sum(PESOS[k] * c[k] for k in PESOS)


def classificar(a, indice):
    """Classe de condição. Equipamento inoperante é sempre crítico."""
    if a["estado"] == "INOPERANTE":
        return "CRÍTICO"
    elif indice >= 80:
        return "NORMAL"
    elif indice >= 50:
        return "ATENÇÃO"
    else:
        return "CRÍTICO"


def prioridade(a, indice):
    """Pontuação de prioridade de 0 a 100: perda de saúde x criticidade."""
    return (100 - indice) * a["criticidade"] / 5


def acima_do_limite(a):
    critico, demais = LIMITE_INDISP[a["tipo"]]
    limite = critico if a["trecho_critico"] == "S" else demais
    return a["horas_indisp_atual"] > limite


def recomendar(a, indice, pontos, inclinacao=None):
    """Transforma a pontuação em ação e aplica as regras de exceção."""
    if pontos >= 50:
        nivel = 3
    elif pontos >= 25:
        nivel = 2
    elif pontos >= 10:
        nivel = 1
    else:
        nivel = 0
    motivos = []
    if a["estado"] == "INOPERANTE":
        minimo = 3 if a["criticidade"] >= 4 else 2
        if nivel < minimo:
            nivel = minimo
        motivos.append("equipamento inoperante")
    if acima_do_limite(a):
        nivel = 3
        motivos.append("indisponibilidade acima do limite de referência")
    if inclinacao is not None and inclinacao <= -1.5 and nivel < 3:
        nivel = nivel + 1
        motivos.append("tendência de queda do índice")
    return NIVEIS[nivel], motivos


def regressao_linear(xs, ys):
    """Reta y = a*x + b por mínimos quadrados."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    sxx = sum((xs[i] - mx) ** 2 for i in range(n))
    a = sxy / sxx
    return a, my - a * mx


def carregar_historico(caminho):
    """Devolve {id: ([semanas], [índices])} com o histórico semanal do índice."""
    historico = {}
    if not os.path.exists(caminho):
        return historico
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            semanas, valores = historico.setdefault(linha["id"], ([], []))
            semanas.append(int(linha["semana"]))
            valores.append(float(linha["indice"]))
    return historico


def ordenar_por_prioridade(linhas):
    """Ordenação por inserção, da maior para a menor pontuação."""
    itens = linhas[:]
    for i in range(1, len(itens)):
        atual = itens[i]
        j = i - 1
        while j >= 0 and itens[j]["pontos"] < atual["pontos"]:
            itens[j + 1] = itens[j]
            j -= 1
        itens[j + 1] = atual
    return itens


def avaliar_todos():
    ativos = carregar_ativos(os.path.join(RAIZ, "dados", "ativos_simulados.csv"))
    historico = carregar_historico(os.path.join(RAIZ, "dados", "historico_is_semanal.csv"))
    resultados = []
    for id_ativo, a in ativos.items():
        indice = indice_saude(a)
        inclinacao = None
        if id_ativo in historico:
            inclinacao, _ = regressao_linear(historico[id_ativo][0], historico[id_ativo][1])
        pontos = prioridade(a, indice)
        acao, motivos = recomendar(a, indice, pontos, inclinacao)
        resultados.append({"id": id_ativo, "ativo": a, "indice": indice,
                           "classe": classificar(a, indice), "pontos": pontos,
                           "acao": acao, "motivos": motivos, "inclinacao": inclinacao})
    return ordenar_por_prioridade(resultados)


def main():
    print("CMA | fila de prioridade de manutenção (dados simulados)\n")
    print(f"{'Ativo':<9} {'km':>4} {'Crit.':>5} {'Índice':>7} {'Classe':<8} {'Prior.':>6}  Ação recomendada")
    for r in avaliar_todos():
        a = r["ativo"]
        extra = f"  ({'; '.join(r['motivos'])})" if r["motivos"] else ""
        print(f"{r['id']:<9} {a['km']:>4} {a['criticidade']:>5} {r['indice']:>7.1f} {r['classe']:<8} "
              f"{r['pontos']:>6.1f}  {r['acao']}{extra}")


if __name__ == "__main__":
    main()
