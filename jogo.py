"""Jogo da Velha com Minimax e Poda Alfa-Beta.

A cada jogada do computador o programa registra quantos nós foram
visitados e quanto tempo a decisão levou. Modos de funcionamento:
Humano x Computador e Computador x Computador, com escolha de quem inicia.
"""
from __future__ import annotations

import argparse
import csv
import time
from dataclasses import dataclass
from pathlib import Path

LINHAS = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
          (0, 3, 6), (1, 4, 7), (2, 5, 8),
          (0, 4, 8), (2, 4, 6))
VAZIO = " "
ALGORITMOS = ("minimax", "alfabeta")
NOMES = {"minimax": "Minimax", "alfabeta": "Alfa-beta"}


def vencedor(tabuleiro):
    for a, b, c in LINHAS:
        if tabuleiro[a] != VAZIO and tabuleiro[a] == tabuleiro[b] == tabuleiro[c]:
            return tabuleiro[a]
    return None


def terminal(tabuleiro):
    return vencedor(tabuleiro) is not None or VAZIO not in tabuleiro


def utilidade(tabuleiro, simbolo):
    """+1 vitória, -1 derrota, 0 empate, do ponto de vista de `simbolo`."""
    v = vencedor(tabuleiro)
    if v is None:
        return 0
    return 1 if v == simbolo else -1


def outro(simbolo):
    return "O" if simbolo == "X" else "X"


def casas_vazias(tabuleiro):
    return [i for i, casa in enumerate(tabuleiro) if casa == VAZIO]


@dataclass
class Metricas:
    nos: int = 0
    podas: int = 0


@dataclass
class Decisao:
    jogada: int
    nos: int
    podas: int
    tempo_s: float


@dataclass
class Registro:
    partida: str
    algoritmo: str
    jogada: int
    pecas: int
    nos: int
    podas: int
    tempo_s: float


def _prefere(valor, profundidade, melhor_valor, melhor_profundidade, maximiza):
    """Compara dois resultados. Empate de valor: vitória mais rápida e derrota
    mais lenta, sem alterar os valores +1, -1 e 0 exigidos no enunciado."""
    if melhor_valor is None:
        return True
    if valor != melhor_valor:
        return valor > melhor_valor if maximiza else valor < melhor_valor
    if valor > 0:
        return profundidade < melhor_profundidade
    if valor < 0:
        return profundidade > melhor_profundidade
    return False


def minimax(tabuleiro, vez, eu, profundidade, metricas):
    """Retorna (valor, profundidade do nó terminal, jogada escolhida)."""
    metricas.nos += 1
    if terminal(tabuleiro):
        return utilidade(tabuleiro, eu), profundidade, None

    maximiza = vez == eu
    melhor_valor = melhor_profundidade = None
    melhor_jogada = None
    for casa in casas_vazias(tabuleiro):
        tabuleiro[casa] = vez
        valor, prof, _ = minimax(tabuleiro, outro(vez), eu, profundidade + 1, metricas)
        tabuleiro[casa] = VAZIO
        if _prefere(valor, prof, melhor_valor, melhor_profundidade, maximiza):
            melhor_valor, melhor_profundidade, melhor_jogada = valor, prof, casa
    return melhor_valor, melhor_profundidade, melhor_jogada


def alfabeta(tabuleiro, vez, eu, profundidade, alfa, beta, metricas):
    """Minimax com poda alfa-beta. Retorna (valor, profundidade, jogada)."""
    metricas.nos += 1
    if terminal(tabuleiro):
        return utilidade(tabuleiro, eu), profundidade, None

    maximiza = vez == eu
    melhor_valor = melhor_profundidade = None
    melhor_jogada = None
    for casa in casas_vazias(tabuleiro):
        tabuleiro[casa] = vez
        valor, prof, _ = alfabeta(tabuleiro, outro(vez), eu, profundidade + 1,
                                  alfa, beta, metricas)
        tabuleiro[casa] = VAZIO
        if _prefere(valor, prof, melhor_valor, melhor_profundidade, maximiza):
            melhor_valor, melhor_profundidade, melhor_jogada = valor, prof, casa
        if maximiza:
            alfa = max(alfa, melhor_valor)
        else:
            beta = min(beta, melhor_valor)
        if alfa >= beta:
            metricas.podas += 1
            break
    return melhor_valor, melhor_profundidade, melhor_jogada


def decidir(tabuleiro, simbolo, algoritmo):
    """Escolhe a jogada do computador e mede nós visitados e tempo."""
    metricas = Metricas()
    inicio = time.perf_counter()
    if algoritmo == "minimax":
        _, _, jogada = minimax(tabuleiro, simbolo, simbolo, 0, metricas)
    else:
        _, _, jogada = alfabeta(tabuleiro, simbolo, simbolo, 0, -1, 1, metricas)
    tempo_s = time.perf_counter() - inicio
    return Decisao(jogada, metricas.nos, metricas.podas, tempo_s)


