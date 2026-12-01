# Release process

Edit release.json and the corresponding releases/vX.Y.Z.md via reviewed PR. A push to main that changes release.json (or a manual dispatch on main) runs catalog tests and metadata validation at the event commit. Only the separate publish job receives contents: write. It creates the tag at that exact SHA and publishes via GitHub CLI using GITHUB_TOKEN. No PAT or catalog tool execution.

Existing tags or releases cause a failure rather than an overwrite. If tag creation succeeds but publication fails, inspect the existing tag and workflow log; a maintainer must resolve the partial release manually. Never delete or move an existing tag automatically. Use a new version for future releases. Repository rules or token restrictions may block publishing. Initial release is a prerelease.

The workflow does not automatically publish on every catalog update. Review and merge of release metadata is the publication decision. CI does not certify factual accuracy or security.
