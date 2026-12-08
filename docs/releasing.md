# Release and integration listing

1. Verify the package name is available on PyPI and confirm that the upstream H-ROTS dependency version is published.
2. Ensure CI passes and review the version in `pyproject.toml`.
3. Build and validate artifacts using `python -m build` and `python -m twine check dist/*`.
4. Configure PyPI Trusted Publishing for this repository before publishing. Use a dedicated release workflow and a protected publishing environment where appropriate. No publishing workflow or credentials are configured by this initial commit.
5. Publish the reviewed artifacts, verify a clean installation from PyPI, and update the README installation instructions.
6. Submit an [integration listing request](https://github.com/langchain-ai/docs/issues/new?template=06-integration-submission.yml), subject to the current [LangChain publishing guide](https://docs.langchain.com/oss/python/contributing/publish-langchain).

Suggested listing: H-ROTS, Python, document_transformers, package langchain-h-rots, source hallymgitoslab/langchain-h-rots. Approval is not guaranteed.
