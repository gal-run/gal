# Sources

Every source below was fetched on 20 December 2026 and answered with HTTP 200, except where a line says otherwise. The study
reads them as primary sources for how the kernel works; it does not quote them as authority for anything else.

## How the Linux kernel collaborates

| Source | Used for |
|---|---|
| [Submitting patches](https://docs.kernel.org/process/submitting-patches.html) | patch form, trailers (`Signed-off-by`, `Reviewed-by`, `Acked-by`, `Tested-by`, `Fixes`, `Link`), the Developer Certificate of Origin |
| [A guide to the Kernel Development Process](https://docs.kernel.org/process/development-process.html) and [How the development process works](https://docs.kernel.org/process/2.Process.html) | the release cycle, the merge window, release candidates, subsystem trees and the integration tree |
| [Posting patches](https://docs.kernel.org/process/5.Posting.html) | patch series, versions, where patches are posted and reviewed |
| [The MAINTAINERS file](https://docs.kernel.org/process/maintainers.html) | areas, maintainers, reviewers, status, the paths each covers |
| [Pull requests](https://docs.kernel.org/maintainer/pull-requests.html) | how a maintainer sends a tree upward |
| [Email clients info for Linux](https://docs.kernel.org/process/email-clients.html) | that patches travel as plain-text email |
| [AI Coding Assistants](https://docs.kernel.org/process/coding-assistants.html) and the [v7.1 edition](https://www.kernel.org/doc/html/v7.1/process/coding-assistants.html) | who may sign off (only a human), the `Assisted-by` tag as of the v7.1 documentation |
| [LWN: docs: remove Assisted-by references](https://lwn.net/Articles/1099653/) | the 2026 Maintainers Summit consensus to deprecate that tag; whether the removal has merged was not confirmed |
| [LWN: On the use of LLM assistants for kernel development](https://lwn.net/Articles/1032612/) and [Toward a policy for machine-learning tools in kernel development](https://lwn.net/Articles/1049830/) | how the policy was argued |
| [Developer Certificate of Origin](https://developercertificate.org/) | the text a sign-off certifies |

## Tools around the lists

| Source | Used for |
|---|---|
| [public-inbox design notes](https://public-inbox.org/design_notes.html) | how a mailing list is stored as git repositories, the layout H6 reproduces |
| [b4](https://b4.docs.kernel.org/) | how a series is fetched, reviewed and applied from a list |
| [git send-email](https://git-scm.com/docs/git-send-email) | how a series is posted |
| lore.kernel.org | the kernel's public list archive. A plain request returned HTTP 403 on 20 December, so no hypothesis reads it by crawling; H2 reads only the `Link:` trailers in the commits. |

## The kernel's history

`torvalds/linux` mainline at git.kernel.org, read as a bare clone; the commit that each measurement reads is pinned in its data
file.

## GAL VC

The `galvc/enterprise` and `gal-run/gal` repositories on GAL VC (Gitea), each read at a pinned commit; the forge's pull request
records through its API, read-only. GitHub is a read-only mirror and is not read.
