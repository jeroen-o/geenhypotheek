#!/usr/bin/env python3
"""Maakt de losse onderwerppagina's, sitemap.xml, llms.txt en site.css op basis van index.html.
Gebruik: python3 tools/bouw-paginas.py   (vanuit de hoofdmap van de site)"""
import re, json, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from teksten import EXTRA
from vragen import VRAGEN

BASE = "https://geenhypotheek.nl"
import datetime as _dt
_MND = "januari februari maart april mei juni juli augustus september oktober november december".split()
_NU = _dt.date.today()
DATUM, DATUM_ISO = "%d %s %d" % (_NU.day, _MND[_NU.month-1], _NU.year), _NU.isoformat()
PUBL_ISO = "2026-12-24"
src = open("index.html", encoding="utf-8").read()

# ---------- bronnen uit index.html ----------
def strip_meer(s): return re.sub(r' ?<a class="meer"[^>]*>.*?</a>', '', s)
OPT = []
for m in re.finditer(r'^   (\{(?:u:"[^"]*",)?t:".*\}),?$', src, flags=re.M):
    j = re.sub(r'(\{|,)(u|t|d|tags|w):', r'\1"\2":', m.group(1))
    OPT.append(json.loads(j))
assert len(OPT) == 20, len(OPT)
LABEL = {"kopen":"Woning kopen","overwaarde":"Overwaarde","blijven":"Blijven wonen","afgewezen":"Na afwijzing","zzp":"Ondernemer","bkr":"BKR","senior":"Senioren"}
FAQ = [(html.unescape(q), strip_meer(a)) for q, a in re.findall(r'<details(?: open)?><summary>(.*?)</summary><p>(.*?)</p></details>', src)]
assert len(FAQ) == 42, len(FAQ)
def faq(prefix):
    r = [x for x in FAQ if x[0].startswith(prefix)]
    assert len(r) == 1, prefix
    return r[0]
def sectie(id_):
    m = re.search(r'<section id="%s"[^>]*><div class="wrap[^>]*>\n(.*?)\n</div></section>' % id_, src, flags=re.S)
    assert m, id_
    return re.sub(r'^\s*<h2>.*?</h2>\n', '', m.group(1), count=1)
