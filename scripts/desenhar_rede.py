import numpy as np
import matplotlib.pyplot as plt
import os

# Caminho do arquivo de pesos da melhor cobra
caminho_pesos = "melhor_cobra.npy"
caminho_salvar = "rede_neural_conexoes.png"

# 1. Carregar pesos reais ou criar pesos aleatórios (caso não exista o arquivo)
if os.path.exists(caminho_pesos):
    print(f"Carregando pesos de: {caminho_pesos}")
    pesos = np.load(caminho_pesos)
    limite = 11 * 10
    pesos_entrada_oculta = pesos[:limite].reshape(11, 10)
    pesos_oculta_saida = pesos[limite:].reshape(10, 3)
else:
    print("Arquivo melhor_cobra.npy não encontrado na raiz. Usando pesos aleatórios...")
    pesos_entrada_oculta = np.random.uniform(-1, 1, (11, 10))
    pesos_oculta_saida = np.random.uniform(-1, 1, (10, 3))

# 2. Configurações gerais de layout (Estilo Escuro Moderno)
fig, ax = plt.subplots(figsize=(15, 10), facecolor='#0f172a') # Slate 900
ax.set_facecolor('#0f172a')

n_entrada = 11
n_oculta = 10
n_saida = 3

# Posições X das camadas
x_entrada = 0.5
x_oculta = 2.5
x_saida = 4.5

# Posições Y de cada neurônio (distribuídos uniformemente)
y_entrada = np.linspace(0.5, 10.5, n_entrada)
y_oculta = np.linspace(1.0, 10.0, n_oculta)
y_saida = np.linspace(3.5, 7.5, n_saida)

# Nomes didáticos dos sensores e ações
labels_entrada = [
    "Perigo à Frente", "Perigo à Direita", "Perigo à Esquerda",
    "Direção Norte", "Direção Sul", "Direção Leste", "Direção Oeste",
    "Maçã à Frente", "Maçã à Direita", "Maçã à Esquerda", "Maçã Atrás"
]

labels_saida = [
    "Manter Direção", "Virar à Esquerda", "Virar à Direita"
]

# Valor máximo absoluto para normalizar a espessura e opacidade das linhas
max_peso_eo = np.max(np.abs(pesos_entrada_oculta))
max_peso_os = np.max(np.abs(pesos_oculta_saida))
max_global = max(max_peso_eo, max_peso_os) if max_peso_eo and max_peso_os else 1.0

# 3. Desenhar conexões: Entrada -> Oculta
for i in range(n_entrada):
    for j in range(n_oculta):
        w = pesos_entrada_oculta[i, j]
        # Rosa/Vermelho para positivo, Azul/Ciano para negativo
        cor = '#f43f5e' if w > 0 else '#38bdf8' 
        # Espessura e opacidade proporcionais à força do peso
        espessura = (abs(w) / max_global) * 3.0 + 0.5
        opacidade = min(0.05 + (abs(w) / max_global) * 0.6, 0.8)
        
        ax.plot([x_entrada, x_oculta], [y_entrada[i], y_oculta[j]], 
                color=cor, alpha=opacidade, linewidth=espessura, zorder=1)

# 4. Desenhar conexões: Oculta -> Saída
for j in range(n_oculta):
    for k in range(n_saida):
        w = pesos_oculta_saida[j, k]
        cor = '#f43f5e' if w > 0 else '#38bdf8'
        espessura = (abs(w) / max_global) * 3.0 + 0.5
        opacidade = min(0.05 + (abs(w) / max_global) * 0.6, 0.8)
        
        ax.plot([x_oculta, x_saida], [y_oculta[j], y_saida[k]], 
                color=cor, alpha=opacidade, linewidth=espessura, zorder=1)

# 5. Desenhar os Círculos dos Neurônios (Nós)
# Camada de Entrada (Azul)
ax.scatter([x_entrada]*n_entrada, y_entrada, color='#0284c7', s=350, zorder=2, edgecolors='white', linewidths=1.5)
for i, label in enumerate(labels_entrada):
    ax.text(x_entrada - 0.15, y_entrada[i], label, color='#e2e8f0', ha='right', va='center', fontsize=11, fontweight='bold')

# Camada Oculta (Roxa)
ax.scatter([x_oculta]*n_oculta, y_oculta, color='#a855f7', s=300, zorder=2, edgecolors='white', linewidths=1.5)
for j in range(n_oculta):
    ax.text(x_oculta, y_oculta[j], f"H{j+1}", color='#ffffff', ha='center', va='center', fontsize=9, fontweight='bold')

# Camada de Saída (Laranja)
ax.scatter([x_saida]*n_saida, y_saida, color='#ea580c', s=350, zorder=2, edgecolors='white', linewidths=1.5)
for k, label in enumerate(labels_saida):
    ax.text(x_saida + 0.15, y_saida[k], label, color='#e2e8f0', ha='left', va='center', fontsize=11, fontweight='bold')

# 6. Adicionar Títulos às Camadas
ax.text(x_entrada, 11.5, "Camada de Entrada\n(11 Sensores)", color='#38bdf8', ha='center', va='bottom', fontsize=13, fontweight='bold')
ax.text(x_oculta, 11.5, "Camada Oculta\n(10 Neurônios ReLU)", color='#c084fc', ha='center', va='bottom', fontsize=13, fontweight='bold')
ax.text(x_saida, 11.5, "Camada de Saída\n(3 Ações de Decisão)", color='#fb923c', ha='center', va='bottom', fontsize=13, fontweight='bold')

# 7. Adicionar Legenda
ax.plot([], [], color='#f43f5e', label='Peso Positivo (+)', linewidth=2)
ax.plot([], [], color='#38bdf8', label='Peso Negativo (-)', linewidth=2)
legend = ax.legend(loc='lower center', bbox_to_anchor=(0.5, -0.05), ncol=2, facecolor='#1e293b', edgecolor='#334155')
for text in legend.get_texts():
    text.set_color('#f1f5f9')

# Ajustes Finais do Gráfico
ax.set_xlim(x_entrada - 1.5, x_saida + 1.5)
ax.set_ylim(-0.5, 12.5)
ax.axis('off')

plt.title("Conexões Sinápticas da Rede Neural da Cobrinha IA", color='#f1f5f9', fontsize=18, fontweight='bold', pad=30)
plt.tight_layout()

# Salvar Imagem
plt.savefig(caminho_salvar, dpi=150, facecolor='#0f172a', bbox_inches='tight')
plt.close()
print(f"Sucesso! Gráfico salvo como '{caminho_salvar}'")
