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
| `role` | One of: crew, officer, soldier, marine, guard, convict, passenger, emigrant, child, enslaved, `company official` (clerks and traders of the Dutch companies), clergyman, `dock worker`, `impressed man`, `expedition member`, airman, prisoner, stowaway, and a few more. `civilian` is mostly townsfolk and local people at the Dutch posts. `convict (assumed)` is a woman on a convict ship whom the source doesn't place. |
| `diagnosis` | The surgeon's or writer's own words, shortened. Dutch is quoted from machine-read text that has been tidied by eye, so check the scan before you print it. |
| `group` | Our grouping. See below. |
| `psychosis` | How sure we are that this was psychosis. See below. |
| `features`, `cause`, `treatment` | Separated by semicolons. `cause` is what people blamed at the time. |
| `summary` | In our own words. Where it says "reads like" or "perhaps", that is Claude's guess, not the source's. |
| `outcome` | Where they were when the record stops: recovered, landed to hospital, asylum, invalided, died and so on. `workhouse` is the hospital handing them to a parish or union. `improved` and `unchanged` are as the source puts it, mostly the hospital's words on discharge. Blank means that nobody wrote it down. |
| `restraint`, `self_harm`, `family_history`, `earlier_episode`, `doubted` | 1 if the source says so. Blank means that it doesn't say, not that it didn't happen. `self_harm` covers thoughts, attempts and deaths; no methods are recorded anywhere in this table. |
| `followup` | What became of them afterwards. Full list with sources in `data/followup.csv`. |
| `detail` | How much the source gives. A: daily notes. B: a paragraph. C: a line or two. |
| `coded_by` | `read`: Claude read the entry and scored it. `rule`: scored automatically from the diagnosis alone (plain epilepsy, hysteria, drink, fever and marine discharge entries). `machine`: drafted by the small language model in the Colab notebook, and seen by nobody. `checked`: a machine row that somebody has marked as right. No human has checked the first two kinds yet either. |
| `sources`, `url` | National Archives reference and folio, transcript and page, or log and date. The Dutch papers give the archive, the inventory number and the scan. `book:` marks a published memoir or history, often written years later: weaker evidence than a surgeon's journal. `second-hand:` and `LEAD, unchecked:` are weaker still. `trial:` is sworn evidence at the Old Bailey. |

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

## The lists the scraper works from

`data/logbooks.csv` is every logbook on the Internet Archive that we could find with page images and no transcription. `read_on` is the day when the machine finished it, and `flagged` is how many pages it picked out. `data/catalogue_records.csv` and `data/volunteer_volumes.txt` are the records and volumes that have been read, so that the scraper only opens new ones.

`data/seamens_hospital_by_year.csv` counts the Dreadnought's admissions by year and by kind of case. `admissions_transcribed` is the denominator.

## The Navy's own numbers

`data/navy_1830s.csv` and `data/navy_1830s_by_ship.csv` are typed up from the tables in the *Statistical Reports on the Health of the Navy* for 1830 to 1836. The 49 station-by-year totals match the printed ones. Man-years by station are worked back from the printed rates, so they are good to within a few hundred. These cases have no names and are not in `data/cases.csv`.

## Self-harm

Methods are not recorded anywhere. In `data/catalogue_entries.csv`, 30 entries have their text withheld for the same reason; the link goes to the original. People who died by suicide with nothing written about their state of mind are not in the table.

## How the entries were found

**Naval surgeons' journals.** Every sick-list entry in the National Archives' descriptions (98,945 of them) was read by machine for about 60 words and phrases, and every one that matched was read. Then came three wider nets, for the ones the word list missed: misspellings ("delerium", "epilipsia", "theomania"), disturbed people with no diagnosis, and anything about beliefs, voices or odd behaviour. These added about 110 entries, some of them the best in the table.

**Typed journals, ships' logs, voyage books, diaries, volunteer transcriptions and newspapers.** Searched the same way. Every passage that matched was read.

**Dutch company papers.** The handwriting had already been read by machine: by the GLOBALISE project for the East India Company (4.8 million pages) and by the National Archives of the Netherlands for the West India Company (1 million). Claude searched every page for old Dutch words for madness in their many spellings (*krankzinnig, uitzinnig, dol, razend, ijlhoofdig, zinneloos, van zijn zinnen beroofd* and so on), read what turned up, and followed names through neighbouring pages and years. Some of the best pages were also read by eye from the scans. Most cases rest on the machine's text.

**Trials.** Every trial at the Old Bailey from 1674 to 1913, in the project's own open dataset. The 177 that have sailors or ships in them and words or signs of madness were looked at: 40 people. Some were ashore by then (`service` is `shore`).

**Seamen's hospital registers.** All 200,751 admissions were sorted by diagnosis and by how the patient left. Fits, drink and delirium were coded by rule. Everything that mentions insanity, an asylum or a strange state of mind was read.

**Scanned logbooks.** A reading model ([LightOnOCR](https://huggingface.co/lightonai/LightOnOCR-3-4B)) turns the page into text and gets about four long words in five right. That is good enough to find a page and not good enough to quote from. Every page that it flagged was read, and the strongest cases were also compared with the scan by eye.

**Rows marked `machine`.** In the notebook a second model ([Gemma](https://huggingface.co/google/gemma-4-12B-it-qat-w4a16-ct)) reads each new passage and drafts a row by the rules in `draft_rows.py`. Tested on passages that Claude had already coded: when it said probable or clear psychosis it was right 83 times in 100 in English and 69 in 100 in old Dutch. Its commonest mistakes are figures of speech, people punished rather than ill, and dates.

`coding/` holds every decision, one line per entry, including what was read and left out. `build_table.py` puts the table together from it.

## Known biases

- **The catalogue is a summary of a journal, and a journal is a selection by a surgeon.** Where a full journal could be read, the catalogue had 20 of the 26 people with probable or clear psychosis. So expect about a quarter to be missing, and quiet psychosis more often than that.
- **Officers are over-counted in the letters.** Nobody wrote to the Admiralty about an insane ordinary seaman. They landed him.
- **Marine discharge records give a year, not a date**, and mostly say nothing about ships.
- **People who were visibly mad were often stopped before sailing**, so the voyages start with a filtered population.
- **The Dutch cases are mostly people who were a problem for somebody.** The companies wrote about a madman when he cost money, broke a rule, or had to be shipped somewhere. Quiet ones are missing, and enslaved people appear mainly when somebody wanted to sell them or complain about them.
- **A machine can only find the words that it can read.** Dutch pages where the handwriting defeated it are missing without trace.
- **The seamen's hospital was a general hospital.** It passed the insane on as fast as it could, often before anybody wrote a diagnosis. So its counts of psychosis are far too low, and its counts of fits and drink are better.
- **The scanned logbooks read so far were picked because their catalogue entries mention trouble.** Don't work out a rate from them. The random sample (one case in 3,165 pages) is the honest number.
- **Convict numbers cover sailings from England only.** Irish sailings are in the journals but not in those registers.
- **Books remember the dramatic ones.** Leave them out of any rate.
- **A trial needs a crime.** The Old Bailey cases are nearly all violent, and people with psychosis mostly aren't. They are the best told cases here and the least typical.
- **Women's journals were read in full and men's mostly were not**, so don't compare the sexes without allowing for it.
