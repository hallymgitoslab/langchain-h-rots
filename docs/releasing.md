# Release and integration listing

## PyPI Trusted Publishing

Configure the PyPI publisher with:

- Project: `langchain-h-rots`
- Owner: `hallymgitoslab`
- Repository: `langchain-h-rots`
- Workflow: `publish.yml`
- Environment: `pypi`

No PyPI token is needed. The [publishing workflow](../.github/workflows/publish.yml) builds and validates distributions and tests the installed wheel before publishing in an isolated OIDC-enabled job.

The initial workflow push bootstraps version 0.1.0 once. Subsequent releases use a published GitHub release tagged `v<version>` or a manual workflow run on main with the exact version. Release commits must be ancestors of main. Use a new version for each subsequent publication; PyPI does not allow overwriting an uploaded distribution.

## Release checklist

1. Verify the upstream H-ROTS dependency is available on PyPI.
2. Review the changes, bump the version in `pyproject.toml`, and ensure CI passes.
3. Create and publish a matching GitHub release (e.g. `v0.1.1`), or dispatch the publishing workflow on main with the exact version.
4. Verify installation from PyPI and update the README as needed.
5. Submit an [integration listing request](https://github.com/langchain-ai/docs/issues/new?template=06-integration-submission.yml) under the current [LangChain publishing guide](https://docs.langchain.com/oss/python/contributing/publish-langchain).

Suggested listing: H-ROTS, Python, document_transformers, package langchain-h-rots, source hallymgitoslab/langchain-h-rots. Approval is not guaranteed.
