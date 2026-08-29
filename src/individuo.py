from jogo import LARGURA_GRELHA, ALTURA_GRELHA

def calcular_posicao(cabeca: tuple, direcao_atual: str, direcao_relativa: str) -> tuple:
    x, y = cabeca
    if(direcao_atual == 'norte'):
        if(direcao_relativa == 'frente'):
            return (x, y-1)
        elif(direcao_relativa == 'esquerda'):
            return (x-1, y)
        elif(direcao_relativa == 'direita'):
            return (x+1, y)
        else:
            return cabeca
    elif(direcao_atual == 'oeste'):
        if(direcao_relativa == 'frente'):
            return (x-1, y)
        elif(direcao_relativa == 'esquerda'):
            return (x, y+1)
        elif(direcao_relativa == 'direita'):
            return (x, y-1)
        else:
            return cabeca   
    elif(direcao_atual == 'leste'):
        if(direcao_relativa == 'frente'):
            return (x+1, y)
        elif(direcao_relativa == 'esquerda'):
            return (x, y-1)
        elif(direcao_relativa == 'direita'):
            return (x, y+1)
        else:
            return cabeca
    elif(direcao_atual == 'sul'):
        if(direcao_relativa == 'frente'):
            return (x, y+1)
        elif(direcao_relativa == 'esquerda'):
            return (x+1, y)
        elif(direcao_relativa == 'direita'):
            return (x-1, y)
        else:
            return cabeca
    else:
        return cabeca

def eh_perigo(proxima_posicao: tuple, corpo: list) -> int:
    """
    Retorna 1 se houver perigo e 0 se não 
    """
    if(proxima_posicao in corpo): return 1
    if(proxima_posicao[0] < 0 or proxima_posicao[0] >= LARGURA_GRELHA): return 1
    if(proxima_posicao[1] < 0 or proxima_posicao[1] >= ALTURA_GRELHA): return 1 
    return 0

def calcular_distancia_manhattan(ponto1: tuple, ponto2: tuple) -> int:
    return abs(ponto1[0] - ponto2[0]) + abs(ponto1[1] - ponto2[1])

def calcular_sensores(estado_jogo: dict) -> tuple:
    cabeca = estado_jogo['cabeca'] # posicao (x, y)
    direcao = estado_jogo['direcao'] # "norte, sul, leste, oeste"
    corpo = estado_jogo['corpo'] # lista de posicoes
    maca = estado_jogo['maca'] # posicao (x, y) da maçã

    posicao_frente = calcular_posicao(cabeca, direcao, 'frente')
    posicao_direita = calcular_posicao(cabeca, direcao, 'direita')
    posicao_esquerda = calcular_posicao(cabeca, direcao, 'esquerda')

    perigo_frente = eh_perigo(posicao_frente, corpo)
    perigo_direita = eh_perigo(posicao_direita, corpo)
    perigo_esquerda = eh_perigo(posicao_esquerda, corpo)

    dir_norte = 1 if direcao == 'norte' else 0
    dir_sul = 1 if direcao == 'sul' else 0
    dir_leste = 1 if direcao == 'leste' else 0
    dir_oeste = 1 if direcao == 'oeste' else 0

    # Vetor de movimento associado à direção atual da cabeça da cobra
    vetores_movimento = {
        'norte': (0, -1),
        'sul': (0, 1),
        'leste': (1, 0),
        'oeste': (-1, 0)
    }
    movimento_x, movimento_y = vetores_movimento.get(direcao, (1, 0))
    
    # Distância no eixo X e Y entre a cabeça da cobra e a maçã
    distancia_x_ate_maca = maca[0] - cabeca[0]
    distancia_y_ate_maca = maca[1] - cabeca[1]

    # Projeções para verificar a orientação da maçã relativa à cobra (frente, atrás, esquerda, direita)
    projecao_frente = (distancia_x_ate_maca * movimento_x) + (distancia_y_ate_maca * movimento_y)
    projecao_lateral = (distancia_x_ate_maca * movimento_y) - (distancia_y_ate_maca * movimento_x)

    maca_frente = 1 if projecao_frente > 0 else 0
    maca_atras = 1 if projecao_frente < 0 else 0
    maca_esquerda = 1 if projecao_lateral > 0 else 0
    maca_direita = 1 if projecao_lateral < 0 else 0

    return (
        perigo_frente, perigo_direita, perigo_esquerda, 
        dir_norte, dir_sul, dir_leste, dir_oeste,
        maca_frente, maca_direita, maca_esquerda, maca_atras
    )

