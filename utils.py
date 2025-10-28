from typing import List, Dict
import json


def load_search_examples() -> List[Dict]:
    """Charge les exemples de prompts de recherche."""
    try:
        with open("datasets/search_prompt_examples.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def format_search_query_template(user_prompt: str) -> str:
    """Crée un prompt pour générer une requête de recherche à partir d'une question utilisateur."""
    template = f"""Tu es un assistant IA. Ta tâche est de transformer la question de l'utilisateur en une requête de recherche optimale.

Question de l'utilisateur: {user_prompt}

Réponds UNIQUEMENT avec la requête de recherche optimale, sans explication supplémentaire ou formatage.
"""
    return template


def format_synthesis_prompt(user_prompt: str, search_results: List[Dict]) -> List[Dict]:
    """Crée le prompt pour la synthèse des résultats de recherche."""
    context = "\n\n".join(
        [
            f"Source {i + 1} - {result.get('title', 'Sans titre')}\n{result.get('content', result.get('description', ''))}"
            for i, result in enumerate(search_results)
        ]
    )

    messages = [
        {
            "role": "system",
            "content": "Tu es une IA qui synthétise des informations provenant de plusieurs sources. Réponds de manière claire.",
        },
        {
            "role": "user",
            "content": f"""Question: {user_prompt}

Sources web:
{context}

Synthétise les informations pertinentes pour répondre à la question. Cite tes sources avec des numéros [1], [2], etc. Ne génère pas de section sources séparée.
""",
        },
    ]

    return messages


def format_response(synthesis: str, results: List[Dict]) -> str:
    """Formate la réponse finale avec les liens sources."""
    if "Sources :" in synthesis:
        return synthesis

    sources_section = "\n\nSources :\n"
    for i, result in enumerate(results, 1):
        sources_section += (
            f"[{i}] {result.get('title', 'Sans titre')} - {result.get('url', '')}\n"
        )

    return synthesis + sources_section
