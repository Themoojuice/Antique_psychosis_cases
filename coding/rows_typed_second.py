"""Second pass through the typed surgeons' journals: fits, hysteria, low mood and feigned illness that the National Archives
catalogue leaves out. Same columns as rows_typed_journals.py. Convulsions that only came at the very end of another illness are left out."""
ROWS = []
def s(ship, year, pdf, page, name, age, dx, group, onset, until, outcome, summary, **k):
    ROWS.append(dict(dict(ship=ship, year=year, pdf=pdf, page=page, name=name, sex='F', age=age, role='convict', dx=dx, group=group, psychosis=0, onset=onset,
                          onset_basis='sick-list date' if len(onset) == 10 else 'year of voyage', ill_to=until, outcome=outcome, summary=summary, detail='C'), **k))
HY, EP, IN, FE = 'hysteria or functional', 'epilepsy or seizures', 'infant convulsions', 'feigned or doubted'

p = 'Midlothian1853_SJ'
s('Midlothian', 1852, p, 5, 'Mary A. McArthur', 25, 'bronchitis, hysteria, paralysis', HY, '1852-12-15', '1853-02-28', 'landed to hospital',
  'Repeated hysterical attacks, then loss of power and feeling down the whole left side with a normal spine, loss of voice and spells of delirium. Still ill at Hobart after ten weeks.',
  features='fits;delirium;left-sided weakness and numbness;loss of voice', treatment='aloes;lavender;iron and quassia', detail='A')
s('Midlothian', 1852, p, 8, 'Mary Walsh', 21, 'hysteria with delirium, paralysis of the left leg', HY, '1852-12-08', '1853-02-28', 'landed to hospital',
  'Hysterical attacks with delirium all voyage, then two months without power or feeling in the left leg. Walking with help by Hobart.',
  features='fits;delirium;leg weakness and numbness', treatment='ammonia;lavender;aloes', detail='A')
