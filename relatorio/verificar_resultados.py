#!/usr/bin/env python3
"""Auditoria de consistência dos resultados do projeto, a partir dos CSVs."""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictReader
from math import exp, isclose, log, log10, sqrt
from pathlib import Path

from scipy.stats import chi2_contingency, norm

PASTA_PADRAO = Path(__file__).resolve().parents[1] / "resultados_av3"

def medidas(linhas):
    return {linha[""]: float(linha["valor"]) for linha in linhas}

def somar(linhas, coluna):
    return sum(int(linha[coluna]) for linha in linhas)

def checar_aprox(esperado, obtido, campo="valor"):
    assert isclose(float(esperado), float(obtido), rel_tol=1e-9, abs_tol=1e-9), (
        f"{campo}: esperado {esperado}; obtido {obtido}"
    )

def validar_teste(contagens, estatisticas):
    a, b, c, d = contagens
    or_bruta = a * d / (b * c)
    erro = sqrt(sum(1 / contagem for contagem in contagens))
    quantil = norm.ppf(.975)
    qui2, _, gl, frequencias = chi2_contingency([[a, b], [c, d]], correction=False)
    verificados = {
        "n": sum(contagens),
        "OR": or_bruta,
        "IC95 inferior": exp(log(or_bruta) - quantil * erro),
        "IC95 superior": exp(log(or_bruta) + quantil * erro),
        "qui2": qui2,
        "gl": gl,
        "log10(p)": log10(2) + norm.logsf(sqrt(qui2)) / log(10),
        "Menor esperado": frequencias.min(),
        "Expostos C34 (%)": 100 * a / (a + b),
        "Expostos outros (%)": 100 * c / (c + d),
    }
    for campo, valor in verificados.items():
        checar_aprox(valor, estatisticas[campo], campo)

def reconstituir_contagens(cenario):
    """Recupera o 2×2 pelas margens e proporções salvas no CSV."""
    n = int(float(cenario["n"]))
    p_c34 = float(cenario["Expostos C34 (%)"]) / 100
    p_outros = float(cenario["Expostos outros (%)"]) / 100
    menor = float(cenario["Menor esperado"])
    for linha_menor in range(2):
        p_menor, p_maior = (p_c34, p_outros) if linha_menor == 0 else (p_outros, p_c34)
        for coluna_menor in range(2):
            # m = N_menor × p_global da coluna; substitua p_global na equação quadrática.
            q_menor, q_maior = (p_menor, p_maior) if coluna_menor == 0 else (1 - p_menor, 1 - p_maior)
            discriminante = q_maior ** 2 + 4 * (q_menor - q_maior) * menor / n
            if discriminante < 0:
                continue
            n_menor = round(2 * menor / (q_maior + sqrt(discriminante)))
            if not 0 < n_menor <= n / 2:
                continue
            n_c34 = n_menor if linha_menor == 0 else n - n_menor
            n_outros = n - n_c34
            a, c = round(n_c34 * p_c34), round(n_outros * p_outros)
            proporcao_coluna = (a + c) / n
            if not isclose(n_menor * min(proporcao_coluna, 1 - proporcao_coluna), menor, rel_tol=1e-9):
                continue
            if isclose(a / n_c34, p_c34, rel_tol=1e-9) and isclose(c / n_outros, p_outros, rel_tol=1e-9):
                return [a, n_c34 - a, c, n_outros - c]
    raise AssertionError(f"Não foi possível reconstituir a tabela do cenário {cenario['']!r}.")


