# NeuroEvolution Snake

Jogo da cobrinha em Python com uma IA treinada por neuroevolucao: uma rede neural simples toma decisoes em tempo real, enquanto um algoritmo genetico evolui populacoes de cobras ate encontrar agentes melhores.

O projeto combina game loop com Pygame, simulacao headless para treinamento rapido, sensores de ambiente, funcao de fitness, selecao, crossover, mutacao e visualizacoes do aprendizado.

## Destaques

- Motor do Snake separado da interface grafica.
- Rede neural MLP com 11 entradas, camada oculta e 3 saidas de decisao.
- Algoritmo genetico com selecao por torneio, crossover, mutacao e elitismo.
- Modo manual para jogar e validar a mecanica.
- Modo de treinamento em lote para evoluir a IA.
- Visualizacao da melhor cobra treinada.
- Graficos para acompanhar fitness e conexoes da rede neural.

## Stack

- Python
- Pygame
- NumPy
- Matplotlib

## Estrutura

```text
.
├── src/
│   ├── main.py              # Jogo manual com Pygame
│   ├── treinamento.py       # Treinamento e visualizacao da IA
│   ├── jogo.py              # Regras puras do Snake
│   ├── visualizacao.py      # Renderizacao do jogo
│   ├── individuo.py         # Agente, sensores e fitness
│   ├── rede_neural.py       # Rede neural MLP
│   └── genetico.py          # Operadores geneticos
├── scripts/
│   └── desenhar_rede.py     # Gera imagem das conexoes neurais
├── docs/                    # Documentacao tecnica e planejamento
├── melhor_cobra.npy         # Pesos da melhor cobra treinada
├── requirements.txt
└── README.md
```

## Como Rodar

Crie um ambiente virtual e instale as dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No Windows:

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Jogar Manualmente

```bash
python src/main.py
```

Controles:

- Setas ou `W`, `A`, `S`, `D`: mover
- `Space` ou `P`: pausar
- `R`: reiniciar apos fim de jogo

### Treinar a IA

```bash
python src/treinamento.py --treinar
```

O treinamento avalia uma populacao de individuos, seleciona os melhores, aplica crossover e mutacao, e salva os pesos do melhor agente em `melhor_cobra.npy`.

### Assistir a Melhor Cobra

```bash
python src/treinamento.py --ver
```

Esse modo carrega `melhor_cobra.npy` e mostra a IA jogando em tempo real.

### Acompanhar Evolucao Visualmente

```bash
python src/treinamento.py --evolucao
```

Durante a visualizacao:

- `N`: pula para a proxima geracao
- `Space` ou `P`: pausa
- `ESC`: cancela

Tambem e possivel ajustar o FPS:

```bash
python src/treinamento.py --evolucao --fps 35
```

### Gerar Visualizacao da Rede

```bash
python scripts/desenhar_rede.py
```

O script gera `rede_neural_conexoes.png`, uma representacao visual dos pesos da rede neural.

## Como a IA Funciona

Cada individuo da populacao representa uma cobra controlada por uma rede neural. A entrada da rede e composta por sensores simples do ambiente, incluindo perigos proximos, direcao atual e posicao relativa da maca.

A rede retorna uma das tres acoes possiveis:

- seguir em frente
- virar a esquerda
- virar a direita

Depois de cada partida, a cobra recebe uma pontuacao de fitness baseada em sobrevivencia, quantidade de macas comidas e penalizacao por ficar muito tempo sem evoluir no jogo. As melhores cobras sao preservadas e combinadas para formar a proxima geracao.

## Resultados Gerados

Durante o uso do projeto, alguns arquivos podem ser gerados na raiz:

- `melhor_cobra.npy`: pesos do melhor agente encontrado.
- `grafico_aprendizado.png`: evolucao do fitness por geracao.
- `rede_neural_conexoes.png`: visualizacao das conexoes da rede.

## Documentacao Extra

Materiais de apoio, explicacoes e planejamento estao em `docs/`:

- `DOCUMENTACAO_COMPLETA_IA.md`
- `EXPLICACAO_SENSORES_MACA.md`
- `GUIA_PROJETO_COBRINHA_IA.md`
- `DELEGACAO_EQUIPE_IA.md`
- `PLANO_INDIVIDUAL_ADIEL.md`

## Autores

- Adiel Emilson
- Carlos Adauto
- Ricardo Pistori
- Guilherme Rocha

## Portfolio

Este projeto demonstra uma aplicacao pratica de inteligencia artificial evolutiva em um ambiente interativo. A implementacao valoriza separacao de responsabilidades, simulacao eficiente para treinamento, visualizacao grafica e experimentacao com algoritmos geneticos aplicados a jogos.
