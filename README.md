# Antique psychosis cases

People who went mad at sea, or at the far end of a sea voyage, between 1503 and 1922. They come out of naval surgeons' journals, ships' logs, hospital registers, trials, newspapers, and the papers of the Dutch East and West India Companies.

**4,239 cases. 1,338 of them probable or clear psychosis.** The rest are what psychosis gets mistaken for, or hides behind: fits, hysteria, delirium, drink, grief and shamming.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Themoojuice/Antique_psychosis_cases/blob/main/ships_log_scraper.ipynb)

**Start with [the cases worth your time](FINDS.md):** about eighty people who are new, strange, overlooked or wrongly called mad.

> **No human has checked this yet.** Claude found, read and scored the cases. Every row links to its source, so look before you quote.

## What's here

| File | What it holds |
|---|---|
| [`FINDS.md`](FINDS.md) | The best cases, one paragraph each, with links to the original pages. |
| [`data/cases.csv`](data/cases.csv) | The master table. One row is one person on one ship or at one post. About 70 rows are groups. |
| [`CODEBOOK.md`](CODEBOOK.md) | What the columns and scores mean, how the cases were found, and the known biases. |
| [`data/sources.csv`](data/sources.csv) | Every source: what was searched, what is still shut, and where to dig next. |
| [`data/logbooks.csv`](data/logbooks.csv) | 4,434 logbooks scanned on the Internet Archive that nobody has typed up. 40 have been read. The notebook works down this list. |
| [`data/voyages.csv`](data/voyages.csv) | 1,241 naval surgeons' journals: ship, dates, surgeon, convicts aboard, sick-list entries, cases. These are the denominators. |
| [`data/seamens_hospital_by_year.csv`](data/seamens_hospital_by_year.csv) | Admissions to the Dreadnought Seamen's Hospital, 1826 to 1922, with the number for each kind of case. |
| [`data/navy_1830s.csv`](data/navy_1830s.csv) | Every case of "mental disease" the Navy counted in 1830 to 1836, by station. Ship by ship in `navy_1830s_by_ship.csv`. |
| [`data/clusters.csv`](data/clusters.csv) | 22 outbreaks. |
| [`data/followup.csv`](data/followup.csv) | What became of the people we could trace. |
| [`data/peirce_by_month.csv`](data/peirce_by_month.csv) | One whaling captain's despair, counted month by month for four years. The chart is in `FINDS.md`. |
| [`data/catalogue_entries.csv`](data/catalogue_entries.csv) | The original text of 1,390 sick-list entries. |
| `coding/` | Every decision, one line per entry, including what was read and left out. |

## Where the cases come from

| Source | Cases | Probable or clear psychosis | How it was read |
|---|---|---|---|
| Dreadnought Seamen's Hospital registers, 1826 to 1922 | 1,328 | 54 | 200,751 admissions, typed up by volunteers |
| Royal Navy surgeons' journals, 1785 to 1880 | 1,131 | 134 | summaries by the National Archives in Kew |
| Dutch East India Company, 1610 to 1796 | 508 | 410 | 4.8 million pages of handwriting, read by machine |
| Letters to the Admiralty and Navy Board | 274 | 155 | catalogue descriptions |
| Dutch West India Company: Guinea, the Guianas and the islands, 1621 to 1806 | 214 | 164 | 1 million pages of handwriting, read by machine |
| Royal Marines discharge papers | 186 | 160 | catalogue descriptions |
| New Zealand newspapers | 178 | 92 | shipping news and court reports |
| Typed journals of female convict ships | 106 | 26 | read in full |
| Scanned whaling and naval logbooks | 34 | 21 | 40 volumes read by machine so far |
| Emigrant diaries and letters | 22 | 4 | typed up by libraries and volunteers |
| Trials at the Old Bailey, 1674 to 1913 | 40 | 25 | sworn evidence, typed up in full |
| Everything else | 218 | 93 | voyage books, naval logs, typed whaling logs, court martials |

As far as Claude can find, nobody has searched the Dutch papers for madness before.

## What it shows so far

First looks, not results.