css = re.search(r'<style>\n(.*?)</style>', src, flags=re.S).group(1)
def lokaal(s): return s.replace('href="#', 'href="/#').replace('href="privacy.html"', 'href="/privacy.html"')
def tekst(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()

# ---------- pagina's ----------
# opties: (slug, naam voor tussenkoppen, h1, title, description, faq-vragen)
O = [
 ("specialistische-geldverstrekker","een specialistische geldverstrekker","Specialistische geldverstrekker: maatwerk als de bank nee zegt","Specialistische geldverstrekker voor je hypotheek","Wijst de bank je hypotheek af? Een specialistische geldverstrekker beoordeelt je aanvraag op maat. Lees hoe het werkt, voor wie het is en wat het kost.",[]),
 ("onderhandse-lening","een onderhandse lening","Onderhandse lening met je woning als onderpand","Onderhandse lening met woning als onderpand","Lenen van een investeerder in plaats van een bank, met je woning als onderpand. Lees hoe een onderhandse lening werkt en wat de risico's zijn.",[]),
 ("familiehypotheek","een familiehypotheek","Familiehypotheek: lenen van familie voor je woning","Familiehypotheek: zo werkt lenen van familie","Wat is een familiehypotheek, hoe leg je de afspraken vast en waar let de Belastingdienst op? Uitleg, voorwaarden en aandachtspunten.",["Wat is een familiehypotheek?"]),
 ("omgekeerde-familiehypotheek","een omgekeerde familiehypotheek","Omgekeerde familiehypotheek: overwaarde opnemen via je kinderen","Omgekeerde familiehypotheek: uitleg en risico's","Bij een omgekeerde familiehypotheek lenen kinderen geld aan hun ouders, met de woning als onderpand. Lees hoe het werkt en waar je op moet letten.",["Wat is een omgekeerde familiehypotheek?"]),
 ("crowdfunding-hypotheek","een crowdfunding hypotheek","Crowdfunding hypotheek: financiering door een groep investeerders","Crowdfunding hypotheek: hoe werkt het?","Een crowdfunding hypotheek komt van een groep investeerders via een platform. Lees voor wie het geschikt is, wat het kost en wat de risico's zijn.",["Wat is een crowdfunding hypotheek?"]),
 ("svn-lening","een SVn-lening","SVn-leningen: Starterslening, Verzilverlening en Blijverslening","SVn-lening: Starters-, Verzilver- en Blijverslening","SVn verstrekt leningen namens gemeenten en provincies. Lees wat de Starterslening, Verzilverlening en Blijverslening zijn en wanneer je in aanmerking komt.",["Wat kan SVn voor mij betekenen?"]),
 ("woning-levensloopbestendig-maken","het levensloopbestendig maken van je woning","Je woning levensloopbestendig maken met hulp van de gemeente","Woning levensloopbestendig maken via de gemeente","Traplift, drempelvrije badkamer of slapen op de begane grond: lees welke regelingen de gemeente heeft, zoals de Wmo, de Blijverslening en de Verzilverlening.",["Welke mogelijkheden biedt de gemeente"]),
 ("mantelzorgwoning","een mantelzorgwoning","Mantelzorgwoning: dicht bij elkaar wonen zonder tweede huis","Mantelzorgwoning: regels, kosten en financiering","Een mantelzorgwoning is een woonunit bij de woning van je kind of ouder. Lees de nieuwe regels per 1 januari 2027 en hoe je hem financiert.",["Is een mantelzorgwoning een alternatief?"]),
 ("woning-splitsen","woningsplitsing","Woning splitsen om samen te blijven wonen","Woning splitsen: regels, kosten en financiering","Je woning splitsen in twee woningen, voor familie of vrienden of om overwaarde vrij te maken. Lees wat er nodig is van gemeente, notaris en geldverstrekker.",["Kan ik mijn woning splitsen"]),
 ("kangoeroewoning","een kangoeroewoning","Kangoeroewoning en kangoeroehypotheek","Kangoeroewoning en kangoeroehypotheek: uitleg","Twee huishoudens in één woning met een gezamenlijke hypotheek. Lees wat een kangoeroewoning en kangoeroehypotheek zijn en waar je op moet letten.",["Wat zijn een kangoeroewoning"]),
 ("samen-kopen","samen kopen","Samen een huis kopen met vrienden of familie","Samen een huis kopen met vrienden of familie","Je hoeft geen partners te zijn om samen een huis te kopen. Lees hoe de hypotheek werkt, wie aansprakelijk is en wat je bij de notaris vastlegt.",["Kan ik samen met vrienden of familie"]),
 ("borg-staan-en-mee-tekenen","borg staan of mee-tekenen","Borg staan of mee-tekenen voor een hypotheek","Borg staan of mee-tekenen voor een hypotheek","Kan een ouder borg staan of mee-tekenen voor jouw hypotheek? Lees het verschil, de gevolgen voor de garantsteller en waar je op moet letten.",["Kan iemand borg staan","Hoe werkt mee-tekenen"]),
 ("verkoop-en-terughuur","verkoop en terughuur","Verkoop en terughuur: je huis verkopen en blijven wonen","Verkoop en terughuur: huis verkopen en blijven wonen","Bij verkoop en terughuur verkoop je je woning aan een investeerder en huur je hem terug. Lees wat het oplevert, wat je rechten zijn en welke risico's er zijn.",["Wat is verkoop en terughuur?"]),
 ("deelverkoop","deelverkoop","Deelverkoop: een deel van je woning verkopen en blijven wonen","Deelverkoop van je woning: uitleg, kosten en risico's","Met deelverkoop verkoop je een deel van je woning aan een investeerder en blijf je er wonen. Lees hoe het werkt, wat het kost en hoe de afrekening gaat.",["Wat is deelverkoop?"]),
 ("erfpacht","verkoop van de grond met erfpacht","Erfpacht: de grond verkopen en terugkrijgen in erfpacht","Erfpacht: grond verkopen, canon en financiering","Je verkoopt de grond onder je woning en krijgt die in erfpacht terug. Lees hoe het werkt, wat de canon kost en wat het betekent voor je hypotheek.",["Wat is erfpacht"]),
 ("opeethypotheek","een opeethypotheek","Opeethypotheek: overwaarde opnemen zonder maandlasten","Opeethypotheek: hoe werkt het en wat zijn de risico's?","Met een opeethypotheek neem je overwaarde op zonder maandlasten. Lees hoe het werkt, wat het kost, welke vormen er zijn en wat het betekent voor je erfenis.",["Wat is een opeethypotheek?"]),
 ("overbruggingsfinanciering","een overbruggingsfinanciering","Overbruggingsfinanciering: kopen voordat je huis verkocht is","Overbruggingsfinanciering: uitleg en risico's","Met een overbruggingsfinanciering gebruik je de overwaarde van je huidige woning voor je nieuwe huis. Lees hoe het werkt en wat de risico's zijn.",[]),
 ("huurkoop","huurkoop","Huurkoop van een woning: betalen in termijnen","Huurkoop van een woning: hoe werkt het?","Bij huurkoop betaal je de koopsom van een woning in termijnen en word je later eigenaar. Lees hoe het wettelijk geregeld is, wat het kost en wat je risico is.",["Wat is huurkoop van een woning?"]),
 ("koopregelingen","een koopregeling","Koopregelingen met korting: Koopstart, Koopgarant en meer","Koopstart, Koopgarant en andere koopregelingen","Koopregelingen zoals Koopstart en Koopgarant verlagen het bedrag dat je zelf moet financieren. Lees hoe ze werken en wat je bij verkoop afrekent.",[]),
 ("zakelijke-financiering-woning-onderpand","een zakelijke financiering met je woning als onderpand","Zakelijke financiering met je woning als onderpand","Zakelijke lening met eigen woning als onderpand","Als ondernemer kun je de overwaarde van je woning gebruiken als zekerheid voor een zakelijke lening. Lees hoe het werkt en wat je risico is.",[]),
]
TAGPAGINA = {"afgewezen":"hypotheek-afgewezen","overwaarde":"overwaarde-opnemen","bkr":"hypotheek-met-bkr","zzp":"hypotheek-zzp-of-tijdelijk-contract","senior":"te-oud-voor-een-hypotheek"}
def tag(t): return [i for i, o in enumerate(OPT) if t in o["tags"]]
# situaties: (slug, h1, title, description, faq-vragen, optie-indexen, kop boven opties, sectie-id, kop boven sectie, verwante slugs)
S = [
 ("hypotheek-afgewezen","Hypotheek afgewezen, wat nu?","Hypotheek afgewezen, wat nu? Stappenplan en opties","Is je hypotheek afgewezen? Lees in vier stappen wat je kunt doen: de afwijsgrond achterhalen, de juiste route kiezen en welke alternatieven er zijn.",["Ik kan geen hypotheek krijgen","De bank wil me geen hypotheek geven","Waarom krijg ik geen hypotheek?"],tag("afgewezen"),"Opties na een afwijzing","afgewezen","Stappenplan na een afwijzing",["alternatieven-voor-een-hypotheek","hypotheek-met-bkr","hypotheek-zzp-of-tijdelijk-contract"]),
 ("alternatieven-voor-een-hypotheek","Alternatieven als je geen hypotheek kunt krijgen","Alternatieven voor een hypotheek: alle opties op een rij","Geen reguliere hypotheek? Bekijk alle alternatieven om toch te kopen of anders te wonen, van familiehypotheek en huurkoop tot kangoeroewoning.",["Welke alternatieven zijn er","Zijn alternatieve financieringen duurder"],list(range(20)),"Alle financieringsopties","alternatieven","Koopvormen en woonvormen op een rij",["hypotheek-afgewezen","overwaarde-opnemen"]),
 ("overwaarde-opnemen","Overwaarde opnemen: welke mogelijkheden zijn er?","Overwaarde opnemen: alle mogelijkheden op een rij","Kun je de overwaarde van je woning opnemen, ook zonder te verhuizen of je hypotheek te verhogen? Bekijk de mogelijkheden en de risico's.",["Kan ik de overwaarde opnemen?","Kan ik overwaarde opnemen zonder te verhuizen?","Kan ik met mijn overwaarde mijn kinderen"],tag("overwaarde"),"Manieren om overwaarde op te nemen",None,None,["overwaardeconstructies","te-oud-voor-een-hypotheek","aflossingsvrije-hypotheek-loopt-af"]),
 ("hypotheek-met-bkr","Hypotheek met een BKR-registratie","Hypotheek met BKR-registratie: wat kan er nog?","Kun je een hypotheek krijgen met een BKR-registratie of codering? Lees wanneer het kan, wat geldverstrekkers beoordelen en welke opties er zijn.",["Kan het ook met een BKR-registratie?"],tag("bkr"),"Opties bij een BKR-registratie",None,None,["hypotheek-afgewezen","betalingsachterstand-hypotheek"]),
 ("hypotheek-zzp-of-tijdelijk-contract","Hypotheek als zzp'er, met tijdelijk contract of ander inkomen","Hypotheek als zzp'er of met tijdelijk contract","Zzp'er, tijdelijk contract, uitkering of buitenlands inkomen: lees wat er mogelijk is voor een hypotheek als je inkomen niet standaard is.",["Mijn inkomen is niet standaard"],tag("zzp"),"Opties voor ondernemers en zzp'ers",None,None,["hypotheek-afgewezen","alternatieven-voor-een-hypotheek"]),
 ("te-oud-voor-een-hypotheek","Ben ik te oud voor een hypotheek?","Te oud voor een hypotheek? Dit kan er op latere leeftijd","Er is geen wettelijke maximumleeftijd voor een hypotheek. Lees waar geldverstrekkers op letten en welke opties er zijn voor senioren.",["Ben ik te oud"],tag("senior"),"Opties voor senioren",None,None,["overwaarde-opnemen","aflossingsvrije-hypotheek-loopt-af"]),
 ("aflossingsvrije-hypotheek-loopt-af","Mijn aflossingsvrije hypotheek loopt af, wat nu?","Aflossingsvrije hypotheek loopt af: wat zijn je opties?","Loopt je aflossingsvrije hypotheek na 30 jaar af? Lees wat er gebeurt met de renteaftrek en welke mogelijkheden er zijn om te blijven wonen.",["Mijn aflossingsvrije hypotheek loopt af"],[15,13,12,3],"Mogelijke oplossingen",None,None,["te-oud-voor-een-hypotheek","overwaarde-opnemen"]),
 ("betalingsachterstand-hypotheek","Betalingsachterstand op je hypotheek: wat kun je doen?","Betalingsachterstand op je hypotheek: wat nu?","Heb je een betalingsachterstand op je hypotheek en vrees je een gedwongen verkoop? Lees wat je als eerste moet doen en waar je hulp vindt.",["Ik heb een betalingsachterstand"],[],None,None,None,["restschuld","hypotheek-met-bkr","hypotheek-afgewezen"]),
 ("restschuld","Restschuld: kun je nog een woning financieren?","Restschuld na verkoop: kun je nog een huis kopen?","Houd je na verkoop van je woning een restschuld over? Lees of je die kunt meefinancieren en welke regelingen er zijn.",["Ik houd een restschuld over"],[],None,None,None,["betalingsachterstand-hypotheek","scheiden-en-hypotheek"]),
 ("scheiden-en-hypotheek","Scheiden en in het huis blijven wonen","Scheiden en hypotheek: kun je in het huis blijven?","Ga je scheiden en wil je in het huis blijven, maar kun je de hypotheek niet alleen dragen? Lees welke mogelijkheden er zijn.",["We gaan scheiden"],[11,2,0],"Opties die kunnen helpen",None,None,["restschuld","hypotheek-afgewezen"]),
 ("uitbouw-financieren-zonder-hypotheek","Een uitbouw financieren zonder hypotheek","Uitbouw of verbouwing financieren zonder hypotheek","Een uitbouw hoeft niet via een hogere hypotheek. Lees welke routes er zijn, van eigen geld en een persoonlijke lening tot regelingen via de gemeente.",["Kan ik een uitbouw financieren"],[5,2],"Opties die kunnen helpen",None,None,["verduurzamen-zonder-hypotheek","overwaarde-opnemen"]),
 ("verduurzamen-zonder-hypotheek","Verduurzamen zonder je hypotheek te verhogen","Woning verduurzamen zonder hogere hypotheek","Isolatie, een warmtepomp of zonnepanelen financieren zonder je hypotheek te verhogen: lees welke leningen en subsidies er zijn.",["Kan ik verduurzamen"],[5],"Opties die kunnen helpen",None,None,["uitbouw-financieren-zonder-hypotheek"]),
 ("werkgeverslening","Werkgeverslening voor een woning","Werkgeverslening voor je woning: hoe werkt het?","Kan je werkgever je een lening geven voor een woning? Lees hoe een werkgeverslening werkt en waar je fiscaal op moet letten.",["Kan mijn werkgever"],[2],"Vergelijkbare optie",None,None,["alternatieven-voor-een-hypotheek"]),
 ("bijzondere-woning-financieren","Een woonboot, recreatiewoning of woon-werkpand financieren","Woonboot, recreatiewoning of woon-werkpand financieren","Een woonboot, recreatiewoning of woon-werkpand financieren kan, maar bij minder geldverstrekkers. Lees waar je rekening mee moet houden.",["Kan ik een woonboot"],[0,1],"Opties die kunnen helpen",None,None,["alternatieven-voor-een-hypotheek"]),
 ("starters","Starters: toch een huis kopen als de bank te weinig leent","Starters zonder genoeg hypotheek: alle opties","Kun je als starter niet genoeg lenen voor een woning? Bekijk de routes: Starterslening, koopregelingen, hulp van ouders, samen kopen en huurkoop.",[],[2,11,10,18,17,0],"Opties voor starters",None,None,["starterslening","hypotheek-zzp-of-tijdelijk-contract","hypotheek-afgewezen"]),
 ("doorstromers","Doorstromers: verhuizen als de financiering niet rondkomt","Doorstromers: opties als de hypotheek niet rondkomt","Wil je verhuizen maar krijg je de financiering niet rond? Lees over overbrugging, je hypotheek meenemen, restschuld en andere routes voor doorstromers.",[],[16,0,2,14],"Opties voor doorstromers",None,None,["restschuld","scheiden-en-hypotheek","overwaarde-opnemen"]),
 ("senioren","Senioren: overwaarde gebruiken of anders gaan wonen","Senioren en hypotheek: overwaarde en woonopties","Met pensioen en veel overwaarde, maar geen ruimte bij de bank? Bekijk de routes voor senioren om te blijven wonen of anders te gaan wonen.",[],[15,13,12,3,6,7],"Opties voor senioren",None,None,["te-oud-voor-een-hypotheek","aflossingsvrije-hypotheek-loopt-af","overwaardeconstructies","familiewoning"]),
 ("ondernemers","Ondernemers en zzp'ers: een woning financieren of overwaarde gebruiken","Ondernemers en zzp'ers: hypotheek en financiering","Als ondernemer of zzp'er geen standaard hypotheek? Bekijk de routes voor een eigen woning en voor het vrijmaken van geld voor je bedrijf.",[],[0,19,4,1,2,11],"Opties voor ondernemers",None,None,["hypotheek-zzp-of-tijdelijk-contract","hypotheek-met-bkr"]),
 ("familiewoning","Familiewoning: vergunningvrij wonen bij familie vanaf 2027","Familiewoning 2027: regels, voorwaarden en financiering","Vanaf 1 januari 2027 mag je onder voorwaarden vergunningvrij een familiewoning op je achtererf bouwen. Lees wie er mag wonen en welke regels gelden.",["Wat is een familiewoning"],[7,9,8,10],"Verwante woonvormen",None,None,["alternatieven-voor-een-hypotheek"]),
 ("starterslening","Starterslening: extra lenen als starter via je gemeente","Starterslening: voorwaarden, aanvragen en risico's","Met de Starterslening van SVn en je gemeente overbrug je het verschil tussen koopprijs en maximale hypotheek. Lees hoe het werkt en wie in aanmerking komt.",["Wat is een Starterslening?"],[5,18,2,11],"Andere opties voor starters",None,None,["hypotheek-afgewezen","alternatieven-voor-een-hypotheek"]),
 ("verzilverlening","Verzilverlening: je woning aanpassen met overwaarde, zonder maandlasten","Verzilverlening: voorwaarden, aanvragen en risico's","Met de Verzilverlening van SVn en je gemeente gebruik je overwaarde om je woning aan te passen of te verduurzamen, zonder maandlasten. Lees hoe het werkt.",["Wat is een Verzilverlening?"],[5,6,15,3],"Vergelijkbare opties",None,None,["blijverslening","overwaarde-opnemen","te-oud-voor-een-hypotheek","verduurzamen-zonder-hypotheek"]),
 ("blijverslening","Blijverslening: je woning aanpassen om langer thuis te wonen","Blijverslening: voorwaarden, aanvragen en risico's","Met de Blijverslening van SVn en je gemeente maak je je woning levensloopbestendig. Lees hoe de lening werkt, welke vormen er zijn en wie in aanmerking komt.",["Wat is een Blijverslening?"],[6,5,7,15],"Vergelijkbare opties",None,None,["verzilverlening","te-oud-voor-een-hypotheek","overwaarde-opnemen"]),
 ("overwaardeconstructies","Overwaardeconstructies: de opties, de valkuilen en box 3","Overwaardeconstructies: opties, valkuilen en box 3","Alle constructies om overwaarde op te nemen naast elkaar, met de valkuilen en een rekenvoorbeeld van de box 3-belasting over een woning van € 600.000.",["Welke overwaardeconstructies zijn er?"],[15,3,13,12,14],"De constructies uitgelicht",None,None,["overwaarde-opnemen","verzilverlening","te-oud-voor-een-hypotheek","aflossingsvrije-hypotheek-loopt-af"]),
 ("kosten","Wat kost advies via GeenHypotheek.nl?","Kosten van advies via GeenHypotheek.nl","Het eerste korte gesprek is gratis. De intake van je dossier kost € 695,-. Daarbovenop komen advies- en bemiddelingskosten. Lees hoe het werkt.",["Wat kost het?","Wie geeft het advies?"],[],None,"kosten","Zo zijn de kosten opgebouwd",["hypotheek-afgewezen","alternatieven-voor-een-hypotheek"]),
]
TITEL = {o[0]: o[2] for o in O}; TITEL.update({s[0]: s[1] for s in S})
KORT = {o[0]: o[4] for o in O}; KORT.update({s[0]: s[3] for s in S})
for i, o in enumerate(O): OPT[i]["u"] = o[0]

LOGO = '<svg width="40" height="40" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="15" fill="%s"/><path d="M11.5 23.5 24 12l12.5 11.5" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="m17.5 30.5 4.6 4.6 8.6-9.4" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="wm"><span><b>GeenHypotheek</b>.nl</span><small>Ontdek je opties &amp; mogelijkheden</small></span>'
footer = lokaal(re.search(r'<footer>.*?</footer>', src, flags=re.S).group(0)).replace('<span id="jaar"></span>', '2026')

def ld(obj): return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'
ORG = {"@type":"Organization","@id":BASE+"/#organisatie","name":"GeenHypotheek.nl","url":BASE+"/","logo":BASE+"/icon-512.png","description":"Informatieplatform over alternatieven voor een standaard hypotheek. Advies wordt uitsluitend gegeven door onafhankelijke Erkend Hypothecair Planners."}

def pagina(slug, title, desc, h1, intro, body, vragen, kruimel=True):
    url = "%s/%s/" % (BASE, slug)
    graph = [ORG,
      {"@type":"Article","@id":url+"#artikel","headline":h1,"description":desc,"inLanguage":"nl-NL","datePublished":PUBL_ISO,"dateModified":DATUM_ISO,"mainEntityOfPage":url,"image":BASE+"/og-geenhypotheek.jpg","author":{"@id":BASE+"/#organisatie"},"publisher":{"@id":BASE+"/#organisatie"}},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"}]+([{"@type":"ListItem","position":2,"name":"Onderwerpen","item":BASE+"/onderwerpen/"},{"@type":"ListItem","position":3,"name":h1,"item":url}] if kruimel else [{"@type":"ListItem","position":2,"name":h1,"item":url}])}]
    if vragen:
        graph.append({"@type":"FAQPage","@id":url+"#faq","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":tekst(a)}} for q, a in vragen]})
    kr = '<a href="/">Home</a> › ' + ('<a href="/onderwerpen/">Onderwerpen</a> › ' if kruimel else '') + '<span>%s</span>' % html.escape(h1)
    e = html.escape
    return f'''<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} | GeenHypotheek.nl</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-snippet:-1,max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="preload" href="/fonts/unbounded.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/encode-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/site.css">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#1b3a57">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="GeenHypotheek.nl">
<meta property="og:title" content="{e(h1)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/og-geenhypotheek.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
{ld({"@context":"https://schema.org","@graph":graph})}
</head>
<body class="sub">
<header><div class="wrap">
  <a class="logo" href="/" aria-label="GeenHypotheek.nl home">{LOGO % ("#1b3a57","#fff","#f5b841")}</a>
  <button id="menuBtn" aria-label="Menu" aria-expanded="false">☰</button>
  <nav id="nav">
    <a href="/#opties">Alle opties</a>
    <a href="/onderwerpen/">Onderwerpen</a>
    <a href="/kosten/">Kosten</a>
    <a href="/#faq">Veelgestelde vragen</a>
    <a href="/#over-ons">Over ons</a>
    <a class="btn btn-green" href="/#contact">Aanvraag doen</a>
  </nav>
</div></header>
<main>
<div class="kop"><div class="wrap smal">
  <nav class="kruimel" aria-label="Kruimelpad">{kr}</nav>
  <h1>{e(h1)}</h1>
  {intro}
</div></div>
<article class="wrap smal tekst">
{body}
  <p class="bijgewerkt">Laatst bijgewerkt: <time datetime="{DATUM_ISO}">{DATUM}</time> · Door de redactie van GeenHypotheek.nl</p>
  <div class="notice"><b>Goed om te weten.</b> Deze pagina geeft algemene informatie en is geen persoonlijk advies. GeenHypotheek.nl geeft zelf geen advies; dat doet uitsluitend een onafhankelijke Erkend Hypothecair Planner. Fiscale regels en voorwaarden van regelingen kunnen wijzigen; laat je situatie altijd persoonlijk beoordelen.</div>
  <div class="cta">
    <h2>Wil je weten wat er in jouw situatie kan?</h2>
    <p>Het eerste korte gesprek is gratis. Je hoort vooraf wat de kosten van een intake en advies zijn.</p>
    <a class="btn btn-green" href="/#contact">Aanvraag doen</a> <a class="btn btn-ghost" href="tel:+31852130371">Bel 085 213 03 71</a>
  </div>
</article>
</main>
{footer}
<script>
(function(){{var mb=document.getElementById("menuBtn"),nav=document.getElementById("nav");
mb.addEventListener("click",function(){{var o=nav.classList.toggle("open");mb.setAttribute("aria-expanded",o)}});
nav.addEventListener("click",function(){{nav.classList.remove("open");mb.setAttribute("aria-expanded",false)}})}})();
</script>
</body>
</html>
'''

