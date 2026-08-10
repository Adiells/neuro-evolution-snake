# 🐍🧠 NeuroEvolution Snake (Cobrinha IA)

Este projeto implementa o clássico jogo da cobrinha (Snake) com uma arquitetura de engenharia de software desacoplada, projetada especificamente para suportar o treinamento de inteligência artificial através de **Neuroevolução** (Rede Neural Artificial + Algoritmo Genético).

---

## 📌 Estado Atual do Projeto

O projeto encontra-se na fase de **Core Engine, Interface Visual e Integração com IA**. Toda a física do jogo, regras, renderização e controle de loop manual estão prontos e testados. Os mecanismos básicos para avaliação da Inteligência Artificial (sensores e fitness) também já foram implementados.

### Módulos Implementados

1. **[jogo.py](jogo.py)**: Lógica pura do jogo.
   - Controla o corpo da cobra, spawn de maçãs, contagem de passos e colisão física (paredes e corpo).
   - **Independência de Interface**: Não utiliza nenhuma biblioteca gráfica, permitindo rodar em modo *headless* (sem tela) para treinamento em alta velocidade (lote).
   - **Rastreamento de Métricas**: Já computa as variáveis cruciais para a função de aptidão (*fitness*):
     - `score`: Número de maçãs comidas.
     - `passos`: Tempo total de sobrevivência.
     - `passos_sem_comer`: Contador de inatividade para penalizar e evitar loops infinitos.

2. **[visualizacao.py](visualizacao.py)**: Engine de renderização com Pygame.
   - Visual moderno em *Slate Dark Mode* e gradientes de cor ao longo do corpo da cobra.
   - Detalhes visuais (olhos dinâmicos na cabeça da cobra que se orientam de acordo com a direção).
   - **Resiliência a Dependências**: Suporta fallback automático e logs em terminal caso o sistema operacional não tenha suporte à renderização de fontes TTF do Pygame.

3. **[main.py](main.py)**: Orquestrador do loop de jogo (10 FPS) e manipulador de eventos de entrada física (teclado).
   - Suporte a comandos manuais (W, A, S, D ou setas direcionais).
   - Atalhos rápidos de pausa (`Space` ou `P`) e reinicialização (`R` após fim de jogo).

4. **[individuo.py](individuo.py)**: Camada de Abstração do Agente (IA).
   - Implementa a classe `Individuo` que representará cada cobra no Algoritmo Genético.
   - **Sensores Computados**: Converte o estado absoluto de `jogo.py` em uma visão relativa de 11 variáveis binárias (perigos imediatos e direção da maçã).
   - **Cálculo de Fitness**: Aplica a fórmula matemática que recompensa a coleta de maçãs (com peso quadrático) e tempo de vida, penalizando a cobra por andar em círculos (inatividade).
   - **Gráfico de Evolução**: Implementa a função `salvar_grafico_aprendizado(historico)` que gera e salva o gráfico (`grafico_aprendizado.png`) comparando o Fitness Médio e Máximo por geração.

5. **[rede_neural.py](rede_neural.py)**: Rede Neural Artificial (Multilayer Perceptron - MLP).
   - Implementa a estrutura da rede neural com 11 entradas (sensores), uma camada oculta de 10 neurônios e 3 saídas (ações relativas da cobra).
   - **Ativação e Predição**: Utiliza a função ReLU na camada oculta para introduzir não-linearidade e realiza o *forward pass* para predizer a direção.
   - **Manipulação de Pesos**: Possui funções para extrair e definir pesos como um vetor 1D do NumPy (140 coeficientes no total), essencial para a otimização via Algoritmo Genético (Neuroevolução).
   - **Análise Visual**: Permite salvar gráficos de heatmap dos pesos atuais (`pesos_heatmap.png`) para facilitar o diagnóstico do aprendizado.

6. **[genetico.py](genetico.py)**: Operadores do Algoritmo Genético.
   - Implementa Seleção por Torneio, Crossover, Mutação uniforme e Elitismo para evolução das populações.

7. **[treinamento.py](treinamento.py)**: Orquestrador do ciclo evolutivo e treinamento da IA.
   - Gerencia a população ao longo das gerações, executando o loop de avaliação, seleção, crossover, mutação e elitismo.

