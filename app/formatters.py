from html import escape

from app.schemas import CodeReviewResult, ReviewIssue


def render_review_text(review: CodeReviewResult) -> str:
    positives = (
        "\n".join(f"- {item}" for item in review.positives)
        if review.positives
        else "- Явных сильных сторон в текущем фрагменте мало."
    )
    issues = (
        "\n".join(_render_issue_text(issue) for issue in review.issues)
        if review.issues
        else "- Критичных проблем не найдено, но код все равно можно усилить."
    )

    return (
        "1. Краткая оценка\n"
        f"{review.summary}\n\n"
        "2. Что хорошо\n"
        f"{positives}\n\n"
        "3. Проблемы и риски\n"
        f"{issues}\n\n"
        "4. Улучшенная версия\n"
        f"{review.improved_code}\n\n"
        "5. Объяснение для джуна\n"
        f"{review.junior_explanation}\n\n"
        "6. Мини-задание\n"
        f"{review.practice_task}"
    )


def render_review_messages_html(review: CodeReviewResult) -> list[str]:
    messages = [
        _render_html_section("1. Краткая оценка", escape(review.summary)),
        _render_html_section("2. Что хорошо", _render_html_bullets(review.positives)),
    ]

    messages.extend(_render_issue_messages(review.issues))

    messages.append(
        _render_html_section(
            "4. Улучшенная версия",
            f"<pre>{escape(review.improved_code)}</pre>",
        )
    )
    messages.append(_render_html_section("5. Объяснение для джуна", escape(review.junior_explanation)))
    messages.append(_render_html_section("6. Мини-задание", escape(review.practice_task)))
    return messages


def split_text_chunks(text: str, chunk_size: int = 3900) -> list[str]:
    chunks: list[str] = []
    remaining = text.strip()

    while remaining:
        if len(remaining) <= chunk_size:
            chunks.append(remaining)
            break

        split_at = remaining.rfind("\n", 0, chunk_size)
        if split_at == -1:
            split_at = chunk_size

        chunks.append(remaining[:split_at].strip())
        remaining = remaining[split_at:].strip()

    return chunks


def _render_issue_messages(issues: list[ReviewIssue], chunk_size: int = 3500) -> list[str]:
    if not issues:
        return [_render_html_section("3. Проблемы и риски", "Критичных проблем не найдено, но код все равно можно усилить.")]

    messages: list[str] = []
    buffer = ""

    for issue in issues:
        issue_block = _render_issue_html(issue)
        candidate = f"{buffer}\n\n{issue_block}".strip() if buffer else issue_block

        if len(candidate) > chunk_size and buffer:
            messages.append(_render_html_section("3. Проблемы и риски", buffer))
            buffer = issue_block
            continue

        buffer = candidate

    if buffer:
        messages.append(_render_html_section("3. Проблемы и риски", buffer))

    return messages


def _render_html_bullets(items: list[str]) -> str:
    if not items:
        return "Явных сильных сторон в текущем фрагменте мало."

    return "\n".join(f"• {escape(item)}" for item in items)


def _render_issue_text(issue: ReviewIssue) -> str:
    return (
        f"- [{issue.severity.value}] {issue.title}: {issue.details} "
        f"Рекомендация: {issue.recommendation}"
    )


def _render_issue_html(issue: ReviewIssue) -> str:
    severity_label = issue.severity.value.upper()
    title = escape(issue.title)
    details = escape(issue.details)
    recommendation = escape(issue.recommendation)

    return (
        f"• <b>[{severity_label}] {title}</b>\n"
        f"{details}\n"
        f"<b>Как улучшить:</b> {recommendation}"
    )


def _render_html_section(title: str, body: str) -> str:
    return f"<b>{escape(title)}</b>\n{body}"
