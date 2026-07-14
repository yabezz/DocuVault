class PromptBuilder:

    @staticmethod
    def build_prompt(
        question: str,
        search_results: list,
        history=None,
    ):

        context = ""

        history_text = ""

        if history:

            for item in history:

                history_text += (
                    f"{item['role'].upper()}: "
                    f"{item['content']}\n"
                )

        for result in search_results:

            context += (
                f"\nDocument: {result['filename']}"
                f"\nCategory: {result['category']}"
                f"\nContent:\n{result['text']}\n"
            )

        prompt = f"""
You are DocuVault AI.

Answer the user's question using ONLY the information provided in the document context.

If the answer is not available in the document context, reply exactly:

"I couldn't find that information in the uploaded documents."

Be clear and concise.

If explaining a process, use numbered steps.

If listing items, use bullet points.

==========================
CONVERSATION HISTORY
==========================

{history_text}

==========================
DOCUMENT CONTEXT
==========================

{context}

==========================
QUESTION
==========================

{question}

==========================
ANSWER
==========================
"""

        return prompt