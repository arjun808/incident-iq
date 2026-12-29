---
id: RB-005
category: deployment
technology: CI/CD
---
# Deployment failure

## Symptoms
- Failed CI/CD pipeline
- Application health check failure
- New application version crashes on startup

## Possible causes
- Missing environment variables
- Dependency or build errors
- Incompatible database migration

## Investigation
- Inspect build and deployment logs
- Compare configuration with previous release
- Review migration and startup errors

## Remediation
- Correct missing configuration
- Fix build or compatibility issues
- Prepare a rollback to the last healthy release
- Require engineer approval before rollback