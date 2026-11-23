#!/usr/bin/env python3
"""Rebuild a reproducible, large *automatically authored* offline quiz bank.

The 120 original editorial starters are retained unchanged. Additional questions
are constructed from local structured references (CountryInfo, PyCountry, RDKit),
hand-curated factual lists, or exact arithmetic/rule-based scenarios.  They are
NOT individually human fact-checked: they require a release editorial pass.
"""
import itertools
import hashlib
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

R = random.Random(20261123)
ROOT = Path(__file__).resolve().parents[1]
ASSET = ROOT / 'app/src/main/assets/questions.json'
STARTER = json.loads((ROOT/'tools/original_120.json').read_text(encoding='utf-8'))
CAT = ['World', 'Science', 'History', 'Technology', 'Nature', 'Sports', 'Film & TV', 'Everyday']
POOL = {c: [] for c in CAT}
STEMS = set()

def opts(correct, distractors):
    correct = str(correct).strip()
    uniq = []
    for x in distractors:
        x = str(x).strip()
        if x.casefold() != correct.casefold() and x.casefold() not in {v.casefold() for v in uniq}:
            uniq.append(x)
    if len(uniq) < 3:
        return None
    return R.sample(uniq, 3)

def add(cat, prompt, correct, incorrect, why, difficulty='medium', source='Rule-based/structured source'):
    key = re.sub(r'\s+', ' ', prompt).strip().casefold()
    if not key or key in STEMS or len(POOL[cat]) >= 4000:
        return False
    bad = opts(correct, incorrect)
    if bad is None:
        return False
    if len(str(why).strip()) < 12:
        return False
    STEMS.add(key)
    POOL[cat].append(dict(category=cat, question=prompt, correct=str(correct), incorrect=bad,
                         explanation=why, difficulty=difficulty, editorialStatus='unreviewed',
                         provenance=source))
    return True

# Geography from bundled countryinfo data; imports have a static snapshot date.
from countryinfo import CountryInfo
from pycountry import countries, currencies, languages

def make_world():
    items=[]
    for name in CountryInfo().all().keys():
        try:
            d=CountryInfo(name).info()
            capital=d.get('capital')
            if not capital or capital in ('None', 'null') or not d.get('ISO') or not isinstance(d['ISO'],dict):continue
            code=d['ISO'].get('alpha2', '')
            if not (len(code)==2 and code.isalpha()):continue
            region=d.get('region','')
            if not region or region in ('','') or isinstance(region,list):continue
            label=str(d['name'])
            if not label or any(x in label for x in ['(',')']):continue
            item={k:d.get(k) for k in ['currencies','languages','callingCodes','region','subregion','capital','name','tld']}
            item['iso2']=code
            if not all(isinstance(v,str) for v in [item['capital'],item['region'],item['name']]):continue
            items.append(item)
        except: pass
    # Ignore countries sharing the same capital string, or capital names that would confuse clues.
    caps=Counter(x['capital'].casefold() for x in items)
    names=list(dict.fromkeys(x['name'] for x in items))
    capitals=list(dict.fromkeys(x['capital'] for x in items))
    regions=list(dict.fromkeys(x['region'] for x in items))
    iso=list(dict.fromkeys(x['iso2'] for x in items))
    curr=[x['currencies'][0] for x in items if x['currencies'] and x['currencies'][0] not in ('','null')]
    tlds=[x['tld'][0] for x in items if x['tld'] and x['tld'][0].startswith('.')]
    for d in items:
        name,cap,region,code=d['name'],d['capital'],d['region'],d['iso2']
        add('World',f'What is the capital of {name}?',cap,capitals,f'{cap} is the capital of {name}.','easy','CountryInfo snapshot: capital')
        if caps[cap.casefold()]==1:
            add('World',f'Which country has {cap} as its capital?',name,names,f'{cap} is the capital city of {name}.','medium','CountryInfo snapshot: capital')
        if len(regions)>=4:
            add('World',f'Which world region includes {name}?',region,regions,
                f'{name} is categorized in the {region} region in the reference dataset.','easy','CountryInfo snapshot: region')
        add('World',f'Which two-letter ISO country code stands for {name}?',code,iso,
            f'The ISO 3166-1 alpha-2 code assigned to {name} is {code}.','hard','CountryInfo: ISO 3166-1 alpha-2')
        if d['currencies'] and d['currencies'][0] not in ('','null'):
            c=d['currencies'][0]
            add('World',f'What three-letter currency code is listed for {name}?',c,curr,
                f'The reference dataset lists {c} as a currency code for {name}.','medium','CountryInfo snapshot: currency (review for changes)')
        if d['tld'] and d['tld'][0].startswith('.'):
            t=d['tld'][0]
            add('World',f'What country-code internet domain is listed for {name}?',t,tlds,
                f'{t} is a listed country-code top-level domain for {name}.','hard','CountryInfo snapshot: country code top-level domains')
    # Several common cross-references add variety without creating non-factual statements.
    codes={x['iso2']:x['name'] for x in items}
    for d in items:
        code=d['iso2']; name=d['name'];
        add('World',f'Which country does the ISO code {code} represent?',name,names,
            f'In the ISO alpha-2 country code system, {code} represents {name}.','medium','CountryInfo snapshot: ISO code')
    print('World candidates',len(POOL['World']))

