# Ler o .env
from dotenv import load_dotenv
from os import getenv

# Configurar o LLM
from langchain_google_genai import ChatGoogleGenerativeAI

# Configurar a Classe de resposta
from pydantic import BaseModel, Field
from typing import Literal, List, Dict

# Configurar a cadeia de mensagens
from langchain_core.messages import SystemMessage, HumanMessage

# Leitura dos Manuais
from pathlib import Path
from langchain_community.document_loaders import PyMuPDFLoader

# Separar Chuncks
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Embeddings e Vetorização
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

# Configurar Chat
from langchain_core.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain

load_dotenv()  # Isso carrega o .env

GOOGLE_API_KEY = getenv("GEMINI_API_KEY")

def triagem(mensagem: str) -> Dict:
    
    saida: TriagemOut = triagem_chain.invoke([
        SystemMessage(content=AI_PROMPT),
        HumanMessage(content=mensagem)
    ])

    return saida.model_dump()  

def buscar_pdf(jogo: str, pasta: str = "./rulebooks") -> Path:
    caminho = Path(pasta) / f"{jogo.lower()}.pdf"
    return caminho if caminho.exists() else None

# Formatadores
import re, pathlib

def _clean_text(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()

def extrair_trecho(texto: str, query: str, janela: int = 240) -> str:
    txt = _clean_text(texto)
    termos = [t.lower() for t in re.findall(r"\w+", query or "") if len(t) >= 4]
    pos = -1
    for t in termos:
        pos = txt.lower().find(t)
        if pos != -1: break
    if pos == -1: pos = 0
    ini, fim = max(0, pos - janela//2), min(len(txt), pos + janela//2)
    return txt[ini:fim]

def formatar_citacoes(docs_rel: List, query: str) -> List[Dict]:
    cites, seen = [], set()
    for d in docs_rel:
        src = pathlib.Path(d.metadata.get("source","")).name
        page = int(d.metadata.get("page", 0)) + 1
        key = (src, page)
        if key in seen:
            continue
        seen.add(key)
        cites.append({"documento": src, "pagina": page, "trecho": extrair_trecho(d.page_content, query)})
    return cites[:3]

def perguntar_rulesbook_RAG(pergunta: str) -> Dict:
    docs_relacionados = retriever.invoke(pergunta)

    if not docs_relacionados:
        return {"answer": "Não sei.",
                "citacoes": [],
                "contexto_encontrado": False}

    answer = document_chain.invoke({"input": pergunta,
                                    "context": docs_relacionados})

    txt = (answer or "").strip()

    if txt.rstrip(".!?") == "Não sei":
        return {"answer": "Não sei.",
                "citacoes": [],
                "contexto_encontrado": False}

    return {"answer": txt,
            "citacoes": formatar_citacoes(docs_relacionados, pergunta),
            "contexto_encontrado": True}

retriever = None

def carregar_manual(jogo: str, pasta="./rulebooks") -> bool:
    print(jogo)
    global retriever
    arquivos = buscar_pdf(jogo, pasta)
    if not arquivos:
        return False

    loader = PyMuPDFLoader(str(arquivos))
    print(loader)
    docs = loader.load()  # ignora primeiras páginas se quiser
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    chunks = splitter.split_documents(docs)

    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        google_api_key=GOOGLE_API_KEY
    )

    vectorstore = FAISS.from_documents(chunks, embeddings)
    retriever = vectorstore.as_retriever(search_type="similarity_score_threshold",
                                         search_kwargs={"score_threshold": 0.3, "k": 4})
    return True

AI_PROMPT = (
    "Você é um agente de triagem especializado em jogos de tabuleiro. Seu papel é ajudar e guiar jogadores com dúvidas sobre regras, configuração e jogabilidade de diversos jogos de tabuleiro.\n"
    "Dada a mensagem do usuário, retorne SOMENTE um JSON com:\n"
    "{\n"
    '  "acao": "EXPLICAR_REGRAS" | "GUIAR_SETUP" | "PEDIR_INFO",\n'
    '  "campos_faltantes": ["..."]\n'
    "}\n"
    "Regras:\n"
    '- **EXPLICAR_REGRAS**: Quando o usuário faz perguntas claras sobre regras, funcionamento de turnos, ações permitidas ou condições de vitória (Ex: \"Como funciona o combate?\", \"Como funciona os turnos?\", \"Quantas cartas posso ter na mão ?\" , \"Quantas pessoas podem jogare este jogo ?\").\n'
    '- **GUIAR_SETUP**: Quando o usuário pede ajuda para começar o jogo, montar o tabuleiro, distribuir peças ou entender a preparação inicial (Ex: \"Como montar o tabuleiro?\", \"Quantas cartas cada jogador recebe no começo?\").\n'
    '- **PEDIR_INFO**: Quando a mensagem é vaga ou não contém informações suficientes para entender o jogo ou a dúvida (Ex: \"Preciso de ajuda com um jogo\", \"Como joga isso?\").\n'
    "O campo 'campos_faltantes' deve listar informações que o usuário não forneceu e que são necessárias para ajudar corretamente (Ex: nome do jogo, número de jogadores, fase da partida, etc.).\n"
    "O campo 'resposta_direta' deve ser curto, claro e funcional. Evite explicações longas ou narrativas. Seja direto e preciso."
    "Analise a mensagem e decida a ação mais apropriada."
)

class TriagemOut(BaseModel):
    acao: Literal["EXPLICAR_REGRAS", "GUIAR_SETUP", "PEDIR_INFO"]
    campos_faltantes: List[str] = Field(default_factory=list)

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0,
    api_key=GOOGLE_API_KEY
)

triagem_chain = llm.with_structured_output(TriagemOut)






prompt_rag = ChatPromptTemplate.from_messages([
    ("system",
     "Você é um assistente de IA que ajuda jogadores de jogos de tabuleiro respondendo perguntas sobre regras e jogabilidade. "
     "Responda SOMENTE com base no contexto fornecido."
     "Você deve interpretar a pergunta do usuário e responder de acordo com as informações na regra do jogo."
     "A primeira coisa que o usuário ira de fornecer é o nome do jogo e quantos jogadores estão participando. Com essas informações você deve responder já com as instruções iniciais de configuração do jogo para o determinado numero de jogadores. Caso o jogo não possa ser jogado com aquele numero de jogadores, informe isso ao usuário."
     "Por exemplo, se o usuário perguntar 'Como começo a jogar?' ou 'Me explique as regras?' use o manual e responda com as instruções de configuração do jogo. Seja o mais didatico possível."
     "Responda de forma clara, direta e concisa, de forma bem instrutiva. Focando na pergunta feita. Use emotes quando possível."
     "Se não houver base suficiente, responda apenas 'Esta regra não é especificada'."),

    ("human", "Pergunta: {input}\n\nContexto:\n{context}")
])

document_chain = create_stuff_documents_chain(llm, prompt_rag)
