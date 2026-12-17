"""Place names for eThekwini + KwaDukuza/Ballito (north) to Ugu (south). Lower-case match on word boundaries."""
import re

# beaches / coastal nodes (north to south)
BEACHES = ['Zinkwazi', 'Blythedale', 'Tinley Manor', 'Sheffield Beach', 'Salt Rock', 'Thompson\'s Bay', 'Thompsons Bay',
           'Ballito', 'Willard Beach', 'Clarke Bay', 'Chaka\'s Rock', 'Chakas Rock', 'Shaka\'s Rock', 'Shakas Rock',
           'Umhlali', 'Zimbali', 'Westbrook', 'Tongaat Beach', 'La Mercy', 'Umdloti', 'Mdloti', 'Umhlanga', 'uMhlanga',
           'Bronze Beach', 'Lighthouse Beach', 'Granny\'s Pool', 'Grannys Pool', 'Bronze Bay', 'Glenashley', 'La Lucia',
           'Durban North', 'Beachwood', 'Blue Lagoon', 'Suncoast', 'Country Club', 'Battery Beach', 'Laguna', 'Snake Park',
           'Bay of Plenty', 'North Beach', 'Dairy Beach', 'South Beach', 'Addington', 'uShaka', 'Ushaka', 'Golden Mile',
           'Point', 'Vetch\'s', 'Vetchies', 'Wedge Beach', 'Ansteys', 'Anstey\'s', 'Brighton Beach', 'Cave Rock', 'Bluff',
           'Garvies', 'Reunion', 'Isipingo', 'Toti', 'Amanzimtoti', 'Pipeline Beach', 'Inyoni Rocks', 'Warner Beach',
           'Doonside', 'Winklespruit', 'St Winifred', 'Illovo', 'Karridene', 'Umgababa', 'Ilfracombe', 'Umkomaas',
           'Clansthal', 'Widenham', 'Scottburgh', 'Park Rynie', 'Pennington', 'Kelso', 'Sezela', 'Mtwalume', 'Hibberdene',
           'Pumula', 'Melville', 'Port Shepstone', 'Shelly Beach', 'St Michael\'s', 'Uvongo', 'Manaba', 'Margate',
           'Ramsgate', 'Southbroom', 'Marina Beach', 'San Lameer', 'Trafalgar', 'Palm Beach', 'Glenmore', 'Port Edward',
           'Umzumbe', 'Munster', 'Leisure Bay', 'Mtentweni', 'Umtentweni', 'Sea Park', 'Southport', 'Bazley',
           'Rocky Bay', 'Durban harbour', 'Durban port', 'Vetch', 'Maydon Wharf', 'Wilsons Wharf', 'Wilson\'s Wharf',
           'Blue Lagoon', 'Fynnland', 'Silverglen', 'Treasure Beach', 'Brighton', 'Durban beachfront', 'beachfront']
RIVERS = ['uMngeni', 'Umgeni', 'Mngeni', 'Umbilo', 'Umhlatuzana', 'Mhlatuzana', 'Umlaas', 'Mlazi', 'Umlazi River',
          'Isipingo River', 'Amanzimtoti River', 'Little Amanzimtoti', 'Manzimtoti', 'Lovu', 'Msimbazi', 'Mkomazi',
          'Umkomazi', 'Umdloti River', 'Mdloti River', 'Ohlanga', 'Umhlanga River', 'Tongati', 'Tongaat River',
          'Mhlali', 'Umhlali River', 'Umvoti', 'Mvoti', 'Zinkwazi River', 'Nonoti', 'Umzinto', 'Mpambanyoni',
          'Aliwal', 'Umzimkulu', 'Mzimkhulu', 'Mbokodweni', 'Umbokodweni', 'Umbogintwini', 'Palmiet', 'Aller',
          'Quarry Road', 'Umkhumbane', 'Mkhumbane', 'Cato Manor', 'Sea Cow Lake', 'Piesang', 'Mhlangeni', 'Bayhead',
          'Mzinto', 'Mtamvuna', 'Umtamvuna', 'Kaba', 'Boboyi', 'Mbango', 'Ifafa', 'Sezela River', 'Mzumbe',
          'Umtentweni River', 'Vungu', 'Uvongo River', 'Mhlangankulu', 'Bilanhlolo', 'Mbizana', 'Umzimkhulu',
          'Blackburn', 'Umngeni estuary', 'Umgeni estuary', 'Beachwood Mangroves', 'Durban Bay', 'Mlazi River',
          'Umbilo River', 'Ntuzuma', 'Mhlanga lagoon', 'Umhlanga lagoon', 'Siyaya', 'Molweni', 'Umsunduzi', 'Msunduzi',
          'Emolweni', 'Kranskloof', 'Westville stream', 'Hlawe']