# Chemistry facts and exact physics/arithmetic questions.
from rdkit import Chem
P = Chem.GetPeriodicTable()

def make_science():
    elements=[(P.GetElementName(z),P.GetElementSymbol(z),z,P.GetRow(z),P.GetAtomicWeight(z)) for z in range(1,119)]
    ens=[e[0] for e in elements]; syms=[e[1] for e in elements]
    for name,sym,z,row,weight in elements:
        add('Science',f'Which chemical element uses the symbol {sym}?',name,ens,
            f'The chemical symbol {sym} denotes {name}.','easy','RDKit periodic table')
        add('Science',f'What is the chemical symbol for {name}?',sym,syms,
            f'{name} has the chemical symbol {sym}.','easy','RDKit periodic table')
        add('Science',f'What is the atomic number of {name}?',z,range(1,119),
            f'{name} has {z} protons in each atom’s nucleus.','medium','RDKit periodic table')
        add('Science',f'Which element has atomic number {z}?',name,ens,
            f'Atomic number {z} identifies the element {name}.','medium','RDKit periodic table')
        add('Science',f'Which periodic-table period contains {name}?',row,list(range(1,8)),
            f'{name} appears in period {row} of the periodic table.','hard','RDKit periodic table')
        # Rounded atomic weight has inevitable collisions, but wrong options are distinct.
        mass=round(weight,1)
        masses=list({round(e[4],1) for e in elements})
        add('Science',f'Approximately what atomic weight is listed for {name} (to one decimal place)?',f'{mass:.1f}',
            [f'{m:.1f}' for m in masses], f'The reference table gives {name} an atomic weight of about {mass:.1f}.',
            'hard','RDKit periodic table: atomic weight')
    for c in range(-30,151,2):
        f=c*9/5+32
        if f.is_integer():
            correct=f'{int(f)} °F'; wrong=[f'{int(f)+d} °F' for d in (-20,-10,10,20,30,40)]
        else:
            correct=f'{f:.1f} °F'; wrong=[f'{f+d:.1f} °F' for d in (-20,-10,10,20,30,40)]
        add('Science',f'A temperature reading is {c} °C. What is that in Fahrenheit?',correct,wrong,
            f'Convert with °F = (°C × 9/5) + 32. For {c} °C, the result is {correct}.','medium','Exact Celsius-to-Fahrenheit formula')
    for km in range(2,302,2):
        m=km*1000
        add('Science',f'A scientific instrument records a distance of {km} kilometres. How many metres is that?',
            f'{m:,} m',[f'{m+d:,} m' for d in (-2000,-1000,1000,2000,5000,10000) if m+d>=0],
            f'One kilometre equals 1,000 metres, so {km} km = {m:,} m.','easy','Exact SI metric conversion')
    for mass in range(1,201):
        mg = mass * 1000
        add('Science',f'A lab sample has a mass of {mass} grams. How many milligrams is that?',
            f'{mg:,} mg', [f'{mg+d:,} mg' for d in [-2000,-1000,1000,2000,5000,10000] if mg+d>0],
            f'A gram equals 1,000 milligrams, so {mass} g = {mg:,} mg.','easy','Exact metric mass conversion')
    print('Science candidates',len(POOL['Science']))

