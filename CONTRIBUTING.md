# Adding a skin to the list

1. Fork this repository.
2. Add your skin at the end of `skins.yml`.
3. Add its picture as `screenshots/<id>.png`.
4. Open a pull request.

That is all there is to edit. The README, `thumbnails/` and `skins.json` are built from `skins.yml` when
the pull request is merged, and [changedetection.io/themes](https://changedetection.io/themes) follows
within a day.

## The entry

    - id: bookstyle
      name: Bookstyle
      description: Quiet paper and ink with one gold accent. Newsreader headings, Hanken Grotesk text.
      author: Leigh Morresi and the changedetection.io contributors
      repo: https://github.com/dgtlmoon/changedetection.io-skin-bookstyle
      pypi: changedetection.io-skin-bookstyle
      license: Apache-2.0
      min_version: 0.71.2
      modes: [light, dark]

| Key | What it is |
|---|---|
| `id` | The `id` of the skin, as in the name of its `.yml` file. 2 to 40 of `a-z`, `0-9` and `-`. |
| `name` | Its name, 40 characters at most. |
| `description` | One line, 200 characters at most. It may have up to three links, see below. |
| `author` | Who made it, 80 characters at most. |
| `repo` | Its repository, on github.com, gitlab.com or codeberg.org. It has to be public. |
| `pypi` | The name of its package on pypi.org. Leave the line out for a skin that is only files to copy. |
| `license` | The licence of the skin, as an SPDX name (`Apache-2.0`, `MIT`, ...). Fonts keep their own. |
| `min_version` | The oldest changedetection.io it works with, `0.71.2` or newer. |
| `modes` | `[light]`, `[dark]` or `[light, dark]`. |
| `included_in_core_since` | Not for a pull request: set by the maintainers on a skin that comes with changedetection.io itself, to the first release that has it (`0.72.0`). |

The version of the skin is not in the entry: for a skin with a package it is read from pypi.org every
day, a new release shows in the list without a pull request.

The text is shown as it is written: no markdown, no HTML, and none of `< > | [ ] \` or a backtick.

The one exception is a link in the `description`, written `[its words](https://its.address)`: an `https://`
address, 200 characters at most. Its words count towards the 200 characters, its address does not.

## The picture

- `screenshots/<id>.png`, a PNG of the watch list with the skin on, 1200 pixels wide or more and under 1.5 MB.
- It is shown whole at any shape up to 16:10 (1280 x 800, 1440 x 900). A taller one loses its bottom.
- `screenshots/<id>-dark.png` beside it, the same way, when the skin has a dark mode. It is not required.
- No addresses, names or anything else of yours that should not be public.

## What is checked

A pull request is checked by `scripts/build.py --check --online`: the keys above, the picture, and that
the repository and the package exist. A skin with a package is then installed into the newest
changedetection.io image, and has to be offered in Settings. Run the first part yourself with:

    pip install pyyaml pillow
    python scripts/build.py --check

After that it is read by a person. What is looked at:

- It is a skin: it changes how changedetection.io looks, and nothing else.
- A package holds what a skin needs (the hook that says where the skin's files are) and no more. No
  network requests, nothing read or written outside its own folder, no dependencies besides
  changedetection.io.
- Its licence allows it to be used, and so do the licences of the fonts and pictures in it.
- The text is readable in each mode it says it has.

A skin that stops working with the newest changedetection.io is taken off the list until it is fixed.
