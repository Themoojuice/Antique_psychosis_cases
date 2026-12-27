# Antique psychosis cases

People who went mad at sea between 1503 and 1922, read out of naval surgeons' journals, ships' logs, letters to the Admiralty, discharge papers and old voyage books.

**1,919 cases. 573 of them probable or clear psychosis.** The rest are what psychosis gets mistaken for, or hides behind: fits, hysteria, delirium, drink, grief and shamming.

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Themoojuice/Antique_psychosis_cases/blob/main/ships_log_scraper.ipynb)

> **No human has checked this yet.** Claude found, read and scored the cases. Every row links to its source, so look before you quote.

## What's here

| File | What it holds |
|---|---|
| [`data/cases.csv`](data/cases.csv) | The case table. One row is one person on one ship. About twenty rows are groups. |
| [`data/voyages.csv`](data/voyages.csv) | 1,241 surgeons' journals: ship, dates, surgeon, convicts aboard, sick-list entries, cases. These are the denominators. |
| [`data/navy_1830s.csv`](data/navy_1830s.csv) | Every case of "mental disease" the Navy counted in 1830 to 1836, by station. Ship by ship in `navy_1830s_by_ship.csv`. |
| [`data/clusters.csv`](data/clusters.csv) | Fifteen outbreaks. |
| [`data/followup.csv`](data/followup.csv) | What became of the people we could trace. |
| [`data/catalogue_entries.csv`](data/catalogue_entries.csv) | The original text of 1,389 sick-list entries. |
| [`data/sources.csv`](data/sources.csv) | Every source, what was searched, and where to dig next. |
| [`CODEBOOK.md`](CODEBOOK.md) | What the columns and scores mean, and the known biases. |
| `coding/` | Every decision, one line per entry, including what was read and left out. |

## What it shows so far

First looks, not results.

- **The Navy counted its own.** From 1830 to 1836 it recorded 87 cases of madness in 157,807 man-years: 55 per 100,000 men a year (95% CI 44 to 68). The modern pooled figure for all psychotic disorders is 27 ([Jongsma and others, 2019](https://doi.org/10.1016/S2468-2667(19)30056-8)), and higher in young men, which is who was aboard.
- **West Africa stands out.** 142 per 100,000 on the Cape and West Africa station, against 49 everywhere else: 15 cases where about 6 were expected (p about 0.001, before allowing for the seven stations compared). Fever is the first suspect.
- **It isn't the first week.** Of 39 psychoses that can be placed on a convict voyage, 6 began in the first month and 25 in the second or third.
- **The moon did nothing.** 1,059 illnesses have a start date. 241 fell within three and a half days of a full moon; chance alone gives 251.
- **Solitary, then company.** Convicts who came straight from separate confinement went into fits as they boarded, up to nine at a time on the *Hashemy*. Boys on the same ship who had worked together in prison had none.
- **The catalogue misses about a quarter.** Where a journal could be read in full, the National Archives' summary had 20 of the 26 people with probable or clear psychosis.

## What isn't covered

- **Newspapers.** Trove needs a free key from the National Library of Australia, so emigrant ships after 1840 are thin.
- **The naval asylums.** The Haslar and Hoxton musters would show how most of the naval cases ended. They haven't been transcribed.
- **The handwriting.** Everything here comes from typed text: catalogues, transcripts and books. The journals themselves often say much more.
- **Irish convict ships** have cases but no passenger totals.
- **Asylum case books**, First World War medical journals, and hundreds of whaling logs that are only photographs.

## Run it

Press the Colab button, then **Runtime > Run all**. The case table opens first. The search then runs for 20 minutes, and picks up where it stopped if you run it again.

Or on your own computer:

```
python ships_log_scraper.py --minutes 20      # everything, in 20-minute bites
python ships_log_scraper.py --only whaling    # one collection
python build_table.py                         # rebuild the tables from coding/
```

Anything new it finds goes to `found/new_finds.csv`. To search more books, add a line to `data/books.csv`.

## Sources and permissions

- UK National Archives catalogue: contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
- [Female Convicts Research Centre](https://femaleconvicts.org.au/convict-ships/convict-ship-records): typed transcripts by its volunteers, for educational or non-commercial use. They were read in full and none of their text is copied here. Please keep the same terms for anything built on those cases.
- British Convict Transportation Registers, State Library of Queensland, and the names index of Libraries Tasmania, both [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Royal Navy logs from [naval-history.net](https://www.naval-history.net/OWShips-LogBooksWW1.htm), transcribed by Old Weather volunteers. Whaling logs from [whalinghistory.org](https://whalinghistory.org/). Eighteenth-century logs from [CLIWOC](https://www.historicalclimatology.com/cliwoc.html).
- Catherine Beck, [Becoming Mad at Sea](https://doi.org/10.1093/shm/hkag015) (2026), CC BY 4.0: the court-martial cases, and the best thing to read on the years before 1816.
- Books are out of copyright, from [Project Gutenberg](https://www.gutenberg.org/) and the [Internet Archive](https://archive.org/).

Methods of self-harm are not recorded anywhere in these files.