# Historical events are a bounded editorial seed, intentionally limited to confident dates.
HISTORY = [
(-44,'Julius Caesar was assassinated'),(476,'the Western Roman Empire is traditionally said to have fallen'),
(622,'the Hijra migration took place'),(800,'Charlemagne was crowned emperor'),
(1066,'the Battle of Hastings took place'),(1096,'the First Crusade began'),
(1215,'Magna Carta was sealed'),(1271,'Marco Polo began his famous journey to Asia'),
(1347,'the Black Death reached Sicily'),(1415,'the Battle of Agincourt took place'),
(1431,'Joan of Arc was executed'),(1453,'Constantinople fell to the Ottomans'),
(1492,'Columbus reached the Caribbean'),(1498,'Vasco da Gama reached India by sea'),
(1517,'Martin Luther published his Ninety-five Theses'),(1521,'Tenochtitlan fell to Spanish-led forces'),
(1588,'the Spanish Armada was defeated'),(1600,'the English East India Company was founded'),
(1607,'Jamestown was founded'),(1618,'the Thirty Years’ War began'),
(1620,'the Mayflower arrived at Plymouth'),(1642,'the English Civil War began'),
(1660,'the English monarchy was restored'),(1666,'the Great Fire of London occurred'),
(1687,'Newton published Principia'),(1688,'the Glorious Revolution began in England'),
(1707,'the Acts of Union created Great Britain'),(1756,'the Seven Years’ War began'),
(1763,'the Treaty of Paris ended the Seven Years’ War'),(1773,'the Boston Tea Party took place'),
(1776,'the US Declaration of Independence was adopted'),(1783,'the Treaty of Paris recognized American independence'),
(1789,'the French Revolution began'),(1793,'Louis XVI was executed'),
(1804,'Napoleon became Emperor of the French'),(1815,'the Battle of Waterloo took place'),
(1821,'Mexico gained independence from Spain'),(1837,'Queen Victoria began her reign'),
(1848,'revolutions swept several European countries'),(1853,'the Crimean War began'),
(1857,'the Indian Rebellion began'),(1861,'the American Civil War began'),
(1863,'the Emancipation Proclamation took effect'),(1865,'the American Civil War ended'),
(1869,'the Suez Canal opened'),(1871,'the German Empire was proclaimed'),
(1876,'Alexander Graham Bell received a telephone patent'),(1883,'the Krakatoa eruption occurred'),
(1886,'the Statue of Liberty was dedicated'),(1896,'the first modern Olympic Games were held'),
(1903,'the Wright brothers made their first powered flight'),(1905,'Einstein published his special relativity paper'),
(1912,'the Titanic sank'),(1914,'World War I began'),(1917,'the Russian October Revolution occurred'),
(1918,'World War I ended'),(1919,'the Treaty of Versailles was signed'),
(1920,'the League of Nations began operating'),(1922,'Tutankhamun’s tomb was discovered'),
(1928,'penicillin was discovered by Alexander Fleming'),(1929,'the Wall Street Crash occurred'),
(1930,'the first FIFA World Cup was held'),(1933,'Hitler became Chancellor of Germany'),
(1936,'the Berlin Summer Olympics were held'),(1939,'World War II began'),
(1941,'the attack on Pearl Harbor occurred'),(1945,'World War II ended'),
(1947,'India became independent'),(1948,'the Universal Declaration of Human Rights was adopted'),
(1949,'the People’s Republic of China was proclaimed'),(1953,'the Korean War armistice was signed'),
(1955,'the Montgomery bus boycott began'),(1957,'Sputnik 1 was launched'),
(1961,'the Berlin Wall was built'),(1962,'the Cuban Missile Crisis occurred'),
(1963,'Martin Luther King Jr. delivered his I Have a Dream speech'),(1965,'the Voting Rights Act was signed in the United States'),
(1969,'Apollo 11 landed on the Moon'),(1971,'Bangladesh became independent'),
(1972,'the Munich Summer Olympics were held'),(1973,'the Paris Peace Accords were signed'),
(1975,'the Vietnam War ended with the fall of Saigon'),(1976,'the United States celebrated its bicentennial'),
(1979,'the Iranian Revolution took place'),(1980,'the Moscow Summer Olympics were held'),
(1981,'the first Space Shuttle mission launched'),(1986,'the Chernobyl disaster occurred'),
(1989,'the Berlin Wall opened'),(1990,'Nelson Mandela was released from prison'),
(1991,'the Soviet Union dissolved'),(1994,'South Africa held its first fully democratic national elections'),
(1997,'Hong Kong was handed over from Britain to China'),(1999,'the euro was introduced for electronic transactions'),
(2001,'the September 11 attacks occurred'),(2004,'the Indian Ocean earthquake and tsunami occurred'),
(2008,'the Beijing Summer Olympics were held'),(2012,'the London Summer Olympics were held'),
(2016,'the Rio de Janeiro Summer Olympics were held'),(2020,'the World Health Organization declared COVID-19 a pandemic'),
(2021,'the Tokyo 2020 Olympics took place after postponement'),(2022,'Russia launched a full-scale invasion of Ukraine')]

