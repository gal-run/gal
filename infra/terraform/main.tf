# The public monorepo of GAL (everything public around gal-run, one tree). This repository's own settings, as code:
# the repository, its default-branch protection and its security settings. Changes to them are made here and applied
# with Terraform, not in the GitHub settings page.
#
# The provider token comes from GITHUB_TOKEN in the environment of the run, never from a file. The state backend is
# configured by the environment as well (backend.tf). Cost: none (a public repository on the organization's plan).
#
# What it makes:
#   - the repository, public, a read-only copy of GAL VC's gal-run/gal: issues, discussions, wiki and projects off (readers send
#     questions and corrections to the patch list, CONTRIBUTING.md), archived (never deleted) if Terraform ever destroys it;
#   - the default branch cannot be deleted or force-pushed, with no bypass;
#   - secret scanning with push protection and vulnerability alerts on; Dependabot security updates off, because they open pull
#     requests and pull requests are off (a maintainer makes the fix from the alert, on GAL VC);
#   - GitHub Actions off, so no pull request can run code with this repository's credentials; should Actions ever be
#     turned on, its token is read-only and cannot approve pull requests.
#
# Not here, because the provider has no argument for it (integrations/terraform-provider-github v6.13.0): pull requests off.
# GitHub added the repository setting in February 2026 (REST has_pull_requests, pull_request_creation_policy). It is set by hand in
# Settings > General > Features > Pull requests, by a maintainer, logged as
# IAC_EXCEPTION="no provider argument for has_pull_requests (integrations/github v6.13.0)", and bring it here when the provider has it.
#
# Also not here, because the provider has no resource for it yet (pull request integrations/terraform-provider-github#2969,
# open): private vulnerability reporting, turned on on 10 Dec 2026 with
#   gh api -X PUT repos/gal-run/gal/private-vulnerability-reporting
# and read back with the same path and no -X. Move it here when the provider supports it.

terraform {
  required_version = ">= 1.6"
  required_providers {
    github = {
      source  = "integrations/github"
      version = "~> 6.0"
    }
  }
}

variable "owner" {
  description = "The GitHub organization that owns the repository."
  type        = string
  default     = "gal-run"
}

variable "name" {
  description = "Repository name."
  type        = string
  default     = "gal"
  validation {
    condition     = can(regex("^[a-z0-9][a-z0-9._-]{0,99}$", var.name))
    error_message = "A repository name is lower-case letters, digits, dot, underscore and hyphen."
  }
}

provider "github" {
  owner = var.owner
  # token: GITHUB_TOKEN in the environment. Never written here.
}

resource "github_repository" "research" {
  name         = var.name
  description  = "GAL, the Governing Agentic Layer: open research, data, specifications and code from GAL Runtime, in one tree. Starts with research on agent configuration."
  homepage_url = "https://gal.run"
  visibility   = "public"

  has_issues      = false
  has_discussions = false
  has_projects    = false
  has_wiki        = false

  # The first commit is pushed from the research working copy, so the history starts with the research itself.
  auto_init = false

  allow_merge_commit     = false
  allow_squash_merge     = true
  allow_rebase_merge     = false
  delete_branch_on_merge = true

  topics = ["agent-configuration", "ai-agents", "agents-md", "agent-skills", "mcp", "harness-engineering", "research", "monorepo"]

  security_and_analysis {
    secret_scanning {
      status = "enabled"
    }
    secret_scanning_push_protection {
      status = "enabled"
    }
  }

  archive_on_destroy = true

  lifecycle {
    prevent_destroy = true
  }
}

resource "github_repository_vulnerability_alerts" "research" {
  repository = github_repository.research.name
  enabled    = true
}

resource "github_repository_dependabot_security_updates" "research" {
  repository = github_repository.research.name
  enabled    = false

  depends_on = [github_repository_vulnerability_alerts.research]
}

# Set before Actions is turned off, so the setting is in place if Actions is ever turned on again.
resource "github_workflow_repository_permissions" "research" {
  repository                       = github_repository.research.name
  default_workflow_permissions     = "read"
  can_approve_pull_request_reviews = false
}

resource "github_actions_repository_permissions" "research" {
  repository = github_repository.research.name
  enabled    = false

  depends_on = [github_workflow_repository_permissions.research]
}

resource "github_repository_ruleset" "default_branch" {
  name        = "default branch cannot be deleted or rewritten"
  repository  = github_repository.research.name
  target      = "branch"
  enforcement = "active"

  conditions {
    ref_name {
      include = ["~DEFAULT_BRANCH"]
      exclude = []
    }
  }

  rules {
    deletion         = true
    non_fast_forward = true
  }
}

output "repository_url" {
  value = github_repository.research.html_url
}
