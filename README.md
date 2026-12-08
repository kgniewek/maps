# Maps for timemaps.co

Open maps that you can browse, animate over time and share on [timemaps.co](https://timemaps.co). Every map is a folder with a few plain text files. Anyone can add one.

## Add your map

1. Fork this repo.
2. Create a folder inside `data/`. **The folder name is the title of your map**, for example `data/Roman Colonies and Cities Founded, 338 BCE-150 CE`.
3. Put these files in it:

| File | Needed | What it is |
| --- | --- | --- |
| `map.csv` | yes | The places on the map |
| `README.md` | yes | The text shown next to the map |
| `cover.webp` | yes | A picture of the map itself, 16:9, about 800 px wide, under 1 MB |
| `routes.csv` | no | Lines drawn on the map (journeys, borders, roads) |

4. Run `python build_index.py` in the root of the repo. It updates `data.csv` for you.
5. Open a pull request. Maps are reviewed before they appear on the site.

Don't edit `data.csv` by hand except for the `category` and `description` of your own map. The script keeps what you type there.

## map.csv

One row per place. The first row is a header. Only `lat` and `lng` are required, but give every place a `name`.

```
name,lat,lng,note,color,icon,start,end
Capua,41.1,14.2,First colony in Campania,#dc2626,,-0338-01-01,-0338-12-31
```

| Column | Meaning |
| --- | --- |
| `name` | Name of the place |
| `lat`, `lng` | Decimal degrees (`41.89`, `12.49`) |
| `note` | Short text shown in the place's details |
| `color` | A hex colour such as `#2563eb` |
| `icon` | One emoji or up to three letters |
| `start`, `end` | Dates for the timeline: `1347`, `1347-10` or `1347-10-01`. BCE years are negative: `-0338-01-01` |

Any other column is kept and shown as extra information.

## routes.csv

One row per point of a line. Rows with the same `route` name make one line, and the colour, note and dates are written on its first row.

```
route,lat,lng,color,note,start,end
Hannibal's march,41.9,12.5,#7c3aed,Crossing of the Alps,-0218-05-01,-0218-10-01
Hannibal's march,45.1,6.9,,,,
```

## README.md of a map

Start with a `# Title` line, then describe the map: what it shows, where the data comes from, and any limits. The first picture in the text is used on the gallery card, so link a web picture you are allowed to use (Wikimedia Commons is a good source). To explain your icons, add a hidden legend, one icon and its meaning per line:

```
<!-- legend
🏛️ Colony
⚓ Port
-->
```

## data.csv

The gallery reads this one file instead of opening every folder. `build_index.py` builds it:

| Column | Filled by |
| --- | --- |
| `name`, `markers`, `start`, `end`, `routes` | the script, from your `map.csv` and `routes.csv` |
| `image` | the script, from the first picture in your README |
| `category`, `description` | you: one category and one or two sentences |

## Rules

- Only add data you made yourself or may share, and say where it comes from in the map's README.
- Keep pictures to ones you have the right to link, and respect their licences.
- No personal data about private people.

## Licence

Add your licence here, for example CC BY 4.0 for the data.
