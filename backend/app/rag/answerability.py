import re


class AnswerabilityChecker:

    def check(self, question: str, search_results: list):

        if not search_results:
            return False

        stop_words = {
            "what", "when", "where", "which",
            "how", "many", "does", "do",
            "the", "and", "for", "are",
            "company", "policy", "about",
            "their", "there", "with", "from",
            "get"
        }

        question_words = {
            word
            for word in re.findall(r"\b\w+\b", question.lower())
            if len(word) > 3 and word not in stop_words
        }

        if not question_words:
            return False

        for result in search_results:

            document_text = result["payload"]["text"].lower()

            matching_words = [
                word
                for word in question_words
                if word in document_text
            ]

            match_ratio = (
                len(matching_words) / len(question_words)
            )

            if match_ratio >= 0.60:
                return True

        return False