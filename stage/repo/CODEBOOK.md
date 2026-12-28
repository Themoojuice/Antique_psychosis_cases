# Codebook

One row in `data/cases.csv` is one person on one ship. If a surgeon wrote about the same person three times, those three entries are merged into one row and all three references are kept in `sources`. A few rows cover several unnamed people at once; `people` says how many.

Who gets in: anyone whose mind or behaviour somebody thought was disturbed, plus fits, hysteria and shamming, if they were

- aboard a ship, landed from one, or on an expedition that lived off one;
- booked into a seamen's hospital; or
- living at one of the Dutch East or West India Company's posts and colonies, which the ships had peopled and still fed, and to and from which they carried the mad. This includes local and enslaved people. `role` and `service` let you leave them out.

Ordinary fevers with a line about delirium are left out.

## The columns that need explaining

| Column | What it holds |
|---|---|
| `case_id` | AP0001 onwards. A case keeps its number for good. The first 1,919 are in date order; later ones take the next free number, so sort by `year`, not by this. |
| `year` | Year the person fell ill, or the year of the document if that is all there is. |
| `onset`, `onset_basis` | First date on record, and what kind of date it is: a sick list, a log, a letter. A letter's date is later than the illness it describes. |
| `day_of_voyage` | Days between the ship's departure and `onset`. Only for transports from England that match the convict registers. |
| `days_ill` | Days between going on and coming off the sick list. Blank if there was more than one spell. |
| `voyage` | The surgeon's journal, as listed in `data/voyages.csv`. |
| `service` | What kind of ship. `navy, ship not named` and `marine service record` come from letters and discharge papers. `shore` is a port, hospital or island. `seamen's hospital` is the Dreadnought at Greenwich. `Dutch East India Company` and `Dutch West India Company` cover their ships and their posts ashore, and the second also covers the Guiana colonies run by its sister companies. |
| `role` | What they were: crew, officer, soldier, convict, passenger, `company official`, enslaved and so on. `other` is mostly local people and townsfolk at the Dutch posts. |
| `diagnosis` | The surgeon's or writer's own words, shortened. Dutch is quoted from machine-read text that has been tidied by eye, so check the scan before you print it. |
| `group` | Our grouping. See below. |
| `psychosis` | How sure we are that this was psychosis. See below. |
| `features`, `cause`, `treatment` | Separated by semicolons. `cause` is what people blamed at the time. |
| `summary` | In our own words. Where it says "reads like" or "perhaps", that is Claude's guess, not the source's. |
| `outcome` | Where they were when the record stops: recovered, landed to hospital, asylum, invalided, died and so on. `workhouse` is the hospital handing them to a parish or union. `improved` and `unchanged` are the hospital's own words on discharge. Blank means that nobody wrote it down. |
| `restraint`, `self_harm`, `family_history`, `earlier_episode`, `doubted` | 1 if the source says so. Blank means that it doesn't say, not that it didn't happen. `self_harm` covers thoughts, attempts and deaths; no methods are recorded anywhere in this table. |
| `followup` | What became of them afterwards. Full list with sources in `data/followup.csv`. |
| `detail` | How much the source gives. A: daily notes. B: a paragraph. C: a line or two. |
| `coded_by` | `read`: Claude read the entry and scored it. `rule`: scored automatically from the diagnosis alone (plain epilepsy, hysteria, drink, fever and marine discharge entries). `machine`: drafted by the small language model in the Colab notebook, and seen by nobody. `checked`: a machine row that somebody has marked as right. No human has checked the first two kinds yet either. |
| `sources`, `url` | National Archives reference and folio, transcript and page, or log and date. The Dutch papers give the archive, the inventory number and the scan. `book:` marks a published memoir or history, often written years later: weaker evidence than a surgeon's journal. `second-hand:` and `LEAD, unchecked:` are weaker still. |

## Psychosis score

