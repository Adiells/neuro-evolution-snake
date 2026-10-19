import argparse
import os
import sys
import numpy as np
import pygame
from jogo import JogoCobrinha, LARGURA_GRELHA, ALTURA_GRELHA
import visualizacao
from rede_neural import RedeNeural
from individuo import Individuo, registrar_geracao, calcular_fitness, salvar_grafico_aprendizado
from genetico import selecao_torneio, crossover, mutacao, elitismo

# O Aquivo ficou grande porque coloquei o main junto, daí para rodar o main manual é python3 main_ricardo.py e usei argparse para o treino usar o main_ricardo.py --treino


TAMANHO_POPULACAO = 200 #não fica muito pesado
NUMERO_GERACOES = 1000
ITERACOES_SEM_MELHORA = 10
TAXA_MUTACAO = 0.05
TAMANHO_TORNEIO = 5
NUMERO_ELITES = 5
MAX_PASSOS = 200*15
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
        individuo.passos_sem_comer,
        individuo.distancia_maca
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
    maior_media = float("-inf")
    geracoes_sem_melhora = 0

    for geracao in range(NUMERO_GERACOES):
        print(
            f"\\n===== GERAÇÃO "
            f"{geracao + 1}/{NUMERO_GERACOES} ====="
        )

        fitness_scores = []
        melhor_da_geracao = None
        maior_fitness_geracao = float("-inf")

        for individuo in populacao:
            fitness = avaliar_individuo(individuo)
            fitness_scores.append(fitness)

            if fitness > maior_fitness_geracao:
                maior_fitness_geracao = fitness
                melhor_da_geracao = clonar_individuo(individuo)
                melhor_da_geracao.fitness = individuo.fitness
                melhor_da_geracao.passos = individuo.passos
                melhor_da_geracao.macas_comidas = individuo.macas_comidas
                melhor_da_geracao.passos_sem_comer = individuo.passos_sem_comer

            if fitness > melhor_fitness:
                melhor_fitness = fitness

        registrar_geracao(
            historico,
            fitness_scores
        )

        media_geracao = historico['media'][-1]
        if media_geracao > maior_media:
            maior_media = media_geracao
            melhor_individuo = clonar_individuo(melhor_da_geracao)
            melhor_individuo.fitness = melhor_da_geracao.fitness
            melhor_individuo.passos = melhor_da_geracao.passos
            melhor_individuo.macas_comidas = melhor_da_geracao.macas_comidas
            melhor_individuo.passos_sem_comer = melhor_da_geracao.passos_sem_comer
            geracoes_sem_melhora = 0
        else:
            geracoes_sem_melhora += 1

        print(
            f"Fitness médio: "
            f"{historico['media'][-1]:.2f}"
        )

        print(
            f"Fitness máximo: "
            f"{historico['maximo'][-1]:.2f}"
        )

        if ITERACOES_SEM_MELHORA is not None and geracoes_sem_melhora >= ITERACOES_SEM_MELHORA:
            print(
                f"\n⏹️ Parada antecipada: {ITERACOES_SEM_MELHORA} "
                f"gerações consecutivas sem melhora na média."
            )
            break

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
    salvar_grafico_aprendizado(historico)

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

    largura_grelha = LARGURA_GRELHA
    altura_grelha = ALTURA_GRELHA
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