s('Midlothian', 1852, p, 1, 'Alice Brien', 29, 'hysteria', HY, '1852-12-12', '1852-12-18', 'recovered', 'Six days on the sick list.')
s('Midlothian', 1852, p, 1, 'Bridget Moran', 20, 'hysteria', HY, '1852-12-15', '1852-12-18', 'recovered', 'Three days on the sick list.')
s('Midlothian', 1853, p, 2, 'Anastasia McGrath', 21, 'hysteria', HY, '1853-01-19', '1853-03-01', 'recovered', 'Six weeks on the sick list, until landing.')
p = 'DuchessOfNorthumberland1853_SJ'
s('Duchess of Northumberland', 1852, p, 1, 'Margaret Jones', 19, 'hysteria', HY, '1852-12-03', '1852-12-18', 'recovered', 'Two weeks on the sick list.')
s('Duchess of Northumberland', 1852, p, 1, 'Johanna Walters', 26, 'hysteria', HY, '1852-12-14', '1853-04-22', 'landed to hospital', 'Two spells: three weeks in December, then a month from 21 March, still ill on landing. The second entry gives her age as 30.')
s('Duchess of Northumberland', 1853, p, 2, 'Mary Blake', 24, 'hysteria', HY, '1853-03-07', '1853-03-16', 'recovered', 'Nine days on the sick list.')
p = 'SurgeonsJournal_Maria1818'
s('Maria', 1818, p, 11, "Mary Alcock, Margaret Spiers' daughter", 0.92, 'convulsions, put down to teething', IN, '1818-04-19', '1818-04-27', 'died', 'Convulsions most nights for a week. Died before the ship had left the Thames.', role='child')
s('Maria', 1818, p, 12, "Susan Pilkington, Anne Pilkington's daughter", 1, 'convulsions, put down to teething', IN, '1818-04-22', '1818-05-02', 'died', 'Ten days of convulsions, warm baths and poppy syrup.', role='child')
s('Maria', 1818, p, 54, "Elizabeth Taylor's child", '', 'violent convulsions, put down to teething', IN, '1818-08-19', '1818-09-14', 'recovered', 'Two attacks four weeks apart, each over within the hour after a warm bath.', role='child', sex='')
s('Maria', 1818, p, 55, "Mary Davey or D'Arcy", 27, 'fits', HY, '1818-08-20', '1818-08-21', 'recovered', 'Sudden loss of movement and apparent loss of pulse with deep sighing, over in an hour, then again. Well the next day.', features='trance-like spells')
p = 'SurgeonsJournal_Mary111-1831'
s('Mary III', 1831, p, 17, 'Mary Ann Drane', 29, 'hysteria', HY, '1831-07-11', '1831-07-28', 'recovered', 'Violent convulsions that took five or six men to hold, three times in July. The surgeon blamed drink, temper and tropical heat.', cause='drink;temper;heat', treatment='bled;cold water;purges', detail='B')
s('Mary III', 1831, p, 17, 'Mary Spenser', 16, 'hysteria', HY, '1831-07-11', '', '', 'Listed with two others: easily upset, and then convulsed.')
s('Mary III', 1831, p, 17, 'Ann Baxter', 39, 'hysteria', HY, '1831-07-11', '', '', 'Listed with two others: easily upset, and then convulsed.')
s('Mary III', 1831, p, 18, 'Eliza or Elizabeth Howard', 20, 'hysteria', HY, '1831-07-11', '1831-07-29', 'recovered', 'Two attacks two weeks apart: fainting, a lump rising in the throat, then general convulsions and insensibility.', treatment='cold water;ammonia;opium', cause='heat')
s('Mary III', 1831, p, 25, 'Margaret Maitland', 21, 'hysteria', HY, '1831-07-22', '', 'recovered', 'Fainting fits lasting hours, after small upsets.')
p = 'SurgeonsJournal_Westmoreland1836'
s('Westmoreland', 1836, p, 6, 'Ann Moore', 29, 'epilepsy', EP, '1836-10-31', '1836-11-07', 'recovered', 'A week on the sick list.')
s('Westmoreland', 1836, p, 6, 'Mary Williams', 25, 'epilepsy', EP, '1836-11-02', '1836-11-06', 'recovered', 'Four days on the sick list.')
s('Westmoreland', 1836, p, 18, 'Elizabeth Cook', 40, 'apoplexy; subject to epileptic fits', EP, '1836-10-18', '1836-10-19', 'died', 'Known epileptic, dead within a day. The surgeon thought it a stroke that a fit had brought on.', earlier=1)
s('Edward', 1834, 'SurgeonsJournal_Edward1834', 1, 'Mary Creed', 28, 'loss of power in the lower limbs', FE, '1834-05', '1834-09-05', 'landed to hospital',
  "Nearly three years in bed at Horsemonger Lane gaol, though she could move her legs. The surgeon was sure that she shammed the paralysis, fits, faints and a lost voice for the wine ration. He threatened to shave her head as if she were mad, and put her in a strait waistcoat when she got drunk.",
  onset_basis='ill nearly three years before boarding', features='in bed three years;fits;faints;loss of voice;violence', treatment='blisters;strait waistcoat;sent to Coventry', restraint=1, doubted=1, detail='A')