def mostrar(tabuleiro):
    print()
    for linha in range(3):
        celulas = []
        for coluna in range(3):
            i = linha * 3 + coluna
            celulas.append(tabuleiro[i] if tabuleiro[i] != VAZIO else str(i + 1))
        print(" " + " | ".join(celulas))
        if linha < 2:
            print("---+---+---")
    print()


def ler(texto):
    try:
        return input(texto).strip()
    except EOFError:
        print("\nEntrada encerrada.")
        raise SystemExit(1)


def perguntar(texto, opcoes):
    """opcoes: dicionário resposta digitada -> valor devolvido."""
    while True:
        resposta = ler(texto).lower()
        if resposta in opcoes:
            return opcoes[resposta]
        print("Opção inválida.")


def ler_jogada(tabuleiro, simbolo):
    livres = {str(i + 1) for i in casas_vazias(tabuleiro)}
    while True:
        resposta = ler(f"Sua jogada ({simbolo}), casa 1-9: ")
        if resposta in livres:
            return int(resposta) - 1
        print("Casa ocupada ou inválida. Escolha uma casa vazia.")


def partida(nome, algoritmos, primeiro, registros):
    """algoritmos: símbolo -> algoritmo, apenas para quem é computador."""
    tabuleiro = [VAZIO] * 9
    vez = primeiro
    numero = 0
    while not terminal(tabuleiro):
        if vez in algoritmos:
            algoritmo = algoritmos[vez]
            decisao = decidir(tabuleiro, vez, algoritmo)
            numero += 1
            registros.append(Registro(nome, algoritmo, numero,
                                      sum(c != VAZIO for c in tabuleiro),
                                      decisao.nos, decisao.podas, decisao.tempo_s))
            print(f"Computador ({vez}, {NOMES[algoritmo]}) joga na casa "
                  f"{decisao.jogada + 1}: {decisao.nos} nós, "
                  f"{decisao.tempo_s * 1000:.3f} ms")
            jogada = decisao.jogada
        else:
            mostrar(tabuleiro)
            jogada = ler_jogada(tabuleiro, vez)
        tabuleiro[jogada] = vez
        vez = outro(vez)

    mostrar(tabuleiro)
    v = vencedor(tabuleiro)
    print(f"Vencedor: {v}" if v else "Empate.")
    return v


def salvar(registros, caminho):
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.writer(arquivo)
        escritor.writerow(["partida", "algoritmo", "jogada", "pecas",
                           "nos", "podas", "tempo_s"])
        for r in registros:
            escritor.writerow([r.partida, r.algoritmo, r.jogada, r.pecas,
                               r.nos, r.podas, f"{r.tempo_s:.9f}"])


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Jogo da Velha com Minimax e poda alfa-beta.")
    parser.add_argument("--modo", choices=("hxc", "cxc"),
                        help="hxc = Humano x Computador, cxc = Computador x Computador")
    parser.add_argument("--algoritmo", choices=ALGORITMOS,
                        help="algoritmo do computador no modo hxc")
    parser.add_argument("--inicia", choices=("humano", "computador"),
                        help="quem começa no modo hxc")
    parser.add_argument("--x", choices=ALGORITMOS, help="algoritmo de X no modo cxc")
    parser.add_argument("--o", choices=ALGORITMOS, help="algoritmo de O no modo cxc")
    parser.add_argument("--csv", type=Path, help="arquivo para salvar as métricas")
    args = parser.parse_args(argv)

    modo = args.modo or perguntar(
        "Modo: 1) Humano x Computador  2) Computador x Computador: ",
        {"1": "hxc", "2": "cxc"})

    if modo == "hxc":
        algoritmo = args.algoritmo or perguntar(
            "Algoritmo do computador: 1) Minimax  2) Alfa-beta: ",
            {"1": "minimax", "2": "alfabeta"})
        inicia = args.inicia or perguntar(
            "Quem inicia? 1) Humano  2) Computador: ",
            {"1": "humano", "2": "computador"})
        computador = "X" if inicia == "computador" else "O"
        algoritmos = {computador: algoritmo}
        nome = f"hxc_{algoritmo}_{inicia}"
    else:
        x = args.x or perguntar(
            "Algoritmo de X (inicia): 1) Minimax  2) Alfa-beta: ",
            {"1": "minimax", "2": "alfabeta"})
        o = args.o or perguntar(
            "Algoritmo de O: 1) Minimax  2) Alfa-beta: ",
            {"1": "minimax", "2": "alfabeta"})
        algoritmos = {"X": x, "O": o}
        nome = f"cxc_{x}_{o}"

    registros = []
    partida(nome, algoritmos, "X", registros)

    if registros:
        print(f"Total: {sum(r.nos for r in registros)} nós, "
              f"{sum(r.tempo_s for r in registros) * 1000:.3f} ms")
    if args.csv:
        salvar(registros, args.csv)
        print(f"Métricas salvas em {args.csv}")


if __name__ == "__main__":
    main()