def executar_modo_ia():
    if not os.path.exists(CAMINHO_MELHOR_COBRA):
        print(f"Erro: Arquivo '{CAMINHO_MELHOR_COBRA}' não encontrado.")
        print("Treine a IA primeiro executando: python main_ricardo.py --treinar")
        return

    rede = carregar_melhor_cobra()
    individuo = Individuo()
    individuo.rede = rede

    pygame.init()

    try:
        pygame.font.init()
    except (ImportError, NotImplementedError, AttributeError) as e:
        print(f"Aviso: Módulo de fontes do Pygame não disponível ({e}).")

    largura_grelha = LARGURA_GRELHA
    altura_grelha = ALTURA_GRELHA
    fps = 20

    jogo = JogoCobrinha(largura_grelha, altura_grelha)
    largura_tela, altura_tela = visualizacao.obter_tamanho_tela(largura_grelha, altura_grelha)

    tela = pygame.display.set_mode((largura_tela, altura_tela))
    pygame.display.set_caption("Cobrinha IA - Visualizando a Melhor Cobra")

    clock = pygame.time.Clock()

    fonte_titulo = None
    fonte_sub = None
    fonte_overlay = None
    fonte_overlay_sub = None

    try:
        fonte_titulo = pygame.font.SysFont("Segoe UI", 24, bold=True)
        fonte_sub = pygame.font.SysFont("Segoe UI", 14)
        fonte_overlay = pygame.font.SysFont("Segoe UI", 28, bold=True)
        fonte_overlay_sub = pygame.font.SysFont("Segoe UI", 16)
    except Exception:
        try:
            fonte_titulo = pygame.font.Font(None, 28)
            fonte_sub = pygame.font.Font(None, 18)
            fonte_overlay = pygame.font.Font(None, 34)
            fonte_overlay_sub = pygame.font.Font(None, 20)
        except Exception:
            pass

    pausado = False

    print("🤖 Exibindo a melhor cobra em ação! Pressione ESPAÇO/P para pausar, R para reiniciar ou feche a janela para sair.")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    jogo.reset()
                    individuo.passos = 0
                    individuo.macas_comidas = 0
                    individuo.passos_sem_comer = 0
                    pausado = False
                elif event.key in (pygame.K_SPACE, pygame.K_p):
                    if not jogo.fim_de_jogo:
                        pausado = not pausado

        if not pausado and not jogo.fim_de_jogo:
            estado_jogo = obter_estado_jogo(jogo)
            acao = individuo.decidir_acao(estado_jogo)
            score_anterior = jogo.score

            jogo.passo(acao)
            comeu_maca = jogo.score > score_anterior
            individuo.registrar_passo(comeu_maca)

            if comeu_maca:
                print(f"🍎 Maçã comida pela IA! Score: {jogo.score} | Passos: {jogo.passos}" )

            if jogo.fim_de_jogo:
                print(f"💀 Fim de jogo da IA! Score final: {jogo.score} | Passos: {jogo.passos}")

        visualizacao.desenhar_jogo(tela, jogo, fonte_titulo, fonte_sub)

        if jogo.fim_de_jogo:
            overlay = pygame.Surface((largura_tela, altura_tela - visualizacao.ALTURA_CABECALHO))
            overlay.set_alpha(200)
            overlay.fill((15, 23, 42))
            tela.blit(overlay, (0, visualizacao.ALTURA_CABECALHO))

            if fonte_overlay is not None and fonte_overlay_sub is not None:
                try:
                    txt_gameover = fonte_overlay.render("FIM DE JOGO - IA", True, (244, 63, 94))
                    txt_restart = fonte_overlay_sub.render("Pressione R para reiniciar a demonstração", True, (241, 245, 249))

                    pos_gameover = (
                        largura_tela // 2 - txt_gameover.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO + (altura_tela - visualizacao.ALTURA_CABECALHO) // 2 - 30
                    )
                    pos_restart = (
                        largura_tela // 2 - txt_restart.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO + (altura_tela - visualizacao.ALTURA_CABECALHO) // 2 + 10
                    )

                    tela.blit(txt_gameover, pos_gameover)
                    tela.blit(txt_restart, pos_restart)
                except Exception:
                    pass

        elif pausado:
            overlay = pygame.Surface((largura_tela, altura_tela - visualizacao.ALTURA_CABECALHO))
            overlay.set_alpha(180)
            overlay.fill((15, 23, 42))
            tela.blit(overlay, (0, visualizacao.ALTURA_CABECALHO))

            if fonte_overlay is not None and fonte_overlay_sub is not None:
                try:
                    txt_pausado = fonte_overlay.render("PAUSADO", True, (56, 189, 248))
                    txt_continuar = fonte_overlay_sub.render("Pressione ESPAÇO para continuar", True, (241, 245, 249))

                    pos_pausado = (
                        largura_tela // 2 - txt_pausado.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO + (altura_tela - visualizacao.ALTURA_CABECALHO) // 2 - 30
                    )
                    pos_continuar = (
                        largura_tela // 2 - txt_continuar.get_width() // 2,
                        visualizacao.ALTURA_CABECALHO + (altura_tela - visualizacao.ALTURA_CABECALHO) // 2 + 10
                    )

                    tela.blit(txt_pausado, pos_pausado)
                    tela.blit(txt_continuar, pos_continuar)
                except Exception:
                    pass

        pygame.display.flip()
        clock.tick(fps)