s('Lady of the Lake', 1829, 'SurgeonsJournal_LadyOfTheLake_1829', 7, 'Anna Maria Dix', 1.08, 'atrophy, with convulsion fits', IN, '1829-07-11', '1829-07-30', 'died', 'A weaned, wasting child who had five fits in three weeks and died in the last.', role='child', detail='B')
s('Henry', 1825, 'Henry1825_SJ', 21, "Margaret Smith's child", '', 'convulsions', IN, '1825-02-06', '1825-02-06', 'died', 'Died in the first fit, while being put into a warm bath.', role='child', sex='')
s('Tasmania', 1844, 'Tasmania1844_SJ1', 13, 'Mary Martin', 26, 'pretended spitting of blood', FE, '1844', '', 'recovered', 'Earlier hysteria in gaol. She spat blood whenever punishment was near, and stopped after a strong emetic.', doubted=1, detail='B')
s('Tasmania', 1845, 'Tasmania1845_SJ', 4, 'Eleanor Shaughnessy', 19, 'hysteria', HY, '1845-11-06', '1845-11-14', 'recovered', 'Eight days on the sick list.')
s('Garland Grove', 1842, 'GarlandGrove1843_SJ', 7, 'Louisa Cogan', 26, 'debility; violent hysteria', HY, '1842-11-02', '1842-12-20', 'died', '"Weak of understanding", starving herself while nursing a baby. One violent hysterical attack at night, then six weeks of decline.', features='fits;picky eating;drinking vinegar', detail='B')
s('Blackfriar', 1851, 'Blackfriar1851_SJ', 5, 'Honora Corcoran', 22, 'constipation; subject to epileptic fits', EP, '1851-02-04', '1851-03-10', 'recovered', 'On the list for her bowels; known to have epilepsy.', earlier=1)
s('Blackfriar', 1851, 'Blackfriar1851_SJ', 15, 'Ellen Leahy', 20, 'dysentery; subject to hysterical attacks', HY, '1851-04-09', '1851-05-06', 'recovered', 'On the list for dysentery; known for hysterical attacks.', earlier=1)
s('Brothers', 1824, 'Brothers1824_SJ', 13, 'A. Wright', '', 'facial neuralgia with fits of hysteria', HY, '1824-03-15', '', '', 'Face pain for over a week, with several fits a day in which she arched backwards or lay insensible for a quarter of an hour. A cathartic enema cut one short.', features='fits;arched back;insensible', cause='pain', treatment='opium;blisters;cinchona', detail='A')
s('Margaret', 1843, 'Margaret1843_SJ_Mould', 4, 'Christian Peddie', 56, 'subacute hysteria', HY, '1843-05-14', '1843-06-05', 'recovered', 'Weakness, back and leg pains and stiff knees, better with bitters and opium.')
p = 'Midas1825_SJ'
s('Midas', 1825, p, 2, 'Ann Phillips', '', 'epileptic fits', EP, '1825-07-08', '', '', 'A severe fit just after being bled for a sore eye. Known to have had three in one day.', earlier=1)
s('Midas', 1825, p, 34, 'Mary Tapper', '', 'epilepsy "of the hysteric class"', EP, '1825-09-04', '1825-10-22', '', 'Fits for seven weeks after a glass of wine on deck: at first coma and convulsions, later set off by a quarrel. She was bled heavily each time.', features='fits;coma', cause='wine;a quarrel;menstruation', treatment='bled;opened temporal arteries;seton;digitalis', detail='A')
for n, role in (('Mrs Davis', 'passenger'), ('Mrs Petit', 'free passenger'), ('Letitia Pickers', 'convict')):
    s('Midas', 1825, p, 41, n, '', 'hysteria "nearly approaching to epilepsy"', HY, '1825-09-11', '', '', 'One of the three worst cases in a run of fits that kept the surgeon up for four days near the equator.', role=role, treatment='bled;purged')
