#!/usr/bin/env python3
"""
Parse Wikipedia data and generate comprehensive terror attacks JSON for Israel
"""

import json
import re
import requests
from datetime import datetime

# Israeli cities and locations for geocoding
ISRAEL_LOCATIONS = {
    "Jerusalem": [31.7683, 35.2137],
    "Tel Aviv": [32.0853, 34.7818],
    "Haifa": [32.7940, 34.9896],
    "Beersheba": [31.2518, 34.7913],
    "Netanya": [32.3215, 34.8532],
    "Ashkelon": [31.6658, 34.5664],
    "Ashdod": [31.8044, 34.6553],
    "Eilat": [29.5577, 34.9519],
    "Afula": [32.6074, 35.2894],
    "Hadera": [32.4340, 34.9196],
    "Rishon LeZion": [31.9730, 34.7925],
    "Petah Tikva": [32.0841, 34.8878],
    "Kfar Saba": [32.1780, 34.9078],
    "Ra'anana": [32.1841, 34.8711],
    "Herzliya": [32.1663, 34.8463],
    "Ramat Gan": [32.0832, 34.8141],
    "Bnei Brak": [32.0833, 34.8333],
    "Holon": [32.0117, 34.7728],
    "Bat Yam": [32.0171, 34.7514],
    "Nahariya": [33.0058, 35.0926],
    "Acre": [32.9260, 35.0836],
    "Kiryat Shmona": [33.2075, 35.5708],
    "Ma'alot": [33.0167, 35.2667],
    "Safed": [32.9658, 35.4983],
    "Tiberias": [32.7922, 35.5312],
    "Nazareth": [32.6996, 35.3035],
    "Beit She'an": [32.5024, 35.4977],
    "Dimona": [31.0700, 35.0333],
    "Sderot": [31.5167, 34.5917],
    "Ofakim": [31.3167, 34.6167],
    "Kiryat Gat": [31.6061, 34.7717],
    "Kiryat Malakhi": [31.7333, 34.7500],
    "Lod": [31.9514, 34.8883],
    "Ramla": [31.9275, 34.8625],
    "Rehovot": [31.8928, 34.8113],
    "Yavne": [31.8667, 34.7333],
    "Modiin": [31.8977, 35.0104],
    "Beit Shemesh": [31.7514, 34.9886],
    "Kiryat Arba": [31.5244, 35.1197],
    "Hebron": [31.5326, 35.0998],
    "Nablus": [32.2211, 35.2544],
    "Jenin": [32.4607, 35.2994],
    "Tulkarm": [32.3104, 35.0286],
    "Qalqilya": [32.1892, 34.9703],
    "Ramallah": [31.9038, 35.2034],
    "Bethlehem": [31.7049, 35.2078],
    "Jericho": [31.8610, 35.4607],
    "Gaza": [31.5017, 34.4668],
    # Specific locations
    "Dizengoff": [32.0809, 34.7739],
    "Ben Yehuda Street": [31.7819, 35.2183],
    "Mahane Yehuda": [31.7850, 35.2117],
    "French Hill": [31.8053, 35.2314],
    "Gilo": [31.7333, 35.2000],
    "Pisgat Ze'ev": [31.8264, 35.2439],
    "Neve Ya'akov": [31.8389, 35.2403],
    "Har Nof": [31.7733, 35.1747],
    "Mount Scopus": [31.7925, 35.2455],
    "Old City": [31.7767, 35.2345],
    "Jaffa Road": [31.7857, 35.2007],
    "King George Street": [31.7800, 35.2167],
    "Zion Square": [31.7811, 35.2189],
    "Central Bus Station Tel Aviv": [32.0561, 34.7792],
    "Central Bus Station Jerusalem": [31.7889, 35.2033],
    "Sarona": [32.0722, 34.7872],
    "Dolphinarium": [32.0648, 34.7586],
    "Park Hotel": [32.3215, 34.8532],
    "Sbarro": [31.7789, 35.2192],
    "Café Moment": [31.7750, 35.2167],
    "Café Apropo": [32.0777, 34.7680],
    "Maxim": [32.8191, 34.9983],
    "Matza Restaurant": [32.8191, 34.9983],
    "Stage Club": [32.0739, 34.7678],
    "Sheffield Club": [31.9730, 34.7925],
    "Mercaz HaRav": [31.7800, 35.1928],
    # Areas/Regions
    "Negev": [30.8500, 34.7500],
    "Galilee": [32.9000, 35.5000],
    "Golan Heights": [32.9500, 35.7500],
    "Jordan Valley": [32.0000, 35.5000],
    "West Bank": [31.9000, 35.2000],
    "Gaza Strip": [31.4500, 34.4000],
    # Kibbutzim and settlements
    "Be'eri": [31.4333, 34.4833],
    "Kfar Aza": [31.4833, 34.4333],
    "Nir Oz": [31.3667, 34.4167],
    "Re'im": [31.3833, 34.4500],
    "Kissufim": [31.3667, 34.4000],
    "Nahal Oz": [31.4833, 34.5167],
    "Netiv HaAsara": [31.5333, 34.5167],
    "Alumim": [31.4000, 34.4500],
    "Ein HaShlosha": [31.3500, 34.4000],
    "Holit": [31.2167, 34.3833],
    "Kerem Shalom": [31.2167, 34.2667],
    "Nirim": [31.3333, 34.3500],
    "Magen": [31.2833, 34.3333],
    "Yakhini": [31.2500, 34.3500],
    "Sufa": [31.2333, 34.3000],
    "Erez": [31.5333, 34.5500],
    "Itamar": [32.1939, 35.3064],
    "Beit El": [31.9500, 35.2333],
    "Ofra": [31.9667, 35.2667],
    "Shiloh": [32.0500, 35.2833],
    "Eli": [32.0833, 35.2667],
    "Ariel": [32.1058, 35.1731],
    "Ma'ale Adumim": [31.7778, 35.3000],
    "Gush Etzion": [31.6500, 35.1167],
    "Efrat": [31.6500, 35.1500],
    "Tekoa": [31.6333, 35.2167],
    "Beit Lid": [32.3333, 34.9167],
    "Megiddo": [32.5833, 35.1833],
    "Binyamina": [32.5167, 34.9500],
    "Atlit": [32.6833, 34.9333],
    "Caesarea": [32.5000, 34.8833],
    "Zichron Ya'akov": [32.5667, 34.9500],
    "Pardes Hanna": [32.4667, 34.9667],
    "Kiryat Motzkin": [32.8333, 35.0667],
    "Kiryat Yam": [32.8500, 35.0667],
    "Kiryat Bialik": [32.8333, 35.0833],
    "Nesher": [32.7667, 35.0333],
    "Tirat Carmel": [32.7667, 34.9667],
    "Karmiel": [32.9167, 35.3000],
    "Shefa-Amr": [32.8056, 35.1694],
    "Elad": [32.0525, 34.9508],
    "Kiryat Yearim": [31.8000, 35.1000],
    "Scorpions Pass": [30.8500, 35.1167],
    "Ma'ale Akrabim": [30.8833, 35.1333],
    "Netzarim": [31.4333, 34.4500],
    "Kfar Darom": [31.3833, 34.3667],
    "Dugit": [31.5500, 34.4833],
    "Mehola": [32.3167, 35.5167],
    "Beka'ot": [32.2667, 35.5333],
    "Kibbutz Misgav Am": [33.2833, 35.5333],
    "Avivim": [33.0833, 35.4500],
    "Shluhot": [32.4500, 35.5167],
    "Coastal Road": [32.2000, 34.8500],
    "Savoy Hotel": [32.0873, 34.7667],
    # October 7 locations
    "Nova Festival": [31.3833, 34.4500],
    "Psyduck Festival": [31.3500, 34.4000],
    "Zikim": [31.5333, 34.5333],
    "Yad Mordechai": [31.5833, 34.5667],
    "Ashkelon Beach": [31.6658, 34.5500],
    # Junctions
    "Beit Lid Junction": [32.3333, 34.9167],
    "Megiddo Junction": [32.5833, 35.1833],
    "Patt Junction": [31.7500, 35.1833],
    "Netzarim Junction": [31.4333, 34.4500],
    "Mehola Junction": [32.3167, 35.5167],
    "Mei Ami Junction": [32.4500, 35.0333],
    "Wadi Ara": [32.4500, 35.0833],
    "Armon HaNatziv": [31.7528, 35.2378],
    "Temple Mount": [31.7781, 35.2353],
    "Western Wall": [31.7767, 35.2344],
    "Damascus Gate": [31.7833, 35.2297],
    "Jaffa": [32.0500, 34.7500],
    "Hawara": [32.1667, 35.2667],
    # 2024-2025 attack locations
    "Glilot": [32.1500, 34.8167],
    "Ramat HaSharon": [32.1453, 34.8392],
    "al-Funduq": [32.1833, 35.0667],
    "Karkur": [32.5167, 34.9667],
    "Harod Valley": [32.5500, 35.4000],
}

# Non-Israel locations to filter out
NON_ISRAEL_LOCATIONS = [
    "Athens", "Zurich", "Munich", "Rome", "Paris", "London", "Buenos Aires",
    "Istanbul", "Entebbe", "Larnaca", "Nairobi", "Mombasa", "Achille Lauro",
    "Mediterranean Sea", "Near Zurich", "Athens Airport"
]

def geocode_location(location):
    """Get coordinates for a location in Israel"""
    # Check our local database first
    for key, coords in ISRAEL_LOCATIONS.items():
        if key.lower() in location.lower():
            return coords

    # Try Nominatim API for unknown locations
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={location},Israel&format=json&limit=1"
        headers = {"User-Agent": "TerrorAttackMap/1.0"}
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        if data:
            return [float(data[0]['lat']), float(data[0]['lon'])]
    except:
        pass

    # Default to Jerusalem if nothing found
    return [31.7683, 35.2137]

def is_israel_location(location):
    """Check if location is in Israel"""
    for non_israel in NON_ISRAEL_LOCATIONS:
        if non_israel.lower() in location.lower():
            return False
    return True

