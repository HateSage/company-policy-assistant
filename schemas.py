from pydantic import BaseModel,Field

class QuestionRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)

class Citation(BaseModel):
    doc_id: str
    section: str
    quote: str

class PolicyResponse(BaseModel):
    question: str
    answered: bool
    answer: str
    citations: list[Citation]

if __name__ == "__main__":
    citation = Citation(
        doc_id="01_annual_leave_policy",
        section="3",
        quote="Employees receive 20 working days."
    )

    print(citation)
    print(citation.model_dump())
    print(citation.model_dump_json())