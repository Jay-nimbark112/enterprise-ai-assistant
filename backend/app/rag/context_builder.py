
class ContextBuilder:

    def build_context(self, search_results):

        context_parts = []

        for index, result in enumerate(search_results, start=1):

            payload = result["payload"]

            document_name = payload["document_name"]
            page_number = payload["page_number"]
            text = payload["text"]

            context_part = (
                f"[Source {index}]\n"
                f"Document: {document_name}\n"
                f"Page: {page_number}\n"
                f"Content:\n{text}"
            )

            context_parts.append(context_part)

        return "\n\n".join(context_parts)

    def build_prompt(self, question, context):

        prompt = f"""
You are an Enterprise AI Assistant.

Answer the user's question using ONLY the provided context.

Rules:
1. Do not invent information.
2. If the answer is not present in the context,
   say that you could not find the answer in the documents.
3. Cite sources using their exact source IDs.
4. Never create a source ID that does not exist in the context.
5. Cite only sources that support your answer.
6. Keep the answer clear and concise.

Context:
{context}

User Question:
{question}

Answer:
"""

        return prompt.strip()
