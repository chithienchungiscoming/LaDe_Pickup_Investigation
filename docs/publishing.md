# Publish the report and case study

## GitHub

1. Create a repository (suggested name: `lade-pickup-investigation`). For this public project, choose Public.
2. Extract the package. Upload the **contents** of its project folder to the repository root. `README.md`, `index.html`, `dashboard/` and `docs/` should be visible at the root, not inside another ZIP or wrapper folder.
3. Commit the files. If GitHub's browser uploader rejects `.github/`, use Git to include the workflow, or add `.github/workflows/check.yml` through the repository editor. It is a validation workflow, not a deployment requirement.
4. In repository **Settings → Pages**, choose **Deploy from a branch**, branch `main`, folder `/(root)`, then Save.
5. Open the URL GitHub displays after deployment. The root redirects to `dashboard/index.html`. Set that URL as the repository's Website and add it to README as **Live case study**.
6. Set `repositoryUrl` in `site-config.js` to the actual repository URL if using a custom domain. Standard project and account GitHub Pages URLs are detected automatically. A custom domain needs an explicit repository URL for the documentation link.

The saved PBIX is about 21.5 MB. Upload the binary as a file; do not open and resave it merely to rename it. Its supplied-package checksum is in `validation/release_manifest.json`. The workflow verifies that identity; a future intentional report revision needs an updated manifest and validation record.

## Connect the actual Power BI report

1. Open the delivered latest-input PBIX in Power BI Desktop, complete the runtime acceptance checklist, then publish that report to your Power BI Service workspace using your account.
2. In the Service report, use **File → Embed report → Publish to web (public)** if available and permitted by the tenant. This feature publishes the report and underlying data publicly; it is not a private sharing link.
3. Copy the HTTPS `https://app.powerbi.com/view?r=...` URL from the supplied embed code. Do not use a signed-in workspace URL, access token or password.
4. Paste that exact URL into the empty `powerBiEmbedUrl` string in root `site-config.js`. Do not paste the entire iframe HTML. Run `node validation/check_embed_config.cjs` before committing. Empty configuration keeps the download fallback; a nonempty invalid URL fails the configuration check.

5. Commit the setting. The website replaces the download fallback with a **Load interactive Power BI report** button and a separate-tab link. Clicking the button loads the actual report; it does not recreate measures in JavaScript.
6. Test the website signed out of Microsoft and run `docs/acceptance.md`. If the embedded report cannot be published under the account's settings, retain the honest download fallback; the case study remains usable.

No public embed URL is included in the delivered package. It must come from the owner's Power BI account. No deployment or signed-out report-runtime verification is claimed by this package.

## Preview locally

From the repository root:

```bash
python -m http.server 8000
```

Open `http://localhost:8000`. The case study contains fixed evidence from May–October. Selections inside the embedded report never change that narrative. Stop the local server with Ctrl+C.

## Before announcing the URL

- Confirm the Pages site, PBIX download and source links open.
- Check Navigation and the four analytical pages in the public report.
- Confirm that no personal credentials or private organizational data have been added.
- Keep raw/prepared CSVs out of Git; the distributed PBIX already includes its imported model.

References: [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages), [Power BI Publish to web](https://learn.microsoft.com/en-us/power-bi/collaborate-share/service-publish-to-web).

## Upload and Pages troubleshooting

Use a local Git client if hidden files are omitted by drag-and-drop. Confirm `.github/workflows/check.yml`, `.gitignore` and `.nojekyll` are committed. Keep the repository's existing branch name or select the branch actually uploaded; `main` in the instructions is an example of that choice.

Before pushing, run the package, preparation and Node checks in the reproduction guide. After pushing, inspect the **Check publication package** workflow separately from the **pages build and deployment** run. Branch-based Pages can deploy even when this validation workflow fails, so inspect both results before sharing the URL. A green validation workflow does not establish data reconciliation or Power BI availability.

For a 404, confirm the published branch, root folder and `index.html` location. Preserve relative links and `.nojekyll`; the website works under both a project path and a domain root. For a blank or blocked report, use the separate-tab link or PBIX download and check the actual publish-to-web code in Power BI Service. Cross-origin iframe events cannot prove that the report has rendered successfully.