def kaart(i):
    o = OPT[i]
    return '<a class="rel" href="/%s/"><b>%s</b><span>%s</span></a>' % (o["u"], html.escape(o["t"]), html.escape(o["d"]))
def links(slugs):
    return '<ul class="lijst">' + ''.join('<li><a href="/%s/">%s</a></li>' % (s, html.escape(TITEL[s])) for s in slugs) + '</ul>'
def vraagknop(slug):
    if slug not in VRAGEN: return ''
    return '  <div class="vraagbox"><div><h2>20 vragen om te stellen</h2><p>Een vragenlijst over %s om mee te nemen naar je adviseur of de aanbieder. Te lezen, te printen en te downloaden.</p></div><a class="btn btn-green" href="/%s/20-vragen/">Bekijk de vragenlijst</a></div>\n' % (html.escape(VRAGEN[slug][0]), slug)
def schrijf(slug, inhoud):
    os.makedirs(slug, exist_ok=True)
    open(os.path.join(slug, "index.html"), "w", encoding="utf-8").write(inhoud)

for i, (slug, naam, h1, title, desc, fq) in enumerate(O):
    o = OPT[i]
    intro = '<p class="lead">%s</p>' % html.escape(o["d"])
    body = '  <div class="kort"><h2>In het kort</h2><ul><li><b>Wat is het?</b> %s</li><li><b>Let op:</b> %s</li><li><b>Past bij:</b> %s</li></ul></div>\n' % (html.escape(o["d"]), html.escape(o["w"]), ", ".join(LABEL[t].lower() for t in o["tags"]))
    vragen = []
    for p in fq:
        q, a = faq(p); vragen.append((q, a))
        body += '  <h2>%s</h2>\n  <p>%s</p>\n' % (html.escape(q), lokaal(a))
    for kop, tx in EXTRA.get(slug, []):
        kop = {"Hoe werkt het?": "Hoe werkt %s?" % naam, "Waar moet je op letten?": "Waar moet je op letten bij %s?" % naam}.get(kop, kop)
        vragen.append((kop, tx))
        body += '  <h2>%s</h2>\n  %s\n' % (html.escape(kop), tx)
    assert vragen, slug
    body += vraagknop(slug)
    rel = (["familiewoning"] if slug in ("mantelzorgwoning", "kangoeroewoning", "woning-splitsen", "samen-kopen") else []) + (["starterslening"] if slug in ("svn-lening", "koopregelingen") else []) + (["verzilverlening"] if slug in ("svn-lening", "woning-levensloopbestendig-maken", "opeethypotheek") else []) + (["blijverslening"] if slug in ("svn-lening", "woning-levensloopbestendig-maken", "mantelzorgwoning") else []) + (["overwaardeconstructies"] if slug in ("opeethypotheek", "deelverkoop", "verkoop-en-terughuur", "omgekeerde-familiehypotheek", "erfpacht") else []) + [TAGPAGINA[t] for t in o["tags"] if t in TAGPAGINA] + ["alternatieven-voor-een-hypotheek"]
    body += '  <h2>Verwante onderwerpen</h2>\n  %s\n' % links(rel)
    schrijf(slug, pagina(slug, title, desc, h1, intro, body, vragen))

