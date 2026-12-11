# Awesome skins and themes for changedetection.io

Skins for [changedetection.io](https://changedetection.io), made by the people who use it. A skin changes
the colours, the typefaces and the spacing of the app, in light mode, dark mode or both.

The same list, with larger pictures, is at [changedetection.io/themes](https://changedetection.io/themes).

## The skins

<!-- skins:start -->
| | |
|---|---|
| <a href="https://github.com/dgtlmoon/changedetection.io-skin-bookstyle"><img src="thumbnails/bookstyle.png" width="320" alt="Bookstyle"></a><br><a href="https://github.com/dgtlmoon/changedetection.io-skin-bookstyle"><img src="thumbnails/bookstyle-dark.png" width="320" alt="Bookstyle, dark"></a> | **[Bookstyle](https://github.com/dgtlmoon/changedetection.io-skin-bookstyle)** 0.1.2 by Leigh Morresi and the changedetection.io contributors<br><br>Quiet paper and ink with one gold accent. Newsreader headings, Hanken Grotesk text. For lovers of fine print and good books.<br><br>Light and dark · changedetection.io 0.71.2 or newer · Apache-2.0<br><br>**Included in core since changedetection.io 0.72.2**, nothing to install from there on. For an older one: `pip install changedetection.io-skin-bookstyle` |
| <a href="https://github.com/dgtlmoon/changedetection.io-skin-catppuccin"><img src="thumbnails/catppuccin-mocha.png" width="320" alt="Catppuccin Mocha"></a><br><a href="https://github.com/dgtlmoon/changedetection.io-skin-catppuccin"><img src="thumbnails/catppuccin-mocha-dark.png" width="320" alt="Catppuccin Mocha, dark"></a> | **[Catppuccin Mocha](https://github.com/dgtlmoon/changedetection.io-skin-catppuccin)** 0.1.0 by Leigh Morresi and the changedetection.io contributors, colours by Catppuccin<br><br>Soothing pastels from the Catppuccin palette. Mocha, the darkest flavour, in dark mode and Latte in light mode.<br><br>Light and dark · changedetection.io 0.71.2 or newer · Apache-2.0<br><br>**Included in core since changedetection.io 0.72.2**, nothing to install from there on. For an older one: `pip install changedetection.io-skin-catppuccin` |
| <a href="https://github.com/dgtlmoon/changedetection.io-skin-catppuccin"><img src="thumbnails/catppuccin-macchiato.png" width="320" alt="Catppuccin Macchiato"></a> | **[Catppuccin Macchiato](https://github.com/dgtlmoon/changedetection.io-skin-catppuccin)** 0.1.0 by Leigh Morresi and the changedetection.io contributors, colours by Catppuccin<br><br>Soothing pastels from the Catppuccin palette. Macchiato, gentle and in the middle, in dark mode and Latte in light mode.<br><br>Light and dark · changedetection.io 0.71.2 or newer · Apache-2.0<br><br>**Included in core since changedetection.io 0.72.2**, nothing to install from there on. For an older one: `pip install changedetection.io-skin-catppuccin` |
| <a href="https://github.com/dgtlmoon/changedetection.io-skin-catppuccin"><img src="thumbnails/catppuccin-frappe.png" width="320" alt="Catppuccin Frappé"></a> | **[Catppuccin Frappé](https://github.com/dgtlmoon/changedetection.io-skin-catppuccin)** 0.1.0 by Leigh Morresi and the changedetection.io contributors, colours by Catppuccin<br><br>Soothing pastels from the Catppuccin palette. Frappé, the lightest of the dark flavours, in dark mode and Latte in light mode.<br><br>Light and dark · changedetection.io 0.71.2 or newer · Apache-2.0<br><br>**Included in core since changedetection.io 0.72.2**, nothing to install from there on. For an older one: `pip install changedetection.io-skin-catppuccin` |
<!-- skins:end -->

## Using one

A skin needs changedetection.io 0.71.2 or newer. Most are a package, installed into the environment that
runs changedetection.io:

    pip install changedetection.io-skin-bookstyle

or with Docker, where the image installs it at startup:

    environment:
      - EXTRA_PACKAGES=changedetection.io-skin-bookstyle

Then **Settings > UI Options > Skin**, pick it and save. "Default" switches it off again.

## Before you install one

A skin that is installed with pip is a Python package, and changedetection.io loads it when it starts: it
can run code, as any plugin can. Each package is read before it is added to this list, but a later
release of it is not read again. Its repository is linked, look at what you install.

A skin without a package is only a YAML file of colours and its fonts, copied into the `skins` folder of
your datastore. There is no code in it.

## Adding yours

Start from [Bookstyle](https://github.com/dgtlmoon/changedetection.io-skin-bookstyle) ("Use this
template" on its page gives you a copy with the tests and the PyPI release already set up), make it your
own, then add it to `skins.yml` here with a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) has the steps.

## Licence

This list is Apache-2.0. Each skin has its own licence, named in the list. The screenshots belong to
those who made them and are here with their permission.
