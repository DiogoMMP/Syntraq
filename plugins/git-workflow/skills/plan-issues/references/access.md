# Access — MCP, CLI, Chrome

How to test each access, and how to create and link issues with it. The commands are for Bash. Use the first one that has the right account and can write in the place.

## 1. MCP connector

Look for the tools with the client's tool search (`github issue`, `jira`, `atlassian`). None → next access.

- **Test:** ask the connector who it is signed in as (GitHub: a "get me" tool; Jira: `getJiraCurrentUser`), then read the repository or project and its issues. "Not found" on a repository that exists means this account has no access.
- **Never reconnect or change a connector's account** to make it work: go to the next access.
- **Tools change between versions.** Read the schema of the ones you find before using them. If there is no tool for a relation (blocked-by, sub-issue) or for the board, do that part with the next access.

**Jira** (Atlassian's connector; names may differ in others): `searchJiraIssuesUsingJql` to read, `createJiraIssue`, `editJiraIssue`, `transitionJiraIssue` for the status, `lookupJiraAccountId` or `listJiraIssueAssignableUsers` for people, `listJiraIssueLinkTypes` and `createJiraIssueLink` for links. Read the project's issue types and required fields before the first create.

- Large piece → Epic, or whatever the project uses as parent; the week → Sprint; blocked-by → the link type "Blocks".
- **The direction of a Jira link is easy to get wrong.** Create the first "Blocks" link, read the issue back, and confirm that the blocked one says "is blocked by". Only then create the others.

## 2. GitHub CLI

- **Test:** `gh auth status` lists the accounts. For the one that belongs to the project, `gh api user -q .login` and `gh repo view <owner>/<repo> --json viewerPermission,hasIssuesEnabled,visibility`. To set labels, assignees and relations, `viewerPermission` must be `TRIAGE`, `WRITE`, `MAINTAIN` or `ADMIN`; to create labels, `WRITE` or more.
- **Another signed-in account:** select it inside each command, in exactly this form, the login check included:

  ```bash
  T="$(command gh auth token --user <login>)" && [ -n "$T" ] && GH_TOKEN="$T" command gh api user -q .login
  ```

  `command` matters: some users have a `gh` shell function that picks an account per folder, and without it the function wins over your `GH_TOKEN`. The two checks matter too: with an empty token, `gh` silently uses its active account. Do not run `gh auth switch`, which changes the account everywhere, and never print the token. A script does not inherit the shell's account: pass it `GH_TOKEN` and check the login from inside it.
- **Titles, bodies and labels never go in the command as text.** A title such as ``Remove `make clean` `` in double quotes runs `make clean`. Write the title and the body to files outside the repository with the `Write` tool, and pass them as below; put labels and field values in single quotes.
- **Create** (relations by issue number or URL; needs a recent `gh`, so check `gh issue create --help` for `--blocked-by` and `--parent`):

  ```bash
  gh issue create -R <owner>/<repo> --title "$(cat <title file>)" --body-file <body file> --label '<a>,<b>' --assignee <login> --blocked-by 12,13 --parent 10
  ```

  `--template` only fills the body from a Markdown template. For an issue form (`.yml`), write the body with the form's sections as `###` headings, and add the labels and type the form would add.
- **Change:** `gh issue edit <n>` with `--title`, `--body-file`, `--add-label`, `--add-assignee`, `--add-blocked-by`, `--add-sub-issue`, `--parent` and their `--remove-…` counterparts.
- **Older `gh`:** the same through the API. Both take the issue's database id (`gh api repos/<o>/<r>/issues/<n> -q .id`), not its number: `gh api -X POST repos/<o>/<r>/issues/<blocked>/dependencies/blocked_by -F issue_id=<id of the blocker>` and `gh api -X POST repos/<o>/<r>/issues/<parent>/sub_issues -F sub_issue_id=<id of the child>`.
- **The board** needs the `project` permission, which `gh` does not have by default (`gh auth status` shows the scopes). Without it, do only the board in Chrome, or give the user the commands to run themselves. `gh auth refresh -s project` changes the **active** account and refuses to run while `GH_TOKEN` is set, so for another account it is `gh auth switch --user <login>`, the refresh, and the switch back. With it: `gh project item-add <number> --owner <owner> --url <issue url>`, then `gh project item-edit <number> --owner <owner> --url <issue url> --field 'Status' --value 'Ready'`, one field per call.
- **Weeks (iteration field):** `gh` cannot create one, so that is done in the project's settings, in Chrome or by the user. To set it, get the ids of the iterations and use `--iteration-id <id>` in place of `--value` (by name it is refused):

  ```bash
  gh api graphql -f query='query($o:String!,$n:Int!){repositoryOwner(login:$o){... on ProjectV2Owner{projectV2(number:$n){fields(first:50){nodes{... on ProjectV2IterationField{name configuration{iterations{id title startDate}}}}}}}}}' -f o=<owner> -F n=<number>
  ```

- **Pace:** one at a time with about a second between them. GitHub slows down accounts that create many things quickly; on a rate-limit error, wait the time it says.

## 3. The user's Chrome

For when the other two do not reach the place, or for the part they cannot do. Use the browser extension's tools, following the client's own rules for it, in a new tab. Not an isolated browser, which is not signed in.

- **Test:** open the repository or the Jira project and read, on the page, which account is signed in. Signed out, or another account → ask the user to sign in, change it or accept the invitation themselves. Never type a password.
- **Create:** in GitHub, open `https://github.com/<owner>/<repo>/issues/new` with `title`, `labels`, `assignees`, `milestone`, `projects` and `template` in the address, encoded, and put the body in the form (a long address is refused). A 404 here can mean that the account may not use one of the parameters, not that it cannot see the repository: try again with only `title` and `template`, and look at the form before submitting. In Jira, use the *Create* button.
- **Text boxes** may continue lists and checkboxes by themselves when text is typed: paste or set the whole text at once, and compare what the page shows with the document before submitting.
- **Relations:** on the open issue, *Relationships* in the sidebar for blocked-by, blocking and parent. In Jira, *Link work item* → "is blocked by". Choose from the list by number, because titles look alike ("Week 1" also matches "Week 10").
- **Many issues:** do the first one step by step; after it is confirmed, go in small groups and check the list between them.
- **Check at the end** on a reloaded page: a page that has not been reloaded can show what was typed and not what was saved.
