---
name: roots-privacy
description: Clean and check a repository before it is published, or before writing in the .roots/ of a public one: private names, keys, e-mails, inner process. Use it when a repo is going to become public, when a push was stopped by the guard, when something private may already be out, or when somebody asks for more privacy. NOT for contributing to the seed (roots-pr) nor for reviewing code security.
---

# roots-privacy

Principles and reasons: `roots_seed.md` § *Privacy*. This is the procedure.

1. **Who can read it?** `roots-public-guard.py --visibility`.
2. **Is there a table of private names?** `git config roots.privateNames`. If not, ask the person where their private place is, and
   build it there with `roots-pseudonyms.py add`. Never inside a public repo.
3. **What is already out?** `roots-public-guard.py --audit`, also on the other branches that are published.
4. **Clean.** `roots-pseudonyms.py clean` shows; `--apply` changes the files. Run the project's tests afterwards. A key is revoked, not hidden.
5. **Read what is left, whole, as a stranger would.** Look for what no tool sees: a client described without being named, an account
   number, a date with an amount, an image. If a detail does not help the reader, take it out.
6. **Decide what shows.** Inner process that is worth seeing goes in `visible_roots`, with the reason. The person decides, not the agent.
7. **Leave the guard installed:** `roots-public-guard.py --install`. If they ask for more: `git config roots.privacy strict`.

Never: `--no-verify` by your own decision; repeating the private datum in a report, a commit message or a branch name; rewriting
history or deleting branches without an explicit yes. If something got out, tell the person what, since when and who could read it.
