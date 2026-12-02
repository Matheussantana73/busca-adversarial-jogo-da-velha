"""Mede Minimax e Alfa-beta no modo Humano x Computador.

Para cada algoritmo e cada escolha de quem inicia, percorre todas as
sequências de jogadas possíveis do humano. Em cada jogada do computador
registra nós visitados, podas e tempo. Gera resultados.csv e os gráficos
de nós e de tempo.
"""
from __future__ import annotations

import csv
import platform
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA))

from jogo import (ALGORITMOS, NOMES, VAZIO, casas_vazias, decidir, outro,
                  terminal)


def percorrer(computador, algoritmo, jogadas, partidas):
    """Percorre todas as partidas possíveis contra o humano."""

    def rec(tabuleiro, vez, numero, soma_nos, soma_tempo):
        if terminal(tabuleiro):
            partidas.append({"algoritmo": algoritmo, "jogadas": numero,
                             "nos": soma_nos, "tempo_s": soma_tempo})
            return
        if vez == computador:
            decisao = decidir(tabuleiro, computador, algoritmo)
            numero += 1
            jogadas.append({
                "algoritmo": algoritmo,
                "inicia": "computador" if computador == "X" else "humano",
                "jogada": numero,
                "pecas": sum(c != VAZIO for c in tabuleiro),
                "nos": decisao.nos,
                "podas": decisao.podas,
                "tempo_s": decisao.tempo_s,
            })
            tabuleiro[decisao.jogada] = vez
            rec(tabuleiro, outro(vez), numero,
                soma_nos + decisao.nos, soma_tempo + decisao.tempo_s)
            tabuleiro[decisao.jogada] = VAZIO
        else:
            for casa in casas_vazias(tabuleiro):
                tabuleiro[casa] = vez
                rec(tabuleiro, outro(vez), numero, soma_nos, soma_tempo)
                tabuleiro[casa] = VAZIO

    rec([VAZIO] * 9, "X", 0, 0, 0.0)


def resumir(jogadas, partidas):
    resumo = {}
    for algoritmo in ALGORITMOS:
        for numero in range(1, 6):
            grupo = [j for j in jogadas
                     if j["algoritmo"] == algoritmo and j["jogada"] == numero]
            if not grupo:
                continue
            resumo[algoritmo, numero] = {
                "posicoes": len(grupo),
                "nos": statistics.mean(j["nos"] for j in grupo),
                "nos_max": max(j["nos"] for j in grupo),
                "podas": statistics.mean(j["podas"] for j in grupo),
                "tempo_s": statistics.mean(j["tempo_s"] for j in grupo),
            }

    totais = {}
    for algoritmo in ALGORITMOS:
        grupo = [p for p in partidas if p["algoritmo"] == algoritmo]
        totais[algoritmo] = {
            "partidas": len(grupo),
            "nos": statistics.mean(p["nos"] for p in grupo),
            "tempo_s": statistics.mean(p["tempo_s"] for p in grupo),
        }
    return resumo, totais


def grafico(resumo, totais, campo, rotulo, arquivo, fator=1.0, casas=0):
    numeros = sorted({n for _, n in resumo})
    fig, (esq, dir_) = plt.subplots(
        1, 2, figsize=(10, 5), gridspec_kw={"width_ratios": [2.2, 1]})
    largura = 0.38

    for i, algoritmo in enumerate(ALGORITMOS):
        valores = [resumo[algoritmo, n][campo] * fator for n in numeros]
        xs = [p + (i - 0.5) * largura for p in range(len(numeros))]
        barras = esq.bar(xs, valores, largura, label=NOMES[algoritmo])
        for barra, valor in zip(barras, valores):
            esq.annotate(f"{valor:.{casas}f}",
                         (barra.get_x() + barra.get_width() / 2,
                          barra.get_height()),
                         ha="center", va="bottom", fontsize=8, rotation=90)

    esq.set_yscale("log")
    esq.set_xticks(range(len(numeros)))
    esq.set_xticklabels([f"{n}ª jogada" for n in numeros])
    esq.set_ylabel(rotulo + " (escala log)", fontsize=11)
    esq.set_title(rotulo + " por jogada do computador (média)", fontsize=12)
    esq.legend(fontsize=10)
    esq.grid(axis="y", which="major", alpha=0.3)

    for i, algoritmo in enumerate(ALGORITMOS):
        valor = totais[algoritmo][campo] * fator
        barra = dir_.bar(i, valor, 0.5, label=NOMES[algoritmo])
        dir_.annotate(f"{valor:.{casas}f}",
                      (barra[0].get_x() + barra[0].get_width() / 2, valor),
                      ha="center", va="bottom", fontsize=10)

    dir_.set_yscale("log")
    dir_.set_xticks(range(len(ALGORITMOS)))
    dir_.set_xticklabels([NOMES[a] for a in ALGORITMOS])
    dir_.set_ylabel(rotulo + " (escala log)", fontsize=11)
    dir_.set_title("Total por partida (média)", fontsize=12)
    dir_.grid(axis="y", which="major", alpha=0.3)

    fig.tight_layout()
    fig.savefig(PASTA / arquivo, dpi=150)
    plt.close(fig)


def main():
    print(platform.python_version(), platform.system(), platform.machine())

    jogadas, partidas = [], []
    for algoritmo in ALGORITMOS:
        for computador in ("X", "O"):
            percorrer(computador, algoritmo, jogadas, partidas)

    resumo, totais = resumir(jogadas, partidas)

    print("\nJogada | posições | nós médios | nós máx | podas | ms")
    for (algoritmo, numero), r in resumo.items():
        print(f"{NOMES[algoritmo]:9} {numero}ª | {r['posicoes']:8} | "
              f"{r['nos']:10.0f} | {r['nos_max']:7} | {r['podas']:5.1f} | "
              f"{r['tempo_s'] * 1000:8.3f}")

    print("\nTotal por partida (média):")
    for algoritmo, t in totais.items():
        print(f"{NOMES[algoritmo]:9} partidas={t['partidas']:4} "
              f"nós={t['nos']:.0f} tempo={t['tempo_s'] * 1000:.3f} ms")

    with open(PASTA / "resultados.csv", "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=list(jogadas[0]))
        escritor.writeheader()
        escritor.writerows(jogadas)

    grafico(resumo, totais, "nos", "Nós visitados", "grafico_nos.png")
    grafico(resumo, totais, "tempo_s", "Tempo (ms)", "grafico_tempo.png",
            fator=1000, casas=3)


if __name__ == "__main__":
    main()
