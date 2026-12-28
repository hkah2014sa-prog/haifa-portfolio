# Assets and licences

Checked on 26 December 2026. Font and logo files were compared byte by byte with the packages listed here.

## Fonts (free to use, keep the licence file with them)

| Font | Files | Source | Licence |
|---|---|---|---|
| Sora | `design/static/fonts/sora.woff2` | `@fontsource-variable/sora` 6.0.0 | SIL OFL 1.1, `licenses/Sora-OFL.txt` |
| Manrope | `design/static/fonts/manrope.woff2` | `@fontsource-variable/manrope` 6.0.0 | SIL OFL 1.1, `licenses/Manrope-OFL.txt` |
| IBM Plex Sans Arabic | `design/static/fonts/ar-*.woff2` | `@fontsource/ibm-plex-sans-arabic` 6.0.0 | SIL OFL 1.1, `licenses/IBM-Plex-Sans-Arabic-OFL.txt`. "Plex" is a reserved name: do not modify the file and keep the name |

Thmanyah Serif Display and Thmanyah Sans (Arabic pages) are **not** open source. Its licence, `licenses/Thmanyah.txt`, allows websites to embed it only inside a packed or obfuscated product and forbids uploading or sharing the font files. So:

- `design/static/type-ar.js` holds the unmodified files, packed. It is the only copy allowed here
- never add the `.otf` files to this repository
- Questions about this licence go to ask@thmanyah.com

For the open fonts in the table, no credit line is needed on the site. The fonts cannot be sold on their own.

## Code

| Part | Source | Licence |
|---|---|---|
| YAML reader in `design/vendor/yaml` | PyYAML 6.0.3 | MIT, `licenses/PyYAML-MIT.txt` |

## Tool logos

`design/static/logos/*.svg` come unchanged from Devicon 2.18.0 (MIT, `licenses/Devicon-MIT.txt`). That licence covers the drawings. Word, Excel and PowerPoint icons come from `vscode-icons` (MIT), Google Docs, Sheets and Autodesk (Fusion 360) from `simple-icons` (CC0), IBM, Oracle and n8n from the `logos` set (CC0), all through `@iconify-json`. Every logo is still a trademark of its owner and appears only to name a tool or an organization.

## Pictures

| Files | Owner | Status |
|---|---|---|
| The liquid-glass heartbeat on the cover (`design/static/glass.webp`, moved by `design/static/ribbon.js`) | Modelled and rendered for this site in Blender. The curve is a drawing, not a patient recording | No outside model |
| Cabinet picture on the project card (`images/projects/safe-cabinet-cover.jpg`) | Modelled for this site after the team's design in Fusion 360 | Illustration, not a photo or the CAD file |
| Link picture (`images/share.jpg`) | Modelled and made for this site | No outside model |
| Cabinet model film (`images/projects/safe-cabinet.mp4`) | Haifa's Fusion 360 recording from the team's course project | Interface cropped out |
| CardioTriage film (`images/projects/cardiotriage-film.mp4`) | The app's screens redrawn for the film, with synthetic data | Own work |
| CardioTriage pitch cover (`images/projects/cardiotriage-pitch.jpg`) | From the team's IBM pitch deck | Supplied by Haifa |
| The moving backgrounds (`cloud.js`, CSS), diagrams | Made for this site | No outside material |
| `images/projects/app-*.jpg` | Screens of the H & H Biotech app, redrawn for the film with synthetic data | **Confirm** the teammate agrees to publishing them |
| `images/projects/hh-biotech.webp` | H & H Biotech logo, from the pitch file | **Confirm** who made it and that it may be published |
| `images/organizations/king-saud-university.png`, `alinma.png` | The university and Alinma, taken from Haifa's own certificates | **Confirm** they allow this use, or replace with their official files |
| `images/organizations/beyond-ai.png`, `sejal.png`, `kiffah.png`, `darb.png`, `numu.png`, `occupational-therapy-club.png`, `biomedical-engineering-technology-society.png`, `kiswat-farah.png`, `cultural-social-club.png`, `ihtiwaa.png`, `tazeez-annual-conference.png`, `applied-medical-sciences-conference.png` | Each initiative or event, supplied by Haifa or taken from her report and certificates. Backgrounds were removed, and Darb, Numu and Sejal, drawn in white on a colour, now use that colour on white | **Confirm** with each one, and replace them with the original files when available |
| `images/organizations/aramco.png`, `ey.png`, `deloitte.png`, `roland-berger.png` | Aramco, EY, Deloitte and Roland Berger, cut from the organizer's message to Haifa, white letters changed to dark ink | Trademarks. **Confirm** participants may show them, or replace with the event name |
| `images/organizations/kaust-academy.png` | KAUST Academy, supplied by Haifa | Trademark. **Confirm** participants may show it |
| `images/organizations/ibm.png`, `oracle.png` | IBM and Oracle | Trademarks, used to name the organization |
| `images/certificates/*.jpg` | Each issuer | Shown as proof of the holder's own certificates. Personal numbers are covered. They carry issuers' logos and signatures, so **remove one if its issuer objects** |
| `files/Haifa_Khalid_Alhammad_CV.pdf` | Haifa | Own document |
