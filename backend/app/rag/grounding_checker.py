
import re


class GroundingChecker:

    def check(self, answer: str, search_results: list, sources: list):

        if not sources:
            return False

        stop_words = {
            "employees", "employee", "company",
            "their", "they", "them", "this",
            "that", "with", "from", "have",
            "has", "are", "was", "were",
            "the", "and", "for", "per",
            "you", "your"
        }

        answer_words = {
            word
            for word in re.findall(r"\b\w+\b", answer.lower())
            if len(word) > 2 and word not in stop_words
        }

        if not answer_words:
            return False

        cited_text = []

        for source in sources:

            for result in search_results:

                payload = result["payload"]

                if (
                    payload["document_name"] == source["document"]
                    and payload["page_number"] == source["page"]
                ):
                    cited_text.append(payload["text"].lower())

        if not cited_text:
            return False

        source_text = " ".join(cited_text)

        matching_words = [
            word
            for word in answer_words
            if word in source_text
        ]

        match_ratio = len(matching_words) / len(answer_words)

        return match_ratio >= 0.50
