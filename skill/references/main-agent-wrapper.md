# Maker wrapper

Before setup or update, verify that your agent profile has this wrapper or a local adaptation.

## Bootstrap prompt

```text
Create a small wrapper skill for setting up new teams and updating existing teams with https://github.com/ataian/generic-devteam.
Clone the Maker into your projects directory if it is not already there.
At the start of each invocation, run `git pull --ff-only` in that checkout.
Then read its current `skill/SKILL.md` and follow the Maker procedure for the requested setup or update.
On Windows, keep the full package outside skill discovery, expose only this wrapper to Windows, and load skill/references/install-in-windows.md before following the Linux steps.
Also trigger the wrapper for team rename and migration assessments.
For those assessments, read the Maker's setup and role-binding references, compare actual and intended bindings, and derive the required steps and approvals; do not treat the file updater as a migration tool.
```
