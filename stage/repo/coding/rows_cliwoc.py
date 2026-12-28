"""Hand-coded events from 18th/19th-century logs in the CLIWOC 1.5 climate database (Dutch, Spanish, French and British logs).

Positions are the noon positions in the database. MCC ships belonged to the Middelburgsche Commercie Compagnie, a slave-trading company.
"""
ROWS = []
U = 'https://www.historicalclimatology.com/cliwoc.html'
def r(**k): ROWS.append(dict({'sex': 'M', 'detail': 'C', 'url': U, 'onset_basis': 'log date'}, **k))
r(ship='[Spanish mail packet]', ship_type='mail ship', year=1766, voyage_from='Havana', voyage_to='La Coruña', sail_date='1766-11-19', name='[the sailor]', role='seaman', dx='"en su delirio"', group='delirium', psychosis=0, onset='1766-12-12', lat=35.97, lon=-49.06, outcome='died', source_ref='Archivo General de Indias, Correos 273A R3', summary='Died in his delirium at three in the morning, mid-Atlantic.')
r(ship='[Dutch corvette, Capt. C. Eeg]', ship_type='warship', year=1827, voyage_from='Mauritius', voyage_to='Texel', sail_date='1827-08-08', name='[one of two invalids]', role='invalid passenger', dx='"krankzinnig" (insane)', group='psychosis or mania', psychosis=2, onset='1827-09-11', lat=-33.14, lon=15.78, outcome='died', source_ref='Nationaal Archief 2.12.03 MAR D23905/3601', summary='Two invalids being shipped home died off the Cape; the log notes one was insane.')
r(ship='[MCC frigate, log 1208]', ship_type='slave ship', year=1754, voyage_from='Epe', voyage_to='Cameroon', sail_date='1754-11-16', name='[the captain]', role='captain', dx='headache, then speechless with "stuipen" (convulsions)', group='epilepsy or seizures', psychosis=0, onset='1755-04-02', lat=-1.87, lon=2.54, source_ref='Zeeuws Archief, MCC 20/1208', summary='Came back from the shore with a headache, then lost his speech and convulsed.')
r(ship='[MCC ship, log 1369]', ship_type='slave ship', year=1766, voyage_from='Gulf of Guinea coast', name='Stoffel van Meesers (?)', role='sailor', dx='"vallende ziekte" (falling sickness)', group='epilepsy or seizures', psychosis=0, onset='1766-02-12', lat=7.18, lon=-29.79, source_ref='Zeeuws Archief, MCC 20/1369', summary='First fit anyone had seen in him on the voyage.')
if __name__ == '__main__': print(len(ROWS))
