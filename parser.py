import requests
from bs4 import BeautifulSoup
import trafilatura
from typing import Optional, List, Dict
from concurrent.futures import ThreadPoolExecutor, as_completed


class WebParser:
    def __init__(self, timeout: int = 10):
        self.timeout = timeout

    def parse_with_trafilatura(self, url: str) -> Optional[str]:
        """Extrait le contenu principal d'une page web avec Trafilatura."""
        try:
            html_content = requests.get(url, timeout=self.timeout).text

            extracted = trafilatura.extract(
                html_content,
                include_comments=False,
                include_tables=True,
                no_fallback=False,
                favor_recall=True,
                with_metadata=False,
                deduplicate=True,
                target_language="fr",
            )

            return extracted
        except Exception as e:
            print(f"Erreur Trafilatura pour {url}: {str(e)}")
            return None

    def parse_with_bs4(self, url: str) -> Optional[str]:
        """Extrait le contenu d'une page web avec BeautifulSoup."""
        try:
            html_content = requests.get(url, timeout=self.timeout).text

            soup = BeautifulSoup(html_content, "lxml")

            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()

            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = " ".join(chunk for chunk in chunks if chunk)

            return text[:5000]

        except Exception as e:
            print(f"Erreur BeautifulSoup pour {url}: {str(e)}")
            return None

    def extract_content(self, url: str) -> Optional[str]:
        """Extrait le contenu d'une URL en essayant d'abord Trafilatura, puis BeautifulSoup."""
        content = self.parse_with_trafilatura(url)

        if not content or len(content.strip()) < 100:
            content = self.parse_with_bs4(url)

        return content

    def extract_content_batch(
        self, results: List[Dict], max_workers: int = 5
    ) -> List[Dict]:
        """Extrait le contenu de plusieurs URLs en parallèle."""
        enriched_results = []

        def process_single_result(result: Dict) -> Optional[Dict]:
            """Traite un seul résultat en utilisant directement BeautifulSoup pour éviter les problèmes de threading."""
            url = result.get("url", "")
            if not url:
                return None

            content = self.parse_with_bs4(url)
            if content:
                return {**result, "content": content[:1500]}
            return None

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_result = {
                executor.submit(process_single_result, result): result
                for result in results
            }

            for future in as_completed(future_to_result):
                try:
                    enriched_result = future.result()
                    if enriched_result:
                        enriched_results.append(enriched_result)
                except Exception as e:
                    original_result = future_to_result[future]
                    print(
                        f"Erreur lors du parsing de {original_result.get('url', 'unknown')}: {str(e)}"
                    )

        return enriched_results
