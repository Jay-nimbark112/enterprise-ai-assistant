
from app.rag.grounding_checker import GroundingChecker


checker = GroundingChecker()


# Simulated retrieved chunks
search_results = [
    {
        "payload": {
            "document_name": "company_policy.pdf",
            "page_number": 1,
            "text": (
                "Employees are entitled to 18 paid annual "
                "leave days per calendar year."
            )
        }
    },
    {
        "payload": {
            "document_name": "company_policy.pdf",
            "page_number": 2,
            "text": (
                "Employees work Monday to Friday."
            )
        }
    }
]


# Test 1: Correct answer with correct citation
answer = (
    "Employees are entitled to 18 paid annual "
    "leave days per calendar year."
)

sources = [
    {
        "document": "company_policy.pdf",
        "page": 1
    }
]

result = checker.check(
    answer=answer,
    search_results=search_results,
    sources=sources
)

print("Test 1 - Supported answer:", result)


# Test 2: Unsupported answer with an existing citation
answer = (
    "Employees receive 30 paid annual leave days "
    "every calendar year."
)

sources = [
    {
        "document": "company_policy.pdf",
        "page": 2
    }
]

result = checker.check(
    answer=answer,
    search_results=search_results,
    sources=sources
)

print("Test 2 - Unsupported answer:", result)


# Test 3: No citation
answer = "Employees receive 18 paid annual leave days."

result = checker.check(
    answer=answer,
    search_results=search_results,
    sources=[]
)

print("Test 3 - No citation:", result)
