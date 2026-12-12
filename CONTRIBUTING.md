# Contributing

Thanks for your interest. Small, focused pull requests are the easiest to review.
Issues labelled `good first issue` are a good place to start: each one says where
to look and when it is done. Comment on the issue before you start, so two people
do not work on the same thing.

## Setup

You need Python 3.10 or later and one SVG rasteriser:

- macOS: `brew install librsvg`
- Debian or Ubuntu: `sudo apt install librsvg2-bin`
- Rust: `cargo install resvg`

There are no Python packages to install.

```bash
git clone https://github.com/fabriziosalmi/github-social-preview-generator
cd github-social-preview-generator
make doctor   # shows the rasterisers it found
make test
make lint
```

## Rules that do not change

1. **No runtime dependencies.** Standard library only.
2. **Rendering never uses the network.**
3. **The output is reproducible.** The same manifest entry gives the same SVG, byte
   for byte. Do not use `random`, the current time or anything that depends on the
   machine.
4. **No SVG filters.** Rasterisers draw them differently.

## Changes that alter the images

If your change alters the SVG of existing previews, say so in the pull request.
`RENDER_EPOCH` in `src/gspg/render.py` must be increased and the previews rendered
again. If you are not sure, open an issue first.

## Before you open a pull request

- Add a test for the behaviour you changed.
- Run `make test` and `make lint`. The style check allows lines up to 96 characters
  and requires a docstring in every module.
- Use [Conventional Commits](https://www.conventionalcommits.org/), for example
  `fix(import): an invalid manifest gives a clear error`.

## License

By contributing, you agree that your contribution is licensed under the
[MIT License](LICENSE).