for slug, h1, title, desc, fq, opts, optkop, sec, seckop, rel in S:
    vragen = [faq(p) for p in fq]
    intro = '<p class="lead">%s</p>' % html.escape(desc)
    body = ''
    for q, a in vragen:
        body += '  <h2>%s</h2>\n  <p>%s</p>\n' % (html.escape(q), lokaal(a))
    for kop, tx in EXTRA.get(slug, []):
        vragen.append((kop, tx))
        body += '  <h2>%s</h2>\n  %s\n' % (html.escape(kop), tx)
    if sec:
        body += '  <h2>%s</h2>\n  <div class="blok">\n%s\n  </div>\n' % (html.escape(seckop), lokaal(sectie(sec)).replace('<h3>Goed om te weten</h3>', '<h3>Goed om te weten over de kosten</h3>'))
    body += vraagknop(slug)
    if slug == "overwaarde-opnemen":
        body += '  <p><a class="btn btn-ghost" href="/#overwaarde">Bereken je overwaarde</a></p>\n'
    if opts:
        body += '  <h2>%s</h2>\n  <div class="rels">%s</div>\n' % (html.escape(optkop), ''.join(kaart(i) for i in opts))
    body += '  <h2>Verwante onderwerpen</h2>\n  %s\n' % links(rel)
    schrijf(slug, pagina(slug, title, desc, h1, intro, body, vragen))

