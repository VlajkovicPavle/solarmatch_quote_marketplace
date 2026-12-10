import pytest

from marketplace.actions.accept_quote import accept_quote
from marketplace.models import Project, Quote
from marketplace.projects.models.enums import ProjectStatus
from marketplace.quotes.models.enums import QuoteStatus


@pytest.mark.django_db
def test_failure_to_close_restores_project_and_both_quotes(
    owned_project, submit_offer, monkeypatch
):
    # Arrange
    selected = submit_offer(owned_project)
    alternative = submit_offer(owned_project)
    original_timestamp = owned_project.updated_at
    original_revision = owned_project.revision

    def fail_close(project, **kwargs):
        assert project.status == ProjectStatus.CLOSED
        assert Quote.objects.get(pk=selected.pk).status == QuoteStatus.ACCEPTED
        assert Quote.objects.get(pk=alternative.pk).status == QuoteStatus.DECLINED
        raise RuntimeError("forced close failure")

    monkeypatch.setattr(Project, "save", fail_close)

    # Act and Assert
    with pytest.raises(RuntimeError, match="forced close failure"):
        accept_quote(
            owned_project.owner_id, owned_project.pk, selected.pk, selected.revision
        )

    # Assert
    owned_project.refresh_from_db()
    assert owned_project.status == ProjectStatus.OPEN
    assert owned_project.updated_at == original_timestamp
    assert owned_project.revision == original_revision
    for offer in (selected, alternative):
        stored = Quote.objects.get(pk=offer.pk)
        assert stored.status == QuoteStatus.PENDING
        assert stored.revision == offer.revision
