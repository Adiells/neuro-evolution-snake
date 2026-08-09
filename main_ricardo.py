import argparse
import sys
import numpy as np
import pygame
from jogo import JogoCobrinha
import visualizacao
from rede_neural import RedeNeural
from individuo import Individuo, registrar_geracao, calcular_fitness
from genetico import selecao_torneio, crossover, mutacao, elitismo

# O Aquivo ficou grande porque coloquei o main junto, daí para rodar o main manual é python3 main_ricardo.py e usei argparse para o treino usar o main_ricardo.py --treino


TAMANHO_POPULACAO = 100 #não fica muito pesado
NUMERO_GERACOES = 100 
TAXA_MUTACAO = 0.05
TAMANHO_TORNEIO = 5 
NUMERO_ELITES = 5 
MAX_PASSOS = 1000
MAX_PASSOS_SEM_COMER = 100 # usei porque o resultado tava convergindo para a estrategia de não comer maçãs e apenas andar os mil passos.

CAMINHO_MELHOR_COBRA = "melhor_cobra.npy"


def criar_individuo():
    individuo = Individuo()
    individuo.rede = RedeNeural()
    return individuo


def converter_direcao(direcao):
    direcoes = {
        (0, -1): "norte",
        (0, 1): "sul",
        (1, 0): "leste",
        (-1, 0): "oeste"
    }
    return direcoes[direcao]


def obter_estado_jogo(jogo):
    return {
        "cabeca": jogo.corpo[0],
        "direcao": converter_direcao(jogo.direcao),
        "corpo": jogo.corpo,
        "maca": jogo.maca
    }


def avaliar_individuo(individuo):
    jogo = JogoCobrinha()

    while (
        not jogo.fim_de_jogo
        and individuo.passos < MAX_PASSOS
        and individuo.passos_sem_comer < MAX_PASSOS_SEM_COMER
    ):
        estado_jogo = obter_estado_jogo(jogo)

        acao = individuo.decidir_acao(
            estado_jogo
        )

        score_anterior = jogo.score

        jogo.passo(acao)

        comeu_maca = jogo.score > score_anterior

        individuo.registrar_passo(
            comeu_maca
        )

    individuo.fitness = calcular_fitness(
        individuo.passos,
        individuo.macas_comidas,
        individuo.passos_sem_comer
    )

    return individuo.fitness


def salvar_melhor_cobra(individuo):
    np.save(
        CAMINHO_MELHOR_COBRA,
        individuo.rede.obter_pesos()
    )
    print(f"Melhor cobra salva em: {CAMINHO_MELHOR_COBRA}")


def carregar_melhor_cobra():
    pesos = np.load(CAMINHO_MELHOR_COBRA)

    rede = RedeNeural()
    rede.definir_pesos(pesos)

    return rede


def clonar_individuo(individuo):
    clone = criar_individuo()
    clone.rede.definir_pesos(
        individuo.rede.obter_pesos().copy()
    )
    return clone


def treinar():
    populacao = [
        criar_individuo()
        for _ in range(TAMANHO_POPULACAO)
    ]

    historico = {
        "media": [],
        "maximo": []
    }

    melhor_individuo = None
    melhor_fitness = float("-inf")

    for geracao in range(NUMERO_GERACOES):
        print(
            f"\\n===== GERAÇÃO "
            f"{geracao + 1}/{NUMERO_GERACOES} ====="
        )

        fitness_scores = []

        for individuo in populacao:
            fitness = avaliar_individuo(individuo)
            fitness_scores.append(fitness)

            if fitness > melhor_fitness:
                melhor_fitness = fitness
                melhor_individuo = clonar_individuo(individuo)
                melhor_individuo.fitness = individuo.fitness
                melhor_individuo.passos = individuo.passos
                melhor_individuo.macas_comidas = individuo.macas_comidas
                melhor_individuo.passos_sem_comer = individuo.passos_sem_comer

        registrar_geracao(
            historico,
            fitness_scores
        )

        print(
            f"Fitness médio: "
            f"{historico['media'][-1]:.2f}"
        )

        print(
            f"Fitness máximo: "
            f"{historico['maximo'][-1]:.2f}"
        )

        if geracao == NUMERO_GERACOES - 1:
            break

        elites = elitismo(
            populacao,
            fitness_scores,
            NUMERO_ELITES
        )

        nova_populacao = [
            clonar_individuo(elite)
            for elite in elites
        ]

        while len(nova_populacao) < TAMANHO_POPULACAO:
            pai = selecao_torneio(
                populacao,
                fitness_scores,
                TAMANHO_TORNEIO
            )

            mae = selecao_torneio(
                populacao,
                fitness_scores,
                TAMANHO_TORNEIO
            )

            pesos_filho = crossover(
                pai.rede.obter_pesos(),
                mae.rede.obter_pesos()
            )

            pesos_filho = mutacao(
                pesos_filho,
                TAXA_MUTACAO
            )

            filho = criar_individuo()
            filho.rede.definir_pesos(pesos_filho)

            nova_populacao.append(filho)

        populacao = nova_populacao

    if melhor_individuo is None:
        raise RuntimeError("Nenhum indivíduo foi avaliado.")

    salvar_melhor_cobra(melhor_individuo)

    print("\n===== TREINAMENTO FINALIZADO =====")
    print(f"Melhor fitness: {melhor_fitness:.2f}")
    print(f"Maçãs comidas: {melhor_individuo.macas_comidas}")
    print(f"Passos: {melhor_individuo.passos}")

    print("\nHistórico:")
    print("Fitness médio:", historico["media"])
    print("Fitness máximo:", historico["maximo"])

    return historico, melhor_individuo


