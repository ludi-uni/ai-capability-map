# Package publisher evidence — Phase 1.1

Checked 2026-12-02 JST. For each of the four documented candidates, compare the upstream install instructions, the registry entry at an explicit release version, and the upstream publishing configuration. Record release-specific provenance where the registry exposes it.

| Registry package | Upstream documentation and publishing configuration | Release-specific evidence |
|---|---|---|
| PyPI `docling` 2.155.0 | [Installation](https://docling-project.github.io/docling/getting_started/installation/) · [docling-project/docling publish workflow](https://github.com/docling-project/docling/blob/4335cd36b13d927a3d3bc71d6b08e351251e6ff4/.github/workflows/pypi.yml) | [PyPI release](https://pypi.org/project/docling/2.155.0/#files) reports Trusted Publishing and a PyPI Publish attestation for `docling-2.155.0-py3-none-any.whl`. The attestation identifies the linked repository, workflow and commit. This release packages Docling as a metapackage. |
| PyPI `playwright` 1.65.3 | [Playwright Python installation](https://playwright.dev/python/docs/library#installation) · [microsoft/playwright-python publish workflow](https://github.com/microsoft/playwright-python/blob/ac446742fb7703105365fa01ace4e9a8023175f2/.github/workflows/publish.yml) | [PyPI release](https://pypi.org/project/playwright/1.65.3/#files) reports Trusted Publishing and a PyPI Publish attestation for `playwright-1.65.3-py3-none-win_amd64.whl`. It identifies the linked Python publishing repository, workflow and commit. |
| PyPI `qdrant-client` 1.20.0 | [Qdrant SDK listing](https://qdrant.tech/documentation/interfaces/) · [qdrant/qdrant-client publish workflow at v1.20.0](https://github.com/qdrant/qdrant-client/blob/v1.20.0/.github/workflows/python-publish.yml) | [PyPI release](https://pypi.org/project/qdrant-client/1.20.0/#files) links the same Python client repository and reports that its release files were uploaded without Trusted Publishing. The tagged workflow uses a PyPI API token. No registry attestation was observed for this release. |
| npm `@qdrant/js-client-rest` 1.20.0 | [Qdrant SDK listing](https://qdrant.tech/documentation/interfaces/) · [qdrant/qdrant-js release workflow](https://github.com/qdrant/qdrant-js/blob/2a3b4bcdb642c233a4f72acfd8c6920d26eca068/.github/workflows/release.yaml) | [Registry version metadata](https://registry.npmjs.org/@qdrant%2fjs-client-rest/1.20.0) links the JS repository and `packages/js-client-rest`. The [registry attestation bundle](https://registry.npmjs.org/-/npm/v1/attestations/@qdrant%2fjs-client-rest@1.20.0) contains a SLSA statement whose subject is this package version and whose workflow, tag and commit match the linked release configuration. |

The four rows support the package-to-project relationships. The two Qdrant packages are SDK clients and the evidence applies to their client repositories. The versions are evidence samples and do not set recommended or minimum versions.

## Artifact checks

Checked 2026-12-02 JST. Downloaded one exact file per mapping from the registry and computed its digest over the archive bytes. All four digests matched the corresponding version's registry metadata. The archives were neither installed nor run.

| Artifact | Computed digest | Provenance verification |
|---|---|---|
| `docling-2.155.0-py3-none-any.whl` | SHA-256 `37dd8d713fe0961b6ad6c9ade62b19a572a85b440644e8f3c717d415dda925d8` | PASS. PyPI Publish attestation verified for `docling-project/docling`. |
| `playwright-1.65.3-py3-none-win_amd64.whl` | SHA-256 `679ef01e2b5af0d46338945614abb1d9243bba6c89a541ea1683140f25582cb4` | PASS. PyPI Publish attestation verified for `microsoft/playwright-python`. |
| `qdrant_client-1.20.0-py3-none-any.whl` | SHA-256 `0ab261197a497d16f3bf8a663c22e994f485c9fd7212d3c8b07c1a9de32fc152` | Unavailable. The [PyPI provenance endpoint for this wheel](https://pypi.org/integrity/qdrant-client/1.20.0/qdrant_client-1.20.0-py3-none-any.whl/provenance) returned HTTP 404. |
| `js-client-rest-1.20.0.tgz` | SHA-512 `361bd6e33deb6f161cd5efa4b07722e6113cbcd0696e2e58a01ef3dddcda55cb243367a5ecefdec4d8397dc94037e1b93179ff4d1c7645c89ef184d7a3661076` | PASS. The SLSA attestation verified for the Qdrant JS release workflow at `refs/tags/v1.20.0`. The signed subject's package URL and SHA-512 matched the downloaded archive. |

For PyPI, compare each archive's SHA-256 with `urls[].digests.sha256` in the version's JSON response. Verify the local wheel against the registry's PEP 740 provenance file with [pypi-attestations](https://pypi.org/project/pypi-attestations/) 0.0.32 and Sigstore 4.6.0:

```sh
pypi-attestations verify pypi --repository https://github.com/docling-project/docling \
  --provenance-file docling-2.155.0-py3-none-any.whl.provenance docling-2.155.0-py3-none-any.whl
pypi-attestations verify pypi --repository https://github.com/microsoft/playwright-python \
  --provenance-file playwright-1.65.3-py3-none-win_amd64.whl.provenance playwright-1.65.3-py3-none-win_amd64.whl
```

For npm, compare the archive's SHA-512 with `dist.integrity` in the version metadata. Verify the SLSA bundle with [Sigstore JS](https://docs.sigstore.dev/language_clients/javascript/) 4.1.1 using issuer `https://token.actions.githubusercontent.com` and exact certificate URI `https://github.com/qdrant/qdrant-js/.github/workflows/release.yaml@refs/tags/v1.20.0`. Then compare its signed subject `pkg:npm/%40qdrant/js-client-rest@1.20.0` and SHA-512 against the package and archive.

The checks apply to the four files listed above. The lookup helper's identity flags still describe what that invocation verifies. See the [separate OSV implementation review](osv-independent-review-plan.md). Dependency coverage remains open.
