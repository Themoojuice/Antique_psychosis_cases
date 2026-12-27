"""Polar expeditions: well documented, so taken second-hand from museum and government pages. Checked 27 December 2026."""
ROWS = []
def r(**k): ROWS.append(dict({'sex': 'M', 'detail': 'B'}, **k))
r(ship='Belgica', year=1898, name='Adam Tollefsen', age=32, role='sailor', dx='"signs of mental confusion"', group='psychosis or mania', psychosis=3, onset='1898-11-05', onset_basis="Amundsen's diary", lat=-70.5, lon=-90.0, place='beset in the Bellingshausen Sea',
  features='believed that his shipmates meant to harm him;startled by the sounds of the ice;headache;later thought the ship haunted', cause='the polar night and isolation (Dr Cook)', treatment='sat with until he slept;given sealskins to prepare', outcome='sent home',
  followup='Worked laying telephone lines, went to Canada in 1903 and came back. Missing from home in 1909, listed as "sick" in the 1910 census, and on the books of Lier psychiatric hospital until he died in 1943, aged 76.',
  source_ref='Roald Amundsen\'s House, Follo Museum', url='https://amundsen.mia.no/en/person/adam-tollefsen-2/', summary='First winter that anyone had spent in the Antarctic pack. He came to believe that his shipmates meant to kill him, was well enough to work for years, then relapsed and never recovered.')
r(ship='Aurora (Mawson\'s expedition, at Cape Denison)', year=1913, name='Sidney Jeffryes', age=28, role='wireless operator', dx='"delusional insanity"', group='psychosis or mania', psychosis=3, onset='1913-07-01', onset_basis='June to July 1913', lat=-67.01, lon=142.66, place='Cape Denison, Antarctica',
  features='sure that the others were trying to murder him;challenged a man to fight;stopped washing;sent secret messages that five of them had gone mad;later said that Mawson had hypnotised him', cause='second winter ashore;the wireless mast blown down', outcome='asylum',
  followup='Found starving in the Victorian bush in early 1914. Ararat, Royal Park and Sunbury, then J Ward at Ararat, where he died of a stroke in 1942 after 28 years.',
  source_ref='Leane and Norris, The Conversation, 2018; Leane, AICCM Bulletin 2019;40:50', url='https://theconversation.com/remembering-sidney-jeffryes-and-the-darker-side-of-our-tales-of-antarctic-heroism-105034',
  summary='A ship\'s wireless man from Toowoomba, and the first to hold two-way contact between Antarctica and the world. That winter he used the set to report, secretly, that everyone but he and Mawson had gone mad.')
if __name__ == '__main__': print(len(ROWS))
