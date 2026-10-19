import random
import numpy as np

def selecao_torneio(populacao, fitness_scores, tamanho_torneio=5):
    
    indices_sorteados = random.sample(range(len(populacao)), tamanho_torneio)
    
    melhor_indice = indices_sorteados[0]
    maior_fitness = fitness_scores[melhor_indice]
    
    for idx in indices_sorteados[1:]:
        if fitness_scores[idx] > maior_fitness:
            maior_fitness = fitness_scores[idx]
            melhor_indice = idx
            
    return populacao[melhor_indice]

def crossover(pesos_pai, pesos_mae):
    tamanho = len(pesos_pai) - 1
    corte = random.randint(0, tamanho)

    pesos_filho_1 = np.concatenate((pesos_pai[:tamanho], pesos_mae[tamanho:]))
    pesos_filho_2 = np.concatenate((pesos_pai[tamanho:], pesos_mae[:tamanho]))
            
    return pesos_filho_1 if random.random() > 0.5 else pesos_filho_2

def mutacao(pesos, taxa=0.1):
    pesos_mutados = np.copy(pesos)
    tamanho = len(pesos_mutados) - 1
    peso_mutado = random.randint(0, tamanho)

    ruido = random.uniform(-0.5, 0.5)

    pesos_mutados[peso_mutado] += ruido if pesos_mutados[peso_mutado] + ruido <= abs(1) else 1 if ruido >= 0 else -1
    
    return pesos_mutados

def selecao_roleta_unica(populacao, fitness_scores, n=5):
    pop_restante = list(populacao)
    fit_restante = list(fitness_scores)
    
    sobreviventes = []
    
    for _ in range(min(n, len(pop_restante))):
        soma_total = sum(fit_restante)
        
        if soma_total <= 0:
            escolhido = random.randrange(len(pop_restante))
        else:
            r = random.uniform(0, soma_total)
            acumulado = 0
            escolhido = 0
            for i, f in enumerate(fit_restante):
                acumulado += f
                if acumulado >= r:
                    escolhido = i
                    break
                    
        sobreviventes.append(pop_restante.pop(escolhido))
        fit_restante.pop(escolhido)
        
    return sobreviventes

def elitismo(populacao, fitness_scores, n=5):
    return selecao_roleta_unica(populacao, fitness_scores, n)