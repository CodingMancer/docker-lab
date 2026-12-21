# Docker Lab — Project Plan

## Project Overview

A hands-on infrastructure engineering lab focused on learning Docker fundamentals, container networking, application deployment, and operational troubleshooting.

This project builds on experience from the [Ansible Infrastructure Lab](https://github.com/CodingMancer/infra-lab-ansible) while maintaining a separate, independently managed Docker learning environment.

## Learning Objectives

- Understand containers versus virtual machines.
- Build and manage Docker images.
- Run, inspect, troubleshoot, and remove containers.
- Understand container networking, ports, and volumes.
- Containerize a lightweight Python application.
- Explore multi-container communication and Docker Compose.
- Practice structured engineering workflows using Jira and GitHub Pull Requests.

## Planned Milestones

| Phase | Focus | Expected Outcome |
| ----- | ----- | ---------------- |
| 1 | Environment assessment & fundamentals | Docker environment reviewed; container lifecycle demonstrated |
| 2 | Python application containerization | Python application packaged into a working image |
| 3 | Container networking & Nginx | Reverse proxy and backend communicate through an isolated network |
| 4 | Docker Compose | Multi-container environment managed declaratively |
| 5 | Validation & troubleshooting | Health checks, failure diagnostics, and recovery exercises |

## Initial Architecture

```text
Developer / Docker CLI
         |
         v
     Docker Host
         |
         v
  Disposable Container
         |
         v
 Inspect, Logs, Exit Status
         |
         v
   Stop and Remove
```

Later milestones will introduce a Dockerized Python application, port mapping, and Nginx reverse proxy.

## Infrastructure Safety

- Preserve the existing Ansible-managed Ubuntu services.
- Select the Docker host before installation.
- Avoid conflicting host ports.
- Prefer native ARM64-compatible images where applicable.
- Avoid privileged containers and unnecessary host access.
- Keep secrets and machine-specific configuration out of Git.
- Obtain approval before infrastructure changes.

## Engineering Workflow

1. Create or select a Jira ticket.
2. Create a GitHub feature branch using the ticket key.
3. Implement and test one manageable change.
4. Document commands and observed results.
5. Open a Jira-linked Pull Request.
6. Review and merge after validation.

**Naming convention:**

- Branch: `feature/KAN-XX-description`
- Commit: `KAN-XX: Describe the change`
- PR: `KAN-XX: Describe the implementation`

Replace `KAN-XX` with the actual assigned Jira ticket key.

## Initial Definition of Success

The first milestone is complete when a Docker environment has been assessed, a disposable container has been operated safely, the key lifecycle concepts can be explained, and the work has been documented through a reviewed Pull Request.

## Future Direction

Expand into containerized applications, networking, Compose, automated validation, and eventually integration with broader infrastructure projects.

This is a learning environment, not a production deployment.
