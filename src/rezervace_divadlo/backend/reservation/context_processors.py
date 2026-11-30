"""Template context shared by every page."""

from . import services

DRAFT_STEPS = ("reservation_form", "reservation_summary")


def active_draft(request):
    """The signed-in user's active DRAFT for the navbar timer and resume button (BR-09)."""
    draft = services.current_draft(getattr(request, "user", None))
    if draft is None:
        return {}
    match = request.resolver_match
    on_draft_step = bool(
        match and match.url_name in DRAFT_STEPS and match.kwargs.get("pk") == draft.pk
    )
    return {"active_draft": draft, "on_draft_step": on_draft_step}