8. **[desenhar_rede.py](desenhar_rede.py)**: Utilitário de Visualização da Rede Neural.
   - Plota a arquitetura da rede neural em formato de grafo de conexões, lendo os pesos do modelo (`melhor_cobra.npy`) para representar visualmente a força de cada sinapse (vermelho para positivo/estímulo e azul para negativo/inibição).

---

## 🧠 Preparado para Neuroevolução

A arquitetura do motor de jogo foi desenhada sob medida para plugar a IA nos próximos passos:
* **Entradas (Sensores)**: Totalmente funcionais através do `individuo.py`.
* **Processamento (Rede Neural)**: Estrutura MLP definida em [rede_neural.py](rede_neural.py) pronta para o forward pass.
* **Saídas (Decisões Relativas)**: O método `passo()` de [jogo.py](jogo.py#L37) aceita ações de rotação relativa de 90° (`0 = seguir em frente`, `1 = virar esquerda`, `2 = virar direita`), mapeando exatamente as 3 saídas da Rede Neural conectada na classe `Individuo`.

---

## 🚀 Como Executar

### 1. Pré-requisitos e Instalação

Certifique-se de ter o **Python 3.8+** instalado em sua máquina.

1. **(Opcional) Criar e ativar um ambiente virtual**:
   - **Linux/macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - **Windows**:
     ```cmd
     python -m venv .venv
     .venv\Scripts\activate
     ```

2. **Instalar as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

---

### 2. Formas de Execução

#### 🎮 Modo Manual (Jogar com o Teclado)
Para jogar manualmente e testar a física, movimentação e interface gráfica:

```bash
python main.py
```

##### Controles do Jogo:
* **Mover a cobra**: Setas direcionais (`↑`, `↓`, `←`, `→`) ou teclas `W`, `A`, `S`, `D`
* **Pausar / Continuar**: Barra de Espaço (`Space`) ou tecla `P`
* **Reiniciar**: Tecla `R` (quando a tela exibir "FIM DE JOGO")

---

#### 🧬 Modo Treinamento Rápido da IA
Para executar o ciclo de evolução genética em alta velocidade no terminal:

```bash
python treinamento.py --treinar
```

---

#### 🎬 Modo Evolução com Visualização ao Vivo (Geração por Geração)
Para acompanhar visualmente a evolução da IA a cada geração:

```bash
python treinamento.py --evolucao
```

* **Como funciona**:
  1. Avalia a população da geração atual em segundo plano.
  2. Apresenta a **animação em tempo real da melhor cobra** daquela geração específica.
  3. Ao morrer, exibe um breve aviso de transição (`Geração X Finalizada`) e aplica o **Algoritmo Genético** (Seleção, Crossover, Mutação e Elitismo) para evoluir a população para a **Geração X+1**.
  4. Repete o ciclo permitindo assistir a evolução completa do aprendizado da cobrinha!
* **Controles na janela durante a animação**:
  * `N`: Pula a animação da geração atual e vai direto para a próxima geração.
  * `Espaço` / `P`: Pausa / Retoma a reprodução.
  * `ESC`: Cancela o treinamento.
  * Você também pode ajustar a velocidade com `--fps 30` (ex: `python treinamento.py --evolucao --fps 35`).

---

#### 👁️ Modo Visualizar a Melhor Cobra Treinada
Após realizar o treinamento e gerar o arquivo `melhor_cobra.npy`, execute:

```bash
python treinamento.py --ver
```

* **O que acontece**: Abre a interface gráfica com a **melhor cobra histórica** jogando em tempo real (20 FPS).

---

#### 🎨 Modo Visualizar Conexões Neurais
Para renderizar e salvar o grafo visual detalhado das conexões e pesos sinápticos do seu melhor modelo treinado:

```bash
python desenhar_rede.py
```
* **Resultado**: Salva o arquivo `rede_neural_conexoes.png` na raiz do projeto com o diagrama explicativo dos pesos.

---

## 👥 Participantes do Projeto

* **Adiel Emilson**
* **Carlos Adauto**
* **Ricardo Pistori**
* **Guilherme Rocha**
