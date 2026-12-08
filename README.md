# Maps for timemaps.co

Open maps that you can browse, animate over time and share on [timemaps.co](https://timemaps.co). Every map is a folder of plain text files in `data/`: a `map.csv` with the places and events, a `README.md` with the story behind them, and a cover picture. `data.csv` is the index the site reads.

## Add your map

1. Fork this repo.
2. Create a folder in `data/` named exactly like your map's title.
3. Add `map.csv`, `README.md` and `cover.webp` (and `routes.csv` if your map has lines).
4. Run `python build_index.py` in the root of the repo to update `data.csv`.
5. Open a pull request. Maps are reviewed before they appear on the site.

The full rules for each file are in [CONTRIBUTING.md](CONTRIBUTING.md). In short: accuracy matters more than size, so please don't pad a map with guesses.

## Licence

The maps, texts and data in this repo are released to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): use them for anything, no credit needed. The script `build_index.py` is under the MIT licence. See [LICENSE](LICENSE). Pictures that maps link to keep their own licences. This does not cover the timemaps.co website or its source code, which are not part of this repository and are not licensed here.