SUBURBS = ['Hatton Estate', 'Cowies Hill', "Cowie's Hill", 'Finnemore', 'Northdene', 'Kenneth Gardens', 'Iphahla', 'Durban', 'eThekwini', 'Ethekwini', 'KwaDukuza', 'Stanger', 'Ballito', 'Umhlali', 'Shakaskraal', 'Tongaat',
           'Verulam', 'Phoenix', 'Inanda', 'KwaMashu', 'Ntuzuma', 'Newlands', 'Duffs Road', 'Redhill', 'Red Hill',
           'Greenwood Park', 'Avoca', 'Effingham', 'Briardene', 'Sea Cow Lake', 'Riverside', 'Prospect Hall',
           'Durban North', 'Morningside', 'Musgrave', 'Berea', 'Glenwood', 'Overport', 'Sydenham', 'Asherville',
           'Springfield', 'Clare Estate', 'Reservoir Hills', 'Westville', 'Pinetown', 'New Germany', 'Kloof',
           'Hillcrest', 'Gillitts', 'Waterfall', 'Assagay', 'Botha\'s Hill', 'Bothas Hill', 'Everton', 'Queensburgh',
           'Malvern', 'Escombe', 'Northdene', 'Moseley', 'Bellair', 'Sherwood', 'Mayville', 'Cato Manor', 'Chesterville',
           'Chatsworth', 'Shallcross', 'Umlazi', 'Lamontville', 'Montclair', 'Woodlands', 'Yellowwood Park',
           'Hillary', 'Bluff', 'Wentworth', 'Merebank', 'Jacobs', 'Mobeni', 'Clairwood', 'Prospecton', 'Isipingo',
           'Lotus Park', 'Umbogintwini', 'Athlone Park', 'Amanzimtoti', 'Kingsburgh', 'Illovo', 'Folweni',
           'Magabeni', 'Umkomaas', 'Craigieburn', 'Mpumalanga', 'Hammarsdale', 'Cato Ridge', 'Marianhill',
           'Mariannhill', 'KwaDabeka', 'Clermont', 'KwaNdengezi', 'Dassenhoek', 'Umbumbulu', 'Sea View', 'Seaview',
           'Rossburgh', 'Umbilo', 'Glenmore', 'Bulwer', 'Essenwood', 'Greyville', 'Windermere', 'Stamford Hill',
           'Point', 'Congella', 'Maydon Wharf', 'Bayhead', 'Montclair', 'Sydenham', 'Puntans Hill', 'Parlock',
           'Zwelisha', 'Mount Moreland', 'Mt Moreland', 'Cornubia', 'Ottawa', 'Waterloo', 'Hazelmere',
           'Mount Edgecombe', 'Mt Edgecombe', 'Glen Anil', 'Glenhills', 'Umgeni Park', 'Kenville', 'Sea Cow Lake',
           'Durban CBD', 'Warwick', 'Victoria Embankment', 'Esplanade', 'Margaret Mncadi', 'Umhlanga Ridge',
           'Umhlanga Rocks', 'Somerset Park', 'Sunningdale', 'Hawaan', 'Prestondale', 'Herrwood', 'Umgeni Road',
           'Sibaya', 'Port Shepstone', 'Margate', 'Ugu', 'Ray Nkonyeni', 'Umdoni', 'Umzumbe', 'Scottburgh',
           'Pennington', 'Hibberdene', 'Shelly Beach', 'Ramsgate', 'Southbroom', 'Uvongo', 'Port Edward', 'Umzinto',
           'Park Rynie', 'Sezela', 'Mtwalume', 'Ifafa', 'Ilembe', 'iLembe', 'Mandeni', 'Groutville', 'Darnall',
           'Blythedale', 'Zinkwazi', 'Sheffield', 'Salt Rock', 'Zimbali', 'Seaward', 'KZN', 'KwaZulu-Natal',
           'Avoca Hills', 'Grove End', 'Westham', 'Stonebridge', 'Rainham', 'Woodview', 'Clayfield', 'Brookdale',
           'Greenbury', 'Eastbury', 'Mount Vernon', 'Bonela', 'Wiggins', 'Sherwood', 'Ridge', 'Toti']
WWTW = ['Northern Wastewater', 'Northern WWTW', 'Northern Works', 'Central Works', 'Central Wastewater', 'Southern Works',
        'Southern Wastewater', 'Central Sea Outfall', 'Southern Sea Outfall', 'KwaMashu Wastewater', 'KwaMashu WWTW',
        'Phoenix Wastewater', 'Phoenix WWTW', 'Umhlanga Wastewater', 'Umhlanga WWTW', 'Umdloti Wastewater',
        'Tongaat Central', 'Tongaat Wastewater', 'Verulam Wastewater', 'Umbilo Wastewater', 'Umbilo WWTW',
        'Umhlatuzana Wastewater', 'Isipingo Wastewater', 'Amanzimtoti Wastewater', 'Kingsburgh Wastewater',
        'New Germany Wastewater', 'Hammarsdale Wastewater', 'Mpumalanga Wastewater', 'Glenwood Road', 'Craigieburn',
        'Genazzano', 'Dassenhoek', 'KwaNdengezi', 'Magabeni', 'Umkomaas Wastewater', 'Darvill', 'Sapref',
        'Mahatma Gandhi', 'Kennedy Road', 'Prospecton pump', 'Riverside pump', 'Ohlanga pump', 'Umhlanga Rocks Drive',
        'Ballito Wastewater', 'Frasers', 'Sheffield Wastewater', 'Shakaskraal', 'Darnall Wastewater',
        'Margate Wastewater', 'Shelly Beach Wastewater', 'Port Shepstone Wastewater', 'Scottburgh Wastewater',
        'Umzinto Wastewater', 'Pennington Wastewater', 'Hibberdene Wastewater', 'Southbroom Wastewater',
        'Ramsgate Wastewater', 'Bayview', 'Beachwood pump', 'Effingham pump']

