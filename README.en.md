# Agent Skills

[简体中文](README.md) · **English**

12 skills for working with AI on engineering decisions, software delivery, and technical research. The skill instructions are written in Chinese. Use them individually or combine them as a task moves from design to implementation and review.

## Try an example

Your team is building an annual report page. A central identity service already handles sign-in. Every test account you've seen has an email address ending in `.com`. Should the report page reject other domains?

| Stage | Ask your AI assistant | What to look for |
| --- | --- | --- |
| Design | Use `design-review` to check whether this restriction is justified. Don't write code yet. | Identify who verifies identity and which domains are allowed. The test accounts alone can't establish that rule. |
| Implementation | Use `development-delivery` to find out who this check might block. Keep the existing access controls. | Test an authorized user with a different allowed domain and a user without access. Check for both false rejections and unauthorized access. |
| Walkthrough | Use `code-walkthrough` to trace the code from sign-in to viewing the report. | Show what each step knows, where the access decision happens, and how to reproduce it. |

## Choose a skill

| Area | Skill | When to use it |
| --- | --- | --- |
| Engineering | [development-delivery](skills/development-delivery/SKILL.md) | Clarify requirements, challenge assumptions, implement changes, verify them independently, and look for related bugs. |
| Engineering | [git-delivery](skills/git-delivery/SKILL.md) | Choose the target branch, organize commits, and confirm which revision is under review. |
| Engineering | [release-watch](skills/release-watch/SKILL.md) | Observe a rollout without making changes and check whether the new behavior has taken effect. |
| Design | [design-review](skills/design-review/SKILL.md) | Find assumptions that could change a decision and compare alternatives. |
| Research | [technical-research](skills/technical-research/SKILL.md) | Check technical claims against papers, documentation, and open-source implementations. |
| Research | [experiment-design](skills/experiment-design/SKILL.md) | Design controlled experiments and check whether traffic replays or load tests are comparable. |
| Research | [data-analysis](skills/data-analysis/SKILL.md) | Align metric definitions, samples, and time windows, and identify missing data. |
| Research | [research-logic-review](skills/research-logic-review/SKILL.md) | Check whether the methods address the research question and the results support the conclusions. |
| Learning | [code-walkthrough](skills/code-walkthrough/SKILL.md) | Trace a single call to understand the implementation and its trade-offs. |
| Learning | [technical-notes](skills/technical-notes/SKILL.md) | Turn verified findings into reusable notes. |
| Reflection | [work-review](skills/work-review/SKILL.md) | Distinguish your decisions, team contributions, and observed outcomes. |
| Writing | [shuorenhua](skills/shuorenhua/SKILL.md) | Explain technical topics in clear, natural language. |

## Use the skills

Start with the `SKILL.md` for the skill you want. You can use it directly as task instructions or copy or symlink the entire skill directory into a location your client scans. Keep any bundled scripts and reference files with the skill.

On macOS or Linux, run the following from the repository root to install one skill. Change `name` to the directory name you want. The command skips any existing file, directory, or symlink with that name.

```sh
name=design-review
dest="$HOME/.agents/skills"
mkdir -p "$dest" &&
  test -f "$PWD/skills/$name/SKILL.md" &&
  if [ ! -e "$dest/$name" ] && [ ! -L "$dest/$name" ]; then
    ln -s "$PWD/skills/$name" "$dest/$name"
  fi
```

Codex and Antigravity can share `~/.agents/skills`. If your client doesn't detect that directory, set `dest` to `$HOME/.codex/skills` for Codex or `$HOME/.gemini/config/skills` for Antigravity, depending on your configuration. Avoid installing the same skill twice for one client. Keep the repository in place when using symlinks and check the skill list in a new session.

- Install `git-delivery` alongside `development-delivery` for Git operations. Use `development-delivery` when moving from `design-review` to implementation.
- When a release investigation moves from observation to troubleshooting, `release-watch` calls for `development-delivery`. Add `data-analysis` for complex metrics and `experiment-design` for controlled experiments as needed.

## Capabilities and permissions

- Independent testing and review require a client that supports separate sessions. If that capability is unavailable, identify which checks remain incomplete. A request for a plan or a read-only investigation grants no permission to edit or publish.
- This repository installs no global rules, background services, or Git hooks. You and your project choose where reports go, which models to use, and how to manage branches and reviews. Keep secrets and real user data out of shared materials.
- The [Git check script](skills/git-delivery/scripts/check_delivery.py) uses Git and the Python 3 standard library. Pass `--target <branch>` when a pull request, merge request, or project convention specifies a target. Otherwise, the script queries the remote's default branch. It fetches the target and updates the remote-tracking ref. It then checks whether your branch includes the latest target commit, counts your commits, and checks the diff for whitespace errors. It never pushes. Run the tests offline with `python3 -B -m unittest discover -s skills/git-delivery/tests`.

## License

[Apache License 2.0](LICENSE)