def treinar_com_visualizacao(fps=25):
    populacao = [criar_individuo() for _ in range(TAMANHO_POPULACAO)]
    historico = {"media": [], "maximo": []}

    pygame.init()
    try:
        pygame.font.init()
    except Exception:
        pass

    largura_grelha = LARGURA_GRELHA
    altura_grelha = ALTURA_GRELHA

    jogo_vis = JogoCobrinha(largura_grelha, altura_grelha)
    largura_tela, altura_tela = visualizacao.obter_tamanho_tela(largura_grelha, altura_grelha)

    tela = pygame.display.set_mode((largura_tela, altura_tela))
    pygame.display.set_caption("Cobrinha IA - Evolução ao Vivo por Geração")
    clock = pygame.time.Clock()

    fonte_titulo = None
    fonte_sub = None
    fonte_overlay = None
    fonte_overlay_sub = None

    try:
        fonte_titulo = pygame.font.SysFont("Segoe UI", 22, bold=True)
        fonte_sub = pygame.font.SysFont("Segoe UI", 13)
        fonte_overlay = pygame.font.SysFont("Segoe UI", 26, bold=True)
        fonte_overlay_sub = pygame.font.SysFont("Segoe UI", 15)
    except Exception:
        try:
            fonte_titulo = pygame.font.Font(None, 24)
            fonte_sub = pygame.font.Font(None, 16)
            fonte_overlay = pygame.font.Font(None, 30)
            fonte_overlay_sub = pygame.font.Font(None, 18)
        except Exception:
            pass

    melhor_global = None
    melhor_fitness_global = float("-inf")
    maior_media_global = float("-inf")
    geracoes_sem_melhora = 0

    print(f"🧬 Iniciando Treinamento com Visualização ({NUMERO_GERACOES} Gerações)!")
    print("Controles na janela: ESPAÇO/P = Pausar | N = Pular animação da geração atual | ESC = Sair")

    for geracao in range(NUMERO_GERACOES):
        # 1. Avaliar silenciosamente toda a população em background para calcular fitness e encontrar a melhor da geração
        fitness_scores = []
        melhor_da_geracao = None
        maior_fitness_geracao = float("-inf")

        for individuo in populacao:
            individuo.passos = 0
            individuo.macas_comidas = 0
            individuo.passos_sem_comer = 0
            fitness = avaliar_individuo(individuo)
            fitness_scores.append(fitness)

            if fitness > maior_fitness_geracao:
                maior_fitness_geracao = fitness
                melhor_da_geracao = clonar_individuo(individuo)
                melhor_da_geracao.fitness = fitness

            if fitness > melhor_fitness_global:
                melhor_fitness_global = fitness

        registrar_geracao(historico, fitness_scores)
        media_fit = historico['media'][-1]
        max_fit = historico['maximo'][-1]

        if media_fit > maior_media_global:
            maior_media_global = media_fit
            melhor_global = clonar_individuo(melhor_da_geracao)
            melhor_global.fitness = melhor_da_geracao.fitness
            geracoes_sem_melhora = 0
        else:
            geracoes_sem_melhora += 1

        print(f"\n===== GERAÇÃO {geracao + 1}/{NUMERO_GERACOES} =====")
        print(f"Fitness Médio: {media_fit:.2f} | Fitness Máximo: {max_fit:.2f}")

        # 2. Animação interativa da melhor cobra desta geração
        jogo_vis.reset()
        ind_anim = clonar_individuo(melhor_da_geracao)
        ind_anim.passos = 0
        ind_anim.macas_comidas = 0
        ind_anim.passos_sem_comer = 0

        pular_geracao = False
        pausado = False

        while not jogo_vis.fim_de_jogo and ind_anim.passos < MAX_PASSOS and ind_anim.passos_sem_comer < MAX_PASSOS_SEM_COMER:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    elif event.key in (pygame.K_SPACE, pygame.K_p):
                        pausado = not pausado
                    elif event.key == pygame.K_n:
                        pular_geracao = True
                        break

            if pular_geracao:
                break

            if not pausado:
                estado_jogo = obter_estado_jogo(jogo_vis)
                acao = ind_anim.decidir_acao(estado_jogo)
                score_ant = jogo_vis.score

                jogo_vis.passo(acao)
                comeu = jogo_vis.score > score_ant
                ind_anim.registrar_passo(comeu)

            # Desenhar tela
            visualizacao.desenhar_jogo(tela, jogo_vis, fonte_titulo, fonte_sub)

            # Overlay extra de informações de Evolução no topo
            if fonte_sub is not None:
                try:
                    txt_ger = fonte_sub.render(f"GERAÇÃO {geracao + 1}/{NUMERO_GERACOES}", True, (56, 189, 248))
                    tela.blit(txt_ger, (20, 36))

                    txt_info = fonte_sub.render(f"Fit Geração: {max_fit:.0f} | Fit Recorde: {melhor_fitness_global:.0f}", True, (241, 245, 249))
                    tela.blit(txt_info, (largura_tela - txt_info.get_width() - 20, 36))
                except Exception:
                    pass

            if pausado:
                overlay = pygame.Surface((largura_tela, altura_tela - visualizacao.ALTURA_CABECALHO))
                overlay.set_alpha(180)
                overlay.fill((15, 23, 42))
                tela.blit(overlay, (0, visualizacao.ALTURA_CABECALHO))
                if fonte_overlay is not None:
                    try:
                        txt_p = fonte_overlay.render("PAUSADO", True, (56, 189, 248))
                        tela.blit(txt_p, (largura_tela // 2 - txt_p.get_width() // 2, altura_tela // 2))
                    except Exception:
                        pass

            pygame.display.flip()
            clock.tick(fps)

        # 3. Pequeno overlay/delay no fim de jogo da cobra antes da próxima geração
        if not pular_geracao and jogo_vis.fim_de_jogo:
            overlay = pygame.Surface((largura_tela, altura_tela - visualizacao.ALTURA_CABECALHO))
            overlay.set_alpha(160)
            overlay.fill((15, 23, 42))
            tela.blit(overlay, (0, visualizacao.ALTURA_CABECALHO))

            if fonte_overlay is not None and fonte_overlay_sub is not None:
                try:
                    txt_morreu = fonte_overlay.render(f"GERAÇÃO {geracao + 1} FINALIZADA", True, (244, 63, 94))
                    txt_next = fonte_overlay_sub.render(f"Evoluindo para Geração {geracao + 2}...", True, (241, 245, 249))
                    tela.blit(txt_morreu, (largura_tela // 2 - txt_morreu.get_width() // 2, altura_tela // 2 - 20))
                    tela.blit(txt_next, (largura_tela // 2 - txt_next.get_width() // 2, altura_tela // 2 + 15))
                except Exception:
                    pass

            pygame.display.flip()
            pygame.time.wait(400)

        # 4. Evolução Genética (Seleção, Crossover, Mutação, Elitismo)
        if ITERACOES_SEM_MELHORA is not None and geracoes_sem_melhora >= ITERACOES_SEM_MELHORA:
            print(f"\n⏹️ Parada antecipada: {ITERACOES_SEM_MELHORA} gerações consecutivas sem melhora na média.")
            break

        if geracao == NUMERO_GERACOES - 1:
            break

        elites = elitismo(populacao, fitness_scores, NUMERO_ELITES)
        nova_populacao = [clonar_individuo(elite) for elite in elites]

        while len(nova_populacao) < TAMANHO_POPULACAO:
            pai = selecao_torneio(populacao, fitness_scores, TAMANHO_TORNEIO)
            mae = selecao_torneio(populacao, fitness_scores, TAMANHO_TORNEIO)

            pesos_filho = crossover(pai.rede.obter_pesos(), mae.rede.obter_pesos())
            pesos_filho = mutacao(pesos_filho, TAXA_MUTACAO)

            filho = criar_individuo()
            filho.rede.definir_pesos(pesos_filho)
            nova_populacao.append(filho)

        populacao = nova_populacao

    if melhor_global is not None:
        salvar_melhor_cobra(melhor_global)
        salvar_grafico_aprendizado(historico)
        print("\n🎉 TREINAMENTO E EVOLUÇÃO FINALIZADOS COM SUCESSO!")
        print(f"Melhor fitness global: {melhor_fitness_global:.2f}")

    pygame.quit()


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--treinar",
        action="store_true",
        help="Executa o treinamento da IA (modo rápido no terminal)."
    )
    parser.add_argument(
        "--treinar-vis", "--evolucao",
        action="store_true",
        dest="treinar_vis",
        help="Executa o treinamento com visualização ao vivo: simula cada geração e mostra a animação da melhor cobra."
    )
    parser.add_argument(
        "--ia", "--ver",
        action="store_true",
        dest="ia",
        help="Visualiza a melhor cobra treinada jogando em tempo real."
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=25,
        help="Velocidade de reprodução dos FPS na animação (padrão: 25)."
    )

    args = parser.parse_args()

    if args.treinar:
        treinar()
    elif args.treinar_vis:
        treinar_com_visualizacao(fps=args.fps)
    elif args.ia:
        executar_modo_ia()
    else:
        executar_modo_manual()


if __name__ == "__main__":
    main()