# oud adres verwijst door naar de nieuwe pagina
OUD = {"overwaarde-opnemen-zonder-maandlasten": "opeethypotheek"}
for oud, nieuw in OUD.items():
    schrijf(oud, '<!DOCTYPE html>\n<html lang="nl"><head><meta charset="utf-8"><title>%s | GeenHypotheek.nl</title><link rel="canonical" href="%s/%s/"><meta name="robots" content="noindex,follow"><meta http-equiv="refresh" content="0; url=/%s/"></head><body><p>Deze pagina is verhuisd naar <a href="/%s/">%s</a>.</p></body></html>\n' % (html.escape(TITEL[nieuw]), BASE, nieuw, nieuw, nieuw, html.escape(TITEL[nieuw])))

# overzichtspagina
body = '  <h2>Financieringsopties</h2>\n  <div class="rels">%s</div>\n  <h2>Situaties en vragen</h2>\n  <div class="rels">%s</div>\n' % (
    ''.join(kaart(i) for i in range(20)),
    ''.join('<a class="rel" href="/%s/"><b>%s</b><span>%s</span></a>' % (s[0], html.escape(s[1]), html.escape(s[3])) for s in S))
schrijf("onderwerpen", pagina("onderwerpen", "Alle onderwerpen over alternatief financieren", "Overzicht van alle onderwerpen op GeenHypotheek.nl: %d financieringsopties en %d situaties, van hypotheek afgewezen tot overwaarde opnemen." % (len(O), len(S)), "Alle onderwerpen", '<p class="lead">Alle financieringsopties en situaties op een rij. Elke pagina legt uit hoe het werkt, voor wie het kan passen en waar je op moet letten.</p>', body, [], kruimel=False))

# ---------- vragenlijsten ----------
ALG = ["Is %s de beste oplossing voor mijn doel, of is er een eenvoudiger of goedkoper alternatief?",
       "Wat zijn de totale kosten over de hele looptijd, inclusief advies, notaris en taxatie?",
       "Wat betekent het voor mijn belasting (box 1 en box 3), mijn toeslagen en een eventuele eigen bijdrage voor zorg?",
       "Wat gebeurt er bij overlijden, scheiding, werkloosheid of arbeidsongeschiktheid?",
       "Kan ik later terug of eerder stoppen, en wat kost dat?",
       "Staat de aanbieder of adviseur onder toezicht van de AFM, en welke vergunning heeft hij?",
       "Staan alle afspraken op papier, en heb ik genoeg bedenktijd gehad voordat ik teken?"]
VCSS = """@font-face{font-family:"Unbounded";src:url(/fonts/unbounded.woff2) format("woff2");font-weight:200 900;font-display:swap}
@font-face{font-family:"Encode Sans";src:url(/fonts/encode-sans.woff2) format("woff2");font-weight:100 900;font-stretch:75% 125%;font-display:swap}
*{box-sizing:border-box}
body{margin:0;font-family:"Encode Sans","Segoe UI",system-ui,-apple-system,Arial,sans-serif;color:#1b3a57;background:#eef2f5;line-height:1.5;font-size:17px;-webkit-font-smoothing:antialiased}
a{color:#1b3a57;text-underline-offset:3px}
.balk{background:#fff;border-bottom:1px solid #d5dee6;position:sticky;top:0;z-index:2}
.balk div{max-width:900px;margin:0 auto;padding:12px 24px;display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.balk span{margin-right:auto;font-weight:600}
.btn{display:inline-block;border-radius:999px;padding:10px 20px;background:#1b3a57;color:#fff;text-decoration:none;font-weight:500;border:1.5px solid #1b3a57;font:inherit;cursor:pointer;white-space:nowrap}
.btn.licht{background:#fff;color:#1b3a57}
.vel{max-width:900px;margin:28px auto;background:#fff;border-radius:28px;padding:48px 56px;box-shadow:0 8px 30px rgba(27,58,87,.08)}
.logo{display:flex;align-items:center;gap:12px;font-size:1.4rem;font-weight:300;line-height:1.1}
.logo b{font-weight:700}.logo small{display:block;font-size:.72rem;font-weight:500;margin-top:3px}
h1{font-family:"Unbounded","Arial Black",sans-serif;font-weight:800;font-size:clamp(1.5rem,3.6vw,2.2rem);line-height:1.12;margin:32px 0 12px;hyphens:auto;overflow-wrap:break-word}
.intro{margin:0 0 22px;max-width:700px}
.velden{display:grid;grid-template-columns:1fr 1fr;gap:10px 28px;margin:0 0 8px;font-size:.95rem}
.velden div{border-bottom:1px solid #9fb2c3;padding:14px 0 4px;color:#4d6377}
h2{font-stretch:85%;font-weight:700;font-size:1.3rem;margin:30px 0 4px;padding-bottom:8px;border-bottom:3px solid #f5b841;break-after:avoid}
ol{list-style:none;margin:0;padding:0}
li{display:grid;grid-template-columns:34px 1fr;gap:0 10px;padding:14px 0 12px;border-bottom:1px solid #d5dee6;break-inside:avoid}
li b{font-family:"Unbounded","Arial Black",sans-serif;font-size:.8rem;width:30px;height:30px;border-radius:50%;background:#f5b841;display:flex;align-items:center;justify-content:center}
li p{margin:3px 0 0;font-weight:600}
li i{grid-column:2;display:block;height:26px;border-bottom:1px dotted #9fb2c3}
.voet{margin-top:28px;font-size:.88rem;color:#4d6377}
.voet b{color:#1b3a57}
@media (max-width:640px){.vel{margin:0;border-radius:0;padding:28px 20px}.velden{grid-template-columns:1fr}.balk span{display:none}}
@media print{@page{margin:16mm}body{background:#fff;font-size:11.5pt}.balk{display:none}.vel{margin:0;padding:0;box-shadow:none;border-radius:0;max-width:none}li b{-webkit-print-color-adjust:exact;print-color-adjust:exact}h2{-webkit-print-color-adjust:exact;print-color-adjust:exact}a{text-decoration:none}}
"""
def vragenpagina(slug):
    naam, eigen = VRAGEN[slug]
    assert len(eigen) == 13, slug
    groepen = [("Past het bij mij?", [ALG[0] % naam] + eigen[0:4]),
               ("Kosten en belasting", eigen[4:7] + ALG[1:3]),
               ("Voorwaarden en risico's", eigen[7:12]),
               ("Later en zekerheid", [eigen[12]] + ALG[3:7])]
    assert sum(len(g[1]) for g in groepen) == 20
    e = html.escape
    h1 = "20 vragen over " + naam
    desc = "De 20 vragen die je stelt voordat je kiest voor %s. Lees, print of download de vragenlijst." % naam
    if len(desc) > 158: desc = "20 vragen over %s. Lees, print of download de vragenlijst." % naam
    tt = h1[0].upper() + h1[1:]
    tt = tt + " | GeenHypotheek.nl" if len(tt) <= 56 else tt
    url = "%s/%s/20-vragen/" % (BASE, slug)
    n = 0; lijst = ''
    for kop, vr in groepen:
        lijst += '<h2>%s</h2>\n<ol>\n' % e(kop)
        for v in vr:
            n += 1
            lijst += '<li><b>%d</b><p>%s</p><i></i></li>\n' % (n, e(v))
        lijst += '</ol>\n'
    graph = [ORG, {"@type":"Article","headline":h1,"description":desc,"inLanguage":"nl-NL","datePublished":PUBL_ISO,"dateModified":DATUM_ISO,"mainEntityOfPage":url,"author":{"@id":BASE+"/#organisatie"},"publisher":{"@id":BASE+"/#organisatie"}},
      {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},{"@type":"ListItem","position":2,"name":TITEL[slug],"item":"%s/%s/" % (BASE, slug)},{"@type":"ListItem","position":3,"name":h1,"item":url}]},
      {"@type":"ItemList","name":h1,"numberOfItems":20,"itemListElement":[{"@type":"ListItem","position":i+1,"name":v} for i, v in enumerate([v for g in groepen for v in g[1]])]}]
    return h1, desc, f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(tt)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-snippet:-1">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta name="theme-color" content="#1b3a57">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="GeenHypotheek.nl">
