# Contributing to Raven Themes

Thank you for making themes for Raven! New themes and fixes to existing themes are welcome.

## Before you open a pull request

- Keep one theme per pull request.
- The theme is one `.theme.css` file in `themes/`, named with lowercase letters and digits, with single dashes between words.
- It has the `@name`, `@description`, `@author`, and `@version` header tags. `@mode` is optional: `dark`, `light`, or `adaptive` (the default; follows Discord's dark and light appearance).
- `@platform` is optional: a comma-separated list such as `desktop, mobile`. Add `mobile` only when the theme's color tokens paint on Raven's Android and iOS app; leave the tag out to list the theme everywhere, or use `@platform desktop` for a desktop-only theme.
- It sets colors Raven reads in `:root`, such as `--bg-tertiary`, `--bg-secondary`, `--bg-elevated`, `--accent`, `--text-normal`, and `--text-muted`.
- It does not use `@import`.
- Run `python tools/generate_index.py` and commit `index.json`.

## Pull requests

1. Fork this repository and create a branch.
2. Add or edit the theme file and run the generator.
3. Try the theme in Discord Phoenix under **User Settings → Raven Settings → Themes**.
4. Open a pull request against `main` and fill in the template.
5. Wait for the **Theme catalog** check.

## Issues

- **Theme bug:** use the theme bug template and name the theme file and your Discord Phoenix build.
- **Raven app bug:** report it in the [Raven repository](https://github.com/ravenwo/raven/issues).

## License

By contributing, you agree that your contributions are licensed under the [EUPL-1.2](LICENSE).
