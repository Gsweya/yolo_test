"""A Label Studio Data Manager action for creating fresh relabeling tasks.

Install this module in ``label_studio/data_manager/actions`` of the Label
Studio environment. The latest completed annotation is copied as an editable
draft, so the new task opens with the existing label geometry visible but is
not counted as already completed.
"""

from copy import deepcopy

from core.permissions import all_permissions
from data_manager.actions import DataManagerAction
from django.db import transaction
from django.db.models import Prefetch
from tasks.models import Annotation, AnnotationDraft, Task
from webhooks.models import WebhookAction
from webhooks.utils import emit_webhooks_for_instance


def duplicate_for_relabeling(project, queryset, **kwargs):
    """Create task copies with the latest label available as an editable draft."""
    user = kwargs["request"].user

    # The latest completed annotation is used as the starting point. A draft
    # keeps the duplicate in the "not completed" queue until the relabeler
    # changes the label and submits it.
    source_tasks = (
        queryset.select_related("file_upload")
        .prefetch_related(
            Prefetch(
                "annotations",
                queryset=Annotation.objects.filter(was_cancelled=False).order_by("-created_at"),
            )
        )
        .order_by("id")
    )
    duplicated_tasks = []

    with transaction.atomic():
        for source in source_tasks.iterator(chunk_size=500):
            duplicate_meta = deepcopy(source.meta) if source.meta is not None else {}
            duplicate_meta["relabel_source_task_id"] = source.id
            duplicate = Task.objects.create(
                project=project,
                data=deepcopy(source.data),
                meta=duplicate_meta,
                file_upload=source.file_upload,
                updated_by=user,
                overlap=project.maximum_annotations,
            )
            duplicated_tasks.append(duplicate)

            source_annotation = next(iter(source.annotations.all()), None)
            if source_annotation:
                AnnotationDraft.objects.create(
                    task=duplicate,
                    user=user,
                    result=deepcopy(source_annotation.result) if source_annotation.result is not None else [],
                    lead_time=source_annotation.lead_time,
                )

    if duplicated_tasks:
        emit_webhooks_for_instance(
            project.organization,
            project,
            WebhookAction.TASKS_CREATED,
            duplicated_tasks,
        )

    count = len(duplicated_tasks)
    return {
        "processed_items": count,
        "detail": (
            f"Created {count} relabeling task(s). The latest completed annotation is copied as an editable draft; "
            "predictions and review state are not copied."
        ),
    }


actions: list[DataManagerAction] = [
    {
        "entry_point": duplicate_for_relabeling,
        "permission": all_permissions.tasks_create,
        "title": "Duplicate for Relabeling",
        "order": 20,
        "experimental": False,
        "dialog": {
            "title": "Duplicate selected tasks for relabeling?",
            "text": (
                "This creates new tasks with the same images and metadata. The latest completed annotation "
                "will be copied as an editable draft, so you can change its label before submitting. "
                "Predictions and review state will not be copied."
            ),
            "type": "confirm",
        },
    }
]