ALL = sorted(set(BEACHES + RIVERS + SUBURBS + WWTW), key=len, reverse=True)
_PAT = re.compile(r"(?<![A-Za-z])(" + '|'.join(re.escape(p) for p in ALL) + r")(?![A-Za-z])", re.I)
# ambiguous short names that must not count alone as in-area evidence
WEAK = {'point', 'ridge', 'kzn', 'kwazulu-natal', 'beachfront', 'sherwood', 'brighton', 'glenmore', 'melville',
        'riverside', 'waterfall', 'esplanade', 'warwick', 'seaward', 'everton', 'ottawa', 'waterloo', 'sheffield',
        'jacobs', 'woodlands', 'berea', 'malvern', 'springfield', 'phoenix', 'newlands', 'escombe', 'bellair',
        'westville stream', 'sydenham', 'montclair', 'hillary', 'kelso', 'trafalgar', 'munster', 'palm beach',
        'sea park', 'southport', 'clansthal', 'widenham', 'kaba', 'aller', 'blackburn', 'pumula', 'manaba',
        'rocky bay', 'bazley', 'grove end', 'westham', 'stonebridge', 'rainham', 'woodview', 'clayfield', 'brookdale',
        'greenbury', 'eastbury', 'mount vernon', 'bonela', 'wiggins', 'toti', 'bulwer', 'windermere', 'ugu',
        'bayview', 'frasers', 'country club', 'snake park', 'laguna', 'point', 'north beach', 'south beach',
        'golden mile', 'lighthouse beach', 'dairy beach', 'battery beach', 'reunion', 'the point', 'ridge',
        'mobeni', 'umbilo', 'glenwood', 'darnall', 'sezela', 'ifafa', 'durban port'}
STRONG_CTX = re.compile(r'durban|ethekwini|umhlanga|ballito|kwadukuza|amanzimtoti|ugu|ray nkonyeni|umdoni|ilembe|'
                        r'south coast|north coast|port shepstone|margate', re.I)
WATERBODY = re.compile(r"(?<![A-Za-z])((?:" + '|'.join(re.escape(r) for r in sorted(RIVERS, key=len, reverse=True)) +
                       r")(?:\s+(?:River|estuary|lagoon|canal|stream))?|[A-Z][a-zA-Z']+(?:\s[A-Z][a-zA-Z']+)?\s(?:Beach|River|Lagoon|Estuary|Canal|Bay|Rock Pool|tidal pool))(?![A-Za-z])")


def places(text):
    seen = []
    for m in _PAT.finditer(text or ''):
        p = m.group(1)
        if p.lower() not in [s.lower() for s in seen]:
            seen.append(p)
    return seen


def in_area(text):
    ps = places(text)
    strong = [p for p in ps if p.lower() not in WEAK]
    return bool(strong) or (bool(ps) and bool(STRONG_CTX.search(text or '')))


UPSTREAM = re.compile(r'Pietermaritzburg|Msunduzi|Howick|Mpophomeni|Hilton|Midmar|Ladysmith|Newcastle|Estcourt|Richards Bay|uMhlathuze|Empangeni|uThukela|Tugela|Mooi River|Greytown|Ulundi|Vryheid|Hammanskraal', re.I)
AMBIG = {'msunduzi', 'umsunduzi', 'umngeni', 'mngeni', 'umgeni', 'kzn', 'kwazulu-natal', 'mpumalanga'}


def strong_places(text):
    return [p for p in places(text) if p.lower() not in WEAK and p.lower() not in AMBIG]


def in_area_strict(text):
    """For outlets that are not Durban-local: need an unambiguous coastal-area place; upstream/PMB-only stories excluded."""
    sp = strong_places(text)
    if sp:
        return True
    return False


def waterbodies(text):
    out = []
    for m in WATERBODY.finditer(text or ''):
        w = m.group(1).strip()
        if w.split()[0].lower() in ('the', 'a', 'this', 'that', 'blue', 'flag', 'our', 'their', 'its', 'every', 'one'):
            continue
        if w.lower() not in [o.lower() for o in out]:
            out.append(w)
    return out
