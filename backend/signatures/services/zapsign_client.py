import httpx
import logging

logger = logging.getLogger(__name__)

class ZapSignClient:
    def __init__(self, base_url: str, api_token: str):
        self.base_url = base_url.rstrip("/")
        self.api_token = api_token

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

    def create_document(self, name: str, pdf_url: str | None = None, base64_pdf: str | None = None, signers: list[dict] | None = None):
        """
        Cria um documento na ZapSign API
        
        Args:
            name: Nome do documento
            pdf_url: URL do arquivo PDF
            signers: Lista de signatários com nome e email
            
        Returns:
            dict: Resposta da API com open_id, token, status, etc.
        """
        payload = {"name": name}

        # A API da ZapSign aceita file_url OU base64_pdf (sandbox pode exigir base64)
        if base64_pdf:
            payload["base64_pdf"] = base64_pdf
        elif pdf_url:
            payload["file_url"] = pdf_url
            
        if signers:
            # Formatar signers conforme esperado pela API ZapSign
            formatted_signers = []
            for signer in signers:
                formatted_signers.append({
                    "name": signer.get("name"),
                    "email": signer.get("email"),
                    "action": "sign"  # Ação padrão para assinatura
                })
            payload["signers"] = formatted_signers
        
        url = f"{self.base_url}/docs/"
        
        try:
            logger.info(f"Criando documento na ZapSign: {name}")
            resp = httpx.post(url, headers=self._headers(), json=payload, timeout=30)
            resp.raise_for_status()
            result = resp.json()
            logger.info(f"Documento criado com sucesso: {result.get('open_id')}")
            return result
        except httpx.HTTPStatusError as e:
            logger.error(f"Erro HTTP ao criar documento: {e.response.status_code} - {e.response.text}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Erro de conexão ao criar documento: {e}")
            raise

    def get_document_status(self, open_id: str):
        """
        Obtém o status de um documento
        
        Args:
            open_id: ID do documento na ZapSign
            
        Returns:
            dict: Status do documento
        """
        url = f"{self.base_url}/docs/{open_id}/"
        
        try:
            resp = httpx.get(url, headers=self._headers(), timeout=20)
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            logger.error(f"Erro ao obter status do documento {open_id}: {e.response.status_code}")
            raise
        except httpx.RequestError as e:
            logger.error(f"Erro de conexão ao obter status: {e}")
            raise
