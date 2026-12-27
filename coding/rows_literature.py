"""Cases taken second-hand from published, openly licensed work, and leads that still need checking at source.

BECK: Catherine Beck, "Becoming Mad at Sea", Social History of Medicine (2026), doi 10.1093/shm/hkag015, CC BY 4.0.
      Her ADM 101 cases are matched to the catalogue rows by reference; the ones below are her court-martial cases (ADM 1).
NZ:   Appendix to the Journals of the House of Representatives (New Zealand), immigrant-ship reports. The site refuses
      automated reading, so these come from search extracts and need a person to open the page.
"""
ROWS = []
def r(**k): ROWS.append(k)
BECK = 'https://doi.org/10.1093/shm/hkag015'
def b(name, ship, year, role, dx, ref, psy, summary, **k):
    r(**dict(dict(name=name, sex='M', ship=ship, year=year, role=role, dx=dx, group='psychosis or mania', psychosis=psy, onset=str(year), onset_basis='year of trial', detail='B', ship_type='warship',
                  source_ref=ref, url=BECK, summary=summary, second_hand=1), **k))
b('Lawrence Ross', '[court martial, Halifax]', 1770, "carpenter's mate", 'judged a lunatic', 'ADM 1/5304', 3, 'Tore his clothes and bedding, refused food and soiled his bed; found a lunatic at his court martial.', self_harm=1, features='refuses food;tears clothes;incontinent')
b('William Kinder', '[court martial, Hamoaze]', 1812, 'seaman', 'neglect of himself', 'Byrn (2009), pp. 126-128', 1, 'Filthy, not eating or sleeping; punished again and again without effect.', features='self-neglect;refuses food;sleepless')
b('Thomas Buck', 'Bienfaisant', 1779, 'seaman', 'plucking at bedclothes', 'ADM 1/5314', 1, 'A shipmate testified to him plucking at the bedclothes.', features='carphologia')
b('William Smith', '[court martial, Mediterranean]', 1794, 'seaman', 'disordered conduct', 'ADM 1/5331', 1, 'Slept naked on deck and struck the master-at-arms.', features='undressing;violence')
b('Richard Cort', '[court martial, Hamoaze]', 1779, 'seaman', 'night fits; surgeon thought feigned', 'ADM 1/5310', 0, 'Night fits and noise that the surgeon took for feigning; sentenced to a hundred lashes.', group='feigned or doubted')
b('John Neil', 'Discovery (bomb vessel)', 1799, 'master', 'hereditary derangement', 'ADM 1/5348', 2, 'Assaulted a lieutenant; insanity accepted on evidence of derangement in the family.', family=1, features='violence')
b('James Kendall', '[court martial, Hamoaze]', 1766, 'marine', '"idiot"', 'ADM 1/5303', 0, 'Tried for desertion, punishment remitted, kept aboard.', group='intellectual disability or dementia')
b('William Fairbrother', '[court martial]', 1761, 'seaman', 'talked to himself', 'ADM 1/5300', 1, 'Talked to himself but still did his duty.', features='talks to himself')
b('Hugh Stevenson', '[court martial, Hamoaze]', 1799, 'seaman', 'talked to himself', 'ADM 1/5349', 1, 'Talked to himself; always came when called.', features='talks to himself')
b('Thomas Maney', '[court martial, Hamoaze]', 1794, 'seaman', 'possible madness after a fractured skull', 'ADM 1/5331', 1, 'Struck an officer; an old skull fracture was offered as the cause.', cause='head injury', self_harm=1)
b('Patrick MacKenzie', '[court martial, Portsmouth]', 1791, 'seaman', 'religious delusions', 'ADM 1/5328', 3, 'Went about undressed with religious delusions; lashed to a gun carriage.', restraint=1, self_harm=1, features='religious delusions;undressing')
b('James Powell', 'Hound', 1792, 'seaman', '"partly distracted"', 'ADM 1/5329', 1, 'Went overboard after a beating and deserted at Jamaica; the court thought him partly distracted and gave him forty lashes.')
b('John Gold', 'Echo', 1791, 'lieutenant', 'disordered command', 'ADM 1/5329', 2, 'Lit lanterns needlessly and left the ship half rigged; tried at his crew\'s request.')
b('Richard Graham', 'Heroine', 1793, 'surgeon', '"evident insanity"', 'ADM 1/5330', 2, 'The ship\'s own surgeon, recommended for pardon for evident insanity.')
b('William Homun', 'Druid', 1769, 'surgeon', 'disordered conduct', 'ADM 1/5304', 1, 'Struck a superior and was careless with a pipe near explosives; recommended to mercy.')
b('David Graham', 'Stately', 1793, "gunner's yeoman", 'barricaded himself in the magazine', 'ADM 1/5330', 2, 'Shut himself in the magazine at Newfoundland and shot the gunner.', features='violence')

NZ = 'https://paperspast.natlib.govt.nz/parliamentary/'
def z(ship, year, name, sex, age, dx, psy, summary, ref, **k):
    r(**dict(dict(name=name, sex=sex, age=age, ship=ship, year=year, role='assisted immigrant', dx=dx, group='psychosis or mania', psychosis=psy, onset=str(year), onset_basis='year of report', detail='C',
                  ship_type='emigrant ship', voyage_to='New Zealand', source_ref=ref, url=NZ, summary=summary, lead=1), **k))
z('[ship reported to Christchurch]', 1872, '[lady in the saloon]', 'F', None, '"insane"', 2, 'A cabin passenger arrived insane, a "nervous excitement", and was well again once with friends.', 'AJHR 1872 session I, p. 1256 of scan', role='cabin passenger', outcome='recovered')
z('[ship of October 1873]', 1873, '[free passenger]', 'M', None, '"evidently a monomaniac"', 2, 'Berthed among the single men, to the trouble of all.', 'AJHR 1874 D-2')
z('[ship of late 1874]', 1874, 'M. C.', 'F', 24, '"of unsound mind"', 2, 'Reported by the ship\'s surgeon and sent to the provincial asylum on arrival.', 'AJHR 1875 D-3', outcome='landed to asylum')
z('[ship of early January 1875]', 1874, 'W. D.', 'M', None, '"symptoms of insanity during the voyage"', 2, 'A single man, noted on arrival at Lyttelton.', 'AJHR 1875 D-3')
z('Oxford', 1877, 'T. D.', 'M', None, '"supposed lunatic", "quite idiotic"', 1, 'Reported on by the Commissioners at Auckland, 6 March 1877.', 'AJHR 1877 D-3, no. 22', group='intellectual disability or dementia', arrive_date='1877-03-05')
z('City of Auckland', 1878, '[single man]', 'M', None, '"dangerous lunatic"', 3, 'Aboard when the ship was wrecked at Otaki on 22 October 1878.', 'AJHR 1879 D-1, no. 10')
if __name__ == '__main__': print(len(ROWS))
