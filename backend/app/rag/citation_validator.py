
import re


class CitationValidator:

    def validate(self, answer: str, search_results: list):

        # Find all source IDs mentioned in the answer
        cited_ids = re.findall(
            r"\[Source\s+(\d+)\]",
            answer,
            re.IGNORECASE
        )

        sources = []
        invalid_source_ids = []

        seen_sources = set()

        for source_id in cited_ids:

            # Convert source ID into a zero-based list index
            index = int(source_id) - 1

            # Check whether this source exists
            if index < 0 or index >= len(search_results):

                invalid_source_ids.append(source_id)
                continue

            payload = search_results[index]["payload"]

            document_name = payload["document_name"]
            page_number = payload["page_number"]

            source_key = (
                document_name,
                page_number
            )

            # Avoid duplicate document/page citations
            if source_key not in seen_sources:

                seen_sources.add(source_key)

                sources.append({
                    "document": document_name,
                    "page": page_number
                })

        return {
            "sources": sources,
            "invalid_source_ids": invalid_source_ids
        }
