"""Hand-coded events from the Royal Navy logs of the First World War era (naval-history.net, Old Weather volunteers).

Logs name an event in a line or two, so almost everything here is detail C. Heat-stroke deaths are left out.
"""
ROWS = []
B = 'https://www.naval-history.net/'
def r(ship, day, name, role, dx, group, psy, summary, page, lat=None, lon=None, **k):
    ROWS.append(dict(dict(ship=ship, year=int(day[:4]), onset=day, onset_basis='log date', name=name, sex='M', role=role, dx=dx, group=group, psychosis=psy,
                          summary=summary, url=B + page, lat=lat, lon=lon, detail='C', ship_type='warship', source_ref='ship\'s log, ' + day), **k))

P, E = 'psychosis or mania', 'epilepsy or seizures'
M = '"mental case"'
r('HMS St George', '1914-02-18', 'F. T. Archer', 'blacksmith', 'inquest: "temporarily insane"', P, 1, 'Verdict at the inquest on his death.', 'OWShips-WW1-05-HMS_St_George.htm', 51.41, 0.55, self_harm=1, outcome='died', onset_basis='date of inquest')
r('HMS Woodcock', '1914-06-04', '[not named]', 'rating', M, P, 2, 'Passed from the gunboat Woodcock to HMS Cadmus at Hankow with two prisoners.', 'OWShips-WW1-18-HMS_Cadmus.htm', 30.57, 114.3, outcome='transferred')
r('HMS Odin', '1915-04-29', '[-] Cobb', 'chief petty officer', '"mental trouble"', P, 2, 'Sent from the Shatt al-Arab to await passage to Bombay.', 'OWShips-WW1-18-HMS_Odin.htm', 30.5, 47.8, outcome='invalided')
r('HMS Trent', '1916-05-18', 'Haji Bin Abdullha', 'seedie boy (Swahili crewman)', '"having become suddenly insane"', P, 2, 'Became suddenly insane while in the ship\'s hospital at Durban, and died at sea.', 'OWShips-WW1-09-HMS_Trent.htm', -29.87, 31.02, self_harm=1, outcome='died')
r('HMS Euryalus', '1916-08-19', '[not named]', 'ordinary seaman', M, P, 2, 'Sent to a hospital ship at Ismailia.', 'OWShips-WW1-05-HMS_Euryalus.htm', 30.58, 32.28, outcome='landed to hospital')
r('HMS Andes', '1916-08-23', 'Percy Hall', 'butcher', 'death after an epileptic fit', E, 0, 'Died off Iceland after a fit.', 'OWShips-WW1-08-HMS_Andes.htm', 66.62, -14.5, age=30, outcome='died')
r('HMS City of London', '1916-09-19', 'William Gribble', 'leading seaman', 'heart failure following epilepsy', E, 0, 'Died in the Sunda Strait.', 'OWShips-WW1-08-HMS_City_of_London.htm', -6.10, 104.82, outcome='died')
r('HMS Drake', '1916-12-24', '[not named]', 'rating', M, P, 2, 'Landed to hospital at St Lucia on Christmas Eve.', 'OWShips-WW1-05-HMS_Drake.htm', 14.02, -61.0, outcome='landed to hospital')
r('HMS Calgarian', '1917-02-25', '[not named]', 'passenger', '"1 lunatic"', P, 2, 'Joined at Liverpool for passage.', 'OWShips-WW1-08-HMS_Calgarian.htm', 53.43, -3.0, outcome='transferred')
r('HMS Marmora', '1917-04-10', '[not named]', 'rating for passage', '"1 insane"', P, 2, 'Listed between six invalids and one prisoner at Sierra Leone.', 'OWShips-WW1-08-HMS_Marmora.htm', 8.7, -13.7, outcome='transferred')
r('HMS Ebro', '1917-06-06', '[-] Earl', 'stoker, Royal Naval Reserve', '"maniac"', P, 2, 'Sent across to HMS Virginian in mid-ocean with the captain.', 'OWShips-WW1-08-HMS_Ebro.htm', 60.05, -12.78, outcome='transferred')
r('HMS Orcoma', '1917-07-17', 'M. Lower', 'seaman, Royal Naval Reserve', 'inquest: "temporary insanity"', P, 1, 'Verdict at the inquest on his death at Liverpool.', 'OWShips-WW1-08-HMS_Orcoma.htm', 53.4, -3.0, self_harm=1, outcome='died', onset_basis='date of inquest')
r('HMS Marmora', '1918-01-04', '[officer, not named here]', 'officer', M, P, 2, 'Under report for disobeying orders; sent to hospital as a mental case and unable to sign the log.', 'OWShips-WW1-08-HMS_Marmora.htm', 50.38, -4.19, outcome='landed to hospital')
r('HMS Challenger', '1918-03-24', '[not named]', 'rating', M, P, 2, 'Landed to hospital at Zanzibar.', 'OWShips-WW1-05-HMS_Challenger.htm', -6.2, 39.2, outcome='landed to hospital')
r('RFA Bacchus', '1918-04-14', 'H. Morris', 'third officer', '"appeared to be insane"', P, 2, 'Doctor signalled for from HMS Latona at Corfu; taken off within the hour for observation.', 'OWShips-WW1-75-RFA_Bacchus.htm', 39.6, 19.9, outcome='transferred')
r('HMS Leviathan', '1918-06-19', '[not named]', 'able seaman', M, P, 2, 'Landed to hospital at Liverpool.', 'OWShips-WW1-05-HMS_Leviathan.htm', 53.4, -3.0, outcome='landed to hospital')
r('HMS Kildonan Castle', '1918-08-22', '[not named]', 'passenger', M, P, 2, 'Brought aboard at Halifax for passage.', 'OWShips-WW1-08-HMS_Kildonan_Castle.htm', 44.3, -63.1, outcome='transferred')
r('HMS Rinaldo', '1918-12-12', '[not named]', 'rating', M, P, 2, 'Sentries posted on him in the sick bay at three in the morning, Saldanha Bay.', 'OWShips-WW1-18-HMS_Rinaldo.htm', -33.1, 18.0, restraint=1)
r('HMS Merlin', '1920-04-17', '[Chinese servant]', 'servant', M, P, 2, 'Returned to the ship from hospital at Gibraltar.', 'OWShips-WW1-18-HMS_Merlin.htm', 36.15, -5.38, outcome='recovered')
r('HMS Colombo', '1920-05-04', '[not named]', 'rating', M, P, 2, 'Taken under escort to the military hospital at Colombo.', 'OWShips-WW1-06-HMS_Colombo.htm', 6.95, 79.85, outcome='landed to hospital')
r('HMS Foxglove', '1920-05-08', '[not named]', 'rating', M, P, 2, 'Received by HMS Colombo from HMS Foxglove.', 'OWShips-WW1-06-HMS_Colombo.htm', 6.95, 79.85, outcome='transferred')
r('HMS Malaya', '1921-02-17', 'Walter James Mason', "chief ship's cook", 'general paralysis of the insane', 'intellectual disability or dementia', 1, 'Died at sea off Sumatra of neurosyphilis.', 'OWShips-WW1-01-HMS_Malaya.htm', 5.21, 99.25, age=35, outcome='died')
r('HMS Hawkins', '1921-04-08', '[not named]', 'rating', M, P, 2, 'Four marines sent to guard him in hospital at Hong Kong.', 'OWShips-WW1-06-HMS_Hawkins.htm', 22.29, 114.17, restraint=1, outcome='landed to hospital')
r('HMS Laburnum', '1922-05-06', '[not named]', 'petty officer', M, P, 2, 'Placed under restraint at Auckland one night and shipped to England the next.', 'OWShips-WW1-18-HMS_Laburnum.htm', -36.83, 174.77, restraint=1, outcome='invalided')
r('HMS Astraea', '1917-09-24', '[not named]', 'rating', 'sent to an asylum', P, 2, 'Nine in the morning at Durban: one rating discharged to the asylum at Pietermaritzburg.', 'OWShips-WW1-05-HMS_Astraea.htm', -29.87, 31.03, outcome='asylum')
r('HMS Calcutta', '1920-07-20', '[a typhoid patient]', 'rating', 'delirious with typhoid', 'delirium', 0, 'His temperature and his delirium were logged day by day.', 'OWShips-WW1-06-HMS_Calcutta.htm')
if __name__ == '__main__':
    import collections
    print(len(ROWS), collections.Counter(x['group'] for x in ROWS))