p = 'SJ_Elizabeth_and_Henry1848'
s('Elizabeth and Henry', 1848, p, 1, 'Anne Henry', 20, 'hysteria like apoplexy', HY, '1848-02-09', '1848-03-01', 'recovered', 'Two spells two weeks apart, lying as if after a stroke, then speaking in a very faint voice.', features='stroke-like;faint voice', detail='A')
s('Elizabeth and Henry', 1848, p, 8, 'Eliza London', 18, 'hysteria', HY, '1848-03-13', '1848-04-06', 'recovered', 'Several hours lying still with her eyes shut and breathing slowly.', features='trance-like spells', detail='A')
s('Elizabeth and Henry', 1848, p, 12, 'Mary Ventore', 25, 'hysterical swelling of the abdomen', HY, '1848-04-06', '1848-04-24', 'recovered', 'A severe convulsive attack, then a hugely swollen abdomen that went down over two weeks.', features='fits;swollen abdomen', detail='A')
p = 'SurgeonsJournal_Hydery1832'
s('Hydery', 1832, p, 27, 'Fanny Gray', 49, 'palpitations', HY, '1832-07-09', '1832-07-10', 'recovered', 'Woke at midnight with chest pain, a pounding heart and such trouble breathing that she could not speak. Gone in half an hour. She had had them on and off since her trial. Reads like panic attacks.', cause='since her trial', treatment='ether and opium', detail='B')
s('Hydery', 1832, p, 29, 'Mary Dockerty', 27, 'attacks of breathlessness and chest pain', HY, '1832-07-06', '', 'recovered', 'Sudden suffocating attacks that left her speechless, each over in half an hour, several in one day. The same had happened for a month a year before. Reads like panic attacks.', earlier=1, treatment='bled;opium;fomentations', detail='B')
s('Mary Anne', 1822, 'SurgeonsJournal_MaryAnn_1822', 36, 'Sarah Fletcher', 23, 'feigned hysteria and retention of urine', FE, '1822', '', '', 'After real pleurisy she could bring on hysterical symptoms and a racing pulse at will, and feigned retention at night. The surgeon used his report to warn his colleagues about her.', doubted=1, features='fits', detail='B')
s('Mermaid', 1828, 'SurgeonsJournal_Mermaid1828', 38, 'Sarah Elliot', 33, 'hysteria', HY, '1828-06-16', '1828-06-21', 'recovered', 'Violent convulsions with loss of awareness, four in a day, and confused, wandering ideas between them.', features='fits;confusion', detail='A')
s('Nautilus', 1838, 'SurgeonsJournal_Nautilus1838', 15, 'Charles Colvin', 19, 'scalp wound, with convulsions', EP, '1838-05-09', '1838-05-13', 'recovered', 'A block fell on his head from the main yard. Violent convulsions, half insensible until morning.', sex='M', role='seaman', cause='head injury', detail='B')
s('Navarino', 1840, 'SurgeonsJournal_Navarino1841', 7, 'James Littlejohn', 1.83, 'wasting from worms, with convulsions', IN, '1840-10-18', '1840-12-24', 'died', 'Began with convulsions, eased by a warm bath. Died of wasting two months later.', sex='M', role='child', detail='B')
s('New Grove', 1834, 'SurgeonsJournal_NewGrove1835', 21, 'J. Pattison', 1.5, 'diarrhoea, with convulsive fits', IN, '1834-12-15', '', '', 'A wasting, neglected child who had violent fits late in the voyage.', sex='M', role='child', detail='B')
s('Platina', 1837, 'SurgeonsJournal_Platina1837', 2, 'Elizabeth Drover', 22, 'hysteria', HY, '1837', '', 'recovered', 'Five days on the sick list.')
p = 'SurgeonsJournal_RoyalAdmiral1842'
s('Royal Admiral', 1842, p, 26, "Jane Martin's infant", 0.02, 'convulsions', IN, '1842', '', 'died', 'Six days old. Died within two hours. All her earlier children had died the same way.', role='child', sex='', family=1)
s('Royal Admiral', 1842, p, 27, "Jemima Street's infant", '', 'convulsions', IN, '1842-08-07', '1842-08-07', 'died', 'Weakly, fed by hand because the mother was ill. Convulsed in the night, dead before daylight.', role='child')
s('America', 1831, 'SurgeonsJournal_America1831', 20, 'Ellen Frost', 20, 'erysipelas; a convulsion fit', EP, '1831-03-13', '', 'recovered', 'One fit while ill with a skin infection. She had had them before.', earlier=1)
s('Cadet', 1849, 'SurgeonsJournal_Cadet1849', 12, 'Jean Armour', 40, 'corneal ulcer; "almost ... in a state of moral mania"', 'psychosis or mania', '1849-03-07', '1849-04-09', 'died', 'Always quarrelling, and obstinate enough for the surgeon to reach for "moral mania". He was describing a temper: no odd ideas are recorded.', psychosis=1, features='irritable')
if __name__ == '__main__': print(len(ROWS))