def executar_modo_manual():
    pygame.init()

    try:
        pygame.font.init()
    except (ImportError, NotImplementedError, AttributeError) as e:
        print(
            f"Aviso: Módulo de fontes do Pygame não disponível ({e}). "
            "O jogo rodará sem exibir textos na tela."
        )

    largura_grelha = 20
    altura_grelha = 20
    fps = 10

    jogo = JogoCobrinha(
        largura_grelha,
        altura_grelha
    )

    largura_tela, altura_tela = (
        visualizacao.obter_tamanho_tela(
            largura_grelha,
            altura_grelha
        )
    )

    tela = pygame.display.set_mode(
        (largura_tela, altura_tela)
    )

    pygame.display.set_caption(
        "Cobrinha IA - Modo Manual"
    )

    clock = pygame.time.Clock()

    fonte_titulo = None
    fonte_sub = None
    fonte_overlay = None
    fonte_overlay_sub = None

    try:
        fonte_titulo = pygame.font.SysFont(
            "Segoe UI", 24, bold=True
        )
        fonte_sub = pygame.font.SysFont(
            "Segoe UI", 14
        )
        fonte_overlay = pygame.font.SysFont(
            "Segoe UI", 28, bold=True
        )
        fonte_overlay_sub = pygame.font.SysFont(
            "Segoe UI", 16
        )
    except Exception:
        try:
            fonte_titulo = pygame.font.Font(None, 28)
            fonte_sub = pygame.font.Font(None, 18)
            fonte_overlay = pygame.font.Font(None, 34)
            fonte_overlay_sub = pygame.font.Font(None, 20)
        except Exception:
            pass

    direcao_desejada = None
    pausado = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    direcao_desejada = (0, -1)

                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    direcao_desejada = (0, 1)

                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    direcao_desejada = (-1, 0)

                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    direcao_desejada = (1, 0)

                elif event.key == pygame.K_r:
                    jogo.reset()
                    direcao_desejada = None
                    pausado = False

                elif event.key in (pygame.K_SPACE, pygame.K_p):
                    if not jogo.fim_de_jogo:
                        pausado = not pausado

        if not pausado and not jogo.fim_de_jogo:
            score_anterior = jogo.score

            jogo.passo(direcao_desejada)
            direcao_desejada = jogo.direcao

            if jogo.score > score_anterior:
                print(
                    f"Maçã comida! "
                    f"Score: {jogo.score} | "
                    f"Passos: {jogo.passos}"
                )

            if jogo.fim_de_jogo:
                print(
                    f"Fim de jogo! "
                    f"Score final: {jogo.score} | "
                    f"Passos: {jogo.passos}"
                )

        visualizacao.desenhar_jogo(
            tela,
            jogo,
            fonte_titulo,
            fonte_sub
        )

        if jogo.fim_de_jogo:
            overlay = pygame.Surface(
                (
                    largura_tela,
                    altura_tela - visualizacao.ALTURA_CABECALHO
                )
            )
            overlay.set_alpha(200)
            overlay.fill((15, 23, 42))
            tela.blit(
                overlay,
                (0, visualizacao.ALTURA_CABECALHO)
            )

            if (
                fonte_overlay is not None
                and fonte_overlay_sub is not None
            ):
                try:
                    txt_gameover = fonte_overlay.render(
                        "FIM DE JOGO",
                        True,
                        (244, 63, 94)
                    )

                    txt_restart = fonte_overlay_sub.render(
                        "Pressione R para reiniciar",
                        True,
                        (241, 245, 249)
                    )

                    pos_gameover = (
                        largura_tela // 2
                        - txt_gameover.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO
                        + (
                            altura_tela
                            - visualizacao.ALTURA_CABECALHO
                        ) // 2
                        - 30
                    )

                    pos_restart = (
                        largura_tela // 2
                        - txt_restart.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO
                        + (
                            altura_tela
                            - visualizacao.ALTURA_CABECALHO
                        ) // 2
                        + 10
                    )

                    tela.blit(txt_gameover, pos_gameover)
                    tela.blit(txt_restart, pos_restart)
                except Exception:
                    pass

        elif pausado:
            overlay = pygame.Surface(
                (
                    largura_tela,
                    altura_tela - visualizacao.ALTURA_CABECALHO
                )
            )
            overlay.set_alpha(180)
            overlay.fill((15, 23, 42))
            tela.blit(
                overlay,
                (0, visualizacao.ALTURA_CABECALHO)
            )

            if (
                fonte_overlay is not None
                and fonte_overlay_sub is not None
            ):
                try:
                    txt_pausado = fonte_overlay.render(
                        "PAUSADO",
                        True,
                        (56, 189, 248)
                    )

                    txt_continuar = fonte_overlay_sub.render(
                        "Pressione ESPAÇO para continuar",
                        True,
                        (241, 245, 249)
                    )

                    pos_pausado = (
                        largura_tela // 2
                        - txt_pausado.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO
                        + (
                            altura_tela
                            - visualizacao.ALTURA_CABECALHO
                        ) // 2
                        - 30
                    )

                    pos_continuar = (
                        largura_tela // 2
                        - txt_continuar.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO
                        + (
                            altura_tela
                            - visualizacao.ALTURA_CABECALHO
                        ) // 2
                        + 10
                    )

                    tela.blit(txt_pausado, pos_pausado)
                    tela.blit(txt_continuar, pos_continuar)
                except Exception:
                    pass

        pygame.display.flip()
        clock.tick(fps)


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--treinar",
        action="store_true",
        help="Executa o treinamento da IA."
    )

    args = parser.parse_args()

    if args.treinar:
        treinar()
    else:
        executar_modo_manual()


if __name__ == "__main__":
    main()


