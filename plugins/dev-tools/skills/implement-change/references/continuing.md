# Continuing a multi-PR change

Phases 3 and 6 are in [`delegation.md`](delegation.md): read it before step 2.

When the user asks to continue an approved spec (Phase 0 sends you here), you do not re-plan: the README is the approved spec, and its §6 says what is left.

1. **Find the record and its state.** Read the README, its §6, the RESULT files already written and the index row. A PR is delivered when its PR is merged into its planned base. The PR's own metadata is the source of truth: `gh pr list --state merged --head <branch> --base <base>`. Branch ancestry (`git branch -r --merged origin/<base>` after `git fetch origin`) is only positive evidence: a squash or rebase merge leaves the branch out of that list, so its absence never proves that a PR is unmerged.
2. **Clean up first.** List `git worktree list`. Remove the worktrees of this change whose branches are pushed and have no uncommitted work, under the same rules as Phase 6. A worktree with uncommitted work is reported, not removed.
3. **Find the next wave** — every planned PR whose dependencies are all merged and which is not delivered or open. If none is ready because a PR it depends on is still open, say which one and stop: never start a PR on top of unmerged work. If every PR is delivered, say so; the change is complete once the closing PR is merged.
4. **Ask before creating anything.** Show the user the PRs of this wave and the branches and worktrees it will create, and wait for a yes: the consent given at the gate covered the first wave's branches, not this one's. If the user declines, create nothing.
5. **Branches from the fresh base.** Only after that yes, every PR of the wave gets its branch cut from `origin/<base>` after `git fetch origin`, so it contains everything merged so far — the first one in this checkout (switching to it only if this checkout has no uncommitted work; otherwise in a worktree too), the others in worktrees, as in Phase 3. If PR 1 is merged, the spec is already in every new branch: give the agents the path inside their own working directory. If PR 1 is still open, the spec is not in the new branches: give the agents the absolute path of the approved spec in the checkout that holds PR 1's branch, as in Phase 3, and never copy it into their worktree.
6. **Then Phase 3 to Phase 6, as always**, for this wave only.
