#!/usr/bin/env python
"""Install the Label Studio “Duplicate for Relabeling” action.

Run this file with the Python interpreter from the Conda environment where
Label Studio is installed, for example after ``conda activate yolo``:

    python install_label_studio_relabel.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ACTION_FILENAME = "duplicate_for_relabeling.py"

ACTION_SOURCE = r'''"""Data Manager action: duplicate a task with an editable relabeling draft."""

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
'''


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Show the install target without writing anything.")
    args = parser.parse_args()

    try:
        import label_studio
    except ImportError:
        print(
            "ERROR: Label Studio is not installed in this Python environment.\n"
            "Activate the Conda environment containing Label Studio (for example: conda activate yolo), "
            "then run this script again.",
            file=sys.stderr,
        )
        return 1

    target = Path(label_studio.__file__).resolve().parent / "data_manager" / "actions" / ACTION_FILENAME
    if not target.parent.is_dir():
        print(f"ERROR: Label Studio actions folder was not found: {target.parent}", file=sys.stderr)
        return 1

    print(f"Installing into: {target}")
    if args.dry_run:
        print("Dry run complete; no files were changed.")
        return 0

    try:
        target.write_text(ACTION_SOURCE, encoding="utf-8", newline="\n")
    except OSError as exc:
        print(f"ERROR: Could not install the action: {exc}", file=sys.stderr)
        return 1

    print("Installed successfully. Restart Label Studio to enable the new dashboard action.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