def validar(pasta):
    def ler(arquivo):
        with (pasta / f"{arquivo}.csv").open(newline="", encoding="utf-8-sig") as entrada:
            return list(DictReader(entrada))

    qualidade = {linha["grupo"]: linha for linha in ler("qualidade")}
    historico = {linha["grupo"]: linha for linha in ler("historico")}
    comparacao = {linha["grupo"]: linha for linha in ler("comparacao")}
    fluxo = {linha[""]: int(linha["Registros"]) for linha in ler("fluxo")}
    auditoria = {int(linha["ano"]): linha for linha in ler("auditoria_anual")}
    pulmao = "Pulmão (C34)"
    outros = "Outros tipos de câncer"
    grupos = [pulmao, outros]
    assert sorted(auditoria) == [ano for ano in range(2000, 2025) if ano != 2022]
    assert set(qualidade) == set(historico) == set(comparacao) == set(grupos)

    for grupo in grupos:
        historicos = historico[grupo].copy()
        del historicos["grupo"]
        exposicao = int(historicos["Ex-fumante"]) + int(historicos["Fumante"])
        sem_exposicao = int(historicos["Nunca fumou / uso esporádico"])
        confronto = comparacao[grupo]
        quantidades = qualidade[grupo]
        assert int(quantidades["n"]) == sum(map(int, historicos.values()))
        assert int(quantidades["conhecido"]) == int(confronto["Total"]) == exposicao + sem_exposicao
        assert int(quantidades["indeterminado"]) == int(quantidades["n"]) - int(quantidades["conhecido"])
        assert int(confronto["Exposto"]) == exposicao
        assert int(confronto["Sem uso habitual"]) == sem_exposicao
        checar_aprox(confronto["Expostos (%)"], 100 * exposicao / (exposicao + sem_exposicao))
        checar_aprox(quantidades["% indeterminado"], 100 * int(quantidades["indeterminado"]) / int(quantidades["n"]))

    assert somar(auditoria.values(), "registros") == fluxo["Registros originais"]
    assert somar(auditoria.values(), "nao_malignos") == fluxo["Excluídos por comportamento/morfologia"]
    assert somar(auditoria.values(), "local_origem_excluido") == fluxo["Excluídos por local de origem inválido ou indefinido"]
    assert somar(auditoria.values(), "elegiveis") == somar(qualidade.values(), "n")
    assert somar(auditoria.values(), "c34") == int(qualidade[pulmao]["n"])
    assert somar(auditoria.values(), "tabaco_indeterminado") == somar(qualidade.values(), "indeterminado")
    assert somar(qualidade.values(), "conhecido") == somar(comparacao.values(), "Total")
    assert fluxo["Registros originais"] - fluxo["Excluídos por comportamento/morfologia"] - fluxo["Excluídos por local de origem inválido ou indefinido"] == somar(qualidade.values(), "n")

    for dimensao in ("ano", "uf", "sexo", "faixa"):
        linhas = ler(f"completude_{dimensao}")
        por_grupo = defaultdict(list)
        for linha in linhas:
            assert int(linha["n"]) == int(linha["conhecido"]) + int(linha["indeterminado"])
            checar_aprox(linha["% indeterminado"], 100 * int(linha["indeterminado"]) / int(linha["n"]))
            por_grupo[linha["grupo"]].append(linha)
        for grupo, subconjunto in por_grupo.items():
            for coluna in ("n", "conhecido", "indeterminado"):
                assert somar(subconjunto, coluna) == int(qualidade[grupo][coluna])

    anos_grupos = defaultdict(list)
    for linha in ler("completude_ano"):
        anos_grupos[int(linha["ano"])].append(linha)
    assert anos_grupos.keys() == auditoria.keys()
    for ano, linhas in anos_grupos.items():
        assert somar(linhas, "n") == int(auditoria[ano]["elegiveis"])
        assert somar(linhas, "indeterminado") == int(auditoria[ano]["tabaco_indeterminado"])
        c34 = [linha for linha in linhas if linha["grupo"] == pulmao]
        assert len(c34) == 1 and int(c34[0]["n"]) == int(auditoria[ano]["c34"])

    for estratificacao in ("idade", "sexo"):
        linhas = ler(f"por_{estratificacao}")
        dimensao = "faixa" if estratificacao == "idade" else "sexo"
        por_estrato = {(linha[dimensao], linha["grupo"]): linha for linha in ler(f"completude_{dimensao}")}
        for linha in linhas:
            n = int(linha["n"])
            assert n == int(por_estrato[(linha["estrato"], linha["grupo"])]["conhecido"])
            checar_aprox(linha["% expostos"], 100 * int(linha["expostos"]) / n)

    principal = medidas(ler("teste_principal"))
    contagens = [int(comparacao[grupo][coluna]) for grupo in grupos for coluna in ("Exposto", "Sem uso habitual")]
    validar_teste(contagens, principal)

    cenarios = ler("sensibilidade")
    for cenario in cenarios:
        validar_teste(reconstituir_contagens(cenario), cenario)

    ajuste = medidas(ler("ajuste_mh"))
    estratos = ler("estratos")
    assert len(estratos) == 12
    assert somar(estratos, "n") == ajuste["N ajuste"]
    ors_estratos = [float(linha["OR estrato"]) for linha in estratos]
    assert min(ors_estratos) - 1e-9 <= ajuste["OR MH"] <= max(ors_estratos) + 1e-9
    checar_aprox(ajuste["OR bruta no subconjunto"], cenarios[-1]["OR"])
    assert 0 < float(cenarios[1]["n"]) <= principal["n"]
    assert 0 < float(cenarios[2]["n"]) <= principal["n"]
    assert 0 < float(cenarios[3]["n"]) <= principal["n"]

    def limites(grupo):
        expostos = int(comparacao[grupo]["Exposto"])
        indeterminados = int(qualidade[grupo]["indeterminado"])
        n = int(qualidade[grupo]["n"])
        return 100 * expostos / n, 100 * (expostos + indeterminados) / n

    lim_c34 = limites(pulmao)
    lim_outros = limites(outros)
    dif = lim_c34[0] - lim_outros[1], lim_c34[1] - lim_outros[0]
    limites_exportados = {linha["medida"]: linha for linha in ler("limites_historico")}
    for medida, intervalo, unidade in (
        (pulmao, lim_c34, "%"),
        (outros, lim_outros, "%"),
        ("Diferença (C34 − outros)", dif, "p.p."),
    ):
        linha = limites_exportados[medida]
        assert linha["unidade"] == unidade
        checar_aprox(intervalo[0], linha["limite_inferior"], f"{medida}: limite inferior")
        checar_aprox(intervalo[1], linha["limite_superior"], f"{medida}: limite superior")
    tem_tabelas_conjuntas = all(campo in estratos[0] for campo in ("a", "b", "c", "d"))
    if tem_tabelas_conjuntas:
        numerador_mh = denominador_mh = 0
        for estrato in estratos:
            a, b, c, d = (int(estrato[campo]) for campo in ("a", "b", "c", "d"))
            n_estrato = int(estrato["n"])
            assert a + b + c + d == n_estrato
            if b * c:
                checar_aprox(a * d / (b * c), estrato["OR estrato"], "OR estratificada")
            numerador_mh += a * d / n_estrato
            denominador_mh += b * c / n_estrato
        checar_aprox(numerador_mh / denominador_mh, ajuste["OR MH"], "OR ajustada")
    print("Tabelas conciliadas: fluxo, 24 partições, 4 tabelas de completude, estratos marginais e 5 cenários 2×2.")
    if tem_tabelas_conjuntas:
        print("Mantel–Haenszel: OR ajustada recalculada a partir das 12 tabelas conjuntas.")
    else:
        print(
            "Mantel–Haenszel: total de estratos, OR bruta de referência e faixa das OR verificadas. "
            "Recalcular a OR ajustada depende das 12 tabelas conjuntas."
        )
    print(
        f"Limites entre elegíveis: C34 {lim_c34[0]:.2f}–{lim_c34[1]:.2f}%; "
        f"demais {lim_outros[0]:.2f}–{lim_outros[1]:.2f}%; diferença {dif[0]:.2f} a {dif[1]:.2f} p.p."
    )


if __name__ == "__main__":
    parser = ArgumentParser(description="Confere a consistência das tabelas exportadas no projeto AV3.")
    parser.add_argument("pasta", nargs="?", default=PASTA_PADRAO, type=Path)
    validar(parser.parse_args().pasta)
