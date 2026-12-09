# Maps for timemaps.co

Open maps that you can browse, animate over time and share on [timemaps.co](https://timemaps.co). Every map is a folder of plain text files in `data/`: a `map.csv` with the places and events, a `README.md` with the story behind them, and optionally a cover picture. `data.csv` is the index the site reads.

## Add your map

1. Fork this repo.
2. Build your map in the web app on timemaps.co and export it as a full package, or write `map.csv` and `README.md` by hand.
3. Put the map's folder in `data/`, named exactly like its title.
4. Add one line for it to `data.csv`, the index the gallery reads.
5. Open a pull request. Maps are reviewed before they appear on the site.

A `cover.webp` picture is optional, and so are the two helper scripts: `build_index.py` writes the `data.csv` line for you and `make_covers.py` makes a satellite cover. The full rules for every file are in [CONTRIBUTING.md](CONTRIBUTING.md). In short: accuracy matters more than size, so please don't pad a map with guesses.

## Licence

The maps, texts and data in this repo are released to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): use them for anything, no credit needed. The scripts `build_index.py` and `make_covers.py` are under the MIT licence. See [LICENSE](LICENSE). Pictures that maps link to, and satellite covers, keep their own licences. This does not cover the timemaps.co website or its source code, which are not part of this repository and are not licensed here.
