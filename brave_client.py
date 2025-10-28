import requests
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv


load_dotenv()

BRAVE_BASE_URL = "https://api.search.brave.com/res/v1/web/search"


class BraveClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("BRAVE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "BRAVE_API_KEY doit être définie dans les variables d'environnement"
            )

        self.base_url = BRAVE_BASE_URL

    def search(
        self,
        query: str,
        country: str = "FR",
        ui_lang: str = "fr-FR",
        count: int = 5,
        safesearch: str = "off",
    ) -> Dict:
        """Effectue une recherche via l'API Brave Search."""
        headers = {
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": self.api_key,
        }

        params = {
            "q": query,
            "country": country,
            "ui_lang": ui_lang,
            "count": count,
            "safesearch": safesearch,
        }

        try:
            response = requests.get(
                BRAVE_BASE_URL, headers=headers, params=params, timeout=30
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la recherche Brave: {str(e)}")
            return {"web": {"results": []}}

    def get_results(self, query: str, count: int = 5) -> List[Dict]:
        """Récupère les résultats de recherche formatés."""
        results = self.search(query, count=count)

        formatted_results = []
        if "web" in results and "results" in results["web"]:
            for item in results["web"]["results"]:
                formatted_results.append(
                    {
                        "title": item.get("title", ""),
                        "url": item.get("url", ""),
                        "description": item.get("description", ""),
                    }
                )

        return formatted_results
