
from app.rag.citation_validator import CitationValidator


# Simulated retrieved search results
search_results = [
    {
        "payload": {
            "document_name": "company_policy.pdf",
            "page_number": 1,
            "text": "Employees get 18 paid annual leave days."
        }
    },
    {
        "payload": {
            "document_name": "company_policy.pdf",
            "page_number": 2,
            "text": "Employees work Monday to Friday."
        }
    },
    {
        "payload": {
            "document_name": "company_policy.pdf",
            "page_number": 3,
            "text": "Employees must provide 30 days notice."
        }
    }
]


validator = CitationValidator()


# Test 1: Valid citation
answer = (
    "Employees get 18 paid annual leave days. "
    "[Source 1]"
)

result = validator.validate(
    answer,
    search_results
)

print("Test 1 - Valid citation:")
print(result)


# Test 2: Multiple citations
answer = (
    "Employees get 18 paid annual leave days. "
    "[Source 1] [Source 2]"
)

result = validator.validate(
    answer,
    search_results
)

print("\nTest 2 - Multiple citations:")
print(result)


# Test 3: Invalid citation
answer = (
    "Employees get 18 paid annual leave days. "
    "[Source 10]"
)

result = validator.validate(
    answer,
    search_results
)

print("\nTest 3 - Invalid citation:")
print(result)


# Test 4: No citation
answer = "Employees get 18 paid annual leave days."

result = validator.validate(
    answer,
    search_results
)

print("\nTest 4 - No citation:")
print(result)
