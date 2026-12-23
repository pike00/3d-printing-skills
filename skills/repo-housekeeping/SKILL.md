---
name: repo-housekeeping
description: Use for authorized Git publication, version tags, device submodule wiring, pointer bumps, and reproducible pinned updates of 3D-print projects. Not for CAD authoring or slicing.
---

# Maintain and publish a print project

## Decide what to publish

- Work in the active Git checkout and preserve unrelated changes. Confirm the
  authorized delivery boundary: editing, committing, opening a review, merging,
  and deploying are distinct. Creating a model, render or slice grants none of
  those actions by itself.
- Keep the editable source authoritative and regenerate assets reproducibly.
  Include only intended source, documentation and approved artifacts. Check the
  outgoing files, history and commit metadata for credentials, personal or health
  data, internal endpoints, and private workspace or account details. Use a
  private destination unless the user explicitly authorizes public publication.
- Follow the project's branch policy, required checks and review. Do not bypass
  hooks, force-push shared history, or move a published release tag. Choose a new
  tag that distinguishes a printable checkpoint from work in progress.

## If the parent tracks devices as submodules

1. Publish the device commit and its authorized tag first. Confirm the device
   remote contains the intended commit. A new device must have a verified
   release and any required renders before it becomes a printable checkpoint.
2. Add the submodule using the authorized remote, or update the recorded pin.
   Refresh the parent index only when the project has one. Review the exact
   gitlink and `.gitmodules` change before publishing the parent.
3. Update an authorized deployment checkout only when its tree and submodules
   are clean and not divergent. Fast-forward the parent to the reviewed commit,
   then reproduce its exact pins:

   ```sh
   git submodule sync --recursive
   git submodule update --init --recursive
   git submodule status --recursive
   ```

   Stop on missing, conflicting, uninitialized or wrong pins; don't reset,
   auto-commit local work, or use `--remote` to chase branch tips. Use Git for
   repository replication; don't substitute file-level synchronization.

Use [create-model](../create-model/SKILL.md) for source geometry and renders, or
[print-prep](../print-prep/SKILL.md) for files-only slicing.