<meta property="og:title" content="{e(h1[0].upper()+h1[1:])}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/og-geenhypotheek.jpg">
{ld({"@context":"https://schema.org","@graph":graph})}
<style>
{VCSS}</style>
</head>
<body>
<div class="balk"><div>
  <span>Vragenlijst</span>
  <a class="btn licht" href="/{slug}/">Terug naar de uitleg</a>
  <a class="btn licht" href="index.html" download="20-vragen-{slug}.html">Download</a>
  <button class="btn" type="button" onclick="window.print()">Print of bewaar als PDF</button>
</div></div>
<main class="vel">
  <div class="logo"><svg width="44" height="44" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="15" fill="#1b3a57"/><path d="M11.5 23.5 24 12l12.5 11.5" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="m17.5 30.5 4.6 4.6 8.6-9.4" fill="none" stroke="#f5b841" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg><span><b>GeenHypotheek</b>.nl<small>Ontdek je opties &amp; mogelijkheden</small></span></div>
  <h1>{e(h1)}</h1>
  <p class="intro">Stel deze vragen aan je adviseur of aan de aanbieder voordat je een beslissing neemt, en noteer de antwoorden. Krijg je op een vraag geen duidelijk antwoord, dan is dat een reden om door te vragen of bedenktijd te nemen.</p>
  <div class="velden"><div>Datum gesprek:</div><div>Adviseur of aanbieder:</div></div>
{lijst}  <p class="voet"><b>Goed om te weten.</b> Deze vragenlijst is algemene informatie en geen persoonlijk advies. GeenHypotheek.nl geeft zelf geen advies; dat doet uitsluitend een onafhankelijke Erkend Hypothecair Planner. Meer uitleg: <a href="{BASE}/{slug}/">geenhypotheek.nl/{slug}/</a>. Vragen? Bel 085 213 03 71 of mail info@n-fa.nl. Versie {DATUM}.</p>
</main>
</body>
</html>
"""
VLIJST = []
for slug in VRAGEN:
    assert slug in TITEL, slug
    h1, desc, inhoud = vragenpagina(slug)
    schrijf(os.path.join(slug, "20-vragen"), inhoud)
    VLIJST.append((slug, h1[0].upper() + h1[1:]))
body = '  <div class="rels">%s</div>\n' % ''.join('<a class="rel" href="/%s/20-vragen/"><b>%s</b><span>Lees, print of download de vragenlijst.</span></a>' % (s_, html.escape(h)) for s_, h in VLIJST)
schrijf("vragenlijsten", pagina("vragenlijsten", "Vragenlijsten: 20 vragen per oplossing", "Voor elke oplossing een vragenlijst met de 20 vragen die je stelt voordat je kiest. Lees, print of download ze en neem ze mee naar je adviseur.", "Vragenlijsten: 20 vragen per oplossing", '<p class="lead">Voor elke oplossing staan hier de 20 vragen die je stelt voordat je kiest. Je kunt elke lijst lezen, printen, als PDF bewaren en downloaden.</p>', body, [], kruimel=False))

# ---------- keuzehulp ----------
KH = {o[0]: (OPT[i]["t"], OPT[i]["d"]) for i, o in enumerate(O)}
KH.update({x[0]: (x[1], x[3]) for x in S})
_V = [("wie","Wat past het best bij jou?",0,[("starter","Ik koop voor het eerst"),("doorstromer","Ik heb een koopwoning en wil verhuizen"),("senior","Ik ben 60 jaar of ouder"),("ondernemer","Ik ben ondernemer of zzp'er"),("anders","Geen van deze")]),
 ("doel","Wat wil je bereiken?",0,[("kopen","Een woning kopen"),("overwaarde","Overwaarde opnemen"),("blijven","In mijn huis kunnen blijven"),("aanpassen","Mijn woning verbouwen of aanpassen"),("familie","Bij of met familie wonen")]),
 ("knel","Waar loop je op vast? Je kunt meer antwoorden kiezen.",1,[("inkomen","Mijn inkomen is te laag"),("flex","Mijn inkomen is niet standaard"),("bkr","Een BKR-registratie"),("leeftijd","Mijn leeftijd of pensioen"),("geld","Te weinig eigen geld"),("scheiding","Een scheiding"),("aflos","Mijn aflossingsvrije hypotheek loopt af"),("achter","Een betalingsachterstand"),("rest","Een restschuld"),("weetniet","Dat weet ik niet")]),
 ("ow","Heb je een koopwoning met overwaarde?",0,[("ja","Ja"),("nee","Nee, of ik huur"),("weetniet","Dat weet ik niet")]),
 ("fam","Kan familie je helpen?",0,[("geld","Ja, met geld"),("samen","Ja, door mee te tekenen of samen te wonen"),("nee","Nee")])]
kh_form = ''.join('  <fieldset><legend>%d. %s</legend>%s</fieldset>\n' % (n + 1, html.escape(v[1]), ''.join('<label class="pil"><input type="%s" name="%s" value="%s"><span>%s</span></label>' % ("checkbox" if v[2] else "radio", v[0], a, html.escape(t)) for a, t in v[3])) for n, v in enumerate(_V))
kh_js = """
var D=__D__;
var W={wie:{starter:{starterslening:3,koopregelingen:2,familiehypotheek:2,'borg-staan-en-mee-tekenen':2,'samen-kopen':2,huurkoop:1},doorstromer:{overbruggingsfinanciering:3,'specialistische-geldverstrekker':1,familiehypotheek:1},senior:{opeethypotheek:2,deelverkoop:2,'verkoop-en-terughuur':1,'omgekeerde-familiehypotheek':2,verzilverlening:1,blijverslening:1},ondernemer:{'specialistische-geldverstrekker':3,'zakelijke-financiering-woning-onderpand':1}},
doel:{kopen:{'specialistische-geldverstrekker':2,familiehypotheek:2,'borg-staan-en-mee-tekenen':1,'samen-kopen':1,starterslening:1,koopregelingen:1,huurkoop:1,erfpacht:1},overwaarde:{opeethypotheek:3,deelverkoop:2,'verkoop-en-terughuur':1,'omgekeerde-familiehypotheek':2,verzilverlening:2,erfpacht:1},blijven:{deelverkoop:2,'verkoop-en-terughuur':2,'omgekeerde-familiehypotheek':2,familiehypotheek:2,'borg-staan-en-mee-tekenen':1,'specialistische-geldverstrekker':1},aanpassen:{blijverslening:3,verzilverlening:3,'woning-levensloopbestendig-maken':2,'omgekeerde-familiehypotheek':1},familie:{familiewoning:3,kangoeroewoning:3,mantelzorgwoning:2,'woning-splitsen':2,'samen-kopen':1}},
knel:{inkomen:{'borg-staan-en-mee-tekenen':2,familiehypotheek:2,'samen-kopen':2,starterslening:1,koopregelingen:1},flex:{'specialistische-geldverstrekker':3,'borg-staan-en-mee-tekenen':1},bkr:{'specialistische-geldverstrekker':2,familiehypotheek:2},leeftijd:{opeethypotheek:1,deelverkoop:1,'omgekeerde-familiehypotheek':1},geld:{familiehypotheek:2,starterslening:2,koopregelingen:2,erfpacht:1},scheiding:{familiehypotheek:1,'borg-staan-en-mee-tekenen':1,'specialistische-geldverstrekker':1},aflos:{opeethypotheek:2,deelverkoop:1,'omgekeerde-familiehypotheek':1}},
ow:{ja:{opeethypotheek:1,deelverkoop:1,overbruggingsfinanciering:1}},
fam:{geld:{familiehypotheek:3,'omgekeerde-familiehypotheek':2},samen:{'borg-staan-en-mee-tekenen':2,'samen-kopen':2,kangoeroewoning:2,familiewoning:2}}};
var UIT={ow:{nee:['opeethypotheek','deelverkoop','verkoop-en-terughuur','verzilverlening','omgekeerde-familiehypotheek','overbruggingsfinanciering']},fam:{nee:['familiehypotheek','omgekeerde-familiehypotheek','borg-staan-en-mee-tekenen','samen-kopen','kangoeroewoning','familiewoning','mantelzorgwoning']}};
var SIT={wie:{starter:'starters',doorstromer:'doorstromers',senior:'senioren',ondernemer:'ondernemers'},knel:{flex:'hypotheek-zzp-of-tijdelijk-contract',bkr:'hypotheek-met-bkr',leeftijd:'te-oud-voor-een-hypotheek',scheiding:'scheiden-en-hypotheek',aflos:'aflossingsvrije-hypotheek-loopt-af',achter:'betalingsachterstand-hypotheek',rest:'restschuld',inkomen:'hypotheek-afgewezen',weetniet:'hypotheek-afgewezen'},doel:{overwaarde:'overwaardeconstructies'}};
function esc(t){var d=document.createElement('div');d.textContent=t;return d.innerHTML}
function kaart(s){return '<a class="rel" href="/'+s+'/"><b>'+esc(D[s][0])+'</b><span>'+esc(D[s][1])+'</span></a>'}
document.getElementById('kh').addEventListener('submit',function(ev){ev.preventDefault();
 var f=new FormData(this),P={},weg={},sit=[],n=0,k,a,m,i,x;
 ['wie','doel','knel','ow','fam'].forEach(function(k){f.getAll(k).forEach(function(a){n++;m=(W[k]||{})[a]||{};for(x in m)P[x]=(P[x]||0)+m[x];((UIT[k]||{})[a]||[]).forEach(function(s){weg[s]=1});x=(SIT[k]||{})[a];if(x&&sit.indexOf(x)<0)sit.push(x)})});
 var u=document.getElementById('khuit');
 if(!n){u.innerHTML='<p class="notice">Kies eerst bij een of meer vragen een antwoord.</p>';u.hidden=false;return}
 if(f.get('wie')!=='starter')weg.starterslening=1;
 var top=Object.keys(P).filter(function(s){return !weg[s]&&P[s]>1}).sort(function(a,b){return P[b]-P[a]}).slice(0,4);
 var h='<h2>Richtingen om te verkennen</h2>';
 if(f.getAll('knel').indexOf('achter')>=0)h+='<p class="notice"><b>Eerst dit.</b> Neem bij een betalingsachterstand eerst contact op met je geldverstrekker en met de schuldhulpverlening van je gemeente, voordat je een nieuwe financiering zoekt.</p>';
 h+=top.length?'<p>Op basis van je antwoorden zijn dit de onderwerpen die het vaakst bij zo’n situatie passen. Het is een algemene wegwijzer en geen advies: of een oplossing voor jou beschikbaar en verstandig is, beoordeelt een adviseur.</p><div class="rels">'+top.map(kaart).join('')+'</div>':'<p>Bij deze combinatie van antwoorden is er geen duidelijke richting aan te wijzen. Bekijk <a href="/onderwerpen/">alle onderwerpen</a> of bespreek je situatie in een gratis eerste gesprek.</p>';
 if(sit.length)h+='<h2>Lees ook over jouw situatie</h2><div class="rels">'+sit.map(kaart).join('')+'</div>';
 u.innerHTML=h;u.hidden=false;u.scrollIntoView({behavior:'smooth',block:'start'})});
