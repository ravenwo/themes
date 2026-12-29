# Raven Themes

All Raven themes live in this repository. Add a theme or fix one with a pull request here, without changing the Raven app or website.

A Raven theme is one `.theme.css` file in `themes/`. It sets Discord's color tokens and can add fonts, `@param` settings, and element rules.

## Themes

| Theme | File | Mode | Platforms |
| :--- | :--- | :--- | :--- |
| Amethyst | `amethyst.theme.css` | dark | desktop, mobile |
| Midnight | `midnight.theme.css` | dark | desktop, mobile |
| Daybreak | `daybreak.theme.css` | light | desktop, mobile |
| Liquid Glass | `liquid-glass.theme.css` | adaptive | desktop, mobile |
| AMOLED | `amoled.theme.css` | dark | desktop, mobile |
| High Contrast | `high-contrast.theme.css` | dark | desktop, mobile |
| Colorblind Friendly | `colorblind-friendly.theme.css` | dark | desktop, mobile |

Liquid Glass is also the built-in theme that ships with Raven. It follows Discord's dark and light appearance, so its `@mode` is `adaptive`.

## Install a theme

- **In Raven:** open **User Settings → Raven Settings → Themes**. The **Theme Catalog** lists every theme here; select **Install**. Raven on Android and iOS has the same **Theme Catalog** under **Raven → Themes** and lists only the themes tagged for mobile.
- **From the website:** the [Raven website](https://github.com/ravenwo/website) shows the themes and has a **Copy URL** button for each one.
- **By hand:** in the **Themes** tab, select **+ URL** and paste:

  ```text
  https://raw.githubusercontent.com/ravenwo/themes/main/themes/midnight.theme.css
  ```

  Or download the file and select **+ File**.

Raven verifies the theme's SHA-256 from `index.json` before it installs a catalog theme.

## Files

```text
themes/<id>.theme.css   Theme files
index.json              Theme catalog, generated from the files in themes/
tools/generate_index.py Regenerates and checks index.json
```

`index.json` holds a `schema` and a `themes` list. Each theme has its `id`, `name`, `description`, `author`, `version`, `mode`, `platforms` (when the theme sets `@platform`), `file`, `url`, `sha256`, and preview `colors`. Raven and the website read this file.

## Add or fix a theme

1. Fork this repository and clone your fork.
2. Add or edit `themes/<id>.theme.css`. Use lowercase letters and digits, with single dashes between words (`midnight.theme.css`, `soft-night.theme.css`).
3. Put the theme's details in the leading comment:

   ```css
   /**
    * @name My Theme
    * @description A short description
    * @author Your Name
    * @version 1.0.0
    * @mode dark
    * @platform desktop, mobile
    **/
   ```

   `@name`, `@description`, `@author`, and `@version` are required. The lines can also start with ` * `. `@mode` is optional: use `dark`, `light`, or `adaptive` (follows Discord's dark and light appearance). Leave it out for an adaptive theme.

   `@platform` is optional: a comma-separated list of the platforms where the theme works. Use `desktop` for desktop Raven, `mobile` for Raven on Android and iOS, or an OS name (`windows`, `linux`, `macos`, `android`, `ios`). Leave it out to list the theme on every platform. Mobile Raven's Theme Catalog only shows themes whose `@platform` includes `mobile` (or its OS), so a theme that sets no color tokens mobile Raven can paint must say `@platform desktop`.

4. Set Raven's color variables in `:root`, or use any custom property names Raven reads. For the preview on the website and in the catalog, the generator picks these when they are present:

   | Variable | Used for |
   | :--- | :--- |
   | `--bg-tertiary` | Main background |
   | `--bg-secondary` | Side panels |
   | `--bg-elevated` | Cards |
   | `--accent` | Accent color |
   | `--text-normal` | Main text |
   | `--text-muted` | Muted text |

5. Run `python tools/generate_index.py` and commit `index.json` with your theme.
6. Open a pull request. The **Theme catalog** workflow checks `index.json` and validates every theme on pull requests, and regenerates the index on `main`.

A theme must be one file. Do not use `@import`. See the [Raven docs](https://docs.getraven.net/themes) for all theme tags, tokens, and element rules.

## Contributing and license

- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md)
- **License:** See [LICENSE](LICENSE) (EUPL-1.2)
