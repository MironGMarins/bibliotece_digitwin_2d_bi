import os
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Biblioteca Inteligente 3D", layout="wide")
st.title("📚 Dashboard da Biblioteca - Visão Expandida")

CSV_FILE = "Biblioteca Crounel - Página1.csv"

if os.path.exists(CSV_FILE):
    df = pd.read_csv(CSV_FILE)
    
    # Mapeamento seguro das colunas principais
    col_id = "ID_Livro" if "ID_Livro" in df.columns else df.columns[0]
    col_estante = "Estante" if "Estante" in df.columns else df.columns[1]
    col_prateleira = "Prateleira" if "Prateleira" in df.columns else df.columns[2]
    
    col_paginas = None
    for col in df.columns:
        if "pag" in col.lower() or "pág" in col.lower():
            col_paginas = col
            break
    if not col_paginas:
        col_paginas = df.columns[7] if len(df.columns) > 7 else df.columns[-1]
    
    # Tratamento de dados numéricos
    df[col_paginas] = pd.to_numeric(df[col_paginas], errors='coerce').fillna(0).astype(int)
    df[col_prateleira] = pd.to_numeric(df[col_prateleira], errors='coerce').fillna(1).astype(int)
    
    # Criando a ordem dos livros lado a lado na prateleira
    df['Posicao_Livro'] = df.groupby([col_estante, col_prateleira]).cumcount() + 1

    # Filtros na Barra Lateral
    st.sidebar.header("Filtros de Busca")
    min_p = int(df[col_paginas].min())
    max_p = int(df[col_paginas].max())
    
    filtro = st.sidebar.number_input(
        f"Digitar Mínimo de {col_paginas}",
        min_value=min_p, max_value=max_p, value=min_p, step=10
    )
    
    # Define o status do filtro
    df['Status'] = df[col_paginas].apply(lambda x: 'Abaixo do Filtro' if x < filtro else 'LIVRO ENCONTRADO!')
    livros_filtrados = df[df[col_paginas] >= filtro]
    
    # --- DIVISÃO HORIZONTAL EM TELA CHEIA ---
    
    # Parte Superior: Dados Filtrados
    st.subheader("Dados Filtrados")
    st.dataframe(df[[col_id, col_estante, col_prateleira, col_paginas]], use_container_width=True)
    st.write(f"**IDs Ativos:** `{livros_filtrados[col_id].tolist()}`")
    
    st.markdown("---") # Linha divisória horizontal
    
    # Parte Inferior: Estrutura da Estante Expandida
    st.subheader("Visualização Física da Estante (5 Prateleiras)")
    
    # Descobre o número máximo de livros em uma única prateleira para calibrar o tamanho da imagem
    max_livros_na_prateleira = df['Posicao_Livro'].max()
    limite_x = max(max_livros_na_prateleira + 1, 8) # Garante um tamanho mínimo bonito mesmo com poucos livros
    
    fig = go.Figure()
    
    # 1. DESENHANDO O ESQUELETO DE 5 PRATELEIRAS FIXAS (De Y=1 até Y=5)
    cor_madeira = "#8B5A2B"
    cor_lateral = "#5C3A1A"
    
    # Desenha as bases horizontais de cada uma das 5 prateleiras
    for p in range(1, 6):
        fig.add_shape(type="rect", x0=0.5, y0=p-0.1, x1=limite_x-0.5, y1=p,
                      fillcolor=cor_madeira, line=dict(color=cor_lateral, width=1))
    
    # Desenha o teto do móvel (fechamento superior)
    fig.add_shape(type="rect", x0=0.5, y0=5.9, x1=limite_x-0.5, y1=6.0,
                  fillcolor=cor_madeira, line=dict(color=cor_lateral, width=1))
                  
    # Lateral Esquerda do Móvel
    fig.add_shape(type="rect", x0=0.3, y0=0.9, x1=0.5, y1=6.0,
                  fillcolor=cor_lateral, line=dict(color=cor_lateral, width=1))
    # Lateral Direita do Móvel
    fig.add_shape(type="rect", x0=limite_x-0.5, y0=0.9, x1=limite_x-0.3, y1=6.0,
                  fillcolor=cor_lateral, line=dict(color=cor_lateral, width=1))

    # 2. POSICIONANDO OS LIVROS DINAMICAMENTE
    for index, row in df.iterrows():
        p_atual = row[col_prateleira]
        
        # Garante que só vai desenhar se estiver dentro das 5 prateleiras visíveis
        if 1 <= p_atual <= 5:
            cor_livro = '#FF4B4B' if row['Status'] == 'LIVRO ENCONTRADO!' else '#D3D3D3'
            linha_livro = '#B22222' if row['Status'] == 'LIVRO ENCONTRADO!' else '#A9A9A9'
            x_base = row['Posicao_Livro']
            
            # Desenha a lombada do livro apoiada na prateleira correta
            fig.add_shape(
                type="rect",
                x0=x_base - 0.3, y0=float(p_atual),        # Base do livro encosta no topo da prateleira (ex: 2.0)
                x1=x_base + 0.3, y1=float(p_atual) + 0.8,  # Altura de 0.8 unidades para o livro
                fillcolor=cor_livro,
                line=dict(color=linha_livro, width=1.5)
            )
            
            # Texto identificador girado na vertical dentro da lombada
            fig.add_annotation(
                x=x_base,
                y=float(p_atual) + 0.4,
                text=row[col_id],
                showarrow=False,
                textangle=-90,
                font=dict(color="white" if row['Status'] == 'LIVRO ENCONTRADO!' else "black", size=11, family="Arial Black")
            )
            
    # Configurações de exibição do Layout
    fig.update_layout(
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0, limite_x]),
        yaxis=dict(
            title="Prateleiras",
            showgrid=False, 
            zeroline=False, 
            tickvals=[1.4, 2.4, 3.4, 4.4, 5.4], 
            ticktext=["Prateleira 1", "Prateleira 2", "Prateleira 3", "Prateleira 4", "Prateleira 5"],
            range=[0.5, 6.5]
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=10, b=10),
        height=600, # Altura generosa para acomodar as 5 prateleiras confortavelmente
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)

else:
    st.error(f"Arquivo {CSV_FILE} não encontrado.")