#!/usr/bin/env python3
"""Maakt de losse onderwerppagina's, sitemap.xml, llms.txt en site.css op basis van index.html.
Gebruik: python3 tools/bouw-paginas.py   (vanuit de hoofdmap van de site)"""
import re, json, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from teksten import EXTRA

BASE = "https://geenhypotheek.nl"
DATUM, DATUM_ISO = "24 december 2026", "2026-12-24"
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
assert len(FAQ) == 39, len(FAQ)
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
 ("mantelzorgwoning","een mantelzorgwoning","Mantelzorgwoning: dicht bij elkaar wonen zonder tweede huis","Mantelzorgwoning: regels, kosten en financiering","Een mantelzorgwoning is een zelfstandige woonunit bij de woning van je kind of ouder. Lees wat de regels zijn en hoe je hem financiert.",["Is een mantelzorgwoning een alternatief?"]),
 ("woning-splitsen","woningsplitsing","Woning splitsen om samen te blijven wonen","Woning splitsen: regels, kosten en financiering","Je woning splitsen in twee woningen, voor familie of vrienden of om overwaarde vrij te maken. Lees wat er nodig is van gemeente, notaris en geldverstrekker.",["Kan ik mijn woning splitsen"]),
 ("kangoeroewoning","een kangoeroewoning","Kangoeroewoning en kangoeroehypotheek","Kangoeroewoning en kangoeroehypotheek: uitleg","Twee huishoudens in één woning met een gezamenlijke hypotheek. Lees wat een kangoeroewoning en kangoeroehypotheek zijn en waar je op moet letten.",["Wat zijn een kangoeroewoning"]),
 ("samen-kopen","samen kopen","Samen een huis kopen met vrienden of familie","Samen een huis kopen met vrienden of familie","Je hoeft geen partners te zijn om samen een huis te kopen. Lees hoe de hypotheek werkt, wie aansprakelijk is en wat je bij de notaris vastlegt.",["Kan ik samen met vrienden of familie"]),
 ("borg-staan-en-mee-tekenen","borg staan of mee-tekenen","Borg staan of mee-tekenen voor een hypotheek","Borg staan of mee-tekenen voor een hypotheek","Kan een ouder borg staan of mee-tekenen voor jouw hypotheek? Lees het verschil, de gevolgen voor de garantsteller en waar je op moet letten.",["Kan iemand borg staan","Hoe werkt mee-tekenen"]),
 ("verkoop-en-terughuur","verkoop en terughuur","Verkoop en terughuur: je huis verkopen en blijven wonen","Verkoop en terughuur: huis verkopen en blijven wonen","Bij verkoop en terughuur verkoop je je woning aan een investeerder en huur je hem terug. Lees wat het oplevert, wat je rechten zijn en welke risico's er zijn.",["Wat is verkoop en terughuur?"]),
 ("deelverkoop","deelverkoop","Deelverkoop: een deel van je woning verkopen en blijven wonen","Deelverkoop van je woning: uitleg, kosten en risico's","Met deelverkoop verkoop je een deel van je woning aan een investeerder en blijf je er wonen. Lees hoe het werkt, wat het kost en hoe de afrekening gaat.",["Wat is deelverkoop?"]),
 ("erfpacht","verkoop van de grond met erfpacht","Grond verkopen en terug in erfpacht","Grond verkopen en terug in erfpacht: zo werkt het","Je verkoopt de grond onder je woning en krijgt die in erfpacht terug. Lees hoe het werkt, wat de canon is en wat het betekent voor je hypotheek.",[]),
 ("opeethypotheek","een opeethypotheek","Opeethypotheek: overwaarde opnemen zonder maandlasten","Opeethypotheek: hoe werkt het en wat zijn de risico's?","Met een opeethypotheek neem je overwaarde op zonder maandlasten. Lees hoe het werkt, wat het kost, welke vormen er zijn en wat het betekent voor je erfenis.",["Wat is een opeethypotheek?"]),
 ("overbruggingsfinanciering","een overbruggingsfinanciering","Overbruggingsfinanciering: kopen voordat je huis verkocht is","Overbruggingsfinanciering: uitleg en risico's","Met een overbruggingsfinanciering gebruik je de overwaarde van je huidige woning voor je nieuwe huis. Lees hoe het werkt en wat de risico's zijn.",[]),
 ("huurkoop","huurkoop","Huurkoop van een woning: betalen in termijnen","Huurkoop van een woning: hoe werkt het?","Bij huurkoop betaal je de koopsom van een woning in termijnen en word je later eigenaar. Lees hoe het wettelijk geregeld is en waar je op moet letten.",[]),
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
      {"@type":"Article","@id":url+"#artikel","headline":h1,"description":desc,"inLanguage":"nl-NL","datePublished":DATUM_ISO,"dateModified":DATUM_ISO,"mainEntityOfPage":url,"image":BASE+"/og-geenhypotheek.jpg","author":{"@id":BASE+"/#organisatie"},"publisher":{"@id":BASE+"/#organisatie"}},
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
    rel = (["starterslening"] if slug in ("svn-lening", "koopregelingen") else []) + (["verzilverlening"] if slug in ("svn-lening", "woning-levensloopbestendig-maken", "opeethypotheek") else []) + (["blijverslening"] if slug in ("svn-lening", "woning-levensloopbestendig-maken", "mantelzorgwoning") else []) + (["overwaardeconstructies"] if slug in ("opeethypotheek", "deelverkoop", "verkoop-en-terughuur", "omgekeerde-familiehypotheek", "erfpacht") else []) + [TAGPAGINA[t] for t in o["tags"] if t in TAGPAGINA] + ["alternatieven-voor-een-hypotheek"]
    body += '  <h2>Verwante onderwerpen</h2>\n  %s\n' % links(rel)
    schrijf(slug, pagina(slug, title, desc, h1, intro, body, vragen))