def yearfmt(y): return f'{abs(y)} BCE' if y<0 else str(y)
def ordinal(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"
def make_history():
    evs=[(y,desc) for y,desc in HISTORY if y>0]
    for y,desc in evs:
        correct=yearfmt(y)
        years=[yearfmt(v) for v,_ in evs if v!=y]
        add('History',f'In what year did this historical event occur: {desc}?',correct,years,
            f'The event occurred in {correct}.','medium','Curated historical event timeline — needs fact review')
        cent=(y-1)//100+1
        add('History',f'Which century saw this historical event: {desc}?',f'{ordinal(cent)} century',
            [f'{ordinal(k)} century' for k in range(5,22) if k!=cent],
            f'The year {y} falls in century {cent} (years {(cent-1)*100+1}–{cent*100}).',
            'medium','Historical chronology + exact century arithmetic')
    rng=random.Random(1031)
    unique={e[1] for e in evs}
    for n in range(15000):
        if len(POOL['History'])>=1060:break
        a,b,c,d=rng.sample(evs,4)
        vals=[a,b,c,d]
        if len({x[0] for x in vals})<4:continue
        early=min(vals); late=max(vals)
        mode=n%4
        if mode==0:
            add('History',f'Which of these events happened EARLIEST: '+', '.join(x[1] for x in vals)+'?',
                early[1],[x[1] for x in vals if x!=early],
                f'{early[1].capitalize()} in {early[0]}, earlier than the other listed events.','hard','Curated timeline comparison')
        elif mode==1:
            add('History',f'Which of these events happened MOST RECENTLY: '+', '.join(x[1] for x in vals)+'?',
                late[1],[x[1] for x in vals if x!=late],
                f'{late[1].capitalize()} in {late[0]}, later than the other listed events.','hard','Curated timeline comparison')
        elif mode==2:
            first,second=sorted((a,b),key=lambda x:x[0]); gap=second[0]-first[0]
            add('History',f'How many years passed between when {first[1]} ({first[0]}) and when {second[1]} ({second[0]})?',
                f'{gap} years',[f'{gap+i} years' for i in [-20,-10,-5,5,10,20] if gap+i>0],
                f'Subtract {first[0]} from {second[0]} to get {gap} years.','medium','Exact arithmetic from timeline facts')
        else:
            first,second=sorted((a,b),key=lambda x:x[0])
            add('History',f'Which event happened before {second[1]}?',first[1],
                [x[1] for x in evs if x[0]>second[0]],
                f'{first[1].capitalize()} in {first[0]}; {second[1]} in {second[0]}.',
                'medium','Curated chronology comparison')
    print('History candidates',len(POOL['History']))

FILMS = [
(1927,'Metropolis'),(1933,'King Kong'),(1937,'Snow White and the Seven Dwarfs'),
(1939,'The Wizard of Oz'),(1939,'Gone with the Wind'),(1940,'Fantasia'),
(1941,'Citizen Kane'),(1942,'Casablanca'),(1946,'It’s a Wonderful Life'),
(1950,'Cinderella'),(1952,'Singin’ in the Rain'),(1954,'Rear Window'),
(1954,'Seven Samurai'),(1955,'Lady and the Tramp'),(1957,'12 Angry Men'),
(1959,'Some Like It Hot'),(1960,'Psycho'),(1961,'West Side Story'),
(1962,'Lawrence of Arabia'),(1964,'Mary Poppins'),(1965,'The Sound of Music'),
(1966,'The Good, the Bad and the Ugly'),(1968,'2001: A Space Odyssey'),
(1972,'The Godfather'),(1973,'The Exorcist'),(1975,'Jaws'),(1976,'Rocky'),
(1977,'Star Wars'),(1978,'Grease'),(1979,'Alien'),(1980,'The Empire Strikes Back'),
(1981,'Raiders of the Lost Ark'),(1982,'E.T. the Extra-Terrestrial'),(1982,'Blade Runner'),
(1983,'Return of the Jedi'),(1984,'Ghostbusters'),(1984,'The Terminator'),
(1985,'Back to the Future'),(1986,'Top Gun'),(1987,'The Princess Bride'),
(1988,'Who Framed Roger Rabbit'),(1988,'Die Hard'),(1989,'Batman'),
(1990,'Home Alone'),(1991,'Beauty and the Beast'),(1991,'Terminator 2: Judgment Day'),
(1992,'Aladdin'),(1993,'Jurassic Park'),(1993,'Groundhog Day'),
(1994,'The Lion King'),(1994,'Forrest Gump'),(1994,'The Shawshank Redemption'),
(1995,'Toy Story'),(1995,'Apollo 13'),(1996,'Independence Day'),
(1997,'Titanic'),(1997,'Men in Black'),(1998,'The Truman Show'),
(1999,'The Matrix'),(1999,'The Sixth Sense'),(2000,'Gladiator'),
(2001,'Shrek'),(2001,'Harry Potter and the Philosopher’s Stone'),
(2001,'The Lord of the Rings: The Fellowship of the Ring'),(2002,'Spider-Man'),
(2002,'The Lord of the Rings: The Two Towers'),(2003,'Finding Nemo'),
(2003,'The Lord of the Rings: The Return of the King'),(2004,'The Incredibles'),
(2005,'Batman Begins'),(2005,'Pride & Prejudice'),(2006,'The Devil Wears Prada'),
(2007,'Ratatouille'),(2008,'The Dark Knight'),(2008,'WALL-E'),
(2009,'Avatar'),(2009,'Up'),(2010,'Inception'),(2010,'Toy Story 3'),
(2011,'Harry Potter and the Deathly Hallows – Part 2'),(2012,'The Avengers'),
(2012,'The Hunger Games'),(2013,'Frozen'),(2014,'Interstellar'),
(2014,'The LEGO Movie'),(2015,'Inside Out'),(2015,'Star Wars: The Force Awakens'),
(2016,'Zootopia'),(2016,'Moana'),(2017,'Coco'),(2017,'Wonder Woman'),
(2018,'Black Panther'),(2018,'Spider-Man: Into the Spider-Verse'),
(2019,'Avengers: Endgame'),(2019,'Toy Story 4'),(2020,'Soul'),
(2021,'Dune'),(2021,'Encanto'),(2022,'Top Gun: Maverick'),
(2022,'Everything Everywhere All at Once'),(2023,'Barbie'),(2023,'Oppenheimer'),
(2024,'Inside Out 2'),(2024,'Dune: Part Two')]

TV_SERIES = [
(1951,'I Love Lucy'),(1959,'The Twilight Zone'),(1963,'Doctor Who (original series)'),
(1972,'M*A*S*H'),(1982,'Cheers'),(1985,'The Golden Girls'),(1987,'Full House'),
(1989,'The Simpsons'),(1989,'Seinfeld'),(1990,'The Fresh Prince of Bel-Air'),
(1993,'Frasier'),(1993,'The X-Files'),(1994,'Friends'),(1994,'ER'),
(1997,'Buffy the Vampire Slayer'),(1998,'Sex and the City'),(1998,'Will & Grace'),
(1999,'The Sopranos'),(1999,'The West Wing'),(2000,'CSI: Crime Scene Investigation'),
(2001,'The Office (UK)'),(2002,'The Wire'),(2003,'NCIS'),(2004,'Lost'),
(2004,'House'),(2005,'The Office (US)'),(2005,'Grey’s Anatomy'),
(2005,'How I Met Your Mother'),(2006,'The IT Crowd'),(2007,'Mad Men'),
(2007,'The Big Bang Theory'),(2008,'Breaking Bad'),(2009,'Modern Family'),
(2009,'Parks and Recreation'),(2010,'Sherlock'),(2010,'Downton Abbey'),
(2010,'The Walking Dead'),(2011,'Game of Thrones'),(2011,'Black Mirror'),
(2012,'Elementary'),(2012,'Girls'),(2013,'Brooklyn Nine-Nine'),
(2013,'Orange Is the New Black'),(2013,'Peaky Blinders'),(2013,'Vikings'),
(2014,'True Detective'),(2015,'Better Call Saul'),(2015,'Narcos'),
(2015,'The Last Kingdom'),(2016,'Stranger Things'),(2016,'The Crown'),
(2016,'Fleabag'),(2016,'The Good Place'),(2016,'Atlanta'),
(2016,'Westworld'),(2017,'Money Heist'),(2017,'Dark'),
(2017,'The Handmaid’s Tale'),(2017,'The Marvelous Mrs. Maisel'),
(2018,'Succession'),(2019,'The Boys'),(2019,'The Mandalorian'),
(2019,'The Witcher'),(2019,'The Umbrella Academy'),(2020,'Ted Lasso'),
(2020,'The Queen’s Gambit'),(2021,'Squid Game'),(2021,'The White Lotus'),
(2022,'The Bear'),(2022,'Wednesday'),(2022,'House of the Dragon'),
(2022,'Andor'),(2023,'The Last of Us'),(2024,'Shōgun (2024 series)')]

def make_film():
    titles=[t for _,t in FILMS]; years=sorted({y for y,t in FILMS})
    for y,t in FILMS:
        add('Film & TV',f'In what year was the film “{t}” released?',str(y),[str(v) for v in years if v!=y],
            f'“{t}” was released in {y}.','medium','Release-year seed timeline (editorial review needed)')
        decade=f'{(y//10)*10}s'
        add('Film & TV',f'In which decade was the film “{t}” first released?',decade,
            [f'{d}s' for d in range(1920,2030,10) if d!=(y//10)*10],
            f'“{t}” came out in {y}, during the {decade}.','easy','Release-year seed timeline (editorial review needed)')
    # Film and television are separate topics within the shared category.
    tvtitles=[t for _,t in TV_SERIES]
    for y,t in TV_SERIES:
        add('Film & TV',f'What year did the television series “{t}” first premiere?',str(y),
            [str(v) for v in years if v!=y],
            f'“{t}” first premiered in {y}.','medium','TV series premiere timeline (review required)')
        dec=f'{(y//10)*10}s'
        add('Film & TV',f'In which decade did the series “{t}” first air?',dec,
            [f'{d}s' for d in range(1950,2030,10) if d!=(y//10)*10],
            f'“{t}” first aired in {y}, within the {dec}.','easy','TV series premiere timeline (review required)')
    rng=random.Random(338)
    for n in range(12000):
        if len(POOL['Film & TV'])>=1050:break
        group=rng.sample(FILMS,4)
        if len({y for y,t in group})<4: continue
        early=min(group); late=max(group)
        mode=n%4
        if mode==0:
            add('Film & TV','Which of these movies was released first: '+', '.join(t for y,t in group)+'?',early[1],
                [t for y,t in group if t!=early[1]],f'“{early[1]}” was released in {early[0]}, before the other listed movies.',
                'hard','Film chronology from curated release years')
        elif mode==1:
            add('Film & TV','Which of these films was released most recently: '+', '.join(t for y,t in group)+'?',late[1],
                [t for y,t in group if t!=late[1]],f'“{late[1]}” was released in {late[0]}, after the others.',
                'hard','Film chronology from curated release years')
        elif mode==2:
            a,b=sorted(group[:2]); diff=b[0]-a[0]
            if diff==0:continue
            add('Film & TV',f'How many years separated “{a[1]}” ({a[0]}) and “{b[1]}” ({b[0]})?',f'{diff} years',
                [f'{diff+i} years' for i in [-9,-5,-2,2,5,9] if diff+i>0],
                f'{b[0]} minus {a[0]} equals {diff} years.','medium','Exact arithmetic on film release years')
        else:
            tvgroup=rng.sample(TV_SERIES,4)
            if len({y for y,t in tvgroup})<4:continue
            older=min(tvgroup)
            add('Film & TV',f'Which television series premiered earliest: '+', '.join(t for y,t in tvgroup)+'?',older[1],
                [t for y,t in tvgroup if t!=older[1]],
                f'“{older[1]}” premiered in {older[0]}, earlier than the other listed series.',
                'hard','TV premiere chronology comparison')
    print('Film candidates',len(POOL['Film & TV']))

ANIMALS={
'Mammal': 'elephant,dolphin,blue whale,killer whale,bat,red fox,grey wolf,lion,tiger,cheetah,leopard,brown bear,polar bear,giant panda,koala,kangaroo,wallaby,otter,beaver,hedgehog,porcupine,sloth,armadillo,anteater,gorilla,chimpanzee,orangutan,gibbon,lemur,baboon,giraffe,zebra,hippopotamus,rhinoceros,camel,llama,alpaca,bison,moose,reindeer,elk,red deer,otter,platypus,echidna,walrus,sea lion,harbour seal,manatee,dugong,meerkat,mongoose,hyena,spotted skunk,opossum,hamster,guinea pig,capybara,black rat,house mouse,domestic rabbit',
'Bird': 'eagle,falcon,hawk,owl,parrot,macaw,cockatoo,penguin,ostrich,emu,cassowary,kiwi,flamingo,heron,stork,crane,pelican,puffin,albatross,seagull,tern,duck,goose,swan,turkey,chicken,peacock,pheasant,quail,woodpecker,kingfisher,hummingbird,robin,sparrow,finch,starling,magpie,crow,raven,rook,nightingale,swallow,swift,sandpiper,plover,cormorant,ibis,egret,partridge',
'Reptile': 'crocodile,alligator,komodo dragon,monitor lizard,iguana,chameleon,gecko,skink,anole,green sea turtle,box turtle,snapping turtle,giant tortoise,python,boa constrictor,cobra,rattlesnake,garter snake,coral snake,sea snake,adder,king snake,water moccasin',
'Amphibian': 'axolotl,common frog,bullfrog,tree frog,poison dart frog,glass frog,toad,fire salamander,newt,tiger salamander,mudpuppy,caecilian,marsh frog,leopard frog,wood frog,spadefoot toad',
'Fish': 'goldfish,carp,Atlantic salmon,rainbow trout,tuna,swordfish,marlin,cod,haddock,halibut,flounder,clownfish,pufferfish,angelfish,seahorse,stingray,manta ray,whale shark,hammerhead shark,thresher shark,catfish,eel,anchovy,sardine,herring,perch,bluegill,lionfish',
'Insect': 'honeybee,bumblebee,wasp,hornet,ant,termite,mosquito,housefly,fruit fly,dragonfly,damselfly,butterfly,moth,ladybird beetle,stag beetle,firefly,grasshopper,cricket,locust,praying mantis,walking stick,leaf insect,cicada,aphid,flea,bedbug,cockroach,earwig,silverfish',
'Arachnid': 'tarantula,wolf spider,jumping spider,black widow spider,orb-weaver spider,tick,scorpion,harvestman,camel spider,mite',
'Mollusc': 'octopus,squid,cuttlefish,nautilus,clam,oyster,mussel,scallop,snail,slug,abalone,limpet,sea hare',
'Crustacean': 'crab,lobster,shrimp,prawn,krill,barnacle,woodlouse,mantis shrimp,crayfish,copepod'
}

def make_nature():
    groups={g:list(dict.fromkeys(x.strip() for x in csv.split(',') if x.strip())) for g,csv in ANIMALS.items()}
    entries=[(g,a) for g,arr in groups.items() for a in arr]
    names=[a for g,a in entries]; kinds=list(groups)
    for g,a in entries:
        add('Nature',f'In a basic animal classification quiz, what kind of animal is the {a}?',g,kinds,
            f'A {a} belongs to the {g.lower()} group.','easy','Curated animal taxonomy (manual review needed)')
        add('Nature',f'Which animal group includes the {a}?',g,kinds,
            f'{a.capitalize()} is classified in the {g.lower()} group.','medium','Curated animal taxonomy (manual review needed)')
    rng=random.Random(9984)
    for n in range(15000):
        if len(POOL['Nature'])>=1080:break
        g=rng.choice(kinds)
        good=rng.choice(groups[g]); wrong=[a for k,arr in groups.items() if k!=g for a in arr]
        bad=rng.sample(wrong,3)
        arr=[good,*bad];rng.shuffle(arr)
        if n%2:
            add('Nature',f'Among {", ".join(arr)}, which animal is a {g.lower()}?',good,bad,
                f'The {good} is a {g.lower()}; the other choices belong to different animal groups.',
                'medium','Curated animal groups')
        else:
            add('Nature',f'Which of these animals is classified as a {g.lower()}: {", ".join(arr)}?',good,bad,
                f'The {good} belongs to the {g.lower()} group.','medium','Curated animal groups')
    print('Nature candidates',len(POOL['Nature']))

# Technology uses exact digital representations, standards and computer-science arithmetic.
TECHPORTS=[(20,'FTP data'),(21,'FTP control'),(22,'SSH'),(23,'Telnet'),(25,'SMTP'),
(53,'DNS'),(67,'DHCP server'),(68,'DHCP client'),(80,'HTTP'),(110,'POP3'),
(123,'NTP'),(143,'IMAP'),(161,'SNMP'),(389,'LDAP'),(443,'HTTPS'),
(445,'SMB'),(465,'SMTPS'),(587,'SMTP message submission'),(636,'LDAPS'),
(993,'IMAPS'),(995,'POP3S'),(3306,'MySQL'),(5432,'PostgreSQL'),(6379,'Redis')]

def make_tech():
    for port,service in TECHPORTS:
        add('Technology',f'Which TCP or UDP port is conventionally associated with {service}?',str(port),
            [str(x) for x,_ in TECHPORTS if x!=port],
            f'The commonly registered default port for {service} is {port}.','hard','IANA-style common port convention (review)')
    for n in range(16,512):
        if len(POOL['Technology'])>=500:break
        b=f'{n:b}'
        add('Technology',f'What decimal number is represented by the binary value {b}?',str(n),
            [str(n+d) for d in [-8,-3,-1,1,3,8] if n+d>=0],
            f'{b} in base 2 equals {n} in base 10.','medium','Exact binary-to-decimal conversion')
    for n in range(16,400):
        if len(POOL['Technology'])>=750:break
        hx=f'{n:X}'
        add('Technology',f'Convert the decimal number {n} to hexadecimal (base 16).',hx,
            [f'{v:X}' for v in [n-2,n-1,n+1,n+2,n+16,n+32] if v>=0],
            f'{n} in decimal is {hx} in hexadecimal.','hard','Exact base-16 conversion')
    for n in range(1,300):
        if len(POOL['Technology'])>=1050:break
        kib=n*1024
        add('Technology',f'How many bytes are in {n} KiB of digital storage?',f'{kib:,} bytes',
            [f'{kib+d:,} bytes' for d in [-1024,-512,512,1024,2048,4096] if kib+d>0],
            f'One kibibyte equals exactly 1,024 bytes; {n} KiB = {kib:,} bytes.','medium','Exact binary unit definition')
    print('Technology candidates',len(POOL['Technology']))

# Sports-themed numerical situations use explicitly specified point values.
def make_sports():
    fifa_winners = [
      (1930,'Uruguay'),(1934,'Italy'),(1938,'Italy'),(1950,'Uruguay'),
      (1954,'West Germany'),(1958,'Brazil'),(1962,'Brazil'),(1966,'England'),
      (1970,'Brazil'),(1974,'West Germany'),(1978,'Argentina'),(1982,'Italy'),
      (1986,'Argentina'),(1990,'West Germany'),(1994,'Brazil'),(1998,'France'),
      (2002,'Brazil'),(2006,'Italy'),(2010,'Spain'),(2014,'Germany'),
      (2018,'France'),(2022,'Argentina')]
    teams=sorted(set(t for _,t in fifa_winners))
    for year,champion in fifa_winners:
        add('Sports',f'Which team won the men’s FIFA World Cup in {year}?',champion,teams,
            f'The {year} men’s FIFA World Cup title went to {champion}.',
            'medium','Men’s FIFA World Cup winner list (historical)')
    for n in range(1,1500):
        if len(POOL['Sports'])>=1080:break
        mode=n%11
        a=1+(n*7)%16;b=1+(n*13)%17;c=1+(n*19)%10
        if mode==0:
            v=3*a+2*b
            prompt=f'In basketball, a player scores {a} three-pointers and {b} two-pointers, with no free throws. How many points is that?'
            exp=f'Three-pointers give {a} × 3 = {3*a}; two-pointers give {b} × 2 = {2*b}; total {v}.'
        elif mode==1:
            b=min(b,a)
            v=6*a+b
            prompt=f'In American football, a team scores {a} touchdowns worth 6 points each and {b} extra-point kicks. How many total points?'
            exp=f'Touchdowns contribute {6*a} points and extra-point kicks contribute {b}, giving {v}.'
        elif mode==2:
            b=min(b,a)
            v=5*a+2*b
            prompt=f'In rugby union, a team scores {a} tries (5 points each) and {b} successful conversions (2 points each). Total points?'
            exp=f'{a} × 5 plus {b} × 2 = {v} points.'
        elif mode==3:
            v=4*a+6*b+c
            prompt=f'In cricket, a batter hits {a} fours, {b} sixes and scores {c} singles. How many runs from these shots?'
            exp=f'{a} fours = {4*a} runs; {b} sixes = {6*b}; plus {c} singles gives {v}.'
        elif mode==4:
            v=2*a+3*b+c
            prompt=f'In basketball, a team makes {a} two-point shots, {b} three-point shots and {c} free throws. What is the total?'
            exp=f'{a}×2 + {b}×3 + {c}×1 = {v} points.'
        elif mode==5:
            v=a+b
            prompt=f'In a two-leg football tie, Team Blue scores {a} goals in leg one and {b} in leg two. How many goals in total?'
            exp=f'Team Blue scored {a} in leg one and {b} in leg two, for a total of {v} goals.'
        elif mode==6:
            v=60*a+ b
            prompt=f'A runner finishes a race in {a} minutes and {b} seconds. What is the total time in seconds?'
            exp=f'{a}×60 + {b} = {v} seconds.'
        elif mode==7:
            v=a*25+b*15
            prompt=f'A sports club sells {a} adult tickets for $25 and {b} junior tickets for $15. What is its ticket revenue?'
            exp=f'{a}×$25 + {b}×$15 = ${v}.'
        elif mode==8:
            v=2*a+b
            prompt=f'In a hockey league that awards 2 points per win and 1 per overtime loss, a team has {a} wins and {b} overtime losses. League points?'
            exp=f'{a} wins give {2*a} league points; {b} overtime losses give {b}, total {v}.'
        elif mode==9:
            v=a*4+b
            prompt=f'In baseball, a team scores {a} runs in each of 4 innings and {b} more in the remaining innings. How many runs?'
            exp=f'Four innings at {a} runs total {4*a}, plus {b} = {v} runs.'
        else:
            v=3*a+b+c
            prompt=f'In a football league using 3 points per win, a team earns {a} wins, {b} draws and {c} losses. How many table points?'
            exp=f'{a} wins yield {3*a} points; {b} draws yield {b}; losses yield zero, total {v}.'
        if mode==7:
            correct=f'${v}'; bad=[f'${v+d}' for d in [-40,-20,-10,10,20,40] if v+d>0]
        elif mode==6:
            correct=f'{v} seconds';bad=[f'{v+d} seconds' for d in [-60,-30,-10,10,30,60] if v+d>0]
        else:
            correct=str(v);bad=[str(v+d) for d in [-12,-6,-3,3,6,12] if v+d>=0]
        add('Sports',prompt,correct,bad,exp,'medium','Exact sport scenario arithmetic (assumptions stated)')
    print('Sports candidates',len(POOL['Sports']))

# Everyday skills are practical arithmetic with all assumptions stated.
def make_everyday():
    for n in range(1,2200):
        if len(POOL['Everyday'])>=1080:break
        mode=n%11
        a=5+(n*11)%105;b=2+(n*7)%25;c=1+(n*13)%17
        if mode==0:
            price=a*10; discount=b; amount=price*(100-discount)/100
            prompt=f'A shop sells an item for ${price} and offers {discount}% off. What is the final price before tax?'
            exp=f'{discount}% of ${price} is ${price*discount/100:.2f}; subtract it to get ${amount:.2f}.'
        elif mode==1:
            price=a*2; count=b; amount=price/count
            prompt=f'A ${price} grocery bill is split equally among {count} friends. What does each owe, rounded to the nearest cent?'
            exp=f'Divide ${price} by {count}; each pays ${amount:.2f}.'
        elif mode==2:
            price=a*3; pct=b; amount=price*pct/100
            prompt=f'At a restaurant, the food total is ${price}. What is a {pct}% tip (before any tax)?'
            exp=f'Multiply ${price} by {pct}/100 to get ${amount:.2f}.'
        elif mode==3:
            price=a*2; count=b; amount=price/count
            prompt=f'A pack of {count} identical items costs ${price}. What is the unit price, rounded to the nearest cent?'
            exp=f'${price} divided by {count} items equals ${amount:.2f} per item.'
        elif mode==4:
            price=a*5; pct=b; amount=price*(100+pct)/100
            prompt=f'A service costs ${price}, plus a stated {pct}% service charge. What is the total?'
            exp=f'${price} × (1 + {pct}/100) = ${amount:.2f}.'
        elif mode==5:
            price=a*8; months=c; amount=price/months
            prompt=f'You want to save ${price} evenly over {months} months. About how much per month, to the nearest cent?'
            exp=f'${price} ÷ {months} = ${amount:.2f} per month.'
        elif mode==6:
            price=a*3; count=b; amount=price*count
            prompt=f'A bus ticket costs ${price} per ride. What is the cost of {count} rides at that price?'
            exp=f'{count} tickets at ${price} each cost ${amount:.2f}.'
        elif mode==7:
            price=a*6; pct=b; amount=price*(100-pct)/100
            prompt=f'Your usual electricity bill is ${price}, and you cut it by {pct}%. What is the new amount?'
            exp=f'${price} × (1 − {pct}/100) = ${amount:.2f}.'
        elif mode==8:
            price=a*4; count=b; amount=price+count*3
            prompt=f'You have ${price} in a budget and add {count} vouchers worth $3 each. What is the new total?'
            exp=f'{count} × $3 = ${count*3}; added to ${price} gives ${amount:.2f}.'
        elif mode==9:
            price=a*10; count=b; amount=price/count
            prompt=f'A household uses {price} litres of water over {count} days. What is its average daily usage?'
            exp=f'{price} litres ÷ {count} days = {amount:.2f} litres per day.'
        else:
            price=a*2; count=b; amount=price*count
            prompt=f'A recipe needs {price} grams of flour per serving. How many grams for {count} servings?'
            exp=f'{price} grams × {count} servings = {amount:.2f} grams.'
        if mode==9:
            correct=f'{amount:.2f} litres'; bad=[f'{amount+d:.2f} litres' for d in [-8,-4,-2,2,4,8] if amount+d>0]
        elif mode==10:
            correct=f'{amount:.2f} g';bad=[f'{amount+d:.2f} g' for d in [-20,-10,-5,5,10,20] if amount+d>0]
        else:
            correct=f'${amount:.2f}';bad=[f'${amount+d:.2f}' for d in [-20,-10,-5,5,10,20] if amount+d>0]
        add('Everyday',prompt,correct,bad,exp,'medium','Exact financial/unit arithmetic (all assumptions stated)')
    print('Everyday candidates',len(POOL['Everyday']))

for q in STARTER:
    STEMS.add(q['question'].casefold())
    q['editorialStatus']='starter_needs_review'; q['provenance']='MinuteMind original starter'
    POOL[q['category']].append(q)

for func in [make_world,make_science,make_history,make_tech,make_nature,make_sports,make_film,make_everyday]:
    func()
for cat in CAT:
    if len(POOL[cat])<1000:
        raise RuntimeError(f'Not enough material for {cat}: {len(POOL[cat])}')
allq=[]
for cat in CAT:
    starters=[q for q in POOL[cat] if q['editorialStatus']=='starter_needs_review']
    generated=[q for q in POOL[cat] if q['editorialStatus']!='starter_needs_review']
    selected=starters + R.sample(generated,1000-len(starters))
    for q in selected:
        fingerprint=hashlib.sha256((q['question']+'|'+q['correct']).encode('utf-8')).hexdigest()[:20]
        q['id']=re.sub('[^a-z]+','-',cat.lower()).strip('-')+'-'+fingerprint
        allq.append(q)
R.shuffle(allq)
ASSET.write_text(json.dumps(allq,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('RESULT',dict(Counter(q['category'] for q in allq)))
print('Output bytes:',ASSET.stat().st_size)
