# The public monorepo of GAL (everything public around gal-run, one tree). This repository's own settings, as code: the repository, its default-branch protection and its security alerts.
# Changes to them are made here and applied with Terraform, not in the GitHub settings page.
#
# The provider token comes from GITHUB_TOKEN in the environment of the run, never from a file. The state backend is
# configured by the environment as well (backend.tf). Cost: none (a public repository on the organization's plan).
#
# What it makes:
#   - the repository, public, issues and discussions on (questions and corrections from readers are part of the method),
#     wiki and projects off, archived (never deleted) if Terraform ever destroys it;
#   - the default branch cannot be deleted or force-pushed, with no bypass;
#   - vulnerability alerts on.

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
  description  = "GAL, in public: research, data, code and specifications, one tree. Starts with open research on agent configuration."
  homepage_url = "https://gal.run"
  visibility   = "public"

  has_issues      = true
  has_discussions = true
  has_projects    = false
  has_wiki        = false

  # The first commit is pushed from the research working copy, so the history starts with the research itself.
  auto_init = false

  allow_merge_commit     = false
  allow_squash_merge     = true
  allow_rebase_merge     = false
  delete_branch_on_merge = true

  topics = ["agent-configuration", "ai-agents", "agents-md", "agent-skills", "mcp", "harness-engineering", "research", "monorepo"]

  archive_on_destroy = true

  lifecycle {
    prevent_destroy = true
  }
}

resource "github_repository_vulnerability_alerts" "research" {
  repository = github_repository.research.name
  enabled    = true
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