def parse_date(date_str):
    """Parse date from various formats"""
    date_str = date_str.strip()
    # Remove wikilinks
    date_str = re.sub(r'\[\[([^\]|]+)\|?[^\]]*\]\]', r'\1', date_str)
    date_str = date_str.strip()

    formats = [
        "%B %d, %Y",
        "%d %B %Y",
        "%Y-%m-%d",
        "%B %d %Y",
        "%d-%m-%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except:
            continue

    # Try to extract year-month-day with regex
    match = re.search(r'(\d{4})-(\d{1,2})-(\d{1,2})', date_str)
    if match:
        return f"{match.group(1)}-{match.group(2).zfill(2)}-{match.group(3).zfill(2)}"

    return None

def parse_number(num_str):
    """Parse number from string, handling ranges and text"""
    if not num_str:
        return 0
    num_str = str(num_str).strip()
    num_str = re.sub(r'\[\[.*?\]\]', '', num_str)
    num_str = re.sub(r'<ref.*?</ref>', '', num_str)
    num_str = re.sub(r'<ref.*?/>', '', num_str)
    num_str = num_str.replace('+', '').replace('~', '').replace('approx.', '')

    # Handle ranges like "100-130" - take the first number
    if '-' in num_str:
        num_str = num_str.split('-')[0]

    # Handle "over X" or "more than X"
    num_str = re.sub(r'(over|more than|at least)\s*', '', num_str, flags=re.I)

    match = re.search(r'(\d+)', num_str)
    if match:
        return int(match.group(1))
    return 0

def parse_wikitable_row(row):
    """Parse a wikitable row into attack data"""
    cells = re.split(r'\|\|', row)
    if len(cells) < 4:
        return None

    # Clean cells
    cells = [re.sub(r'^\|', '', c.strip()) for c in cells]

    attack = {}

    # Try to identify columns
    for i, cell in enumerate(cells):
        cell_lower = cell.lower()
        cell_clean = re.sub(r'\[\[([^\]|]+)\|?[^\]]*\]\]', r'\1', cell)
        cell_clean = re.sub(r'<ref.*?</ref>', '', cell_clean)
        cell_clean = re.sub(r'<ref.*?/>', '', cell_clean)
        cell_clean = cell_clean.strip()

        # Check for date patterns
        if re.search(r'\d{1,2}\s+(January|February|March|April|May|June|July|August|September|October|November|December)', cell, re.I) or \
           re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}', cell, re.I):
            attack['date'] = parse_date(cell_clean)

        # Check for location (usually contains [[...]])
        elif '[[' in cell and 'date' in attack and 'location' not in attack:
            location = re.sub(r'\[\[([^\]|]+)\|?[^\]]*\]\]', r'\1', cell)
            attack['location'] = location.strip()

        # Check for numbers (dead/injured)
        elif re.match(r'^\d+', cell_clean):
            num = parse_number(cell_clean)
            if 'killed' not in attack:
                attack['killed'] = num
            elif 'wounded' not in attack:
                attack['wounded'] = num

    return attack if attack.get('date') and attack.get('location') else None

