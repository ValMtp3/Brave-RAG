from profiler import RAGProfiler
from brave_client import BraveClient
from parser import WebParser
from lm_interface import MistralClient
from utils import format_synthesis_prompt, format_response


def test_rag_simple():
    profiler = RAGProfiler()

    brave_client = BraveClient()
    parser = WebParser()
    lm_client = MistralClient()

    user_prompt = "Quelle est la capitale de la France?"
    search_query = "capitale France"

    print(f"\n🎯 Question: {user_prompt}")
    print(f"🔍 Requête de recherche: {search_query}\n")

    try:
        with profiler.profile_step("1. Recherche Brave"):
            results = brave_client.get_results(search_query, count=5)
            print(f"📊 {len(results)} résultats trouvés")

        if not results:
            print("❌ Aucun résultat trouvé")
            profiler.print_report()
            return

        with profiler.profile_step("2. Parsing des pages web (parallèle)"):
            print(f"  📄 Parsing de {len(results)} pages en parallèle...")
            enriched_results = parser.extract_content_batch(results, max_workers=5)
            for result in enriched_results:
                print(
                    f"     ✅ {result.get('url', '')}: {len(result.get('content', ''))} caractères"
                )

        if not enriched_results:
            print("❌ Impossible d'extraire le contenu")
            profiler.print_report()
            return

        print(f"\n✅ {len(enriched_results)} pages extraites avec succès")

        with profiler.profile_step("3. Synthèse LLM"):
            synthesis_messages = format_synthesis_prompt(user_prompt, enriched_results)
            print(f"📨 Envoi de {len(synthesis_messages)} messages au LLM")
            synthesis = lm_client.chat(
                synthesis_messages, max_tokens=1000, temperature=0.3
            )
            print(f"💬 Synthèse générée: {len(synthesis)} caractères")

        with profiler.profile_step("4. Formatage de la réponse"):
            formatted_response = format_response(synthesis, results)

        print(f"\n{'=' * 80}")
        print("📝 RÉPONSE FINALE:")
        print(f"{'=' * 80}")
        print(
            formatted_response[:500] + "..."
            if len(formatted_response) > 500
            else formatted_response
        )
        print(f"{'=' * 80}\n")

        profiler.print_report()

    except Exception as e:
        print(f"❌ Erreur: {str(e)}")
        import traceback

        traceback.print_exc()
        profiler.print_report()


if __name__ == "__main__":
    test_rag_simple()
