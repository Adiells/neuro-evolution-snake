import genetico
from individuo import Individuo
from rede_neural import RedeNeural

def evoluir_populacao(populacao, fitness_scores, tamanho_elite=5, taxa_mutacao=0.1):
    """
    Função principal que avança uma geração inteira.
    
    Recebe:
    - populacao: Lista de instâncias de Individuo.
    - fitness_scores: Lista de floats com o fitness correspondente.
    
    Retorna:
    - nova_populacao: Nova lista de instâncias de Individuo prontas para jogar.
    """
    tamanho_populacao = len(populacao)
    nova_populacao = []
    
    # 1. Elitismo: Pegamos os melhores indivíduos
    elites = genetico.elitismo(populacao, fitness_scores, n=tamanho_elite)
    
    for elite in elites:
        # Clonagem obrigatória: 
        # O novo indivíduo nasce zerado (0 maçãs, 0 passos), mas herda o cérebro intacto da elite.
        clone_elite = Individuo()
        clone_elite.rede = RedeNeural()
        clone_elite.rede.definir_pesos(elite.rede.obter_pesos())
        
        nova_populacao.append(clone_elite)
    
    # 2. Preencher o restante da população (Reprodução)
    vagas_restantes = tamanho_populacao - tamanho_elite
    
    for _ in range(vagas_restantes):
        # A. Seleção
        pai = genetico.selecao_torneio(populacao, fitness_scores)
        mae = genetico.selecao_torneio(populacao, fitness_scores)
        
        # B. Extração: Acessar a classe RedeNeural DENTRO do Individuo
        pesos_pai = pai.rede.obter_pesos() 
        pesos_mae = mae.rede.obter_pesos()
        
        # C. Crossover
        pesos_filho = genetico.crossover(pesos_pai, pesos_mae)
        
        # D. Mutação
        pesos_filho_mutados = genetico.mutacao(pesos_filho, taxa=taxa_mutacao)
        
        # E. Injeção Genética: Criar novo Individuo, inicializar a rede e injetar os pesos
        novo_individuo = Individuo()
        novo_individuo.rede = RedeNeural()
        novo_individuo.rede.definir_pesos(pesos_filho_mutados)
        
        nova_populacao.append(novo_individuo)
        
    return nova_populacao