# Main list of attacks - manually curated from Wikipedia data
ATTACKS = [
    # 1948-1950s
    {"date": "1948-04-13", "name": "Hadassah Medical Convoy Massacre", "location": "Jerusalem", "killed": 78, "wounded": 0, "type": "Ambush", "perpetrator": "Arab forces", "description": "<strong>78 doctors, nurses, patients, and faculty murdered.</strong> Arab forces ambushed a medical convoy heading to Hadassah Hospital. Victims were burned alive in their vehicles. British forces nearby refused to intervene for hours as the massacre unfolded. Bodies were mutilated beyond recognition."},
    {"date": "1952-01-01", "name": "Beit Jirja attack", "location": "Beit Jirja", "killed": 1, "wounded": 0, "type": "Shooting", "perpetrator": "Fedayeen", "description": "Fedayeen infiltrators murdered a civilian worker in the Negev desert."},
    {"date": "1953-03-17", "name": "Ma'ale Akrabim massacre", "location": "Scorpions Pass", "killed": 11, "wounded": 2, "type": "Ambush", "perpetrator": "Fedayeen", "description": "<strong>Passengers executed one by one.</strong> Fedayeen ambushed a bus traveling from Eilat. After stopping the bus, terrorists boarded and shot passengers at point-blank range. <strong>A pregnant woman was among those murdered.</strong>"},
    {"date": "1954-03-17", "name": "Scorpions Pass attack", "location": "Scorpions Pass", "killed": 11, "wounded": 0, "type": "Ambush", "perpetrator": "Egyptian Fedayeen", "description": "<strong>11 passengers slaughtered.</strong> Egyptian-backed fedayeen stopped a civilian bus and executed all passengers, including <strong>women and elderly</strong>."},
    {"date": "1956-04-11", "name": "Shafrir Synagogue attack", "location": "Shafrir", "killed": 5, "wounded": 5, "type": "Grenade Attack", "perpetrator": "Fedayeen", "description": "<strong>Grenades thrown into synagogue during evening prayers.</strong> Fedayeen terrorists targeted Jewish worshippers, murdering 5 including <strong>children studying Torah</strong>."},
    {"date": "1956-04-12", "name": "Negev bus attack", "location": "Negev", "killed": 3, "wounded": 0, "type": "Shooting", "perpetrator": "Fedayeen", "description": "Fedayeen murdered 3 agricultural workers, leaving their bodies in the fields."},

    # 1970s
    {"date": "1970-05-08", "name": "Avivim school bus massacre", "location": "Avivim", "killed": 12, "wounded": 25, "type": "Ambush", "perpetrator": "PFLP-GC", "description": "<strong>9 CHILDREN MURDERED.</strong> PFLP terrorists fired rockets at a school bus full of children. <strong>The youngest victim was 6 years old.</strong> Children's bodies were torn apart by shrapnel. 19 children were orphaned in a single attack."},
    {"date": "1972-05-30", "name": "Lod Airport massacre", "location": "Lod", "killed": 26, "wounded": 80, "type": "Shooting", "perpetrator": "Japanese Red Army/PFLP", "description": "<strong>26 murdered in cold blood.</strong> Japanese Red Army terrorists, working with PFLP, opened fire with automatic weapons on crowds at the airport. Victims included Christian pilgrims from Puerto Rico. Terrorists threw grenades at the wounded."},
    {"date": "1974-04-11", "name": "Kiryat Shmona massacre", "location": "Kiryat Shmona", "killed": 18, "wounded": 15, "type": "Shooting", "perpetrator": "PFLP-GC", "description": "<strong>8 CHILDREN SLAUGHTERED.</strong> Terrorists went apartment to apartment, executing families. <strong>Entire families were wiped out, including babies in their cribs.</strong> One family lost 5 members. Terrorists deliberately targeted children's bedrooms."},
    {"date": "1974-05-15", "name": "Ma'alot school massacre", "location": "Ma'alot", "killed": 31, "wounded": 70, "type": "Hostage Taking", "perpetrator": "DFLP", "description": "<strong>22 CHILDREN MURDERED.</strong> DFLP terrorists took 115 schoolchildren hostage on a field trip. When rescue was attempted, terrorists opened fire on the children and threw grenades. <strong>Children aged 14-16 were executed.</strong> Many were shot while trying to shield their friends."},
    {"date": "1975-03-05", "name": "Savoy Hotel attack", "location": "Tel Aviv", "killed": 11, "wounded": 0, "type": "Hostage Taking", "perpetrator": "Fatah", "description": "Fatah terrorists arrived by boat and seized the beachfront hotel. 8 hostages murdered including tourists. <strong>A Holocaust survivor was among the victims.</strong>"},
    {"date": "1975-07-04", "name": "Zion Square bombing", "location": "Jerusalem", "killed": 15, "wounded": 77, "type": "Bombing", "perpetrator": "PLO", "description": "<strong>15 murdered while shopping.</strong> PLO placed a bomb disguised inside a refrigerator. Explosion tore through crowded market street. <strong>Victims included a pregnant woman and children.</strong> Body parts scattered across the square."},
    {"date": "1978-03-11", "name": "Coastal Road massacre", "location": "Coastal Road", "killed": 38, "wounded": 71, "type": "Bus Hijacking", "perpetrator": "Fatah", "description": "<strong>13 CHILDREN MURDERED.</strong> Fatah terrorists hijacked two buses full of families on a Saturday outing. <strong>American photographer Gail Rubin was murdered first on the beach.</strong> Terrorists shot passengers at point-blank range. A mother was killed shielding her children. The deadliest terror attack in Israeli history until October 7."},

    # 1980s
    {"date": "1980-04-07", "name": "Misgav Am hostage crisis", "location": "Kibbutz Misgav Am", "killed": 3, "wounded": 7, "type": "Hostage Taking", "perpetrator": "ALF", "description": "<strong>Terrorists seized a nursery full of infants and toddlers.</strong> Arab Liberation Front held babies hostage. A 2-year-old child and his father were murdered. The kibbutz secretary was killed trying to protect the children."},
    {"date": "1989-07-06", "name": "Bus 405 attack", "location": "Kiryat Yearim", "killed": 16, "wounded": 27, "type": "Bus Attack", "perpetrator": "PIJ", "description": "<strong>16 passengers murdered.</strong> A terrorist grabbed the steering wheel of a crowded bus and drove it off a cliff into a ravine. <strong>Women and elderly crushed in the wreckage.</strong> Survivors heard screams of the dying for hours."},

    # 1990s - First Intifada and Oslo period
    {"date": "1990-05-20", "name": "Rishon LeZion massacre", "location": "Rishon LeZion", "killed": 7, "wounded": 16, "type": "Shooting", "perpetrator": "Israeli", "description": "Seven Palestinian workers killed by an Israeli gunman."},
    {"date": "1993-04-16", "name": "Mehola Junction bombing", "location": "Mehola Junction", "killed": 1, "wounded": 10, "type": "Suicide Bombing", "perpetrator": "Hamas/PIJ", "description": "<strong>First suicide bombing in Israel.</strong> Hamas began its campaign of suicide terror. The bomber drove an explosive-laden vehicle into a bus, inaugurating decades of civilian massacres."},
    {"date": "1994-04-06", "name": "Afula bus bombing", "location": "Afula", "killed": 8, "wounded": 40, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>8 murdered while waiting for bus.</strong> Hamas suicide bomber detonated in crowded bus station. <strong>A 17-year-old girl died shielding her friend.</strong> Body parts scattered across the station."},
    {"date": "1994-04-13", "name": "Hadera bus station bombing", "location": "Hadera", "killed": 5, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>5 murdered, 30 wounded.</strong> Hamas struck again one week after Afula. <strong>Pregnant woman severely wounded.</strong> Witnesses described scenes of carnage and screaming."},
    {"date": "1994-10-19", "name": "Dizengoff Street bus bombing", "location": "Tel Aviv", "killed": 22, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>22 MURDERED on morning commute.</strong> Hamas bomber detonated on packed Bus No. 5 on Dizengoff Street. <strong>Bodies flew from windows.</strong> The bus was torn in half. Among the dead: <strong>a mother and her daughter, soldiers heading to base, students going to school.</strong>"},
    {"date": "1994-11-11", "name": "Netzarim Junction bombing", "location": "Netzarim Junction", "killed": 3, "wounded": 11, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>3 soldiers murdered by bicycle bomb.</strong> Islamic Jihad terrorist on an explosive-laden bicycle approached soldiers and detonated."},
    {"date": "1994-12-25", "name": "Jerusalem bus bombing", "location": "Jerusalem", "killed": 0, "wounded": 13, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "Hamas suicide bombing on Jerusalem bus. 13 wounded, including <strong>children and elderly passengers.</strong>"},
    {"date": "1995-01-22", "name": "Beit Lid massacre", "location": "Beit Lid Junction", "killed": 22, "wounded": 69, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>22 YOUNG SOLDIERS MASSACRED.</strong> Two suicide bombers struck a bus stop where soldiers waited. The first bomber detonated among the crowd. <strong>The second waited for rescuers to arrive, then detonated among the wounded.</strong> Most victims were 18-20 years old, beginning their military service."},
    {"date": "1995-04-09", "name": "Kfar Darom bus attack", "location": "Kfar Darom", "killed": 8, "wounded": 52, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>8 murdered, including an American student.</strong> Islamic Jihad bomber drove explosives-laden van into Israeli bus. <strong>Young American Alisa Flatow, 20, killed.</strong> Her organs saved 5 lives through donation."},
    {"date": "1995-07-24", "name": "Ramat Gan bus bombing", "location": "Ramat Gan", "killed": 6, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>6 murdered on Bus 20.</strong> Hamas suicide bomber detonated during morning rush hour in the crowded suburb. <strong>A teacher and grandmother were among the dead.</strong>"},
    {"date": "1995-08-21", "name": "Ramat Eshkol bus bombing", "location": "Jerusalem", "killed": 4, "wounded": 100, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>American teacher among 4 murdered.</strong> Joan Davenny, a teacher from Connecticut, killed along with 3 Israelis. <strong>100 wounded.</strong> The bomber boarded a bus full of students."},
    {"date": "1996-02-25", "name": "First Jerusalem bus 18 bombing", "location": "Jerusalem", "killed": 26, "wounded": 48, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>26 MASSACRED on Bus 18.</strong> Hamas bomber detonated on a packed commuter bus near the central bus station. <strong>Bodies thrown into street.</strong> Among the dead: soldiers, students, and workers beginning their day. Blood ran down the streets."},
    {"date": "1996-02-25", "name": "Ashkelon bus station bombing", "location": "Ashkelon", "killed": 2, "wounded": 80, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>Simultaneous attack on same day.</strong> While Jerusalem buried its dead, Hamas struck again. 2 murdered, <strong>80 wounded including a 9-year-old child</strong> who lost limbs."},
    {"date": "1996-03-03", "name": "Second Jerusalem bus 18 bombing", "location": "Jerusalem", "killed": 19, "wounded": 7, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>19 MORE MURDERED - SAME BUS LINE ONE WEEK LATER.</strong> Hamas targeted the same Bus 18 route exactly one week after the first massacre. <strong>Among the dead: a 49-year-old mother of 5.</strong> The route became known as 'the line of death.'"},
    {"date": "1996-03-04", "name": "Dizengoff Center bombing", "location": "Tel Aviv", "killed": 13, "wounded": 130, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>13 MURDERED ON PURIM - CHILDREN'S HOLIDAY.</strong> Hamas bomber detonated outside Dizengoff Center shopping mall as families celebrated Purim. <strong>A 13-year-old boy in costume among the dead. Children's blood on their costumes.</strong> 130 wounded."},
    {"date": "1997-03-21", "name": "Café Apropo bombing", "location": "Tel Aviv", "killed": 3, "wounded": 48, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>3 women murdered at cafe.</strong> Hamas bomber walked into a crowded Tel Aviv cafe and detonated. All three victims were <strong>young women in their 20s and 30s meeting friends.</strong>"},
    {"date": "1997-07-30", "name": "Mahane Yehuda Market bombing", "location": "Jerusalem", "killed": 16, "wounded": 178, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>16 MURDERED while shopping for Shabbat.</strong> Two Hamas bombers detonated simultaneously in Jerusalem's crowded open-air market. <strong>Elderly women shopping, merchants, mothers buying food for their families.</strong> 178 wounded. Body parts hung from market stalls."},
    {"date": "1997-09-04", "name": "Ben Yehuda Street bombing", "location": "Jerusalem", "killed": 5, "wounded": 192, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>5 murdered including 3 teenage girls.</strong> Three Hamas bombers detonated on the crowded pedestrian mall. <strong>Smadar Elhanan, 14; Yael Botvin, 14; and Sivan Zarka, 14</strong> - three friends killed together. 192 wounded."},
    {"date": "1998-10-29", "name": "Kfar Darom school bus bombing", "location": "Gaza Strip", "killed": 1, "wounded": 3, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>Attack on school bus full of children.</strong> Hamas targeted a bus carrying children to school. One teacher killed shielding students."},
    {"date": "1998-11-06", "name": "Jerusalem bombing", "location": "Jerusalem", "killed": 2, "wounded": 20, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>2 murdered in coordinated attack.</strong> Two Islamic Jihad suicide bombers struck Mahane Yehuda market again. 20 wounded, including <strong>elderly shoppers.</strong>"},

    # 2000s - Second Intifada
    {"date": "2000-10-12", "name": "Ramallah lynching", "location": "Ramallah", "killed": 2, "wounded": 0, "type": "Lynching", "perpetrator": "Palestinian mob", "description": "<strong>Two reservists beaten, stabbed, and torn apart by mob.</strong> Vadim Nurzhitz and Yosef Avrahami were dragged from PA police station. One terrorist waved his blood-soaked hands to cheering crowd. <strong>Bodies mutilated beyond recognition.</strong>"},
    {"date": "2000-11-02", "name": "Mahane Yehuda Market attack", "location": "Jerusalem", "killed": 2, "wounded": 9, "type": "Car Bombing", "perpetrator": "PIJ", "description": "<strong>2 murdered at market.</strong> Booby-trapped car exploded near shoppers. Among the wounded were <strong>children and elderly.</strong>"},
    {"date": "2001-01-01", "name": "Netanya centre bombing", "location": "Netanya", "killed": 0, "wounded": 60, "type": "Bombing", "perpetrator": "Hamas", "description": "<strong>60 wounded on New Year's Day.</strong> Hamas car bomb targeted civilian crowds in city center. <strong>Children among the seriously wounded.</strong>"},
    {"date": "2001-03-04", "name": "Netanya bombing", "location": "Netanya", "killed": 3, "wounded": 60, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>3 murdered, 60 wounded.</strong> Hamas bomber detonated on crowded street. <strong>Victims included shoppers and workers.</strong>"},
    {"date": "2001-03-27", "name": "Egged bus 6 bombing", "location": "Jerusalem", "killed": 0, "wounded": 28, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>28 wounded including children.</strong> Hamas bomber detonated on bus in French Hill neighborhood."},
    {"date": "2001-03-28", "name": "Mifgash Shalom attack", "location": "Kfar Saba", "killed": 2, "wounded": 4, "type": "Suicide Bombing", "perpetrator": "Hamas/PIJ", "description": "<strong>2 teenagers murdered.</strong> Suicide bomber targeted a gas station where young people gathered. <strong>Victims were 16 and 18 years old.</strong>"},
    {"date": "2001-05-18", "name": "HaSharon Mall bombing", "location": "Netanya", "killed": 5, "wounded": 100, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>5 murdered at shopping mall entrance.</strong> Hamas bomber detonated among families shopping on Friday. <strong>Body parts scattered across mall entrance.</strong> 100 wounded."},
    {"date": "2001-06-01", "name": "Dolphinarium discotheque bombing", "location": "Tel Aviv", "killed": 21, "wounded": 132, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>21 TEENAGERS MURDERED.</strong> Hamas bomber targeted teens waiting outside beachfront nightclub on Friday night. <strong>Average age of victims: 16. The youngest victim was 14.</strong> Bodies of children scattered on the beach. 132 wounded. The deadliest attack on teenagers in Israel's history."},
    {"date": "2001-07-16", "name": "Binyamina train station bombing", "location": "Binyamina", "killed": 2, "wounded": 11, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>2 soldiers murdered waiting for train.</strong> Islamic Jihad bomber struck during evening commute."},
    {"date": "2001-08-09", "name": "Sbarro restaurant bombing", "location": "Jerusalem", "killed": 15, "wounded": 130, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>15 MURDERED INCLUDING 7 CHILDREN AND A PREGNANT WOMAN.</strong> Hamas bomber walked into crowded pizzeria full of families eating lunch. <strong>Malki Roth, 15, killed along with her entire family.</strong> A pregnant mother and her 3 children were murdered. <strong>A father and his 3 sons killed together.</strong> 130 wounded."},
    {"date": "2001-08-12", "name": "Wall Street Cafe bombing", "location": "Kiryat Motzkin", "killed": 0, "wounded": 21, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>21 wounded in cafe bombing.</strong> Islamic Jihad targeted young people at cafe. Several sustained permanent injuries."},
    {"date": "2001-09-04", "name": "Jerusalem car bombings", "location": "Jerusalem", "killed": 0, "wounded": 23, "type": "Car Bombing", "perpetrator": "Unknown", "description": "<strong>23 wounded in series of car bombs.</strong> Multiple explosions rocked Jerusalem streets. <strong>Children and elderly among the wounded.</strong>"},
    {"date": "2001-09-09", "name": "Nahariya train station bombing", "location": "Nahariya", "killed": 3, "wounded": 94, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>3 murdered, 94 wounded.</strong> Hamas bomber struck crowded train station. <strong>An Arab Israeli among the dead.</strong> Body parts thrown onto train tracks."},
    {"date": "2001-11-29", "name": "Egged bus 823 bombing", "location": "Haifa", "killed": 3, "wounded": 9, "type": "Suicide Bombing", "perpetrator": "PIJ/AAMB", "description": "<strong>3 murdered on morning bus.</strong> Suicide bomber targeted commuters. Among the dead: <strong>a grandmother heading to visit her grandchildren.</strong>"},
    {"date": "2001-12-01", "name": "Ben Yehuda Street bombing", "location": "Jerusalem", "killed": 11, "wounded": 188, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>11 TEENAGERS MURDERED.</strong> Two Hamas bombers detonated 20 seconds apart on the crowded pedestrian mall on Saturday night. A car bomb followed. <strong>The dead were aged 14-21.</strong> 188 wounded. Streets covered with blood."},
    {"date": "2001-12-02", "name": "Haifa bus 16 bombing", "location": "Haifa", "killed": 15, "wounded": 40, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>15 MURDERED the next day.</strong> Hamas struck again, 24 hours after Ben Yehuda massacre. Bomber detonated on packed bus. <strong>Victims included students heading to school.</strong>"},
    {"date": "2001-12-12", "name": "Neve Dekalim bus attack", "location": "Gaza Strip", "killed": 0, "wounded": 5, "type": "Bombing", "perpetrator": "Hamas", "description": "Hamas bomb attack on bus. 5 wounded."},
    {"date": "2002-01-17", "name": "Hadera bat mitzvah attack", "location": "Hadera", "killed": 7, "wounded": 33, "type": "Shooting", "perpetrator": "AAMB", "description": "<strong>7 MURDERED AT CELEBRATION.</strong> Terrorist opened fire on bat mitzvah party. <strong>A grandmother and her granddaughter killed together.</strong> Children watched their parents murdered before their eyes."},
    {"date": "2002-01-22", "name": "Jaffa Street shooting", "location": "Jerusalem", "killed": 2, "wounded": 37, "type": "Shooting", "perpetrator": "AAMB", "description": "<strong>2 women murdered.</strong> Terrorist opened fire on pedestrians on busy street. 37 wounded, many seriously."},
    {"date": "2002-01-25", "name": "Tel Aviv Old Central Bus Station", "location": "Tel Aviv", "killed": 0, "wounded": 24, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>24 wounded including migrant workers.</strong> Suicide bombing near bus station."},
    {"date": "2002-01-27", "name": "Jaffa Street bombing", "location": "Jerusalem", "killed": 1, "wounded": 150, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>First female suicide bomber.</strong> Wafa Idris murdered 1 and wounded 150 on busy shopping street. <strong>She was celebrated as a 'martyr' by Palestinian leadership.</strong>"},
    {"date": "2002-02-16", "name": "Karnei Shomron mall bombing", "location": "Karnei Shomron", "killed": 3, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "PFLP", "description": "<strong>3 TEENAGERS MURDERED.</strong> PFLP bomber targeted mall on Saturday night. <strong>Victims were 15, 16, and 16 years old.</strong> They were buying pizza when the bomb exploded."},
    {"date": "2002-02-18", "name": "Ma'ale Adumim attack", "location": "Ma'ale Adumim", "killed": 1, "wounded": 0, "type": "Shooting", "perpetrator": "Unknown", "description": "<strong>Police officer murdered.</strong> Ambush shooting on highway."},
    {"date": "2002-02-19", "name": "Ein Arik checkpoint attack", "location": "Ramallah", "killed": 6, "wounded": 0, "type": "Shooting", "perpetrator": "AAMB", "description": "<strong>6 soldiers murdered.</strong> Terrorists attacked IDF checkpoint at night. <strong>Young soldiers killed in ambush.</strong>"},
    {"date": "2002-02-22", "name": "Efrat attack", "location": "Efrat", "killed": 1, "wounded": 0, "type": "Shooting", "perpetrator": "Unknown", "description": "<strong>Father murdered in front of his children.</strong> Shooting attack on family vehicle."},
    {"date": "2002-02-27", "name": "Ma'ale Adumim attack", "location": "Ma'ale Adumim", "killed": 1, "wounded": 4, "type": "Shooting", "perpetrator": "Unknown", "description": "<strong>Policewoman murdered.</strong> Shooting attack on security patrol."},
    {"date": "2002-03-02", "name": "Beit Yisrael bombing", "location": "Jerusalem", "killed": 11, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>11 MURDERED INCLUDING 7 CHILDREN.</strong> Suicide bomber struck as families left synagogue after Shabbat service. <strong>Entire families wiped out. Parents watching their babies die in the street.</strong> The Nehmad family lost 4 members. Blood of children ran down the stairs."},
    {"date": "2002-03-05", "name": "Afula bus station bombing", "location": "Afula", "killed": 1, "wounded": 3, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>Young woman murdered.</strong> Suicide bombing at bus station."},
    {"date": "2002-03-09", "name": "Café Moment bombing", "location": "Jerusalem", "killed": 11, "wounded": 54, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>11 murdered at Saturday night cafe.</strong> Hamas bomber walked into trendy Jerusalem cafe. <strong>Young people enjoying their evening were torn apart.</strong> Blood splattered on the walls."},
    {"date": "2002-03-20", "name": "Bus 823 attack", "location": "Afula", "killed": 7, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>7 murdered on commuter bus.</strong> Islamic Jihad bomber detonated during morning rush. <strong>Workers heading to jobs killed.</strong>"},
    {"date": "2002-03-21", "name": "King George Street bombing", "location": "Jerusalem", "killed": 3, "wounded": 90, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>3 murdered on crowded shopping street.</strong> Bomber detonated in center of Jerusalem. 90 wounded, many permanently maimed."},
    {"date": "2002-03-27", "name": "Park Hotel bombing (Passover massacre)", "location": "Netanya", "killed": 30, "wounded": 140, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>30 MURDERED AT PASSOVER SEDER.</strong> Hamas bomber walked into hotel dining room as families celebrated the Jewish holiday of freedom. <strong>Elderly Holocaust survivors killed. Grandparents, parents, and children murdered at the same table.</strong> Many elderly victims died from injuries in following weeks. Blood mixed with Passover wine. The attack triggered Operation Defensive Shield."},
    {"date": "2002-03-29", "name": "Kiryat Yovel supermarket bombing", "location": "Jerusalem", "killed": 2, "wounded": 28, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>2 murdered while grocery shopping.</strong> Female bomber targeted families. <strong>A mother and security guard killed.</strong>"},
    {"date": "2002-03-30", "name": "Tel Aviv cafe bombing", "location": "Tel Aviv", "killed": 1, "wounded": 32, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>Young woman murdered at cafe.</strong> 32 wounded including tourists."},
    {"date": "2002-03-31", "name": "Matza Restaurant bombing", "location": "Haifa", "killed": 15, "wounded": 35, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>15 MURDERED INCLUDING 3 GENERATIONS OF ONE FAMILY.</strong> Hamas bomber entered restaurant during Passover meal. <strong>A grandfather, father, and grandson killed together.</strong> Arab Israelis among the dead."},
    {"date": "2002-04-10", "name": "Yagur Junction bombing", "location": "Haifa", "killed": 8, "wounded": 22, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>8 murdered on bus.</strong> Hamas bomber targeted morning commute. Bodies thrown from windows."},
    {"date": "2002-04-12", "name": "Mahane Yehuda bombing", "location": "Jerusalem", "killed": 6, "wounded": 104, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>6 murdered by female bomber.</strong> Woman disguised as pregnant detonated in crowded market. <strong>Used her fake pregnancy belly to hide the bomb.</strong> 104 wounded."},
    {"date": "2002-05-07", "name": "Sheffield Club bombing", "location": "Rishon LeZion", "killed": 16, "wounded": 55, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>16 MURDERED while playing pool.</strong> Hamas bomber entered the pool hall on Tuesday night. <strong>Young people enjoying their evening were massacred.</strong> Bodies scattered among the pool tables."},
    {"date": "2002-05-19", "name": "Netanya market bombing", "location": "Netanya", "killed": 3, "wounded": 56, "type": "Suicide Bombing", "perpetrator": "PFLP", "description": "<strong>3 murdered at market.</strong> Bomber dressed as soldier. <strong>Elderly shoppers among the dead.</strong>"},
    {"date": "2002-05-22", "name": "Rothschild Street bombing", "location": "Rishon LeZion", "killed": 2, "wounded": 40, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>2 murdered on pedestrian mall.</strong> Hamas bomber targeted evening crowds."},
    {"date": "2002-05-27", "name": "Petah Tikva mall bombing", "location": "Petah Tikva", "killed": 2, "wounded": 37, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>Grandmother and granddaughter murdered.</strong> Bomber targeted families at mall entrance. <strong>Ruth Peled, 56, and her granddaughter Sinai, 2, killed together.</strong>"},
    {"date": "2002-06-05", "name": "Megiddo Junction bombing", "location": "Megiddo Junction", "killed": 17, "wounded": 43, "type": "Car Bombing", "perpetrator": "PIJ", "description": "<strong>17 MURDERED in massive explosion.</strong> Islamic Jihad car bomb detonated next to bus. <strong>Bodies thrown 100 meters.</strong> Bus completely destroyed. 43 wounded, many lost limbs."},
    {"date": "2002-06-11", "name": "Herzliya shawarma bombing", "location": "Herzliya", "killed": 1, "wounded": 15, "type": "Suicide Bombing", "perpetrator": "Unknown", "description": "<strong>Teenage girl murdered.</strong> 15-year-old killed at restaurant."},
    {"date": "2002-06-18", "name": "Patt Junction bus bombing", "location": "Jerusalem", "killed": 19, "wounded": 74, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>19 MURDERED on morning bus.</strong> Hamas bomber detonated on packed Bus 32A. <strong>High school students heading to school among the dead.</strong> Parents identified children by scraps of school uniforms."},
    {"date": "2002-06-19", "name": "French Hill bus stop bombing", "location": "Jerusalem", "killed": 7, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>7 murdered waiting for bus.</strong> Bomber struck as crowds waited at busy stop. <strong>A mother and daughter killed together.</strong>"},
    {"date": "2002-07-17", "name": "Neve Shaanan bombing", "location": "Tel Aviv", "killed": 5, "wounded": 38, "type": "Double Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>5 murdered in double bombing.</strong> Two Islamic Jihad bombers struck minutes apart near bus station."},
    {"date": "2002-07-31", "name": "Hebrew University bombing", "location": "Jerusalem", "killed": 9, "wounded": 85, "type": "Bombing", "perpetrator": "Hamas", "description": "<strong>9 MURDERED including 5 Americans.</strong> Hamas planted bomb in cafeteria. <strong>Students from around the world killed during lunch.</strong> Among the dead: young researchers and doctoral students."},
    {"date": "2002-08-04", "name": "Egged bus 361 bombing", "location": "Meron Junction", "killed": 9, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>9 murdered including entire Philippine family.</strong> Hamas bomber struck bus in Galilee. <strong>Grandmother, mother, and two children from one family killed.</strong>"},
    {"date": "2002-09-18", "name": "Umm al-Fahm bombing", "location": "Umm al-Fahm", "killed": 1, "wounded": 3, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>Police officer murdered.</strong> Hamas bomber targeted security forces near Arab town."},
    {"date": "2002-09-19", "name": "Allenby Street bus bombing", "location": "Tel Aviv", "killed": 6, "wounded": 70, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>6 murdered on bus.</strong> Hamas bomber detonated during evening rush. 70 wounded."},
    {"date": "2002-10-10", "name": "Shlomo Hamekhel Street bombing", "location": "Tel Aviv", "killed": 1, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>Woman murdered on street.</strong> Hamas bombing wounded 30."},
    {"date": "2002-10-21", "name": "Egged bus 841 bombing", "location": "Hadera", "killed": 14, "wounded": 40, "type": "Car Bombing", "perpetrator": "PIJ", "description": "<strong>14 MURDERED.</strong> Islamic Jihad car bomb detonated alongside bus. <strong>Bus torn apart.</strong> 40 wounded, many seriously."},
    {"date": "2002-10-27", "name": "Ariel Junction bombing", "location": "Ariel Junction", "killed": 3, "wounded": 14, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>3 murdered at gas station.</strong> Islamic Jihad bomber targeted motorists."},
    {"date": "2002-11-04", "name": "Kfar Saba mall bombing", "location": "Kfar Saba", "killed": 2, "wounded": 70, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>2 murdered, 70 wounded at mall.</strong> Islamic Jihad bomber struck shopping center."},
    {"date": "2002-11-21", "name": "Kiryat Menachem bus bombing", "location": "Jerusalem", "killed": 11, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>11 MURDERED on morning bus.</strong> Hamas bomber targeted commuters. <strong>A mother taking her children to kindergarten was killed.</strong>"},
    {"date": "2002-11-28", "name": "Beit She'an attack", "location": "Beit She'an", "killed": 6, "wounded": 0, "type": "Shooting", "perpetrator": "PFLP", "description": "<strong>6 murdered at Likud primary.</strong> PFLP terrorists opened fire on voters. <strong>Democracy itself was the target.</strong>"},
    {"date": "2003-01-05", "name": "Tel Aviv Central Bus Station massacre", "location": "Tel Aviv", "killed": 23, "wounded": 107, "type": "Double Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>23 MURDERED in double bombing.</strong> Two Fatah bombers detonated simultaneously in the crowded bus station area. <strong>Foreign workers, including Romanians and Chinese, among the dead.</strong> Bodies scattered across streets."},
    {"date": "2003-03-05", "name": "Bus No. 37 bombing", "location": "Haifa", "killed": 17, "wounded": 53, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>17 MURDERED on bus.</strong> Hamas bomber targeted high school students. <strong>Entire groups of friends killed together.</strong> Bus was carrying students home from school."},
    {"date": "2003-03-30", "name": "London Cafe bombing", "location": "Netanya", "killed": 0, "wounded": 59, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>59 wounded at cafe.</strong> Islamic Jihad bomber targeted Saturday night crowd. Many sustained permanent injuries."},
    {"date": "2003-04-24", "name": "Kfar Saba train station bombing", "location": "Kfar Saba", "killed": 1, "wounded": 13, "type": "Suicide Bombing", "perpetrator": "AAMB/Hamas", "description": "<strong>Security guard murdered protecting commuters.</strong> He died stopping the bomber from entering the crowded station."},
    {"date": "2003-04-30", "name": "Mike's Place bombing", "location": "Tel Aviv", "killed": 3, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>3 murdered at beachfront bar.</strong> British citizen suicide bombers targeted Tel Aviv nightlife. <strong>Young people enjoying the evening killed.</strong>"},
    {"date": "2003-05-17", "name": "Hebron road attack", "location": "Hebron", "killed": 2, "wounded": 0, "type": "Shooting", "perpetrator": "PIJ", "description": "<strong>Husband and wife murdered.</strong> Couple shot dead in their vehicle."},
    {"date": "2003-05-18", "name": "Jerusalem bus bombing", "location": "Jerusalem", "killed": 7, "wounded": 20, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>7 murdered on morning bus.</strong> Hamas bomber disguised as religious Jew. <strong>Victims included a young bride-to-be.</strong>"},
    {"date": "2003-05-19", "name": "Afula mall bombing", "location": "Afula", "killed": 3, "wounded": 70, "type": "Suicide Bombing", "perpetrator": "PIJ/AAMB", "description": "<strong>3 murdered by female bomber.</strong> Woman bomber struck mall entrance. <strong>A 16-year-old girl among the dead.</strong>"},
    {"date": "2003-06-11", "name": "Bus No. 14A bombing", "location": "Jerusalem", "killed": 17, "wounded": 100, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>17 MURDERED on bus.</strong> Hamas bomber dressed as ultra-Orthodox Jew detonated on packed bus on Jaffa Road. <strong>Bodies thrown from the bus.</strong> 100 wounded."},
    {"date": "2003-06-19", "name": "Sde Trumot attack", "location": "Sde Trumot", "killed": 1, "wounded": 0, "type": "Shooting", "perpetrator": "PIJ", "description": "<strong>Teenage girl murdered.</strong> 17-year-old killed in kibbutz attack."},
    {"date": "2003-07-07", "name": "Kfar Yavetz attack", "location": "Kfar Yavetz", "killed": 1, "wounded": 3, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>Grandmother murdered in her home.</strong> Bomber invaded home. Elderly woman killed protecting her family."},
    {"date": "2003-08-12", "name": "Ariel and Rosh HaAyin bombings", "location": "Ariel", "killed": 2, "wounded": 10, "type": "Double Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>2 murdered in coordinated attacks.</strong> Hamas struck two locations simultaneously."},
    {"date": "2003-08-19", "name": "Bus No. 2 bombing", "location": "Jerusalem", "killed": 23, "wounded": 136, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>23 MURDERED INCLUDING 7 CHILDREN.</strong> Hamas bomber targeted bus full of families returning from prayers at the Western Wall. <strong>Parents watched their children die. Entire families wiped out.</strong> Youngest victim was an infant. 136 wounded."},
    {"date": "2003-09-09", "name": "Cafe Hillel bombing", "location": "Jerusalem", "killed": 7, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>7 murdered including Dr. David Applebaum and his daughter Nava.</strong> Father and daughter killed night before her wedding. <strong>She was to be married the next day.</strong> Her wedding dress became her burial shroud."},
    {"date": "2003-09-09", "name": "Tzrifin base bombing", "location": "Tzrifin", "killed": 9, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>9 soldiers murdered.</strong> Hamas bomber struck military base entrance. Young soldiers killed at beginning of their service."},
    {"date": "2003-10-04", "name": "Maxim restaurant bombing", "location": "Haifa", "killed": 21, "wounded": 60, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>21 MURDERED INCLUDING 4 CHILDREN.</strong> Female Islamic Jihad bomber struck popular Arab-Jewish restaurant. <strong>3 generations of two families wiped out.</strong> Jews and Arabs killed together. A baby was among the victims."},
    {"date": "2003-10-15", "name": "Erez Crossing bombing", "location": "Erez Crossing", "killed": 3, "wounded": 0, "type": "Suicide Bombing", "perpetrator": "Unknown", "description": "<strong>3 Americans murdered.</strong> Bombing targeted U.S. diplomatic security convoy. American security personnel killed."},
    {"date": "2003-12-25", "name": "Petah Tikva bus station bombing", "location": "Petah Tikva", "killed": 4, "wounded": 20, "type": "Suicide Bombing", "perpetrator": "PFLP", "description": "<strong>4 murdered on Christmas Day.</strong> PFLP bomber struck bus station. <strong>Foreign workers among the dead.</strong>"},
    {"date": "2004-01-14", "name": "Erez Crossing attack", "location": "Erez Crossing", "killed": 4, "wounded": 10, "type": "Suicide Bombing", "perpetrator": "Hamas/AAMB", "description": "<strong>4 murdered by first female Hamas bomber.</strong> Mother of two children blew herself up. <strong>She left two young children orphaned to murder strangers.</strong>"},
    {"date": "2004-01-29", "name": "Bus No. 19 bombing", "location": "Jerusalem", "killed": 11, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>11 MURDERED near Prime Minister's residence.</strong> Fatah bomber targeted bus on Aza Street. <strong>Among the dead: a father and son riding together.</strong>"},
    {"date": "2004-02-22", "name": "Liberty Bell Park bombing", "location": "Jerusalem", "killed": 8, "wounded": 60, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>8 MURDERED on morning bus.</strong> Fatah bomber struck during rush hour. <strong>High school students among the dead.</strong>"},
    {"date": "2004-03-14", "name": "Ashdod Port bombing", "location": "Ashdod", "killed": 10, "wounded": 16, "type": "Double Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>10 MURDERED in double suicide attack.</strong> Two Hamas bombers infiltrated port hidden in cargo container. <strong>Workers killed at their jobs.</strong> Port shut down for days."},
    {"date": "2004-08-31", "name": "Beersheba bus bombings", "location": "Beersheba", "killed": 16, "wounded": 100, "type": "Double Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>16 MURDERED in simultaneous bombings.</strong> Two Hamas bombers struck two buses at the same time. <strong>A mother and her two children killed.</strong> Blood ran down the streets of Beersheba."},
    {"date": "2004-09-22", "name": "French Hill bus bombing", "location": "Jerusalem", "killed": 2, "wounded": 20, "type": "Suicide Bombing", "perpetrator": "Hamas", "description": "<strong>2 young women murdered.</strong> Hamas bomber targeted commuter bus."},
    {"date": "2004-10-07", "name": "Taba bombings", "location": "Taba", "killed": 34, "wounded": 171, "type": "Bombing", "perpetrator": "Unknown", "description": "<strong>34 MURDERED including Israeli tourists.</strong> Massive truck bomb at Taba Hilton during Jewish holiday. <strong>Families celebrating holiday killed.</strong> Hotel partially collapsed."},
    {"date": "2004-11-01", "name": "Carmel Market bombing", "location": "Tel Aviv", "killed": 3, "wounded": 30, "type": "Suicide Bombing", "perpetrator": "PFLP", "description": "<strong>3 murdered at outdoor market.</strong> PFLP bomber struck crowded Tel Aviv market. <strong>A 16-year-old boy among the dead.</strong>"},
    {"date": "2005-01-13", "name": "Karni Crossing attack", "location": "Karni Crossing", "killed": 6, "wounded": 5, "type": "Bombing", "perpetrator": "Hamas/AAMB", "description": "<strong>6 workers murdered.</strong> Terrorists exploded truck bomb and then opened fire. <strong>Workers at the crossing killed.</strong>"},
    {"date": "2005-02-25", "name": "Stage Club bombing", "location": "Tel Aviv", "killed": 5, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>5 murdered outside nightclub.</strong> Islamic Jihad bomber targeted young people on Friday night. <strong>Victims were waiting in line to enter.</strong>"},
    {"date": "2005-07-12", "name": "HaSharon Mall bombing", "location": "Netanya", "killed": 5, "wounded": 90, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>5 murdered at mall.</strong> Islamic Jihad bomber struck shopping center entrance. <strong>2 teenage girls among the dead.</strong> 90 wounded."},
    {"date": "2005-08-28", "name": "Beersheba bus station bombing", "location": "Beersheba", "killed": 0, "wounded": 50, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>50 wounded.</strong> Islamic Jihad bomber partially detonated at bus station. Many sustained permanent injuries."},
    {"date": "2005-10-26", "name": "Hadera market bombing", "location": "Hadera", "killed": 7, "wounded": 55, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>7 murdered at falafel stand.</strong> Islamic Jihad bomber struck crowds at outdoor market. <strong>Elderly shoppers among the dead.</strong>"},
    {"date": "2005-12-05", "name": "Netanya mall bombing", "location": "Netanya", "killed": 5, "wounded": 40, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>5 murdered at mall entrance.</strong> Islamic Jihad bomber targeted pre-holiday shoppers. <strong>A security guard killed trying to stop the bomber.</strong>"},
    {"date": "2006-01-19", "name": "Tel Aviv Old Central Bus Station", "location": "Tel Aviv", "killed": 0, "wounded": 31, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>31 wounded.</strong> Islamic Jihad bomber partially detonated near bus station. Many seriously injured."},
    {"date": "2006-03-30", "name": "Kedumim attack", "location": "Kedumim", "killed": 4, "wounded": 0, "type": "Suicide Bombing", "perpetrator": "AAMB", "description": "<strong>4 murdered at Passover.</strong> Fatah bomber targeted vehicle at settlement. <strong>Attack occurred during Jewish holiday.</strong>"},
    {"date": "2006-04-17", "name": "Rosh Ha'ir restaurant bombing", "location": "Tel Aviv", "killed": 11, "wounded": 70, "type": "Suicide Bombing", "perpetrator": "PIJ", "description": "<strong>11 MURDERED at restaurant.</strong> Islamic Jihad bomber struck during Passover holiday. <strong>Families celebrating holiday killed.</strong> Last major suicide bombing before security fence completion."},
    {"date": "2008-02-04", "name": "Dimona bombing", "location": "Dimona", "killed": 1, "wounded": 11, "type": "Suicide Bombing", "perpetrator": "AAMB/Hamas", "description": "<strong>First suicide bombing in 2 years.</strong> Bomber struck shopping center. <strong>A 73-year-old woman murdered.</strong> Second bomber shot before detonating."},
    {"date": "2008-03-06", "name": "Mercaz HaRav massacre", "location": "Jerusalem", "killed": 8, "wounded": 11, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>8 YESHIVA STUDENTS MURDERED.</strong> Gunman entered prestigious religious school and opened fire on students in library. <strong>Young men aged 15-26 killed while studying Torah.</strong> Students were shot at point-blank range."},
    {"date": "2008-07-02", "name": "Jerusalem bulldozer attack", "location": "Jerusalem", "killed": 3, "wounded": 30, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>3 murdered including infant.</strong> Terrorist drove bulldozer into buses and cars on Jaffa Road. <strong>A 6-month-old baby killed.</strong> 30 wounded."},
    {"date": "2008-07-22", "name": "Jerusalem bulldozer attack 2", "location": "Jerusalem", "killed": 0, "wounded": 16, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>Second bulldozer attack in 3 weeks.</strong> Copycat attack wounded 16."},
    {"date": "2008-09-22", "name": "Jerusalem car attack", "location": "Jerusalem", "killed": 0, "wounded": 19, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>19 wounded in ramming attack.</strong> Terrorist drove car into crowd near Old City. Soldiers among the wounded."},

    # 2010s
    {"date": "2011-03-11", "name": "Itamar attack", "location": "Itamar", "killed": 5, "wounded": 0, "type": "Stabbing", "perpetrator": "Hamas", "description": "<strong>ENTIRE FAMILY SLAUGHTERED IN THEIR BEDS.</strong> Two Hamas terrorists infiltrated a home and murdered the Fogel family. <strong>Father Udi, mother Ruth, and three children: Yoav (11), Elad (4), and baby Hadas (3 months old).</strong> The baby was decapitated in her crib. Killers drank coffee before leaving. <strong>12-year-old Tamar found her murdered family when she returned home.</strong>"},
    {"date": "2011-08-18", "name": "Eilat highway attack", "location": "Eilat", "killed": 8, "wounded": 31, "type": "Shooting", "perpetrator": "PRC", "description": "<strong>8 murdered in coordinated terror attack.</strong> Multiple attacks on buses and cars near Egyptian border. <strong>Civilians and soldiers ambushed on highway.</strong> Rockets fired at Beersheba simultaneously."},
    {"date": "2012-11-21", "name": "Bus No. 40 bombing", "location": "Tel Aviv", "killed": 0, "wounded": 28, "type": "Bombing", "perpetrator": "Unknown", "description": "<strong>28 wounded in bus bombing.</strong> Bomb exploded on bus near Defense Ministry during Operation Pillar of Defense. Return of suicide bombings to Tel Aviv after years."},
    {"date": "2014-11-18", "name": "Har Nof synagogue massacre", "location": "Jerusalem", "killed": 6, "wounded": 7, "type": "Stabbing/Shooting", "perpetrator": "PFLP", "description": "<strong>5 RABBIS BUTCHERED WITH AXES AND MEAT CLEAVERS DURING MORNING PRAYERS.</strong> Two PFLP terrorists entered synagogue and attacked worshippers wrapped in prayer shawls. <strong>Men were hacked to death while praying.</strong> Blood covered the holy books. A Druze police officer murdered responding to attack. <strong>Victims included 3 Americans and a British rabbi.</strong>"},
    {"date": "2015-10-01", "name": "Nablus Gate shooting", "location": "Jerusalem", "killed": 2, "wounded": 2, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>PARENTS MURDERED IN FRONT OF THEIR 4 CHILDREN.</strong> Beginning of the 'Knife Intifada'. Eitam and Na'ama Henkin were shot dead while driving. <strong>Their children aged 4 months to 9 years watched their parents die.</strong> Killers approached the car and shot them at point-blank range."},
    {"date": "2015-10-03", "name": "Old City stabbing", "location": "Jerusalem", "killed": 2, "wounded": 2, "type": "Stabbing", "perpetrator": "Lone attacker", "description": "<strong>2 murdered in Old City.</strong> Rabbi Nehemia Lavi rushed to help and was stabbed to death. Aharon Banita murdered in front of his wife and 2-year-old son. <strong>The toddler was covered in his father's blood.</strong>"},
    {"date": "2015-10-09", "name": "Jerusalem attacks", "location": "Jerusalem", "killed": 2, "wounded": 6, "type": "Multiple", "perpetrator": "Lone attackers", "description": "<strong>2 murdered, 6 wounded in multiple attacks.</strong> Wave of stabbings across Jerusalem. <strong>An elderly woman among the victims.</strong>"},
    {"date": "2015-10-13", "name": "Jerusalem bus attacks", "location": "Jerusalem", "killed": 3, "wounded": 20, "type": "Stabbing/Shooting", "perpetrator": "Lone attackers", "description": "<strong>3 murdered on buses.</strong> Two terrorists attacked passengers on buses simultaneously. <strong>Passengers stabbed in their seats.</strong> One terrorist shot passengers then attacked with a meat cleaver."},
    {"date": "2015-11-19", "name": "South Tel Aviv stabbing", "location": "Tel Aviv", "killed": 2, "wounded": 2, "type": "Stabbing", "perpetrator": "Lone attacker", "description": "<strong>2 murdered at workplace.</strong> Terrorist stabbed people in office building. <strong>American student among the dead.</strong>"},
    {"date": "2016-01-01", "name": "Dizengoff Street shooting", "location": "Tel Aviv", "killed": 3, "wounded": 5, "type": "Shooting", "perpetrator": "Arab Israeli", "description": "<strong>3 murdered at New Year's celebration.</strong> Terrorist opened fire at a pub on busy Dizengoff Street. <strong>Young people celebrating were gunned down.</strong> Killer evaded capture for a week."},
    {"date": "2016-03-08", "name": "Jaffa Port stabbing", "location": "Jaffa", "killed": 1, "wounded": 11, "type": "Stabbing", "perpetrator": "Lone attacker", "description": "<strong>American tourist murdered.</strong> Taylor Force, 29, was stabbed to death while visiting Israel. <strong>He was a West Point graduate and veteran.</strong> Attack led to US Taylor Force Act cutting PA funding."},
    {"date": "2016-06-08", "name": "Sarona Market shooting", "location": "Tel Aviv", "killed": 4, "wounded": 16, "type": "Shooting", "perpetrator": "Lone attackers", "description": "<strong>4 murdered at popular market.</strong> Two Palestinian gunmen dressed in suits opened fire at crowded Sarona Market. <strong>Families eating dinner were targeted.</strong> Killers shot people at close range."},
    {"date": "2016-07-01", "name": "Kiryat Arba stabbing", "location": "Kiryat Arba", "killed": 1, "wounded": 0, "type": "Stabbing", "perpetrator": "Lone attacker", "description": "<strong>13-YEAR-OLD AMERICAN GIRL MURDERED IN HER BED.</strong> Hallel Yaffa Ariel was stabbed to death while sleeping. <strong>Terrorist entered through her bedroom window and killed her as she slept.</strong> She was 13 years old, the same age as her killer."},
    {"date": "2017-01-08", "name": "Jerusalem truck attack", "location": "Jerusalem", "killed": 4, "wounded": 17, "type": "Vehicle Ramming", "perpetrator": "ISIS supporter", "description": "<strong>4 SOLDIERS MURDERED.</strong> ISIS-inspired terrorist drove truck into group of soldiers at Armon HaNatziv promenade. <strong>All victims were young cadets aged 20-22.</strong> Truck reversed to run over bodies again."},
    {"date": "2017-07-14", "name": "Temple Mount shooting", "location": "Jerusalem", "killed": 2, "wounded": 1, "type": "Shooting", "perpetrator": "Arab Israeli", "description": "<strong>2 Druze police officers murdered.</strong> Three Israeli Arab terrorists opened fire at Temple Mount entrance. <strong>Haiel Sitawe, 30, and Kamil Shnaan, 22, were killed protecting Jerusalem's holy site.</strong>"},
    {"date": "2017-07-21", "name": "Halamish stabbing", "location": "Halamish", "killed": 3, "wounded": 1, "type": "Stabbing", "perpetrator": "Lone attacker", "description": "<strong>3 GENERATIONS OF FAMILY MURDERED AT SHABBAT DINNER.</strong> Terrorist entered home during Friday night dinner. <strong>Yosef Salomon, 70, his daughter Chaya, 46, and son Elad, 36, were stabbed to death.</strong> Grandmother survived by hiding in bathroom. The family was celebrating birth of grandchild."},
    {"date": "2017-09-26", "name": "Har Adar shooting", "location": "Har Adar", "killed": 3, "wounded": 1, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>3 security guards murdered.</strong> Terrorist with work permit opened fire at community entrance. <strong>Killed men who knew him and let him enter daily for work.</strong>"},
    {"date": "2018-01-09", "name": "Havat Gilad shooting", "location": "Nablus area", "killed": 1, "wounded": 2, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>Rabbi and father of 6 murdered.</strong> Raziel Shevach, 35, was shot in drive-by attack while driving home. <strong>Left behind a widow and 6 children.</strong>"},
    {"date": "2018-03-18", "name": "Ariel Junction attack", "location": "Ariel Junction", "killed": 0, "wounded": 2, "type": "Stabbing/Car Ramming", "perpetrator": "Lone attacker", "description": "<strong>2 wounded in combined attack.</strong> Terrorist rammed car into pedestrians then stabbed soldier."},
    {"date": "2019-03-17", "name": "Ariel Junction shooting", "location": "Ariel Junction", "killed": 2, "wounded": 2, "type": "Shooting/Stabbing", "perpetrator": "Hamas", "description": "<strong>2 murdered including soldier.</strong> Hamas terrorist grabbed soldier's weapon and opened fire. <strong>A 19-year-old soldier and a 47-year-old rabbi were killed.</strong>"},
    {"date": "2019-08-08", "name": "Dolev spring bombing", "location": "Dolev", "killed": 1, "wounded": 2, "type": "Bombing", "perpetrator": "PFLP", "description": "<strong>17-YEAR-OLD GIRL MURDERED.</strong> PFLP planted IED at natural spring. Rina Shnerb was killed when bomb exploded. <strong>She was hiking with her father and brother, who were seriously wounded.</strong> Her father is a rabbi."},

    # 2020s
    {"date": "2022-03-22", "name": "Beersheba attack", "location": "Beersheba", "killed": 4, "wounded": 2, "type": "Stabbing/Vehicle Ramming", "perpetrator": "ISIS supporter", "description": "<strong>4 MURDERED in ISIS-inspired attack.</strong> Bedouin terrorist rammed car into cyclist, then stabbed shoppers at mall. <strong>A mother shopping with her daughter was killed.</strong> Terrorist killed people randomly on the street."},
    {"date": "2022-03-27", "name": "Hadera shooting", "location": "Hadera", "killed": 2, "wounded": 12, "type": "Shooting", "perpetrator": "ISIS", "description": "<strong>2 Border Police officers murdered.</strong> Two ISIS-affiliated gunmen opened fire on busy street. <strong>Officers Yezen Falah, 19, and Shirel Abukarat, 19, were killed.</strong> Attack occurred during dinner with families nearby."},
    {"date": "2022-03-29", "name": "Bnei Brak shooting", "location": "Bnei Brak", "killed": 5, "wounded": 0, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>5 MURDERED in ultra-Orthodox city.</strong> Terrorist with M-16 went street to street shooting people. <strong>Victims included a father walking with his 2-year-old son.</strong> A Ukrainian refugee who survived war was killed."},
    {"date": "2022-04-07", "name": "Dizengoff Street shooting", "location": "Tel Aviv", "killed": 3, "wounded": 12, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>3 murdered at bars on Dizengoff Street.</strong> Terrorist opened fire on people enjoying Thursday night out. <strong>Young friends killed at outdoor tables.</strong> Massive manhunt followed."},
    {"date": "2022-05-05", "name": "Elad axe attack", "location": "Elad", "killed": 3, "wounded": 4, "type": "Stabbing/Axe Attack", "perpetrator": "Lone attackers", "description": "<strong>3 FATHERS MURDERED WITH AXES ON INDEPENDENCE DAY.</strong> Two terrorists attacked people in a park during holiday celebrations. <strong>All victims were fathers. Yonatan Havakuk, 44, left behind 5 children. Boaz Gol, 49, left behind 5 children. Oren Ben Yiftach, 35, left behind 6 children.</strong> 16 children orphaned."},
    {"date": "2023-01-27", "name": "Neve Ya'akov shooting", "location": "Jerusalem", "killed": 7, "wounded": 3, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>7 MURDERED outside synagogue on Shabbat.</strong> 21-year-old terrorist opened fire on worshippers leaving Friday night prayers. <strong>Victims included elderly congregants and young residents.</strong> Deadliest attack in Jerusalem in years."},
    {"date": "2023-01-28", "name": "Ir David shooting", "location": "Jerusalem", "killed": 0, "wounded": 2, "type": "Shooting", "perpetrator": "Lone attacker (13 years old)", "description": "<strong>13-year-old terrorist opened fire.</strong> Child shooter wounded father and son near Old City. <strong>Youngest terrorist in recent history.</strong>"},
    {"date": "2023-02-26", "name": "Hawara shooting", "location": "Hawara", "killed": 2, "wounded": 0, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>TWO BROTHERS MURDERED TOGETHER.</strong> Hillel, 21, and Yagel Yaniv, 19, were shot dead in their car. <strong>Brothers driving together were ambushed.</strong> Parents lost both sons in seconds."},
    {"date": "2023-03-09", "name": "Dizengoff Street shooting", "location": "Tel Aviv", "killed": 0, "wounded": 7, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>7 wounded in shooting attack.</strong> Terrorist opened fire on popular street. <strong>Young people enjoying evening wounded.</strong>"},
    {"date": "2023-04-07", "name": "Tel Aviv promenade attack", "location": "Tel Aviv", "killed": 1, "wounded": 5, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>Italian tourist murdered.</strong> Terrorist drove car into pedestrians on beachfront promenade. <strong>Alessandro Parini, 35, was killed while touring Israel.</strong>"},

    # October 7, 2023 - Hamas Massacre
    {"date": "2023-10-07", "name": "Nova Music Festival massacre", "location": "Re'im", "killed": 364, "wounded": 200, "type": "Mass Shooting/Massacre", "perpetrator": "Hamas", "description": "<strong>364 YOUNG PEOPLE SLAUGHTERED AT PEACE FESTIVAL.</strong> Hamas terrorists arrived at sunrise and hunted down revelers for hours. <strong>Women were raped before being murdered. Bodies mutilated.</strong> Young people were executed while hiding in bushes and bomb shelters. Bodies burned beyond recognition. <strong>Many were tortured. Dozens kidnapped to Gaza.</strong> The deadliest single attack on civilians in Israel's history."},
    {"date": "2023-10-07", "name": "Kibbutz Be'eri massacre", "location": "Be'eri", "killed": 130, "wounded": 50, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>130 RESIDENTS MASSACRED - 10% OF THE COMMUNITY.</strong> Hamas went house to house executing families. <strong>Babies burned alive. Elderly couples murdered in their beds.</strong> Terrorists tortured victims for hours. Women were raped and mutilated. Hostages taken to Gaza. <strong>Entire families wiped out.</strong> Bodies found bound and burned."},
    {"date": "2023-10-07", "name": "Kibbutz Kfar Aza massacre", "location": "Kfar Aza", "killed": 64, "wounded": 30, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>64 MURDERED INCLUDING BABIES.</strong> Hamas terrorists invaded homes and executed families. <strong>Infants were beheaded. Parents murdered shielding their children.</strong> First responders found bodies of babies and children. <strong>Houses burned with families inside.</strong> Dozens kidnapped."},
    {"date": "2023-10-07", "name": "Kibbutz Nir Oz massacre", "location": "Nir Oz", "killed": 46, "wounded": 15, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>QUARTER OF THE KIBBUTZ KILLED OR KIDNAPPED.</strong> 46 murdered, 79 taken hostage - from a community of 400. <strong>Entire families disappeared.</strong> Bodies burned in their homes. <strong>Holocaust survivors among the murdered and kidnapped.</strong> The community essentially destroyed."},
    {"date": "2023-10-07", "name": "Sderot massacre", "location": "Sderot", "killed": 50, "wounded": 40, "type": "Mass Shooting", "perpetrator": "Hamas", "description": "<strong>50 MURDERED in city streets.</strong> Hamas terrorists roamed the city executing civilians. <strong>Police station overrun.</strong> Officers murdered defending the city. Civilians shot in their cars and homes. <strong>Bodies left in the streets for hours.</strong>"},
    {"date": "2023-10-07", "name": "Netiv HaAsara massacre", "location": "Netiv HaAsara", "killed": 21, "wounded": 15, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>21 MURDERED in small moshav.</strong> Entire families killed in their homes. <strong>A grandmother and granddaughter murdered together.</strong> Terrorists filmed their atrocities."},
    {"date": "2023-10-07", "name": "Nahal Oz massacre", "location": "Nahal Oz", "killed": 100, "wounded": 30, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>100 MURDERED at kibbutz and military base.</strong> Young female lookouts were first to be attacked. <strong>52 soldiers killed, many women.</strong> Observer unit that warned of the attack was overrun. <strong>Bodies of young women found mutilated.</strong>"},
    {"date": "2023-10-07", "name": "Kissufim massacre", "location": "Kissufim", "killed": 18, "wounded": 10, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>18 murdered in kibbutz.</strong> Families killed in their safe rooms. <strong>Residents burned alive when terrorists set houses on fire.</strong>"},
    {"date": "2023-10-07", "name": "Ein HaShlosha attack", "location": "Ein HaShlosha", "killed": 5, "wounded": 5, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>5 murdered including young women.</strong> Terrorists entered kibbutz through tunnels. <strong>Residents shot while trying to flee.</strong>"},
    {"date": "2023-10-07", "name": "Holit attack", "location": "Holit", "killed": 13, "wounded": 5, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>13 murdered in small moshav.</strong> Terrorist squad went house to house. <strong>Elderly residents murdered. Some kidnapped to Gaza.</strong>"},
    {"date": "2023-10-07", "name": "Alumim massacre", "location": "Alumim", "killed": 17, "wounded": 10, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>17 MURDERED - MOSTLY THAI WORKERS.</strong> Foreign workers were hunted down and executed in fields. <strong>Workers from Thailand murdered while working to feed Israel.</strong> Several taken hostage."},
    {"date": "2023-10-07", "name": "Yakhini massacre", "location": "Yakhini", "killed": 7, "wounded": 3, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>7 murdered in moshav attack.</strong> Families killed in their homes. <strong>A security guard murdered defending the community.</strong>"},
    {"date": "2023-10-07", "name": "Nirim attack", "location": "Nirim", "killed": 5, "wounded": 5, "type": "Massacre", "perpetrator": "Hamas", "description": "<strong>5 murdered defending kibbutz.</strong> Residents fought for hours waiting for help. <strong>Security team held off terrorists as long as possible.</strong>"},
    {"date": "2023-10-07", "name": "Zikim attack", "location": "Zikim", "killed": 3, "wounded": 5, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>3 murdered at beach community.</strong> Hamas landed by sea and attacked. <strong>Soldiers and civilians killed on the beach.</strong>"},

    # 2024
    {"date": "2024-01-15", "name": "Ra'anana attack", "location": "Ra'anana", "killed": 1, "wounded": 18, "type": "Stabbing/Vehicle Ramming", "perpetrator": "Khalil al-Rahman Brigade", "description": "<strong>1 murdered, 18 wounded.</strong> Two Palestinian terrorists drove car into pedestrians then stabbed victims. <strong>Elderly woman murdered.</strong> Attack in upscale central Israel city."},
    {"date": "2024-02-16", "name": "Kiryat Malakhi shooting", "location": "Kiryat Malakhi", "killed": 2, "wounded": 4, "type": "Shooting", "perpetrator": "Lone attacker", "description": "<strong>2 murdered at bus station.</strong> Gunman opened fire at Re'em Junction. <strong>Killed by off-duty soldier who happened to be nearby.</strong>"},
    {"date": "2024-03-14", "name": "Route 60 shooting", "location": "West Bank", "killed": 2, "wounded": 5, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>2 murdered in drive-by shooting.</strong> Hamas terrorists opened fire on vehicles. <strong>Civilians in their cars ambushed.</strong>"},
    {"date": "2024-08-18", "name": "Lehi Street bombing", "location": "Tel Aviv", "killed": 1, "wounded": 1, "type": "Suicide Bombing", "perpetrator": "Hamas/PIJ", "description": "<strong>RETURN OF SUICIDE BOMBINGS.</strong> Bomber's device detonated prematurely on Tel Aviv street. <strong>Hamas declared it would resume suicide attacks.</strong> First suicide bombing attempt in years."},
    {"date": "2024-10-01", "name": "Jaffa shooting", "location": "Jaffa", "killed": 7, "wounded": 17, "type": "Shooting", "perpetrator": "Hamas", "description": "<strong>7 MURDERED on light rail and street.</strong> Two Hamas terrorists from Hebron opened fire on passengers and pedestrians. <strong>Young people shot at point-blank range.</strong> Attack ended when armed civilian and security guard killed the terrorists."},
    {"date": "2024-10-06", "name": "Beersheba bus station shooting", "location": "Beersheba", "killed": 1, "wounded": 13, "type": "Shooting/Stabbing", "perpetrator": "Lone attacker", "description": "<strong>1 murdered, 13 wounded.</strong> Terrorist attacked at central bus station with gun and knife. <strong>Attack on day before October 7 anniversary.</strong>"},
    {"date": "2024-10-27", "name": "Tel Aviv truck attack", "location": "Tel Aviv", "killed": 1, "wounded": 35, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>1 murdered near Mossad headquarters.</strong> Terrorist drove truck into crowd near Glilot military base. <strong>35 wounded in ramming attack.</strong> Stopped by armed citizens."},

    # 2025
    {"date": "2025-01-06", "name": "al-Funduq shooting", "location": "al-Funduq", "killed": 3, "wounded": 8, "type": "Shooting", "perpetrator": "Palestinian gunmen", "description": "<strong>3 murdered in ambush.</strong> Three Palestinian gunmen opened fire on bus and vehicles. <strong>Civilians shot on their way to work.</strong>"},
    {"date": "2025-02-20", "name": "Bat Yam bus bombings", "location": "Bat Yam", "killed": 0, "wounded": 0, "type": "Bombing", "perpetrator": "Unknown", "description": "<strong>5 BUSES TARGETED WITH BOMBS.</strong> Three buses exploded in Bat Yam. Two more bombs found in Holon before detonation. <strong>Return of coordinated bombing campaign.</strong> Message 'Revenge from Tulkarem' found."},
    {"date": "2025-02-27", "name": "Karkur Junction attack", "location": "Karkur", "killed": 1, "wounded": 13, "type": "Vehicle Ramming", "perpetrator": "Lone attacker", "description": "<strong>1 murdered, 13 wounded.</strong> Terrorist drove into pedestrians at busy junction. <strong>Shot by police.</strong>"},
    {"date": "2025-12-26", "name": "Harod Valley attack", "location": "Harod Valley", "killed": 2, "wounded": 2, "type": "Vehicle Ramming/Stabbing", "perpetrator": "Lone attacker", "description": "<strong>2 murdered in combined attack.</strong> Terrorist rammed car into people then stabbed victims in Harod Valley. <strong>Shot and arrested by security forces.</strong>"},
]

def main():
    """Generate the comprehensive attacks JSON file"""
    attacks_data = []

    for i, attack in enumerate(ATTACKS):
        location = attack.get('location', 'Jerusalem')

        # Skip non-Israel attacks
        if not is_israel_location(location):
            continue

        # Get coordinates
        coords = geocode_location(location)

        attack_entry = {
            "id": i + 1,
            "date": attack['date'],
            "name": attack.get('name', f"Attack in {location}"),
            "location": location,
            "city": location.split(',')[0].strip() if ',' in location else location,
            "coordinates": coords,
            "killed": attack.get('killed', 0),
            "wounded": attack.get('wounded', 0),
            "type": attack.get('type', 'Attack'),
            "perpetrator": attack.get('perpetrator', 'Unknown'),
            "description": attack.get('description', '')
        }

        attacks_data.append(attack_entry)

    # Sort by date
    attacks_data.sort(key=lambda x: x['date'])

    # Reassign IDs after sorting
    for i, attack in enumerate(attacks_data):
        attack['id'] = i + 1

    # Calculate totals
    total_killed = sum(a['killed'] for a in attacks_data)
    total_wounded = sum(a['wounded'] for a in attacks_data)

    # Get unique attack types
    attack_types = list(set(a['type'] for a in attacks_data))

    # Create final data structure
    final_data = {
        "attacks": attacks_data,
        "attackTypes": sorted(attack_types),
        "majorCities": {k: v for k, v in ISRAEL_LOCATIONS.items() if k in [
            "Jerusalem", "Tel Aviv", "Haifa", "Beersheba", "Netanya",
            "Ashkelon", "Ashdod", "Eilat", "Afula", "Hadera"
        ]},
        "metadata": {
            "version": "2.0",
            "lastUpdated": datetime.now().strftime("%Y-%m-%d"),
            "totalAttacks": len(attacks_data),
            "totalKilled": total_killed,
            "totalWounded": total_wounded,
            "dateRange": {
                "start": attacks_data[0]['date'] if attacks_data else None,
                "end": attacks_data[-1]['date'] if attacks_data else None
            }
        }
    }

    return final_data

if __name__ == "__main__":
    data = main()
    print(json.dumps(data, indent=2, ensure_ascii=False))
