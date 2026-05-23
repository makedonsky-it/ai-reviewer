from enum import Enum

from pydantic import BaseModel, Field


class ReviewLevel(str, Enum):
    junior = "junior"
    middle = "middle"
    senior = "senior"


class IssueSeverity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class CodeReviewRequest(BaseModel):
    code: str = Field(
        min_length=10,
        max_length=15_000,
        description="Python code snippet to review.",
    )
    level: ReviewLevel = Field(default=ReviewLevel.junior)


class ReviewIssue(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    severity: IssueSeverity = Field(default=IssueSeverity.medium)
    details: str = Field(min_length=10)
    recommendation: str = Field(min_length=10)


class CodeReviewResult(BaseModel):
    summary: str = Field(min_length=10)
    positives: list[str] = Field(default_factory=list)
    issues: list[ReviewIssue] = Field(default_factory=list)
    improved_code: str = Field(min_length=1)
    junior_explanation: str = Field(min_length=20)
    practice_task: str = Field(min_length=10)


class CodeReviewResponse(BaseModel):
    provider: str
    model: str
    review: CodeReviewResult
