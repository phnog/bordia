import streamlit as st
import os
import base64
import urllib.parse

# CSS para estilo moderno com animações
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: #ffffff;
        font-family: 'Segoe UI', sans-serif;
    }
    .stAppHeader {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: #ffffff;
        font-family: 'Segoe UI', sans-serif;
    }
    .img-container {
        display: inline-block;
        margin: 15px;
        text-align: center;
        background: rgba(255,255,255,0.05);
        border-radius: 12px;
        box-shadow: 0 6px 12px rgba(0,0,0,0.4);
        transition: transform 0.3s, box-shadow 0.3s;
        cursor: pointer;
        width: 200px;
        height: 270px;
    }
    .img-container:hover {
        transform: translateY(-8px) scale(1.05);
        box-shadow: 0 12px 20px rgba(0,0,0,0.6);
    }
    .img-container img {
        height: 200px;
        width: 100%;
        object-fit: fit;
        border-radius: 12px 12px 0 0;
    }
    .caption {
        margin-top: 8px;
        font-size: 1rem;
        color: #f0f0f0;
        padding: 8px;
    }
    </style>
""", unsafe_allow_html=True)

left, mid, right = st.columns(3)
mid.image("./icon.png", width=300)
st.markdown("""<h1 style='text-align:center;margin-top:20px;'>Catálogo de Jogos de Tabuleiro</h1>""", unsafe_allow_html=True)

# Pasta com imagens
image_folder = "./assets"
image_files = [f for f in os.listdir(image_folder) if f.lower().endswith((".png", ".jpg", ".jpeg"))]

# Grid responsivo com 3 colunas
for i in range(0, len(image_files), 3):
    cols = st.columns(3)
    for j in range(3):
        if i + j < len(image_files):
            file = image_files[i + j]
            path = os.path.join(image_folder, file)
            caption = os.path.splitext(file)[0].replace("_", " ").title()
            encoded_caption = urllib.parse.quote(caption)

            with open(path, "rb") as img:
                encoded = base64.b64encode(img.read()).decode()
                ext = os.path.splitext(file)[1][1:]

            html = f'''
                <div class="img-container">
                    <a href="chat_page?nome={encoded_caption}">
                        <img src="data:image/{ext};base64,{encoded}" alt="{caption}">
                    </a>
                    <div class="caption">{caption}</div>
                </div>
            '''
            cols[j].markdown(html, unsafe_allow_html=True)
