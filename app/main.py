from fastapi import Body, Depends, FastAPI, HTTPException, Query, status

from app.llm import get_llm_client
from app.llm.errors import LLMConfigurationError, LLMRequestError, LLMResponseError
from app.schemas import CodeReviewResponse, ReviewLevel
from app.services.code_review import CodeReviewService

app = FastAPI(
    title="AI Code Review Mentor",
    version="1.0.0",
    description="Backend service for AI-powered Python code reviews.",
)


def get_code_review_service() -> CodeReviewService:
    return CodeReviewService(get_llm_client())


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/review",
    response_model=CodeReviewResponse,
    summary="Review Python code",
    description="Accepts Python code as plain text for удобного ввода в Swagger UI.",
)
async def review_code(
    level: ReviewLevel = Query(
        default=ReviewLevel.junior,
        description="Target developer level for the review tone and depth.",
    ),
    code: str = Body(
        ...,
        media_type="text/plain",
        min_length=10,
        max_length=15_000,
        openapi_examples={
            "basic_function": {
                "summary": "Simple Python function",
                "value": "def add(a, b):\n    return a + b",
            }
        },
    ),
    service: CodeReviewService = Depends(get_code_review_service),
) -> CodeReviewResponse:
    try:
        review = await service.review_code(
            code=code,
            level=level,
        )
    except LLMConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except (LLMRequestError, LLMResponseError) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected server error: {exc}",
        ) from exc

    llm_client = get_llm_client()
    return CodeReviewResponse(
        provider=llm_client.provider_name,
        model=llm_client.model_name,
        review=review,
    )
