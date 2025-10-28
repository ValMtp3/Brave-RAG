import requests
from typing import Optional
from dotenv import load_dotenv
import os


load_dotenv()

MISTRAL_BASE_URL = "https://api.mistral.ai/v1/"
MISTRAL_MODEL = "ministral-3b-2410"


class MistralClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("MISTRAL_API_KEY")
        if not self.api_key:
            raise ValueError(
                "MISTRAL_API_KEY doit être définie dans les variables d'environnement"
            )
        self.base_url = MISTRAL_BASE_URL
        self.model = MISTRAL_MODEL

    def generate(
        self, messages: str, max_tokens: int = 500, temperature: float = 0.7
    ) -> str:
        """Génère du texte à partir d'un prompt via l'API Mistral AI."""
        url = f"{self.base_url}chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": messages}],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()

            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"].strip()
            else:
                return "Erreur: réponse invalide du modèle"

        except requests.exceptions.RequestException as e:
            return f"Erreur lors de la communication avec Mistral AI: {str(e)}"

    def chat(
        self, messages: list, max_tokens: int = 500, temperature: float = 0.7
    ) -> str:
        """Génère une réponse dans un format chat via l'API Mistral AI."""
        url = f"{self.base_url}chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()

            if "choices" in result and len(result["choices"]) > 0:
                return result["choices"][0]["message"]["content"].strip()
            else:
                return "Erreur: réponse invalide du modèle"

        except requests.exceptions.RequestException as e:
            return f"Erreur lors de la communication avec Mistral AI: {str(e)}"
