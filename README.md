# Film By Asif — Personal Portfolio

Official personal photography and filmmaking portfolio of Asif Ahmad Udoy.

**Original live website:** https://film-by-asif-portfolio.vercel.app/

## Publish on GitHub Pages

1. Open this repository's **Settings → Pages**.
2. Set **Build and deployment → Deploy from a branch**.
3. Select **main** and **/(root)**, then click **Save**.
4. The published address will be **https://251-40-030-cloudasif.github.io/Film-by-Asif/**.

All HTML/CSS/JavaScript and WebP photos live in the repository root and `assets/photos/`. The six Facebook-generated video previews are downloaded to `assets/video-thumbnails/`, because static GitHub Pages does not support Vercel serverless functions.

The site is a static HTML/CSS/JS project; no npm or build step is necessary. A GitHub Actions workflow imports and validates the entire current Vercel site and the six original public Facebook cover frames. The import source is pinned in **.github/portfolio-manifest.json** so future changes to the Vercel website will not silently replace this backup. To import a newer version, update that source URL and run **Actions → Import Film By Asif site and images → Run workflow**.

Video links still open the original Facebook posts, and their visibility depends on Facebook's audience permissions.