for slug, h1, title, desc, fq, opts, optkop, sec, seckop, rel in S:
    vragen = [faq(p) for p in fq]
    q0, a0 = vragen[0]
    intro = '<p class="lead">%s</p>' % html.escape(desc)
    body = ''
    for q, a in vragen:
        body += '  <h2>%s</h2>\n  <p>%s</p>\n' % (html.escape(q), lokaal(a))
    for kop, tx in EXTRA.get(slug, []):
        vragen.append((kop, tx))
        body += '  <h2>%s</h2>\n  %s\n' % (html.escape(kop), tx)
    if sec:
        body += '  <h2>%s</h2>\n  <div class="blok">\n%s\n  </div>\n' % (html.escape(seckop), lokaal(sectie(sec)).replace('<h3>Goed om te weten</h3>', '<h3>Goed om te weten over de kosten</h3>'))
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
.bijgewerkt{color:var(--muted);font-size:.92rem;margin-top:2.4em}
.tekst .notice{margin:1em 0 0}
.cta{margin-top:36px;border-radius:32px;padding:32px;background:linear-gradient(120deg,var(--blauw),var(--lav))}
.cta h2{margin:0 0 .3em}.cta p{margin:0 0 1em}.cta .btn{margin:0 8px 8px 0}.tekst .cta a.btn-green{color:#fff}
@media (max-width:640px){.sub .kop{border-radius:0 0 44px 44px;padding:28px 0 40px}.rels{grid-template-columns:1fr}.cta{padding:24px}}
'''
open("site.css", "w", encoding="utf-8").write(css_sub)

# ---------- sitemap, llms.txt ----------
alle = ["onderwerpen"] + [s[0] for s in S] + [o[0] for o in O]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
sm += '  <url><loc>%s/</loc><lastmod>%s</lastmod></url>\n' % (BASE, DATUM_ISO)
sm += ''.join('  <url><loc>%s/%s/</loc><lastmod>%s</lastmod></url>\n' % (BASE, s, DATUM_ISO) for s in alle)
sm += '  <url><loc>%s/privacy.html</loc><lastmod>%s</lastmod></url>\n</urlset>\n' % (BASE, DATUM_ISO)
open("sitemap.xml", "w", encoding="utf-8").write(sm)
ll = '# GeenHypotheek.nl\n\n> Nederlands informatieplatform over alternatieven voor een standaard hypotheek: toch een woning financieren of overwaarde opnemen als een reguliere hypotheek niet lukt. Het platform geeft zelf geen advies en heeft geen AFM-vergunning; advies wordt uitsluitend gegeven door onafhankelijke Erkend Hypothecair Planners (EHP), aangesloten bij de NVHP.\n\n'
ll += 'Kosten: het eerste korte gesprek is gratis. De intake van een dossier kost € 695,- (geen btw) en is altijd verschuldigd, ook als er geen passende oplossing is. Daarbovenop komen advies- en bemiddelingskosten, die vooraf worden opgegeven.\n\nContact: Nobel financieel advies (Addy Nobel), 085 213 03 71, info@n-fa.nl.\n\nDe informatie is algemeen van aard en geen persoonlijk advies.\n\n'
ll += '## Situaties en vragen\n\n' + ''.join('- [%s](%s/%s/): %s\n' % (s[1], BASE, s[0], s[3]) for s in S)
ll += '\n## Financieringsopties\n\n' + ''.join('- [%s](%s/%s/): %s Let op: %s\n' % (OPT[i]["t"], BASE, o[0], OPT[i]["d"], OPT[i]["w"]) for i, o in enumerate(O))
ll += '\n## Overig\n\n- [Alle onderwerpen](%s/onderwerpen/)\n- [Homepage met alle veelgestelde vragen](%s/)\n- [Privacyverklaring](%s/privacy.html)\n' % (BASE, BASE, BASE)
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
