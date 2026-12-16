# .github

Organisation-wide defaults for `GEG-ETHZ`.

- **`profile/README.md`** is the text on the
  [organisation page](https://github.com/GEG-ETHZ).
- **`.github/ISSUE_TEMPLATE/`** holds the default issue forms: Task, Bug, Feature and
  Topic. Every repository without its own `.github/ISSUE_TEMPLATE/` folder uses them.
  Each form sets the issue type and adds the issue to the
  [GEG-AI board](https://github.com/orgs/GEG-ETHZ/projects/7). Blank issues are off.
- **`.github/workflows/gitleaks.yml`** scans a repository's full history for secrets.
  An organisation ruleset requires it on pull requests in every repository it targets,
  so no repository pins gitleaks in its own CI. Why, and how to set it up:
  `computing/code/secrets.md` in the `geg-ops` repository.
- **`.github/workflows/python-check.yml`** is the CI for Python projects: it runs
  `just check`. A project calls it from its own workflow, pinned to a commit of this
  repository. The check is cancelled after 20 minutes; a project with slow tests raises
  that with the `timeout-minutes` input. `just` comes from the project's own `uv.lock`.
  How projects use it: `computing/code/quality-gates.md` in the `geg-ops` repository.
- **`.github/workflows/pr-description.yml`** checks a pull request against the commit
  rules: no AI attribution in the description or the commit messages, and no emoji in
  the title or the commit messages. It takes emoji out of the title itself; a commit
  message with emoji fails. It also checks that the description names the pull
  request's issue (`Closes #12`, `Part of #12`), reading it again for up to 10 minutes
  so a line added after opening counts; Dependabot's pull requests are exempt.
  An organisation ruleset runs it in every repository. The emoji rule is
  `scripts/no_gitmoji.py`, a copy of `tests/no_gitmoji.py` in the `geg-ops` repository.
  The rules: `computing/code/commits.md` in the `geg-ops` repository.

How the board, issue types and forms are meant to be used is documented in
`planning/` in the `geg-ops` repository (team members only).

To change a form, change it here. `scripts/check_issue_forms.py` runs on every pull
request and checks that each form sets an issue type, that Task is the first form, and
that blank issues stay off. A repository that adds its own
`.github/ISSUE_TEMPLATE/` folder stops getting these forms, so do not add one unless
that repository really needs different forms.