document.getElementById('kh').addEventListener('reset',function(){var u=document.getElementById('khuit');u.hidden=true;u.innerHTML=''});
""".replace('__D__', json.dumps(KH, ensure_ascii=False))
kh_body = '  <form id="kh" class="kh">\n' + kh_form + '  <p><button class="btn btn-green" type="submit">Toon mijn richtingen</button> <button class="btn btn-ghost" type="reset">Opnieuw</button></p>\n  </form>\n  <noscript><p class="notice">De keuzehulp werkt met JavaScript. Bekijk anders <a href="/onderwerpen/">alle onderwerpen</a>.</p></noscript>\n  <div id="khuit" aria-live="polite" hidden></div>\n  <p class="notice"><b>Goed om te weten.</b> De keuzehulp slaat niets op en verstuurt geen gegevens; je antwoorden blijven in je eigen browser. De uitkomst is een algemene wegwijzer en geen persoonlijk advies. GeenHypotheek.nl geeft zelf geen advies.</p>\n  <script>' + kh_js + '</script>\n'
schrijf("keuzehulp", pagina("keuzehulp", "Keuzehulp: welke alternatieven passen bij jouw situatie?", "Beantwoord vijf korte vragen en zie welke alternatieven voor een standaard hypotheek het vaakst bij jouw situatie passen. Zonder gegevens achter te laten.", "Keuzehulp: wat past bij jouw situatie?", '<p class="lead">Vijf korte vragen. Daarna zie je welke onderwerpen bij jouw situatie passen en waar je verder kunt lezen. Je hoeft geen gegevens achter te laten.</p>', kh_body, [], kruimel=False))

# ---------- site.css ----------
css_sub = css.replace('url(fonts/', 'url(/fonts/') + '''
/* onderwerppagina's */
.wrap.smal{max-width:900px}
.sub .kop{background:linear-gradient(100deg,var(--lav) 0%,#e8f0f6 38%,var(--yel) 100%);border-radius:0 0 64px 64px;padding:44px 0 56px}
.sub .kop h1{font-size:clamp(1.45rem,4.2vw,3rem);line-height:1.1;margin:.35em 0 .4em;hyphens:auto;overflow-wrap:break-word}
.sub .kop .lead{margin:0;max-width:none}
.kruimel{font-size:.92rem}.kruimel a{color:var(--ink)}.kruimel span{color:var(--muted)}
.tekst{padding-top:40px;padding-bottom:80px}
.tekst h2{font-family:var(--sans);font-stretch:85%;font-weight:700;font-size:1.6rem;line-height:1.2;margin:1.9em 0 .5em;letter-spacing:0}
.tekst>p,.tekst>ul{margin:0 0 1em}.tekst li{margin:.35em 0}
.tekst a{color:var(--ink);text-underline-offset:3px}
.tekst .tbl{margin:0 0 1em}.tekst .tbl td:first-child a{font-weight:700}
.kort{border:1px solid var(--line);border-left:6px solid var(--accent);border-radius:24px;padding:22px 26px;background:#fff}
.kort h2{margin:0 0 .4em;font-size:1.25rem}.kort ul{margin:0;padding-left:1.1em}
.rels{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}
.rel{display:block;border:1px solid var(--line);border-radius:24px;padding:18px 22px;text-decoration:none;background:#fff}
.rel:hover{border-color:var(--ink)}.rel b{display:block;font-stretch:85%;font-size:1.15rem;margin-bottom:4px}.rel span{color:var(--muted);font-size:.95rem;display:block}
.lijst{padding-left:1.1em}
.blok{margin-top:1em}
.vraagbox{display:flex;align-items:center;justify-content:space-between;gap:20px;flex-wrap:wrap;margin-top:36px;border:1px solid var(--line);border-left:6px solid var(--accent);border-radius:24px;padding:22px 26px;background:#fff}
.vraagbox h2{margin:0 0 .2em;font-size:1.3rem}.vraagbox p{margin:0;max-width:520px}.tekst .vraagbox a.btn-green{color:#fff}
.bijgewerkt{color:var(--muted);font-size:.92rem;margin-top:2.4em}
.tekst .notice{margin:1em 0 0}
.cta{margin-top:36px;border-radius:32px;padding:32px;background:linear-gradient(120deg,var(--blauw),var(--lav))}
.cta h2{margin:0 0 .3em}.cta p{margin:0 0 1em}.cta .btn{margin:0 8px 8px 0}.tekst .cta a.btn-green{color:#fff}
.kh fieldset{border:1px solid var(--line);border-radius:24px;padding:18px 22px 20px;margin:0 0 16px;background:#fff;min-width:0}
.kh legend{font-weight:700;font-stretch:85%;font-size:1.2rem;padding:0 8px}
.pil{display:inline-flex;margin:8px 8px 0 0;cursor:pointer}.pil input{position:absolute;opacity:0;width:1px;height:1px}
.pil span{border:1px solid var(--line);border-radius:999px;padding:10px 18px;background:#fff;font-weight:600}
.pil input:checked+span{background:var(--ink);border-color:var(--ink);color:#fff}.pil input:focus-visible+span{outline:3px solid var(--accent);outline-offset:2px}.pil:hover span{border-color:var(--ink)}
#khuit{margin:8px 0 28px;scroll-margin-top:90px}#khuit h2:first-child{margin-top:.6em}
@media (max-width:640px){.sub .kop{border-radius:0 0 44px 44px;padding:28px 0 40px}.rels{grid-template-columns:1fr}.cta{padding:24px}}
'''
open("site.css", "w", encoding="utf-8").write(css_sub)

# ---------- sitemap, llms.txt ----------
alle = ["keuzehulp", "onderwerpen", "vragenlijsten"] + [s[0] for s in S] + [o[0] for o in O] + [v[0] + "/20-vragen" for v in VLIJST]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += '  <url><loc>%s/</loc><lastmod>%s</lastmod></url>\n' % (BASE, DATUM_ISO)
sm += ''.join('  <url><loc>%s/%s/</loc><lastmod>%s</lastmod></url>\n' % (BASE, s, DATUM_ISO) for s in alle)
sm += '  <url><loc>%s/privacy.html</loc><lastmod>%s</lastmod></url>\n</urlset>\n' % (BASE, DATUM_ISO)
open("sitemap.xml", "w", encoding="utf-8").write(sm)
ll = '# GeenHypotheek.nl\n\n> Nederlands informatieplatform over alternatieven voor een standaard hypotheek: toch een woning financieren of overwaarde opnemen als een reguliere hypotheek niet lukt. Het platform geeft zelf geen advies en heeft geen AFM-vergunning; advies wordt uitsluitend gegeven door onafhankelijke Erkend Hypothecair Planners (EHP), aangesloten bij de NVHP.\n\n'
ll += 'Kosten: het eerste korte gesprek is gratis. De intake van een dossier kost € 695,- (geen btw) en is altijd verschuldigd, ook als er geen passende oplossing is. Daarbovenop komen advies- en bemiddelingskosten, die vooraf worden opgegeven.\n\nContact: Nobel financieel advies (Addy Nobel), 085 213 03 71, info@n-fa.nl.\n\nDe informatie is algemeen van aard en geen persoonlijk advies.\n\n'
ll += '## Situaties en vragen\n\n' + ''.join('- [%s](%s/%s/): %s\n' % (s[1], BASE, s[0], s[3]) for s in S)
ll += '\n## Financieringsopties\n\n' + ''.join('- [%s](%s/%s/): %s Let op: %s\n' % (OPT[i]["t"], BASE, o[0], OPT[i]["d"], OPT[i]["w"]) for i, o in enumerate(O))
ll += '\n## Vragenlijsten (20 vragen per oplossing)\n\n' + ''.join('- [%s](%s/%s/20-vragen/)\n' % (h, BASE, s_) for s_, h in VLIJST)
ll += '\n## Overig\n\n- [Keuzehulp](%s/keuzehulp/)\n- [Alle onderwerpen](%s/onderwerpen/)\n- [Homepage met alle veelgestelde vragen](%s/)\n- [Privacyverklaring](%s/privacy.html)\n' % (BASE, BASE, BASE, BASE)
open("llms.txt", "w", encoding="utf-8").write(ll)
open("robots.txt", "w").write("User-agent: *\nAllow: /\nDisallow: /tools/\n\nSitemap: %s/sitemap.xml\n" % BASE)

# ---------- index.html bijwerken ----------
s = src
# slugs in de optielijst
def met_u(m):
    j = json.loads(re.sub(r'(\{|,)(u|t|d|tags|w):', r'\1"\2":', m.group(1)))
    i = [x["t"] for x in OPT].index(j["t"])
    return '   {u:"%s",%s' % (O[i][0], re.sub(r'^\{(?:u:"[^"]*",)?', '', m.group(1))) + m.group(2)
s = re.sub(r'^   (\{(?:u:"[^"]*",)?t:".*\})(,?)$', met_u, s, flags=re.M)
# vooraf ingevulde optielijst (voor zoekmachines die geen script uitvoeren)
def art(o):
    e = html.escape
    return '<article class="opt"><h3><a href="/%s/">%s</a></h3><p>%s</p><div class="tags">%s</div><div class="warn"><b>Let op:</b> %s</div><div class="optl"><a href="/%s/">Lees meer →</a><a href="#contact" data-optie="%s">Bespreek deze optie →</a></div></article>' % (
        o["u"], e(o["t"]), e(o["d"]), ''.join('<span class="tag">%s</span>' % LABEL[t] for t in o["tags"]), e(o["w"]), o["u"], e(o["t"]))
s, n = re.subn(r'<!--opties-->.*?<!--/opties-->', lambda m: '<!--opties-->' + ''.join(art(o) for o in OPT) + '<!--/opties-->', s, flags=re.S); assert n == 1
# lees-meer-links bij de veelgestelde vragen
MEER = {}
for o in O:
    for p in o[5]: MEER.setdefault(p, o[0])
for x in S:
    for p in x[4]: MEER.setdefault(p, x[0])
MEER.pop("Wie geeft het advies?", None)
def faqlink(m):
    q, a = html.unescape(m.group(2)), strip_meer(m.group(3))
    for p, slug in MEER.items():
        if q.startswith(p):
            a += ' <a class="meer" href="/%s/">Lees meer →</a>' % slug
            break
    return '%s<summary>%s</summary><p>%s</p></details>' % (m.group(1), m.group(2), a)
s = re.sub(r'(<details(?: open)?>)<summary>(.*?)</summary><p>(.*?)</p></details>', faqlink, s)
# gestructureerde gegevens
graph = [ORG, {"@type":"WebSite","@id":BASE+"/#website","url":BASE+"/","name":"GeenHypotheek.nl","inLanguage":"nl-NL","publisher":{"@id":BASE+"/#organisatie"}},
  {"@type":"FAQPage","@id":BASE+"/#faq","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":tekst(a)}} for q, a in FAQ]},
  {"@type":"ItemList","@id":BASE+"/#opties","name":"Alternatieven voor een standaard hypotheek","itemListElement":[{"@type":"ListItem","position":i+1,"name":o["t"],"url":"%s/%s/" % (BASE, o["u"])} for i, o in enumerate(OPT)]}]
s, n = re.subn(r'<!--ld-->.*?<!--/ld-->', lambda m: '<!--ld-->' + ld({"@context":"https://schema.org","@graph":graph}) + '<!--/ld-->', s, flags=re.S); assert n == 1
open("index.html", "w", encoding="utf-8").write(s)
print("pagina's:", len(alle), "| opties:", len(OPT), "| vragen:", len(FAQ))
