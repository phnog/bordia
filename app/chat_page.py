import streamlit as st
import streamlit.components.v1 as components
from main import carregar_manual, perguntar_rulesbook_RAG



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
	.st-emotion-cache-hzygls  {
		background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: #ffffff;
        font-family: 'Segoe UI', sans-serif;
	}
    .chat-container {
        background: rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 20px;
        margin: 20px auto;
        box-shadow: 0 6px 12px rgba(0,0,0,0.3);
        max-width: 900px;
    }
    .stChatMessage {
        font-size: 1rem;
        line-height: 1.5;
    }
    h1 {
        text-align: center;
        color: #f0f0f0;
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# --- Nome do jogo ---
query_params = st.query_params
nome = query_params.get("nome", ["Jogo Desconhecido"])
nome_formatado = nome[0].lower().replace(" ", "_") if isinstance(nome, list) else nome.lower().replace(" ", "_")

# --- Carregamento do PDF com animação ---
if "manual_carregado" not in st.session_state:
    loading_container = st.empty()

    # Exibe animação full-page
    with loading_container.container():
        st.components.v1.html(
            """
            <div style="position:fixed;top:0;left:0;width:100%;height:100vh;
                        display:flex;justify-content:center;align-items:center;
                        z-index:9999;">
                <div style="text-align:center;">
                    <script src="https://unpkg.com/@lottiefiles/dotlottie-wc@0.8.1/dist/dotlottie-wc.js" type="module"></script>
                    <dotlottie-wc
                        src="https://lottie.host/b01377d4-ca14-47cc-8324-f080c1b51654/rJE3ZVApt7.lottie"
                        style="width: 300px;height: 300px"
                        autoplay
                        loop
                    ></dotlottie-wc>
                </div>
            </div>
            """,
            height=700,
            scrolling=False
        )

    # --- Tenta carregar manual ---
    try:
        sucesso = carregar_manual(nome_formatado)
        st.session_state.manual_carregado = bool(sucesso)
    except Exception as e:
        st.session_state.manual_carregado = False
        st.session_state.manual_erro = str(e)

    # --- Remove animação após tentar carregar ---
    loading_container.empty()

# --- Renderiza conteúdo baseado no sucesso do carregamento ---
if st.session_state.get("manual_carregado"):
    # Chat do jogo
    st.title(f"Jogo: {nome[0] if isinstance(nome, list) else nome}")

    if "chat_log" not in st.session_state:
        st.session_state.chat_log = []

    if not st.session_state.chat_log:
        mensagem_inicial = (
            f"Oi, sou sua assistente para jogar o jogo **{nome[0] if isinstance(nome, list) else nome}**! 🎲\n\n"
            "Estou aqui para tirar suas dúvidas sobre as regras, te ajudar a configurar o jogo e até jogar a primeira rodada com vocês para guiá-los.\n\n"
            "**Primeiro me diga, quantas pessoas vocês são?**"
        )
        st.session_state.chat_log.append({"role": "assistant", "content": mensagem_inicial})

    # Exibe mensagens
    for message in st.session_state.chat_log:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Input do usuário
    prompt = st.chat_input("Digite sua dúvida sobre o jogo")

    if prompt:
        st.session_state.chat_log.append({"role": "user", "content": prompt})
        st.chat_message("user").markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Digitando...", show_time=True):
                resposta = perguntar_rulesbook_RAG(prompt)

            if resposta["contexto_encontrado"]:
                st.markdown(resposta["answer"])
                st.session_state.chat_log.append({"role": "assistant", "content": resposta["answer"]})
            else:
                st.markdown("Não encontrei essa informação no manual.")
                st.session_state.chat_log.append({"role": "assistant", "content": "Não encontrei essa informação no manual."})

            if resposta["contexto_encontrado"]:
                for cite in resposta["citacoes"]:
                    st.markdown(f"📄 **Manual {nome}**, página {cite['pagina']}")
                    st.write(f"> {cite['trecho']}")
else:
    # PDF não carregou, mostra erro
    erro_msg = st.session_state.get("manual_erro", "Ocorreu um erro ao carregar o manual do jogo.")
    st.error(f"❌ {erro_msg}")