| Score | Meaning | Example |
|---|---|---|
| 3 | Clear. Delusions, hallucinations, disorganised or catatonic behaviour, or mania is described. | "Convinced the ship's crew had threatened to throw him overboard" |
| 2 | Probable. Called insane, maniacal, deranged or a lunatic, but not described. | "Lieutenant Gardner has been discharged as insane" |
| 1 | Possible. Doubted at the time, or better explained by drink, fever or low mood. | "Either drunk or deranged in his intellects" |
| 0 | Not psychosis. Kept because it belongs in the denominator, or because it is what psychosis gets mistaken for. | Epilepsy, hysteria, feigned illness |

A 3 is about how well it is described, not how ill the person was.

Delirium follows its own rule: 2 if visions or persecutory beliefs are described, otherwise 0 or 1. It is not psychosis in the modern sense, but in these records the two are often impossible to tell apart.

## Groups

`psychosis or mania`, `melancholia`, `puerperal`, `nostalgia`, `alcohol` (delirium tremens and drink-related madness), `delirium` (fever, head injury), `epilepsy or seizures`, `epilepsy with psychosis`, `hysteria or functional`, `feigned or doubted`, `intellectual disability or dementia`, `nervous debility`, `heat`, `other neurological`, `infant convulsions`, `unclear`.

These sort nineteenth-century labels. They are not modern diagnoses. In 1830 "mania" meant any excited insanity, "melancholia" could include delusions, and "hysteria" covered anything from panic to epilepsy.

## Corrections

Three dates in the catalogue are a year out, judging by the voyage, and are put right here: Margaret Hogan (*Elizabeth*, January 1828), William Roebuck (*Katherine Stewart Forbes*, December 1829) and William Brown (*Termagant*, December 1855). Sarah Evans (*Asia*, 1847) is printed as 89 years old, so her age is left blank.

## The voyage table

`data/voyages.csv` has one row per surgeon's journal. `convicts` and `women` are the numbers aboard when the ship sailed, from the convict registers. `sick_list_entries` is how many entries the National Archives describes for that journal, so one patient can count more than once. `cases` and `psychosis_2_or_3` count rows in `data/cases.csv`. A blank `sick_list_entries` means that the journal is listed by title only: a zero there says nothing about how healthy the ship was.

## The Navy's own numbers

`data/navy_1830s.csv` and `data/navy_1830s_by_ship.csv` are typed up from the tables in the *Statistical Reports on the Health of the Navy* for 1830 to 1836. The 49 station-by-year totals match the printed ones. Man-years by station are worked back from the printed rates, so they are good to within a few hundred. These cases have no names and are not in `data/cases.csv`.

## Self-harm

Methods are not recorded anywhere. In `data/catalogue_entries.csv`, 30 entries have their text withheld for the same reason; the link goes to the original. People who died by suicide with nothing written about their state of mind are not in the table.

## How the entries were found

1. Every sick-list entry in the National Archives' descriptions of naval surgeons' journals (98,096 of them) was read by machine for about 60 words and phrases, and every one that matched was read.
2. Then three wider nets, for the ones the word list missed: misspellings ("delerium", "epilipsia", "theomania"), disturbed people with no diagnosis, and anything about beliefs, voices or odd behaviour. These added about 110 entries, some of them the best in the table.
3. The typed journals, ships' logs and voyage books were searched the same way.

`coding/` holds every decision, one line per entry, including what was read and left out. `build_table.py` puts the table together from it.

## Known biases

- **The catalogue is a summary of a journal, and a journal is a selection by a surgeon.** Where a full journal could be read, the catalogue had 20 of the 26 people with probable or clear psychosis. So expect about a quarter to be missing, and quiet psychosis more often than that.
- **Officers are over-counted in the letters.** Nobody wrote to the Admiralty about an insane ordinary seaman. They landed him.
- **Marine discharge records give a year, not a date**, and mostly say nothing about ships.
- **People who were visibly mad were often stopped before sailing**, so the voyages start with a filtered population.
- **Convict numbers cover sailings from England only.** Irish sailings are in the journals but not in those registers.
- **Books remember the dramatic ones.** Leave them out of any rate.
- **Women's journals were read in full and men's mostly were not**, so don't compare the sexes without allowing for it.
