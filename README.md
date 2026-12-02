# Jogo da Velha com Minimax e Poda Alfa-Beta

O projeto implementa um software jogador de jogo da velha em Python, com os
algoritmos Minimax e Minimax com poda alfa-beta. A cada jogada do computador
o programa registra quantos nós foram visitados, quantas podas ocorreram e
quanto tempo a decisão levou.

## Requisitos

- Python 3.10 ou superior (testado com 3.12).
- `matplotlib`, apenas para refazer os gráficos da medição.

## Jogar

Na pasta `Busca Adversarial`:

```bash
python3 jogo.py
```

Sem argumentos, o programa pergunta o modo, o algoritmo e quem inicia. Também
é possível começar direto:

```bash
python3 jogo.py --modo hxc --algoritmo minimax --inicia humano
python3 jogo.py --modo hxc --algoritmo alfabeta --inicia computador
python3 jogo.py --modo cxc --x minimax --o alfabeta
```

- `--modo hxc`: Humano x Computador; `--algoritmo` escolhe `minimax` ou
  `alfabeta` e `--inicia` escolhe `humano` ou `computador`.
- `--modo cxc`: Computador x Computador; `--x` e `--o` escolhem o algoritmo
  de cada lado. `X` sempre começa.
- `--csv arquivo.csv`: grava as métricas de cada jogada do computador.

No modo Humano x Computador o humano digita o número da casa (1 a 9) e o
programa recusa casa ocupada.

## Refazer a medição e os gráficos

```bash
python3 medir.py
```

O script percorre todas as partidas possíveis do modo Humano x Computador,
nas duas escolhas de quem inicia, e grava `resultados.csv`,
`grafico_nos.png` e `grafico_tempo.png`.

## Uso de IA

O script de medição (`medir.py`), a geração do CSV e dos gráficos e este
README foram desenvolvidos com o auxílio de ferramentas de inteligência
artificial.
