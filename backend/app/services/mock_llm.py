
import re

from app.services.llm_provider import LLMProvider


class MockLLM(LLMProvider):

    def generate(self, prompt: str) -> str:

        question_marker = "User Question:"

        question = (
            prompt.split(question_marker, 1)[-1]
            .split("Answer:", 1)[0]
            .strip()
            .lower()
        )

        # Handle annual leave questions
        if "annual leave" in question:

            # Find each retrieved source in the prompt
            source_blocks = re.finditer(
                r"\[Source\s+(\d+)\](.*?)(?=\[Source\s+\d+\]|User Question:|$)",
                prompt,
                re.IGNORECASE | re.DOTALL
            )

            for block in source_blocks:

                source_id = block.group(1)
                source_text = block.group(2)

                # Extract the actual annual leave policy sentence
                match = re.search(
                    r"Employees are entitled to\s+\d+\s+paid annual leave days per calendar year\.",
                    source_text,
                    re.IGNORECASE
                )

                if match:
                    answer = match.group(0)

                    return (
                        f"{answer}\n"
                        f"Source: [Source {source_id}]."
                    )

        return (
            "I could not find the answer "
            "in the provided documents."
        )
