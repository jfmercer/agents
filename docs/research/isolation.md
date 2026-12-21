# What does local isolation protect during parallel work?

Use a linked worktree per trusted worker to separate edits. When workers need
different permissions, use a separate local Docker Sandbox per worker. To keep
local secrets private, start without a host workspace and clone a reviewed
revision inside the VM. [Git worktrees][git] · [Docker workspaces][files]

This comparison covers local `sbx` on [Apple silicon with macOS 14 or later](https://docs.docker.com/sandboxes-cli/install/).
It describes documented behavior, without a runtime test.

## What workers share

- **Git.** Each linked checkout has its own files, index and HEAD. Objects,
  most refs (including branch tips) and, by default, repository configuration
  are shared. A worker can change shared refs even when its checkout stays
  clean. Git adds no process, filesystem permission or network policy.
  Workers running under the same account retain whatever access the host
  grants them to sibling directories and [credential helpers](https://git-scm.com/doc/credential-helpers)
  such as macOS Keychain. [Git worktree details][git]
- **Docker.** Each microVM has a private filesystem and Docker daemon.
  By default, `sbx run` shares the current directory read-write. Two VMs
  mounting the same directory can overwrite each other's changes. Deletions
  persist on the host. Clone mode directs edits to a private volume but
  still exposes the original repository read-only, including ignored and
  untracked files such as `.env`. [Architecture][arch] · [Workspace modes][files]
- **Other host access.** Check the skills mount explicitly. Docker's
  [security guide][security] describes its default as read-only in the text
  and writable in the diagram. A forwarded SSH agent can sign requests.
  Local MCP servers can act with host permissions. Review both before
  granting access. [Security model][security]

## Which requests can leave?

The [host proxy][arch] enforces outbound TCP rules. Unmatched connections
are denied, but kits and policies can already allow destinations even with
the Locked Down preset. Check effective rules and the [network log][net].
[Credential injection][auth] can keep tokens on the host while authorizing
matching requests. A worker can still exercise that authority, and OAuth
passthrough can expose actual tokens. Scope service permissions separately.

## Cancellation and evidence

1. For host workers, stop and verify the worker and its children separately.
   [Worktree removal][git] cleans up files and normally refuses dirty trees.
   For local VMs, explicitly [stop the sandbox][life]. A background sandbox
   can outlive a session. Its files survive a stop.
2. Before cleanup, retain the base and result commit IDs, a [diff](https://git-scm.com/docs/git-diff),
   [status including untracked files](https://git-scm.com/docs/git-status),
   test output and any network decisions outside the worker. Fetch private
   clone commits or [copy artifacts out][files] before removing the VM.
3. Verify external effects separately. A diff cannot show an API call,
   and a network allow decision cannot prove it succeeded. Neither cleanup
   mechanism reverses a remote push or cancels a remote job. [Network logs][net] ·
   [Sandbox lifecycle][life] · [Git cleanup][git]

[git]: https://git-scm.com/docs/git-worktree
[arch]: https://docs.docker.com/sandboxes/architecture/
[files]: https://docs.docker.com/sandboxes/workspaces/
[security]: https://docs.docker.com/sandboxes/security/
[net]: https://docs.docker.com/sandboxes/network-access/
[auth]: https://docs.docker.com/sandboxes/credentials/injection/
[life]: https://docs.docker.com/sandboxes/lifecycle/
