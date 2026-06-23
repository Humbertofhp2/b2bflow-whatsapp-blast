import os
import logging
import requests
from dotenv import load_dotenv
from supabase import create_client, Client

# Configuração de Logs para auditoria do fluxo
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - [%(levelname)s] - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

# Inicialização das configurações
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
ZAPI_INSTANCE_ID = os.getenv("ZAPI_INSTANCE_ID")
ZAPI_TOKEN = os.getenv("ZAPI_TOKEN")
ZAPI_CLIENT_TOKEN = os.getenv("ZAPI_CLIENT_TOKEN")

# Validação básica de ambiente
if not all([SUPABASE_URL, SUPABASE_KEY, ZAPI_INSTANCE_ID, ZAPI_TOKEN]):
    logging.critical("Erro crítico: Variáveis de ambiente ausentes no arquivo .env!")
    exit(1)

def conectar_supabase() -> Client:
    """Estabelece a conexão com o cliente Supabase."""
    try:
        return create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        logging.error(f"Erro ao conectar ao Supabase: {str(e)}")
        raise e

def buscar_contatos(supabase_client: Client) -> list:
    """Busca até 3 contatos cadastrados na tabela 'contatos'."""
    try:
        logging.info("Buscando contatos no Supabase...")
        # Buscando id, nome e telefone limitando a 3 registros
        resposta = supabase_client.table("contatos") \
            .select("id, nome, telefone") \
            .limit(3) \
            .execute()
        
        contatos = resposta.data
        logging.info(f"Sucesso! Encontrado(s) {len(contatos)} contato(s).")
        return contatos
    except Exception as e:
        logging.error(f"Falha ao consultar tabela no Supabase: {str(e)}")
        return []

def enviar_mensagem_zapi(nome: str, telefone: str) -> bool:
    """Envia a mensagem exata exigida pelo desafio através da API da Z-API."""
    url = f"https://api.z-api.io/instances/{ZAPI_INSTANCE_ID}/token/{ZAPI_TOKEN}/send-text"
    
    headers = {
        "Content-Type": "application/json"
    }
    # Caso a Z-API exija Client-Token em seu plano
    if ZAPI_CLIENT_TOKEN:
        headers["Client-Token"] = ZAPI_CLIENT_TOKEN

    # Texto exato solicitado no desafio da b2bflow
    mensagem_exata = f"Olá, {nome} tudo bem com você?"
    
    payload = {
        "phone": telefone,
        "message": mensagem_exata
    }

    try:
        logging.info(f"Enviando mensagem para {nome} ({telefone})...")
        resposta = requests.post(url, json=payload, headers=headers, timeout=10)
        
        if resposta.status_code in [200, 201]:
            logging.info(f"Mensagem enviada com sucesso para {nome}!")
            return True
        else:
            logging.error(f"Erro Z-API ({resposta.status_code}): {resposta.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        logging.error(f"Falha de rede ao tentar comunicação com Z-API: {str(e)}")
        return False

def executor_principal():
    """Fluxo principal de execução ponta a ponta."""
    logging.info("Iniciando Desafio de Automação b2bflow...")
    
    try:
        supabase_client = conectar_supabase()
        lista_contatos = buscar_contatos(supabase_client)
        
        if not lista_contatos:
            logging.warning("Nenhum contato encontrado ou erro ao processar lista.")
            return

        for contato in lista_contatos:
            nome = contato.get("nome")
            # Remove caracteres não numéricos se necessário, mas mantém string
            telefone = str(contato.get("telefone")).strip()
            
            if nome and telefone:
                enviar_mensagem_zapi(nome, telefone)
            else:
                logging.warning(f"Contato ignorado devido a dados incompletos: {contato}")
                
    except Exception as e:
        logging.critical(f"Falha catastrófica na execução: {str(e)}")

if __name__ == "__main__":
    executor_principal()