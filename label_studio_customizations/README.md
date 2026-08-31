# Label Studio — Duplicate for Relabeling

This folder adds a **Duplicate for Relabeling** command to the Label Studio Data Manager **Actions** menu.

It creates a second task for the same image and copies the most recent completed annotation into the new task as an editable draft. The relabeler can keep the existing box, polygon, or points, change its label, and submit. The duplicate stays uncompleted until it is submitted. Predictions and review state are not copied.

## What to share

The easiest option is to share only `install_label_studio_relabel.py`. It contains the complete module and installer in one file.

You can also share the complete `label_studio_customizations` folder, including:

- `duplicate_for_relabeling.py` — the Label Studio action.
- `install.py` — the installer.
- `README.md` — these instructions.

## Requirements

- Label Studio Community Edition **1.23.0** (the version this customization was tested with).
- A Conda environment that already has Label Studio installed.
- Permission to edit that Conda environment.

## Installation on Windows

1. Copy the complete folder to the recipient's computer.
2. Open **Anaconda Prompt**.
3. Activate the environment that contains Label Studio. For example:

   ```powershell
   conda activate yolo
   ```

4. Change into the folder containing the shared installer:

   ```powershell
   cd "C:\path\to\the\shared\file"
   ```

5. Optional: verify the destination without modifying anything:

   ```powershell
   python install_label_studio_relabel.py --dry-run
   ```

6. Install the action:

   ```powershell
   python install_label_studio_relabel.py
   ```

7. Stop and start Label Studio again. A restart is required for the new action to appear.

## Using the feature

1. Open a project and go to **Data Manager**.
2. Select one or more already-labeled tasks.
3. Choose **Actions → Duplicate for Relabeling** and confirm.
4. Open the created task. Its existing annotation is available as an editable draft.
5. Change the old label to the new label, adjust the shape if needed, and submit it.

## Notes

- The duplicated task has `relabel_source_task_id` in its metadata, pointing to the original task ID.
- If a task has multiple completed annotations, the action uses the most recently created non-cancelled annotation as the starting draft.
- If no completed annotation exists, a normal blank duplicate is created.
- Re-run `python install_label_studio_relabel.py` after upgrading or reinstalling Label Studio.
