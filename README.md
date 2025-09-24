`

# 🧠 BOARDIA — Assistente de Regras para Jogos de Tabuleiro

**BoardIA** é uma aplicação interativa construída com [Streamlit](https://streamlit.io/) que atua como uma assistente inteligente para jogos de tabuleiro. Ela responde dúvidas sobre regras, ajuda na configuração do jogo e até simula rodadas iniciais com os jogadores.

---

## 🎲 Funcionalidades

- 📖 Carregamento automático de manuais em PDF
- 💬 Chat interativo com histórico de conversa
- 🧠 Respostas contextualizadas usando RAG (Retrieval-Augmented Generation)
- 🔍 Citações diretas do manual com página e trecho
- 🖼️ Galeria visual de jogos com animação de zoom
- 🎨 Interface temática inspirada em jogos de tabuleiro

---

## 🗂 Estrutura do Projeto

```
BOARDIA/
├── app/
│   ├── assets/               # Imagens dos jogos
│   ├── rulebooks/            # PDFs com regras dos jogos
│   ├── app.py                # Arquivo principal da aplicação
│   ├── chat_page.py          # Página de chat com assistente
│   ├── home_page.py          # Página inicial com galeria
│   ├── main.py               # Lógica de carregamento e RAG
│   ├── icon.png              # Logo da aplicação
│   └── __pycache__/          # Cache de compilação
├── .env                      # Variáveis de ambiente (API keys, etc.)
├── .gitignore                # Arquivos ignorados pelo Git
├── Dockerfile                # Configuração para containerização
└── requirements.txt          # Dependências do projeto
```

---

## 🚀 Como rodar localmente

1. **Clone o repositório**

\`\`\`bash
git clone https://github.com/seu-usuario/boardia.git
cd boardia/app
\`\`\`

2. **Instale as dependências**

\`\`\`bash
pip install -r requirements.txt
\`\`\`

3. **Adicione seus manuais**

Coloque os arquivos \`.pdf\` dos jogos na pasta \`rulebooks/\` com nomes no formato:

\`\`\`
nome_do_jogo.pdf
\`\`\`

Exemplo: \`zombicide.pdf\`, \`unstable_unicorns.pdf\`

4. **Execute o app**

\`\`\`bash
streamlit run app.py
\`\`\`

---

## 🧠 Como funciona o assistente

O `chat_page.py` utiliza um sistema de RAG (Retrieval-Augmented Generation) para buscar trechos relevantes do manual e gerar respostas contextualizadas. O carregamento do manual é feito com `PyMuPDFLoader`, e os chunks são indexados com FAISS.

---

## 📦 Tecnologias utilizadas

- Python 3.13
- Streamlit
- LangChain
- FAISS
- PyMuPDF
- Base64 + HTML/CSS para visualização

---

## 🛠️ Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues, sugerir melhorias ou enviar pull requests.

---
