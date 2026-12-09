# Contributing

Thank you for adding a map. This page has everything a map needs to be accepted. A short summary is in the [README](README.md).

## How to add a map

There are two ways to make the files: build the map in the web app on [timemaps.co](https://timemaps.co) and export it as a full package, or write the files by hand as described below. Then:

1. Fork this repo.
2. Put your map's folder inside `data/`. **The folder name is the title of your map**, for example `data/Roman Colonies and Cities Founded, 338 BCE-150 CE`. Leave out only these characters: `\ / : * ? " < > |`
3. Add one line for your map to `data.csv`, the index the gallery reads (see [data.csv](#datacsv) below). The optional script `build_index.py` can write that line for you.
4. Open a pull request. Maps are reviewed before they appear on the site.

What goes in the folder:

| File | Needed | What it is |
| --- | --- | --- |
| `map.csv` | yes | The places and events on the map |
| `README.md` | yes | A short text about the subject, with one picture and your sources |
| `cover.webp` | no | A picture of the map itself, 16:9. Without it the gallery card shows your README picture, or the logo. The web app can export one, or use `make_covers.py` |
| `routes.csv` | no | Lines drawn on the map (journeys, borders, roads) |

## Quality first

A shorter map that is right is always better than a longer one that is padded. Please don't add duplicates, guesses or invented entries just to make a map bigger. If the history can't support more rows, stop there. Maps with doubtful data will be sent back.

## map.csv

One row per place or event. Use exactly these thirteen columns, in this order, each with its header:

```
name,lat,lng,note,color,start,end,icon,layer,description,size,country,precision
```

| Column | What goes in it |
| --- | --- |
| `name` | Name of the place or event |
| `lat`, `lng` | Decimal degrees with 4 decimals, taken from a reliable source (Wikipedia, Wikidata, GeoNames, an official site) or from a place you know for certain. If a point is only approximate (a region, a ship at sea, a disputed site), use the best known point and write "approximate location" in the note |
| `note` | Short context only. Country and precision belong in their own columns |
| `color` | A hex colour such as `#2563eb`, one per layer. Pick colours that are easy to tell apart |
| `start` | `YYYY-MM-DD` in the Gregorian calendar. If only the month or year is known, use the first day of it and say so in `precision` |
| `end` | For anything that lasted (a battle, a campaign, a journey, a reign, a construction) when the end is known. Leave it empty for single moments |
| `icon` | Exactly one emoji, the same for the same type of row. Leave it empty only if no single emoji fits or every row would get the same one |
| `layer` | The group used for filtering, see below |
| `description` | One to three sentences, in sentence case, ending with a full stop. Confident facts only, not a repeat of the note |
| `size` | `1`, `2` or `3` for how important the entry is: minor, notable or major. Use all three, and keep `3` for the few that are truly major |
| `country` | The country the place is in today |
| `precision` | How exact the start date is: `day`, `month`, `season` or `year`. Never present an estimate as exact |

Sort the rows by `start`, save the file as UTF-8 and put quotes around fields that contain commas. You may add extra columns after `precision`, with single lowercase headers, if they add real value. Fill them with checked values or leave them empty, and never put image links in them.

### Layers

Layers let people filter the map, and the animation already shows place and time, so don't group by region or period unless nothing better fits. Group by what the entries are: event type, cause, outcome, side or faction, scale or severity, kind of site, or theme. A map about earthquakes might use magnitude classes, a map about suffrage might use who got the vote. Use 3 to 8 layers with short, clear names, and give each layer at least 8 rows (merge or drop the smaller ones). The map is richer when icons and layers carry different information.

### Dates before year 1

If your subject really reaches into BCE, write a minus before the year, with 1 to 4 digits: `-1177-01-01` is 1177 BCE and `-0044-03-15` is 44 BCE. There is no year 0, so `-0001` is 1 BCE and the next year is `0001`. Never write "BC", "BCE" or "AD" in the date columns. Sort the BCE rows first, from the most negative year. Many ancient dates are estimates, so use the lowest honest `precision` and write "approximate" in the note where scholars disagree. If your subject is entirely CE, don't use BCE dates at all and don't go earlier than year 1.

## routes.csv

One row per point of a line. Rows with the same `route` name make one line, and the colour, note and dates are written on its first row.

```
route,lat,lng,color,note,start,end
Hannibal's march,41.9000,12.5000,#7c3aed,Crossing of the Alps,-0218-05-01,-0218-10-01
Hannibal's march,45.1000,6.9000,,,,
```

## README.md of a map

Plain text about the subject itself, in the style of an encyclopedia or a documentary introduction.

- Write three to five short paragraphs: what happened, where, when, who was involved, why it mattered and how it unfolded over time.
- No title, no headings, no lists and no bold text. The folder name is the title.
- Write only about the history. Don't mention the map, the site, markers, layers or the data, and don't address the reader with "you" or "we". If something is uncertain, say it about the history ("exact dates from this period are often disputed"), not about your file.
- Add exactly one picture above the sources: a public domain image from Wikimedia Commons that shows the event, place or period itself, such as an artwork, an old map, an engraving or a historic photo. Not a logo, not a modern photo and not a loosely related portrait. Open the picture's `File:` page on commons.wikimedia.org and copy the file name exactly. It must end in `.jpg`, `.jpeg`, `.png` or `.webp`. Remove the `File:` prefix, replace spaces with `_`, and write `(` as `%28` and `)` as `%29`. Put the picture on its own line and a short caption in italics on the next line:

```
![short description](https://commons.wikimedia.org/wiki/Special:FilePath/FILE_NAME?width=960)
*Title, author*
```

- The first picture in the text is also the one used on the gallery card.
- Only if your icons might not be clear, add one hidden legend just above the sources, one icon and 1 to 3 words per line. If the icons are obvious, skip it:

```
<!-- legend
🏛️ Colony
⚓ Port
-->
```

- End with the sources. The word `Sources:` stands alone on its own line, and each link goes on its own line below it, one working `https://` link per line. Use stable pages that you know exist, such as Wikipedia articles, Commons categories or the top level of a museum, government or official database. No deep links you are unsure of, and never an invented link.

## data.csv

The gallery reads this one file instead of opening every folder, so every map needs a line in it. The columns:

| Column | What goes in it |
| --- | --- |
| `name` | The folder name, exactly |
| `markers` | How many rows `map.csv` has |
| `start`, `end` | The earliest and latest date in the map. These drive the date slider |
| `category` | One category, such as "Wars and Conflicts" |
| `description` | One or two sentences |
| `routes` | `yes` if the folder has a `routes.csv`, otherwise empty |
| `image` | A picture link for the gallery card. Optional |

You can fill the line in by hand. Keep the header row as it is and quote fields that contain commas.

## Optional scripts

Both scripts are optional helpers. The repo works without them.

- `build_index.py` writes or updates the `data.csv` lines from your folders: counts, dates, routes and the card picture (the first picture in your README). It keeps the category and description you typed, and saves the old file as `data.csv.bak`. Run `python build_index.py` in the root of the repo.
- `make_covers.py` makes a satellite `cover.webp` for every folder that doesn't have one. Run `pip install pillow requests`, then `python make_covers.py`. Options: `--force` redoes existing covers, `--only "text"` handles only folders whose path contains that text, `--no-labels` leaves out place names. It downloads map tiles, so it needs an internet connection.

## Rights and licence

By opening a pull request you confirm that:

- the files are your own work, or you have the right to share them;
- you release them to the public domain under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), the same as everything else in this repo, and you allow timemaps.co to show them;
- the text is written in your own words. Don't copy text from Wikipedia or other websites, because it carries its own licence;
- no personal data about private people is included.

Coordinates, dates and other facts are not protected by copyright, but the way you write them up is, which is why the README text must be your own. Pictures in a README are only linked, so each one keeps its own licence, and you should link only pictures you have the right to use. A `cover.webp` made from satellite map tiles also keeps the licence of the imagery it shows, so it is not covered by the public-domain release.

If you find a map that breaks someone's rights or contains a mistake, open an issue and it will be fixed or removed.
