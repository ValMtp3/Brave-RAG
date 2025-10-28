import gradio as gr
from lm_interface import MistralClient
from brave_client import BraveClient
from parser import WebParser
from utils import format_search_query_template, format_synthesis_prompt, format_response


class RAGApplication:
    def __init__(self):
        self.lm_client = MistralClient()
        self.brave_client = BraveClient()
        self.parser = WebParser()

    def process_query(self, user_prompt: str) -> str:
        """Traite une requête utilisateur via le pipeline RAG."""

        if not user_prompt.strip():
            return "Veuillez saisir une question."

        try:
            search_query_template = format_search_query_template(user_prompt)

            print("📝 Génération de la requête de recherche...")
            search_query = self.lm_client.generate(
                search_query_template, max_tokens=100
            )
            print(f"🔍 Requête générée: {search_query}")

            print("🌐 Recherche sur Brave Search...")
            results = self.brave_client.get_results(search_query, count=5)

            if not results:
                return "Aucun résultat trouvé pour cette recherche."

            print(f"📄 Parsing de {len(results)} pages web en parallèle...")
            enriched_results = self.parser.extract_content_batch(results, max_workers=5)

            if not enriched_results:
                return "Impossible d'extraire le contenu des pages web."

            print("🤖 Synthèse des informations...")
            synthesis_messages = format_synthesis_prompt(user_prompt, enriched_results)
            synthesis = self.lm_client.chat(
                synthesis_messages, max_tokens=1000, temperature=0.3
            )

            print("✅ Génération de la réponse finale...")
            formatted_response = format_response(synthesis, results)

            return formatted_response

        except Exception as e:
            return f"Erreur lors du traitement: {str(e)}"


def create_interface():
    """Crée l'interface Gradio."""
    app = RAGApplication()

    with gr.Blocks(title="Mistral RAG avec Brave Search") as demo:
        gr.Markdown("""
        # 🔍 Mistral RAG avec Brave Search

        Posez votre question et obtenez une réponse enrichie par une recherche web en temps réel.
        """)

        with gr.Row():
            with gr.Column(scale=5):
                user_input = gr.Textbox(
                    label="Votre question",
                    placeholder="Exemple: Quels sont les derniers développements en intelligence artificielle?",
                    lines=3,
                )

        with gr.Row():
            submit_btn = gr.Button(
                "Rechercher et synthétiser", variant="primary", scale=1
            )
            clear_btn = gr.Button("Effacer", scale=1)

        with gr.Row():
            output = gr.Textbox(label="Réponse", lines=20, interactive=False)

        submit_btn.click(
            fn=app.process_query,
            inputs=user_input,
            outputs=output,
        )

        clear_btn.click(
            fn=lambda: ("", ""),
            outputs=[user_input, output],
        )

    return demo


if __name__ == "__main__":
    demo = create_interface()
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
