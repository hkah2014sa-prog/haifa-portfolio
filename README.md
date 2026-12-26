# Haifa Khalid Alhammad, portfolio

Bilingual (English and Arabic) portfolio of a Biomedical Engineering student at King Saud University.

- `content/`: all text, as YAML files with both languages side by side
- `images/`, `files/`: pictures and the CV
- `build.py`: checks the content and builds the site into `site/`
- `design/`: templates, styles and fonts
- `.github/workflows/publish.yml`: runs the build and publishes it when every check passes
- `.pages.yml`: forms for Pages CMS
- `tests/run.py`: breaks a copy of the content on purpose and checks that the build refuses it

Run it locally with `python3 build.py --serve` (Python 3.9 or later, nothing to install).

The site was designed and coded with AI assistance (Claude). Third-party assets are listed in [ASSETS.md](ASSETS.md). The Arabic guide is in `guide/guide-ar.html`.

Text, pictures and certificates are © Haifa Khalid Alhammad or their respective owners and are not licensed for reuse.