def calcular_fitness(passos: int, macas_comidas: int, passos_sem_comer: int, distancia_maca: float = 0.0) -> float:
    pontos_sobrevivencia = passos * 0.2
    pontos_comida = (macas_comidas**2) * 300
    penalidade = passos_sem_comer * 1.5

    progresso_direcional = distancia_maca * 2 

    fitness = pontos_sobrevivencia + pontos_comida - penalidade + progresso_direcional

    return max(fitness, 1)

def registrar_geracao(historico, fitness_scores):
    media = sum(fitness_scores) / len(fitness_scores)
    maximo = max(fitness_scores)

    historico['media'].append(media)
    historico['maximo'].append(maximo)

def salvar_grafico_aprendizado(historico: dict, caminho_arquivo: str = "grafico_aprendizado.png"):
    """
    Gera e salva um gráfico de linha mostrando a evolução do fitness médio e máximo ao longo das gerações.
    """
    import matplotlib.pyplot as plt

    if not historico or "media" not in historico or "maximo" not in historico or len(historico["media"]) == 0:
        print("Aviso: Histórico de aprendizado vazio. Gráfico não gerado.")
        return

    geracoes = range(1, len(historico["media"]) + 1)

    plt.figure(figsize=(10, 6))
    plt.plot(geracoes, historico["media"], label="Fitness Médio", color="#38bdf8", linewidth=2)
    plt.plot(geracoes, historico["maximo"], label="Fitness Máximo", color="#f43f5e", linewidth=2)

    plt.title("Evolução do Aprendizado (Neuroevolução - Cobrinha IA)", fontsize=14, fontweight="bold", pad=15)
    plt.xlabel("Geração", fontsize=12)
    plt.ylabel("Fitness", fontsize=12)
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.legend(fontsize=11)
    plt.tight_layout()

    plt.savefig(caminho_arquivo, dpi=300)
    plt.close()
    print(f"📈 Gráfico de aprendizado salvo em: {caminho_arquivo}")

plotar_evolucao = salvar_grafico_aprendizado


class Individuo:
    def __init__(self):
        self.rede = 0
        self.passos = 0
        self.macas_comidas = 0
        self.distancia_maca = 0  # Recompensa/penalidade acumulada por aproximação/afastamento da maçã
        self.ultimo_distancia_maca = None
        self.passos_sem_comer = 0
        self.fitness = 0
        self.vivo = 0

    def decidir_acao(self, estado_jogo: dict):
        sensores = calcular_sensores(estado_jogo)
        acao = self.rede.prever(sensores)
        
        # Distância de Manhattan atual entre a cabeça e a maçã
        distancia_maca_atual = calcular_distancia_manhattan(estado_jogo['cabeca'], estado_jogo['maca'])
        
        # Comparar com a distância do passo anterior para premiar (+1) ou penalizar (-1.5)
        if self.ultimo_distancia_maca is not None:
            if distancia_maca_atual < self.ultimo_distancia_maca:
                self.distancia_maca += 1.0   # Recompensa por se aproximar da maçã
            elif distancia_maca_atual > self.ultimo_distancia_maca:
                self.distancia_maca -= 1.5   # Penalidade leve por se afastar da maçã
                
        self.ultimo_distancia_maca = distancia_maca_atual
        
        return acao 

    def registrar_passo(self, comeu_maca: bool):
        self.passos += 1
        if comeu_maca:
            self.macas_comidas += 1
            self.passos_sem_comer = 0
            self.ultimo_distancia_maca = None  # Reseta a referência para a nova maçã gerada
        else:
            self.passos_sem_comer += 1
    
    def finalizar(self):
        self.fitness = calcular_fitness(self.passos, self.macas_comidas, self.passos_sem_comer, self.distancia_maca)
        return self.fitness




if __name__ == '__main__':
    # apenas para teste, desconsiderem
    estado_fake = {
        "cabeca": (5, 5),
        "direcao": 'norte',
        'corpo': [(5,5), (5, 6), (5, 7)],
        'maca': (8, 2)
    }
    sensores = calcular_sensores(estado_fake)
    print(sensores)

    print(calcular_fitness(passos=150, macas_comidas=3, passos_sem_comer=20))