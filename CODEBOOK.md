# Codebook

One row in `data/cases.csv` is one person on one ship. If a surgeon wrote about the same person three times, those three entries are merged into one row and all three references are kept in `sources`.

## The columns that need explaining

| Column | What it holds |
|---|---|
| `case_id` | AP0001 onwards, in date order. Renumbered whenever the table is rebuilt, so cite `sources`, not this. |
| `year` | Year the person fell ill, or the year of the document if that is all there is. |
| `onset`, `onset_basis` | First date on record, and what kind of date it is: a sick list, a log, a letter. A letter's date is later than the illness it describes. |
| `day_of_voyage` | Days between the ship's departure and `onset`. Only for transports from England that match the convict registers. |
| `days_ill` | Days between going on and coming off the sick list. |
| `voyage` | The surgeon's journal, as listed in `data/voyages.csv`. |
| `diagnosis` | The surgeon's or writer's own words, shortened. |
| `group` | Our grouping. See below. |
| `psychosis` | How sure we are that this was psychosis. See below. |
| `features`, `cause`, `treatment` | Separated by semicolons. `cause` is what people blamed at the time. |
| `restraint`, `self_harm`, `family_history`, `earlier_episode`, `doubted` | 1 if the source says so. Blank means that it doesn't say, not that it didn't happen. `self_harm` covers thoughts, attempts and deaths; no methods are recorded anywhere in this table. |
| `followup` | What became of them afterwards. Full list with sources in `data/followup.csv`. |
| `detail` | A: daily notes. B: a paragraph. C: a line or two. |
| `coded_by` | `read`: Claude read the entry and scored it. `rule`: scored automatically from the diagnosis alone (plain epilepsy, hysteria, fever and marine discharge entries). No human has checked either yet. |
| `sources`, `url` | National Archives reference and folio, transcript and page, or log and date. |

## Psychosis score

| Score | Meaning | Example |
|---|---|---|
| 3 | Clear. Delusions, hallucinations, disorganised or catatonic behaviour, or mania is described. | "Convinced the ship's crew had threatened to throw him overboard" |
| 2 | Probable. Called insane, maniacal, deranged or a lunatic, but not described. | "Lieutenant Gardner has been discharged as insane" |
| 1 | Possible. Doubted at the time, or better explained by drink, fever or low mood. | "Either drunk or deranged in his intellects" |
| 0 | Not psychosis. Kept because it belongs in the denominator, or because it is what psychosis gets mistaken for. | Epilepsy, hysteria, feigned illness |

A 3 is about how well it is described, not how ill the person was.

## Groups

`psychosis or mania`, `melancholia`, `puerperal`, `nostalgia`, `alcohol` (delirium tremens and drink-related madness), `delirium` (fever, head injury), `epilepsy or seizures`, `epilepsy with psychosis`, `hysteria or functional`, `feigned or doubted`, `intellectual disability or dementia`, `nervous debility`, `heat`, `other neurological`, `infant convulsions`.

These sort nineteenth-century labels. They are not modern diagnoses. In 1830 "mania" meant any excited insanity, "melancholia" could include delusions, and "hysteria" covered anything from panic to epilepsy.

## Known biases

- **The catalogue is a summary of a journal, and a journal is a selection by a surgeon.** Quiet psychosis is under-counted twice.
- **Officers are over-counted in the letters.** Nobody wrote to the Admiralty about an insane ordinary seaman. They landed him.
- **Marine discharge records give a year, not a date**, and say nothing about ships.
- **People who were visibly mad were often stopped before sailing**, so the voyages start with a filtered population.
- **Convict numbers cover sailings from England only.** Irish sailings are in the journals but not in those registers.