- **The Navy counted its own.** From 1830 to 1836 it recorded 87 cases of madness in 157,807 man-years: 55 per 100,000 men a year (95% CI 44 to 68). The modern pooled figure for all psychotic disorders is 27 ([Jongsma and others, 2019](https://doi.org/10.1016/S2468-2667(19)30056-8)), and higher in young men, which is who was aboard.
- **West Africa stands out.** 142 per 100,000 on the Cape and West Africa station, against 49 everywhere else: 15 cases where about 6 were expected (p about 0.001, before allowing for the seven stations compared). Fever is the first suspect.
- **It isn't the first week.** Of 39 psychoses that can be placed on a convict voyage, 6 began in the first month and 25 in the second or third.
- **The moon did nothing.** 1,089 illnesses have a start date. 249 fell within three and a half days of a full moon; chance alone gives 258.
- **Solitary, then company.** Convicts who came straight from separate confinement went into fits as they boarded, up to nine at a time on the *Hashemy*. Boys on the same ship who had worked together in prison had none.
- **Drink rose and fell.** Admissions to the Dreadnought for drink went from 11 per 10,000 in the 1820s to 89 in the 1870s, and were back to 24 in the 1880s.
- **Logbooks are thin.** In 3,165 pages picked at random from the scanned logbooks, one was a true case. That suggests a few hundred more in the other 800,000 pages, though anything from a handful to 1,400 would fit.

## How new cases get in

The notebook looks for madness, drafts a row for each find, and adds it to the master table marked `machine`. Nobody has seen those rows. When the machine calls something probable or clear psychosis, it is right about 83 times in 100 on English pages and 69 in 100 on old Dutch, going by a sample that Claude checked. You can go through them one at a time in the notebook, with the original page a click away, and turn them into `checked` or throw them out.

## What isn't covered

- **Most of the scanned logbooks.** Reading all of them would take about 260 hours on a Colab L4 graphics card, or some 750 Colab units.
- **Asylum case books.** New Norfolk in Tasmania, Woogaroo in Queensland and others are scanned online, but those sites refuse automated reading. They would show what happened after the ship.
- **Trove.** It needs a free key from the National Library of Australia, so Australian newspapers are missing.
- **The naval asylums.** The Haslar and Hoxton musters would show how most of the naval cases ended. They haven't been transcribed.
- **The naval journals themselves.** The catalogue only summarises them, and misses about a quarter: where a journal could be read in full, it had 20 of the 26 people with probable or clear psychosis.
- **Irish convict ships** have cases but no passenger totals.

[`data/sources.csv`](data/sources.csv) has the full list, with links.

## Run it

Press the Colab button, then **Runtime > Run all**. It takes about an hour and a half with the settings as they are and uses about 3 Colab units an hour. To let it save to this page you need to make one key, once: the notebook says how.

Or on your own computer, without the handwriting:

```
python ships_log_scraper.py --minutes 20      # whatever is new online
python ships_log_scraper.py --only whaling    # one collection, from the beginning
python build_table.py                         # rebuild the tables from coding/
```

To search more books, add a line to `data/books.csv`. To read more logbooks, add a line to `data/logbooks.csv`.

## Sources and permissions

- UK National Archives catalogue, and the Dreadnought registers (National Maritime Museum, transcribed by HMS NHS volunteers on Zooniverse): contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- Dutch East India Company: [GLOBALISE](https://doi.org/10.34894/50ZYWS), machine transcriptions, CC0. Dutch West India Company, Guinea, Suriname, Berbice, Demerara, Essequibo and the islands: [Liesbeth Keijser and the National Archives of the Netherlands](https://zenodo.org/records/11209325), CC BY 4.0.
- Scanned logbooks: [Internet Archive](https://archive.org/), from the New Bedford Whaling Museum, the Providence and New Bedford public libraries, the Nantucket Historical Association, the Phillips Library, the Maine Maritime Museum and others.
- New Zealand newspapers: [Papers Past](https://paperspast.natlib.govt.nz/), National Library of New Zealand.
- Trials: Old Bailey Online XML Data, [University of Sheffield](https://orda.shef.ac.uk/articles/dataset/Old_Bailey_Online_XML_Data/4775434), CC BY-NC 4.0: for non-commercial use only.
- Emigrant diaries: [State Library of South Australia](https://www.slsa.sa.gov.au/). Other diaries, logs and letters: volunteers on [FromThePage](https://fromthepage.com/).
- [Female Convicts Research Centre](https://femaleconvicts.org.au/convict-ships/convict-ship-records): typed transcripts by its volunteers, for educational or non-commercial use. They were read in full and none of their text is copied here. Please keep the same terms for anything built on those cases.
- British Convict Transportation Registers, State Library of Queensland, and the names index of Libraries Tasmania, both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Royal Navy logs from [naval-history.net](https://www.naval-history.net/OWShips-LogBooksWW1.htm), transcribed by Old Weather volunteers. Whaling logs from [whalinghistory.org](https://whalinghistory.org/). Eighteenth-century logs from [CLIWOC](https://www.historicalclimatology.com/cliwoc.html).
- Catherine Beck, [Becoming Mad at Sea](https://doi.org/10.1093/shm/hkag015) (2026), CC BY 4.0: the court-martial cases, and the best thing to read on the years before 1816.
- 875 books, out of copyright, from [Project Gutenberg](https://www.gutenberg.org/) and the [Internet Archive](https://archive.org/).

Methods of self-harm are not recorded anywhere in these files.
