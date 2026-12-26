
import ollama


class LLM:

    def __init__(self, model_name="qwen3:4b"):

        self.model_name = model_name

    def generate_answer(self, question, context):

        if not context or not context.strip():

            return (
                "I could not find relevant information "
                "in the uploaded documents."
            )

        prompt = f"""
You are a document-based AI assistant.

Answer the user's question using ONLY the
provided document context.

Instructions:
1. Do not use outside knowledge.
2. Do not invent facts.
3. If the answer is not present in the context,
   clearly say that the information is not available.
4. Give a clear and simple answer.
5. Keep the answer relevant to the question.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            options={
                "temperature": 0.2
            }
        )

        return response["message"]["content"]
