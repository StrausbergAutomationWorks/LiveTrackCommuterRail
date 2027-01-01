# Live Track Commuter Rail

[English](README.md) · **Dansk** · [Suomi](README.fi.md) · [Svenska](README.sv.md) · [Norsk bokmål](README.nb.md) · [Español](README.es.md) · [Nederlands](README.nl.md) · [Gaeilge](README.ga.md) · [Alle sprog](#sprog)

**Nærbanetog til Home Assistant, på ét kort.** Live Track Commuter Rail sætter
hvert tog fra de nærbaner, du vælger, på dit Home Assistant-kort, live: hvor
det er, dets tognummer eller linje, om det er forsinket, og dets næste stop.
Hver bane tilføjes for sig, ud fra dens egne åbne data.

> **Live Track Commuter Rail er ét modul i Live Track**, en familie af Home
> Assistant-integrationer, der tegner alt, hvad der bevæger sig, og vejret, det
> bevæger sig igennem, på ét fælles kort: fly, skibe, tog og vejr. Installer
> det alene eller ved siden af de andre moduler
> ([liste nedenfor](#en-del-af-live-track-de-andre-moduler)).

> **I vækst, og åben for idéer.** Live Track Commuter Rail dækker i dag 33
> baner i 9 lande på 3 kontinenter, og vi tilføjer flere baner og lande.
> Mangler din? [Foreslå den](#hjælp-den-med-at-vokse), eller tilføj den selv:
> vi hjælper dig med det.

**Status: 0.1.18, udgivet.** I Markedspladsens katalog ([installér den
nedenfor](#installation-trin-for-trin)).

Originalt værk af StrausbergAutomationWorks. Ikke tilknyttet eller godkendt af
Metra, Northern Indiana Commuter Transportation District (NICTD), ETA SPOT,
Renfe, Fintraffic, HSL, VR, Entur, Vy, Go-Ahead Norge, Flytoget, Trafikverket,
SL, Västtågen, Arlanda Express, Irish Rail, National Transport Authority
(Irland), NS, OVapi, DSB, Lokaltog, Rejseplanen, Vejdirektoratet, Translink,
Queensland Rail, Transport for NSW, Transport Victoria, V/Line, Adelaide Metro,
Public Transport Authority of Western Australia eller nogen anden bane.

---

## Indhold

1. [Alt, hvad den gør](#alt-hvad-den-gør)
2. [Hvor den virker](#hvor-den-virker)
3. [En del af Live Track: de andre moduler](#en-del-af-live-track-de-andre-moduler)
4. [Før du begynder](#før-du-begynder)
5. [Installation, trin for trin](#installation-trin-for-trin)
6. [Opsætning, trin for trin](#opsætning-trin-for-trin)
7. [Gratis nøgler, der slår mere til, trin for trin](#gratis-nøgler-der-slår-mere-til-trin-for-trin)
8. [Sæt kortet på et dashboard](#sæt-kortet-på-et-dashboard)
9. [Brug den i automatiseringer](#brug-den-i-automatiseringer)
10. [Alt på kortet i detaljer](#alt-på-kortet-i-detaljer)
11. [Alle entiteter, den opretter](#alle-entiteter-den-opretter)
12. [Hvad den sender og henter](#hvad-den-sender-og-henter)
13. [Hjælp den med at vokse](#hjælp-den-med-at-vokse)
14. [Sprog](#sprog)
15. [Tak og licenser](#tak-og-licenser)
16. [Nøgleord](#nøgleord)

---

## Alt, hvad den gør

### På kortet, uden at du skal sætte noget op

Du tilføjer en **bane**: du vælger et land eller en region og derefter en af
dens nærbaner. Alt nedenfor vises så for den bane. Tilføj integrationen igen
for hver anden bane, du vil have.

| Hvad | Hvor | Fra |
|---|---|---|
| **Tog i drift**: én markør pr. tog, med tognummeret eller linjen som etiket, i banens egne farver, drejet i den retning, det kører | hver bane | hver banes eget live-feed |
| **Forsinkelse**: et tog vises som forsinket eller meget forsinket efter banens egen regel, hvor banen offentliggør en | hver bane, der melder forsinkelser | hver banes eget feed og køreplan |
| **Næste stop og tidspunktet**: den station, toget standser ved som det næste, og hvornår det ventes der | hver bane, hvis feed eller køreplan siger det | hver banes eget feed og køreplan |
| **Tog, der følger sporet**: mellem to positioner glider et tog langs linjen, ikke tværs over | Danmark, Finland, Nederlandene, Sverige | sporfiler, der følger med integrationen eller hentes af den |
| **Materiel, der ikke er i drift**: tomme tog mellem depoter, vist, mens de kører | baner, hvis feeds melder dem | hver banes eget feed |
| **To optællinger pr. bane**: tog i drift og køretøjer, der ikke er i drift | hver bane | det samme feed |

### Slået til med din egen gratis nøgle eller konto

| Gratis nøgle eller konto | Hvad den tilføjer |
|---|---|
| Nøgle fra **Metra** | Metras tog (Chicago-området, USA) |
| Nøgle fra **Trafikverket** | SL Pendeltåg, Västtågens pendeltåg og Arlanda Express (Sverige) |
| Nøgle fra **NS' API-portal** | NS Sprinter-tog (Nederlandene) |
| Nøgle fra **Transport for NSW Open Data** | NSW TrainLink Intercity-tog (New South Wales, Australien) |
| Nøgle fra **Transport Victoria Open Data** | V/Lines nærbanetog (Victoria, Australien) |
| Konto hos **Dataudveksleren** | DSB S-tog og Lokaltog (Danmark) |

Hver nøgle tager et par minutter at få: [trin for trin nedenfor](#gratis-nøgler-der-slår-mere-til-trin-for-trin).
Kontoen hos Dataudveksleren kan tage op til en uge. De øvrige 26 baner kræver
ingen af delene.

---

## Hvor den virker

| Region | Hvad du får | Fra | Kræver |
|---|---|---|---|
| **Australien**: New South Wales | NSW TrainLink Intercity: linjerne Blue Mountains, Central Coast and Newcastle, Hunter, South Coast og Southern Highlands ud fra Sydney | Transport for NSW | en gratis nøgle |
| **Australien**: Queensland | Queensland Rail Citytrain, det sydøstlige Queensland (Brisbane) | Translink | intet |
| **Australien**: South Australia | Adelaide Metros tog: linjerne Belair, Gawler, Outer Harbor og Seaford | Adelaide Metro | intet |
| **Australien**: Victoria | V/Lines nærbanetog: linjerne Geelong, Ballarat, Bendigo, Seymour og Traralgon | Transport Victoria | en gratis nøgle |
| **Australien**: Western Australia | Perths tog, alle ni linjer, kun fra køreplanen ([hvorfor](#perths-tog-western-australia-australien)) | Public Transport Authority of Western Australia | intet |
| **Europa**: Danmark | DSB S-tog (København), alle syv linjer; Lokaltogs lokalbaner på Sjælland, Lolland og Falster | Rejseplanen, gennem Dataudveksleren | en gratis konto |
| **Europa**: Finland | VR's og HSL's nærtog omkring Helsinki | Fintraffic Digitraffic | intet |
| **Europa**: Irland | Irish Rails nærbanetog omkring Dublin og Cork | Irish Rail, National Transport Authority | intet |
| **Europa**: Nederlandene | NS Sprinter-tog, hele landet | NS, OVapi | en gratis nøgle |
| **Europa**: Norge | Vys L1, L2 og L4 (Oslo-området, Bergen), Go-Ahead Norges L5 (Stavanger), Flytoget (Oslo Lufthavn) | Entur | intet |
| **Europa**: Spanien | Renfe Cercanías og Rodalies de Catalunya, 15 net: Madrid, Barcelona, Asturien, Sevilla, Cádiz, Málaga, Valencia, Murcia og Alicante, Cartagena, Ferrol, León, Bilbao, San Sebastián, Cantabrien, Zaragoza | Renfe | intet |
| **Europa**: Sverige | SL Pendeltåg (Stockholm), Västtågens pendeltåg (Göteborg), Arlanda Express | Trafikverket | en gratis nøgle |
| **Nordamerika**: USA | Metra (Chicago-området: Illinois, Wisconsin) | Metra | en gratis nøgle |
| **Nordamerika**: USA | South Shore Line (Chicago til South Bend: Illinois, Indiana) | NICTD, gennem ETA SPOT | intet |

Står det ikke på listen? [Fortæl os det](#hjælp-den-med-at-vokse). Hvor nogen
offentliggør dataene åbent, ser vi på at tilføje det.

⚠ **Et tog er kun så godt som dets banes feed.** Nogle baner placerer deres tog
efter køreplanen i stedet for med GPS, nogle melder kun et tog ved signaler,
der ligger nogle minutter fra hinanden, og nogle feeds stopper eller fryser for
en tid. Hver banes begrænsninger står under
[Alt på kortet i detaljer](#alt-på-kortet-i-detaljer).

⚠ **Det er ikke banens officielle information.** Tjek banens egen app eller
hjemmeside, før du rejser.

---

## En del af Live Track: de andre moduler

Live Track er en række Home Assistant-integrationer, én for hver slags ting,
der bevæger sig, alle tegnet på det samme kortkort. Hver virker for sig;
sammen giver de ét levende billede. De deler kortkortet og et Python-bibliotek
([saw-livetrack](https://github.com/StrausbergAutomationWorks/LiveTrackCore)),
så installerer du endnu et modul, kommer der ingen ekstra forespørgsler til en
kilde, som et andet allerede læser.

| Modul | Hvad det sætter på kortet | Status |
|---|---|---|
| [Live Track Aircraft](https://github.com/StrausbergAutomationWorks/LiveTrackAircraft) | fly over dig via ADS-B, med ruter og typeikoner | udgivet |
| [Live Track Ships](https://github.com/StrausbergAutomationWorks/LiveTrackShips) | skibe og både via AIS, nær dig eller hvor som helst | udgivet |
| **Live Track Commuter Rail** | nærbanetog i Nordamerika, Europa og Australien (dette modul) | udgivet |
| [Live Track Intercity Rail](https://github.com/StrausbergAutomationWorks/LiveTrackIntercityRail) | intercity- og fjerntog i Nordamerika, Europa og Australien | udgivet |
| [Live Track SALT](https://github.com/StrausbergAutomationWorks/LiveTrackSALT) | fly og skibe fra udlændinge- og føderale ordensmyndigheder, fra offentlige lister | udgivet |
| [Live Track Weather](https://github.com/StrausbergAutomationWorks/LiveTrackWeather) | vejr, storme og naturfarer | udgivet |
| [Live Track Internet](https://github.com/StrausbergAutomationWorks/LiveTrackInternet) | internetudfald, søkabler og landkabler | udgivet |
| Live Track Stations | afgangstavler og "tid til at gå"-påmindelser for hver station | planlagt |
| Live Track Satellites | satellitter, der passerer over dig | planlagt |
| Live Track Freight Trains | gods- og arbejdstog, hvor jernbaner offentliggør dem | planlagt |
| Live Track Transit | bybusser, sporvogne, færger og metro | planlagt |
| Live Track Intercity Buses | fjern- og regionalbusser | planlagt |
| Live Track Commuter Buses | pendlerbusser | planlagt |
| [LiveTrackMapCard](https://github.com/StrausbergAutomationWorks/LiveTrackMapCard) | det fælles kortkort, som hvert modul tegner på | udgivet, installeres med hvert modul |

Alt er gratis og open source. Intet holdes tilbage til sponsorer.

---

## Før du begynder

* **Home Assistant** 2026.11 eller nyere.
* **Markedspladsen** (HACS) i din Home Assistant, så du kan installere og
  opdatere den på den nemme måde. Uden den kan du kopiere filerne i hånden.
* **Internetadgang** for Home Assistant: hvert tog kommer fra banens eget
  offentlige feed.
* Intet at betale. 26 af de 33 baner kræver ingen konto; fem kræver din egen
  gratis nøgle, og de to danske en gratis konto
  ([ovenfor](#slået-til-med-din-egen-gratis-nøgle-eller-konto)).
* Home Assistant installerer selv de Python-pakker, den har brug for
  (`saw-livetrack`, `gtfs-realtime-bindings` og `tzdata`), første gang
  integrationen indlæses.

---

## Installation, trin for trin

### Fra Markedspladsen (anbefalet)

1. Åbn **Indstillinger → Markedspladsen** (HACS) i Home Assistant.
2. Søg efter **Live Track Commuter Rail**, og åbn den.
3. Vælg **Download** (eller **Installér**).
4. **Genstart Home Assistant**: **Indstillinger → System → Reparationer**
   tilbyder genstarten, eller brug **Indstillinger → System → Genstart**.

Hvis søgningen ikke finder den, så tilføj den via dens link: vælg **Tilføj fra
link** (eller menuen med de tre prikker → **Brugerdefinerede repositorier**),
skriv `StrausbergAutomationWorks/LiveTrackCommuterRail`, vælg **Integration**,
hvis du bliver spurgt om typen, og fortsæt derefter fra trin 3.

Markedspladsen tilbyder derefter hver ny udgivelse som en opdatering.

### I hånden

1. Hent kildekoden til den
   [seneste udgivelse](https://github.com/StrausbergAutomationWorks/LiveTrackCommuterRail/releases/latest).
2. Kopiér dens mappe `custom_components/live_track_commuter_rail` ind i
   mappen `custom_components` i din Home Assistants konfigurationsmappe (opret
   `custom_components`, hvis den ikke findes).
3. Genstart Home Assistant.

For at opdatere i hånden erstatter du mappen med den nye udgivelses mappe og
genstarter.

---

## Opsætning, trin for trin

1. Åbn **Indstillinger → Enheder & tjenester**.
2. Vælg **Tilføj integration** (nederst til højre), og søg efter **Live Track
   Commuter Rail**.
3. **Område**: vælg banens land, eller landet og regionen. Kun steder med
   mindst én bane står på listen. Vælg **Indsend**.
4. **Bane**: vælg banen. Vælg **Indsend**.
5. **API-nøgle**: kun for Metra, de tre svenske baner, NS Sprinter, NSW
   TrainLink Intercity og V/Line commuter. Indsæt din nøgle
   ([sådan får du en](#gratis-nøgler-der-slår-mere-til-trin-for-trin)), og vælg
   **Indsend**. De øvrige baner springer dette trin over.
6. **Din konto hos Dataudveksleren**: kun for DSB S-tog og Lokaltog. Udfyld de
   fire felter ([sådan får du dem](#dataudveksleren-danmark-dsb-s-tog-og-lokaltog)),
   og vælg **Indsend**.

Det er det hele. Togene vises inden for et minut. Hvor en banes næste stop
kommer fra dens køreplan, kommer de til i løbet af de første minutter, når
køreplanen er hentet. De danske tog vises, når deres køreplan er hentet, nogle
minutter efter at du har tilføjet den første danske bane. For at følge en anden
bane tilføjer du integrationen igen. Den samme bane to gange afvises.

### Skift, hvad den viser: indstillingerne

Åbn **Indstillinger → Enheder & tjenester → Live Track Commuter Rail →
Konfigurér** (tandhjulet) på den bane, du vil ændre. Hver indstilling, med
enkle ord:

| Indstilling | Hvad den gør | Standard |
|---|---|---|
| **Opdateringsinterval** | hvor ofte banens feed læses, 15 til 600 sekunder. De fleste feeds opdateres cirka hvert 30. sekund, så et kortere interval viser sjældent mere | 30 sekunder |
| **Vis henstillet materiel** | fra: materiel, der ikke er i drift, vises kun, mens det kører, og forsvinder fra kortet efter 10 minutter i ro. Til: hvert køretøj i feedet vises, også henstillede tog | fra |

---

## Gratis nøgler, der slår mere til, trin for trin

Fem baner beder hver bruger om sin egen nøgle. Hver af disse nøgler er gratis,
og hver person, der installerer Live Track Commuter Rail, får sin egen. Du
indsætter nøglen, når opsætningsdialogen beder om den
([trin 5 ovenfor](#opsætning-trin-for-trin)). Der spørges kun om nøglen: ingen
adgangskode og ingen hemmelighed. Nøglen gemmes i Home Assistant sammen med
integrationen og skrives aldrig i loggen. Hvis banen bliver ved med at afvise
den, beder Home Assistant dig om en ny.

De to danske baner beder om en konto i stedet for en nøgle:
[Dataudveksleren, nedenfor](#dataudveksleren-danmark-dsb-s-tog-og-lokaltog).

### Metra (Chicago-området, USA)

1. Åbn <https://metra.com/developers>, og rul ned til **GTFS Realtime API Key
   Request Form**.
2. Udfyld **First Name**, **Last Name**, **Email Address** (der spørges to
   gange) og **Purpose of Use** (for eksempel: Home Assistant).
3. Sæt hak i **I have read and agree to the License Agreement.** (aftalen
   ligger på <https://metra.com/gtfs-realtime-api-key-request-license-agreement>),
   og vælg **Submit**.
4. Indsæt den nøgle, du får fra Metra, i **API-nøgle**, når du tilføjer Metra.

### Trafikverket (Sverige: SL Pendeltåg, Västtågen, Arlanda Express)

1. Åbn <https://data.trafikverket.se/oauth2/Account/register>.
2. Udfyld **Email**, **Displayname** (visningsnavn), **Password**
   (adgangskode) og **Confirm password**, sæt hak i **Accept license and
   Agreement**, og vælg **Register**.
3. Åbn <https://data.trafikverket.se/get-started>, og vælg **Create key** under
   **Create a key**. Log ind med den konto, du oprettede, og opret nøglen.
4. Indsæt den i **API-nøgle**, når du tilføjer en svensk bane. Én nøgle gælder for
   alle tre.

### NS (Nederlandene)

1. Åbn <https://apiportal.ns.nl/>, vælg **Inloggen** (log ind) og derefter
   **Externe bezoeker** (ekstern besøgende).
2. Udfyld formularen, og send den. En e-mail bekræfter registreringen. Det kan
   tage op til 5 minutter, før API'erne vises i portalen.
3. Åbn siden for **Virtual Train API** (NS' togpositioner). Under **Related
   Products** åbner du dens produkt, giver dit abonnement et navn og vælger
   **Subscribe**.
4. Når NS har godkendt abonnementet, står din nøgle på din profilside. Indsæt
   den i **API-nøgle**, når du tilføjer NS Sprinter.

### Transport for NSW (New South Wales, Australien)

1. Åbn <https://opendata.transport.nsw.gov.au/>, vælg **Register**, opret en
   konto, og log ind.
2. Vælg ikonet for din brugerprofil og derefter **API Tokens**.
3. Skriv et navn til nøglen, og vælg **CREATE API TOKEN**. Kopiér nøglen med
   det samme: siden viser den kun én gang.
4. Indsæt den i **API-nøgle**, når du tilføjer NSW TrainLink Intercity. Indsæt
   kun nøglen: Live Track Commuter Rail sætter selv ordet `apikey` foran.

### Transport Victoria (Victoria, Australien)

1. Åbn <https://opendata.transport.vic.gov.au/>, vælg **Login** og derefter
   **Sign up**.
2. Udfyld dine oplysninger, og vælg **Create Account**. Skriv koden fra den
   e-mail, du modtager, og vælg **Confirm**.
3. Portalen beder om en godkendelsesapp på din telefon: scan QR-koden med den,
   skriv appens kode, og vælg **Confirm**. Log derefter ind med din e-mail,
   din adgangskode og appens kode.
4. Vælg **My Account** → **Profile** → **API tokens**. Din nøgle står der
   allerede. Indsæt den i **API-nøgle**, når du tilføjer V/Line commuter.

### Dataudveksleren (Danmark: DSB S-tog og Lokaltog)

Dataudveksleren er Danmarks nationale adgangspunkt for trafikdata og drives af
Vejdirektoratet. Hver banes realtidstider er ét **datasæt** dér. Du opretter en
**servicekonto** (service account), et login til et program, og abonnerer med
den på datasættet for hver bane, du vil have. Regn med op til en uge, hvis du
ikke har et europæisk eID.

1. **Få en profil.**
   * Med et dansk MitID Erhverv eller et andet europæisk lands eID: åbn
     <https://du-portal-ui.dataudveksler.app.vd.dk>, og log ind med det.
   * Uden: udfyld formularen på
     <https://www.vejdirektoratet.dk/side/profile-creation-foreign-users>. Dit
     login kommer på e-mail inden for 5 hverdage. Log derefter ind på adressen
     ovenfor, og vælg **User Catalog**.
2. **Første login.** Skriv dit telefonnummer (landekoden først) og dit navn, læs
   vilkårene, og acceptér de to obligatoriske. Det tredje, for dem, der
   offentliggør data, er frivilligt og ikke nødvendigt her. Vælg **Save**.
3. **Opret en servicekonto**: åbn din profil og derefter **Service accounts**.
   ⚠ **Adgangskoden vises kun én gang.** Gem den med det samme: den kan ikke
   vises igen eller nulstilles. Mister du den, må du oprette en ny servicekonto
   og abonnere igen. Har du allerede en til Live Track Intercity Rail, så brug
   den samme.
4. **Abonnér** med servicekontoen på datasættet for hver bane, du vil have. Søg
   på dets nummer:

   | Bane | Datasæt |
   |---|---|
   | DSB S-tog | 801 |
   | Lokaltog | 799 |

   Vælg **Subscribe**, vælg din servicekonto, og skriv med få ord, hvad den skal
   bruges til, for eksempel "personal use: train times in my own Home
   Assistant".
5. Åbn din profil og derefter **My subscriptions**. Portalen viser tre værdier
   for hvert abonnement: servicekontoens ID (**service account ID**), tenant-ID
   (**tenant ID**) og **AMQP URL**.
6. Tilføj banen i Home Assistant, og udfyld de fire felter. I **Abonnement
   (AMQP-URL)** indsætter du hele adressen, der begynder med `amqps://`. For den
   anden danske bane er de tre første allerede udfyldt: indsæt kun dens egen
   AMQP-URL.

⚠ **Ét abonnement til hver Home Assistant.** En besked er væk, når den er læst,
så to Home Assistant på ét abonnement får hver kun en del af realtidstiderne.

De fire værdier gemmes i Home Assistant sammen med integrationen, sendes kun til
Microsofts login-tjeneste, som Dataudveksleren bruger, og til Dataudveksleren
selv, og skrives aldrig i loggen eller i en hentet diagnosticeringsfil.

---

## Sæt kortet på et dashboard

Kortet er [LiveTrackMapCard](https://github.com/StrausbergAutomationWorks/LiveTrackMapCard),
det kort, som hvert Live Track-modul tegner på. **Det installeres med Live
Track Commuter Rail**: intet at hente, intet at kopiere, ingen ressource at
tilføje.

1. Åbn **Indstillinger → Betjeningspaneler**, og vælg **Tilføj
   betjeningspanel**.
2. Under **Fællesskabs-betjeningspaneler** vælger du **Live Track** og derefter
   **Opret**.

Det er det hele: betjeningspanelet har kortet og på den anden fane
afkrydsningsfelter for, hvad det viser. Andre Live Track-moduler kommer selv på
det samme kort. Står **Live Track** ikke på listen, så genindlæs siden.

**På et betjeningspanel, du allerede har:** vælg blyanten (**Redigér
betjeningspanel**), derefter **Tilføj kort** og så **Live Track Map Card**.
Eller vælg **Manuel** dér, og indsæt dette:

```yaml
type: custom:live-track-map-card
entity_filter:
  include:
    - domain: geo_location
      attributes:
        source: live_track_commuter_rail
      options:
        display: attribute
        attribute: marker_label
        position_transition: auto
        arrow_attribute: icon_rotation_deg
  exclude:
    - state: unavailable
```

Andre Live Track-moduler kommer i `entity_filter` på samme måde: én regel
`- domain: geo_location` mere for hver kilde.

**På kortet:**

* Hvert tog er en skive i sin linjes eller banes farver, med sit tognummer
  eller sin linje som etiket. På de fleste baner bytter farverne om med
  retningen: udfyldt ud fra den største by, hvid ind mod den.
* En pil viser den retning, toget kører. Et tog, der holder stille, beholder sin
  seneste retning.
* **Peg på** et tog for at se dets bane, nummer eller linje, og hvor det kører.
  **Klik** på det for at se alle detaljerne, også dets næste stop og dets
  forsinkelse.

Hvis dine dashboards' ressourcer sættes i YAML (`lovelace: resource_mode: yaml`),
kan intet registreres for dig: en meddelelse under **Reparationer** giver så de
præcise linjer, du skal tilføje i `configuration.yaml`. De ser sådan ud, med
integrationens egen adresse i stedet for pladsholderne:

```yaml
lovelace:
  resource_mode: yaml
  resources:
    - url: /live_track_commuter_rail/map-card/<12 hex>/live-track-map-card.js?v=<version>&h=<12 hex>
      type: module
```

Hvert Live Track-modul har en kopi af kortet og registrerer den, når Home
Assistant starter. Sammen holder de præcis én række i **Indstillinger →
Betjeningspaneler → Ressourcer**: den nyeste kortversion, som et af dem har,
aldrig en ældre. Et kort, du selv har installeret via Markedspladsen, lades i
fred. Når du fjerner dette moduls sidste bane, går rækken videre til et
andet Live Track-modul, eller den fjernes, hvis der ikke er flere. Hvis
integrationens filer fjernes, mens dens baner stadig er sat op, og intet
andet Live Track-modul er installeret, så fjern selv rækken i **Indstillinger
→ Betjeningspaneler → Ressourcer**.

**Vil du hellere installere kortet i hånden**, så følg trinene i
[kortets README](https://github.com/StrausbergAutomationWorks/LiveTrackMapCard#live-track).
En række, du selv har lavet til en kopi under `/local/` eller på en anden
adresse, bliver aldrig ændret eller fjernet. Så længe den indlæser kortet,
overlader alle Live Track-moduler kortet til den, også når et modul har en nyere
udgivelse, og intet under **Reparationer** gør opmærksom på det. Vil du tilbage
til modulets kopi, så fjern din række under **Indstillinger → Betjeningspaneler
→ Ressourcer**, og genstart Home Assistant. Sletter du filen til din kopi, så
fjern også dens række: så længe en række, hvis fil er væk, bliver stående,
tilføjer modulet ingen række af sin egen.

Ethvert andet kort, der viser `geo_location`-entiteter, viser også togene,
som almindelige markører.

---

## Brug den i automatiseringer

Alt er almindelige Home Assistant-entiteter, så automatiseringseditoren
arbejder med dem, uden kode.

**En notifikation på telefonen, når din bane næsten ingen tog viser** (feedet
kan være stoppet, eller trafikken kan være forstyrret):

1. **Indstillinger → Automatiseringer & scener → Tilføj automatisering →
   Opret ny automatisering**.
2. **Når**: **Tilføj udløser** → **Entitet** → **Numerisk tilstand krydsede
   tærskel**. Vælg banens entitet **Trains in service** (tog i drift) og
   **Under** `3`.
3. **Så gør**: **Tilføj handling**, søg efter din telefons notifikationshandling
   (den bærer din telefons navn), og skriv en besked, for eksempel:

   ```text
   Næsten ingen tog på kortet: tjek banens egen app
   ```

4. **Gem**.

**Andre idéer:** en lampe, der tænder, når et tog er inden for 1 km (0,6 miles)
af dit hjem i Stockholm (Sverige), ud fra markørernes afstand; en optælling på
dashboardet af Metras tog i drift i morgenmyldretiden (Chicago, USA); en besked,
når dagens første tog kører i Brisbane (Australien), ud fra **Trains in
service**, der stiger over 0.

---

## Alt på kortet i detaljer

### Tog, og materiel, der ikke er i drift

Hvert tog er én markør. Dens tilstand er dens afstand fra dit hjem, i
kilometer. Markøren vises, når banens feed melder toget, og fjernes, når toget
forsvinder fra feedet (efter 3 minutter, så et kort hul i feedet ikke fjerner
det).

* **Et tog i drift** har sit tognummer eller sin linje som etiket, som banen
  nummererer dem (hver bane nedenfor siger hvilket).
* **Materiel, der ikke er i drift**, har etiketten `NIS` og sit enhedsnummer, så
  et enhedsnummer aldrig forveksles med et tognummer. Det vises kun, mens det
  kører, og forsvinder fra kortet efter 10 minutter i ro. Slå **Vis henstillet
  materiel** til for at se hvert køretøj i feedet.
* **Mellem to positioner** flytter kortkortet markøren fra én virkelig position
  til den næste. Intet opfindes efter den seneste virkelige position.
* **En position, der ikke er på en jernbane, afvises.** Et tog, der meldes væk
  fra sporene, vises på sin seneste position på dem i op til 10 minutter og
  skjules derefter, indtil det er tilbage. Et tog, der første gang ses væk fra
  sporene, vises ikke.
* **Forsinket og meget forsinket**: hvor banen offentliggør sin egen regel for
  et forsinket tog, bruger integrationen den og skriver det nedenfor.

På hvert tog: `marker_label`, `observed_at` (hvornår dets position var sand),
`course_deg` (mens det kører), `next_stop` og `arrival_estimated_at` (hvor de
kendes), `delay_min`, `stalled`, `attribution`, og mellem to positioner
`previous_latitude`, `previous_longitude`, `previous_observed_at` og
`segment_duration_s`. En position, som integrationen har skønnet, og som banen
ikke selv har meldt, har `position_source: estimated`.

### NSW TrainLink Intercity (New South Wales, Australien)

Fra Transport for NSW's feeds for NSW TrainLink og Sydney Trains, med din egen
nøgle. En tur, der er i begge feeds, er én markør. Etiketten er linjekoden (BMT,
CCN, HUN, SCO, SHL); turen og dens endestationer står i boksen, når du peger
("Train KN56 · Bomaderry–Kiama"). Linjens farve fra køreplanen, udfyldt ud fra
Sydney Central og byttet om ind mod den. Tomme tog er `NIS` og deres tur, i
gråt. Det næste stop er en station, aldrig en perron. ⚠ En position, der er mere
end 10 minutter gammel, tegnes ikke, og et tog fjernes, når dets tur er slut.
Forsinket fra 6 minutter (Transport for NSW's mål for Intercity), meget
forsinket fra 12.

### Queensland Rail Citytrain (Queensland, Australien)

Fra Translinks åbne feed. ⚠ Positionerne er faste punkter på sporet, ikke GPS,
uden fart og uden retning; pilen følger togets rute i køreplanen. En position,
der er mere end 5 minutter gammel, afvises, fordi feedet beholder et tog, hvis
position er frosset, til driftsdøgnets slutning. Etiketten er linjens T-nummer i
Translinks linjefarver, byttet om for tog mod syd, og en stjerne for særtog uden
T-nummer. Forsinket fra 4 minutter, 6 på linjerne Gold Coast, Rosewood og
Sunshine Coast (Queensland Rails egen regel).

### Adelaide Metro (South Australia, Australien)

Fra Adelaide Metros åbne feed, som også har dens sporvogne og busser (ikke
tegnet her). Positionerne er GPS, med togets egen retning. Adelaide offentliggør
intet tognummer, så etiketten er de tre første bogstaver i Adelaide Metros
rutekode (SEA, FLN, GAW, BEL, OUT og så videre); boksen, når du peger, giver
hele koden ("SEAFRD to Seaford · railcar 4006"). Farverne er banekortets: Belair
grøn, Seaford og Flinders orange, Gawler rød, Outer Harbor, Port Dock og Grange
blå; udfyldt ud fra byen, hvid ind mod Adelaide Railway Station. En position,
der er mere end 5 minutter gammel eller mere end 1 km fra enhver af Adelaides
togruter, afvises. Forsinket fra 5 minutter (Adelaide Metros egen regel), meget
forsinket fra 10.

### V/Line commuter (Victoria, Australien)

Fra Transport Victorias V/Line-feed, med din egen nøgle. Etiketten er linjekoden
(GEL, BAT, BGO, SER, TRN); tognummeret og linjen står i boksen, når du peger
("Train 8037 · Bendigo - Melbourne via Gisborne"). Hver linje er V/Line-lilla:
udfyldt ud fra Melbourne, hvid ind mod Southern Cross. ⚠ V/Lines positioner
følger køreplanen mere end toget: en tur forlader feedet cirka et minut efter
sin planlagte ankomst, uanset hvor toget er, og positionerne fryser omkring
midnat. Derfor beholder et tog sin seneste position i op til 10 minutter og
forlader så kortet, og et forsinket tog kan forsvinde før sin sidste station.
Forsinket fra 6 minutter (V/Lines regel for nærbanetog), meget forsinket fra 12.

**Når V/Lines livefeed går i stå** (ingen ny position i 20 minutter, mens
mindst tre tog burde køre), tegnes togene efter køreplanen i halv styrke og
mærket "Timetable", og en besked under **Reparationer** gør opmærksom på det.
Et aflyst tog kan så stadig blive vist. Hvert tog går tilbage til sin
liveposition, når feedet er i gang igen.
Har under en tredjedel af de tog, der
burde køre, en liveposition i ti minutter, tegnes kun de manglende sådan.

### Perths tog (Western Australia, Australien)

⚠ **Perth offentliggør ingen live-positioner.** Hvert tog tegnes ud fra Public
Transport Authority of Western Australias køreplan: placeret langs sin rute
efter sine planlagte tider, markeret som et skøn, uden forsinkelse. Køreplanen
tjekkes én gang om dagen. Etiketten er linjens tre første bogstaver (MAN, YAN,
ARM, FRE, MID, ELL, AIR, THO; STA for et særtog til stadion); boksen, når du
peger, viser "Mandurah Line · Perth Underground–Mandurah". Farverne er
linjekortets: udfyldt ud fra Perth, hvid ind mod byen.

### DSB S-tog og Lokaltog (Danmark)

⚠ **Danmark offentliggør ingen togpositioner.** Det offentliggør køreplanen,
hvert togs linje og realtidstider. Derfor placeres hvert tog langs sin egen
linje efter køreplanen, rettet med sine realtidstider, og markeres som et skøn.
Realtidstiderne kræver din egen
[konto hos Dataudveksleren](#dataudveksleren-danmark-dsb-s-tog-og-lokaltog).

* **DSB S-tog**: linjerne A, B, Bx, C, E, F og H, hver i sin egen farve, med
  linjen som etiket. Linjerne A, B, Bx, C, E og H kører alle gennem København H:
  et tog er hvidt ind mod stationen og udfyldt, når det har forladt den. Linje F
  standser aldrig dér og er altid udfyldt.
* **Lokaltog**: etiketten er linjens nummer (910, og 930 for 930R), i
  køreplanens farver, blå for R-nettets linjer og gul for de øvrige, ens i
  begge retninger.

Boksen, når du peger, giver linjen, tognummeret og endestationerne ("S-tog A
614557 · Hillerød–Hundige"). Et tog vises fra 5 minutter før afgang. Hvis
realtidstiderne stopper, kører togene videre efter køreplanen og den senest
kendte forsinkelse. Efter en genstart fortsætter integrationen fra de
realtidstider, den havde gemt. Forsinket fra 3 minutter. DSB's øvrige tog og
Danmarks øvrige baner er i
[Live Track Intercity Rail](https://github.com/StrausbergAutomationWorks/LiveTrackIntercityRail).

### VR's og HSL's nærtog (Finland)

Fra Fintraffics Digitraffic. Et tog er en tur: dets tognummer og den dag, det
begyndte. Etiketten er linjebogstavet, farvet, som HSL's kort og stationsskilte
farver linjerne: HSL-lilla, mens det næste stop er i HSL's takstzoner A til E,
VR-grøn uden for dem. Et tog på vej væk fra Helsinki er en udfyldt skive; et tog
på vej mod byen er hvidt. Et tog vises fra sin første station til sit sidste
stop og fjernes derefter. Ture på linje V uden passagerer vises som `NIS`, mens
de kører. Mellem to positioner glider et tog langs sporet. Linjerne I og P
melder ingen position i Ringbanens tunnel ved Helsinki Lufthavn, så dér flytter
integrationen toget langs sporet efter dets køreplan, indtil en virkelig
position kommer tilbage. Forsinket fra 4 minutter (VR's regel), meget forsinket
fra 8. En position, der er over 10 minutter gammel, afvises.

### Irish Rail (Irland)

Fra Irish Rails live-tjeneste, med National Transport Authoritys køreplan til
ruter og stationer. ⚠ Irish Rail melder kun et tog, når det passerer signaler,
der ligger nogle minutter fra hinanden, så hvert tog tegnes ud fra sin køreplan
og sin seneste forsinkelse, flyttet langs sin rute; Corks tog, som Irish Rail
ikke følger, kommer alene fra køreplanen. Etiketten er tognummeret uden bogstav
(P508 viser 508). Farven er linjens på Transport for Irelands netkort, byttet om
ind mod Dublin eller Cork. Forsinket fra 5 minutter (Irish Rails egen regel),
meget forsinket fra 10.

### NS Sprinter (Nederlandene)

Fra NS' køretøjsdata, med din egen nøgle. Fra 13. december 2026 er etiketten
togets linje (S41) i dens farve fra NS' linjekort, med en ring efter nuancen, og
boksen, når du peger, nævner linjen før tognummeret. Et tog uden linje beholder
sit nummer og er NS-gult med en NS-blå ring; boksen viser så "Sprinter 6632 ·
Dordrecht–Arnhem Centraal". Det er det eneste feed her, der melder et togs egen
fart og retning, og begge gives videre (`speed_kmh`, `course_deg`). Det næste
stop og forsinkelsen kommer fra OVapis køreplan. Sporet er NS' SpoorKaart,
hentet én gang om dagen; et tog glider langs det mellem positionerne, og en
position, der er mere end 1 km fra det, afvises. Forsinket fra 3 minutter (NS'
egen definition), meget forsinket fra 10.

Indtil da forbliver NS' Sprinter-tog gule med deres nummer, og boksen viser den
linje, hvert tog skal køre på ("Sprinter 5126 (S51 from 13 Dec)"); i et år efter
skiftet viser den den togserie fra 2026, som linjen har overtaget ("S51 5126
(was series 5000–5200)"). NS har omnummereret hele forbindelser til 2027, så en
linjes nummer er ikke altid dens gamle serie: serie 4000 (Uitgeest–Rotterdam
Centraal) bliver S75. Oversigten viser alle NS' linjer, deres farve og den
serie, de afløser:

![NS' linjer fra 13. december 2026, deres farver og de togserier fra 2026, de afløser](docs/nl_lines_2027.svg)

### Vy, Go-Ahead Norge og Flytoget (Norge)

Fra Entur, hver bane sin egen post. Etiketten er linjekoden (L1, L2, L4, L5,
FLY1, FLY2); tognummeret og linjens navn står i boksen, når du peger. En L-linje
har sin farve fra køreplanen, udfyldt ud fra Oslo S (Bergen på L4, Stavanger på
L5) og byttet om ind mod den. Flytoget er gråt med en orange ring mod Oslo
Lufthavn og orange med en grå ring væk fra den. Entur offentliggør hverken fart
eller retning, så pilen følger togets linje. I Oslos lange tunneler flyttes et
tog, hvis positioner stopper, langs sin linje, indtil de kommer tilbage.
Forsinket fra 4 minutter, meget forsinket fra 8.

### Renfe Cercanías og Rodalies (Spanien)

Fra Renfes åbne feed, hvert af de 15 net sin egen post. Etiketten er linjen (C5,
R2N) i linjens egen farve fra Renfes køreplan. Tognummeret og linjens navn står
i boksen, når du peger. ⚠ Renfe placerer sine tog på deres rute i stedet for med
GPS, så de holder stille og springer så. Et tog flytter sig kun fremad langs sin
egen linje: en position væk fra den, bagud langs den eller umuligt hurtig
afvises, og den seneste gode beholdes i op til 10 minutter. Et tog kaldes først
standset efter 6 minutter samme sted. Renfe offentliggør ingen regel for et
forsinket tog, så kortkortets egne tærskler gælder.

### SL Pendeltåg, Västtågen og Arlanda Express (Sverige)

Fra Trafikverket, med din egen gratis nøgle (én nøgle til alle tre). Etiketten
er tognummeret; mærket, nummeret og endestationerne står i boksen, når du peger.
SL Pendeltåg er lyserødt, Västtågen lyseblåt, Arlanda Express gult; hvert bytter
farverne om mod Stockholm C (Stockholm City for pendeltåget) eller, på en tur,
der ikke standser ved nogen af dem, mod sin største endeby. Mellem to positioner
glider et tog langs sin turs linje, og en position, der er mere end 1 km fra
den, afvises. Forsinket fra 3 minutter på SL Pendeltåg (Region Stockholms
regel), meget forsinket fra 6; forsinket fra 6 og meget forsinket fra 12 på de
to andre (Trafikverkets regel).

### Metra og South Shore Line (USA)

Metra fra sit eget feed, med din egen nøgle; South Shore Line fra det feed, ETA
SPOT offentliggør for NICTD, uden nøgle. Etiketten er tognummeret. Metra nævner
det næste stop og dets tidspunkt. South Shore Lines feed giver kun et stopnummer
og en forsinkelse, så dens køreplan giver stationen og tidspunktet. En position,
der er mere end 300 m fra enhver jernbane i North American Rail Network (USA)
eller fra banens egen rute, afvises. ⚠ Metras feed har på nogle dage knyttet få
af sine tog til en tur; resten vises så som `NIS` eller slet ikke, og kortet
ligner en stille dag. Optællingen **Trains in service** viser bagefter, hvilke
dage det var.

---

## Alle entiteter, den opretter

For hver bane:

| Entitet | Hvad den er |
|---|---|
| `sensor.<bane>_trains_in_service` | **Trains in service** (tog i drift): hvor mange tog i drift banens feed melder nu. For Metra: `sensor.metra_chicago_area_trains_in_service` |
| `sensor.<bane>_vehicles_not_in_service` | **Vehicles not in service** (ikke i drift): hvor mange køretøjer feedet melder, som ikke er i drift |
| `geo_location.<bane>_unit_…` | én pr. tog eller køretøj (`geo_location.metra_unit_8426`); den kommer og går med toget. Hver har `source: live_track_commuter_rail`, og dens tilstand er dens afstand fra dit hjem i kilometer |

Entiteternes navne er på engelsk, uanset sproget i din Home Assistant.

Hver bane kører med en kendt vognpark. En markørs entitets-ID kommer fra banen
og køretøjets nummer i feedet, aldrig fra dens etiket, så det samme køretøj får
det samme entitets-ID, hver gang det dukker op: `geo_location.metra_unit_8426`
er altid Metras vogn 8426. Markøren fjernes, når køretøjet forsvinder fra
feedet, eller efter 10 minutter henstillet, mens **Vis henstillet materiel** er
slået fra. Markørerne har intet unikt ID, ligesom ingen Live Track-kortmarkør
har, så de kan ikke omdøbes, skjules eller tildeles et område i brugerfladen. De
to sensorer har et unikt ID og kan omdøbes.

Attributter, der ændrer sig ved hver hentning, markørernes positioner og tider,
gemmes i Home Assistants historik, som for enhver entitet. De to sensorer har
ingen attributter, så de koster lidt at gemme, og de er optegnelsen over, hvor
mange tog der kørte på en dag. For at holde markørerne ude af historikken
tilføjer du dette i `configuration.yaml` og genstarter:

```yaml
recorder:
  exclude:
    entity_globs:
      - geo_location.*_unit_*
```

Har din `configuration.yaml` allerede en `recorder:`-sektion, så tilføj kun
mønstret `geo_location.*_unit_*` til den, under `exclude:` og `entity_globs:`.
Mønstret rammer kun dette moduls togmarkører. Et kort, der er sat til at tegne
historik, har så intet spor at tegne.

---

## Hvad den sender og henter

**Om din placering.** Intet. Dit hjems position bruges kun inde i din Home
Assistant, til at give hvert togs afstand. Din nøgle, hvor en bane kræver en,
sendes kun til den bane. Intet andet om dig sendes nogen steder hen. Hver
tjeneste ser din internetadresse, som enhver hjemmeside gør.

**Hvor meget.** Hvert live-feed læses ved hver hentning, som standard hvert 30.
sekund (**Opdateringsinterval**, 15 til 600 sekunder), eller sjældnere, hvor
tabellen siger det. Hvor flere Live Track-moduler læser det samme feed, læser én
fælles klient det én gang for dem alle. Målt den 19. november 2026, 02:20 til
02:40 UTC:

| Bane | Live-feed, én læsning | Køreplan |
|---|---|---|
| NSW TrainLink Intercity (Australien) | 402 KB fra fire feeds, højst én gang hvert 55. sekund | 51 MB (to køreplaner), når den ændres, tjekket dagligt |
| Queensland Rail Citytrain (Australien) | 141 KB | 42 MB, hver dag |
| Adelaide Metro (Australien) | 298 KB | 20 MB, når Adelaide Metro offentliggør en ny version |
| V/Line commuter (Australien) | 14 KB | 59 MB, når den ændres, tjekket dagligt |
| Perths tog (Australien) | intet: Perth offentliggør intet live-feed | 28 MB, når den ændres, tjekket dagligt |
| DSB S-tog, Lokaltog (Danmark), målt den 21. december 2026 | intet ved en hentning: realtidstiderne kommer, efterhånden som de ændres, cirka 1 KB i sekundet for hver bane i eftermiddagsmyldretiden | 52 MB, én fil for hele Danmark, når den ændres, tjekket dagligt; den hentede fil slettes, og 15 MB med togene gemmes |
| VR's og HSL's nærtog (Finland) | 1,1 KB komprimeret for positionerne, plus ændringerne i dagens tog én gang i minuttet | ingen fil: dagens tog kommer med live-dataene |
| Irish Rail (Irland) | 0,2 KB, højst én gang hvert 55. sekund | 6,6 MB, når den ændres, tjekket dagligt; stationslisten, 18 KB, én gang om ugen |
| NS Sprinter (Nederlandene) | 1,2 KB; forsinkelser fra OVapi, 1,6 MB, hvert 5. minut og kun, når de ændres | OVapis køreplan, 274 MB, højst én gang om ugen og kun, når den ændres; NS' sporkort, 1,3 MB, hver dag |
| Vy, Go-Ahead Norge, Flytoget (Norge) | Vy 497 KB, Go-Ahead Norge 7 KB, Flytoget 233 KB | Vy 67 MB, Go-Ahead Norge 20 MB, Flytoget 0,6 MB, når de ændres, tjekket dagligt |
| Renfe Cercanías og Rodalies (Spanien) | ét feed for alle 15 net: 26 byte, om natten, når ingen tog kører | 16 MB, hver dag |
| SL Pendeltåg, Västtågen, Arlanda Express (Sverige) | 3,7 KB første gang, derefter cirka 2 KB ændringer | intet; stationslisten, 0,15 MB, hver dag |
| Metra (USA) | 18 KB | 0,4 MB, hver dag |
| South Shore Line (USA) | under 1 KB | 0,14 MB, hver dag |

⚠ Da dette blev målt, var det dag i Australien, aften i USA og nat i Europa. Et
live-feed er mindst om natten: om dagen er de europæiske feeds større, end
tabellen viser.

**Efter en fejl.** De seneste gode positioner vises i to mislykkede læsninger
mere; derefter markeres togene som utilgængelige, indtil feedet svarer. En
køreplan, der ikke kan hentes, forsøges igen en time senere, og den kopi, du
har, bliver ved med at blive brugt. Hvis banen bliver ved med at afvise din
nøgle, beder Home Assistant om en ny.

**På disken.** Køreplanerne gemmes i Home Assistants mappe `.storage` under
navne, der begynder med `saw_`, delt med de andre Live Track-moduler, der læser
den samme bane: dem, der er mærket "når den ændres", som de blev hentet, de
øvrige som et mindre udtræk. Hvis du fjerner Live Track Commuter Rail, og intet
andet Live Track-modul bruger dem, kan du slette dem i hånden.

---

## Hjælp den med at vokse

Live Track Commuter Rail vokser stadig. Vi tilføjer baner og lande,
efterhånden som vi finder dem, og vi vil gerne vide, hvad du kunne tænke dig
næste gang.

### Foreslå noget

Mangler dit land eller din bane? Er noget forkert eller svært at forstå?
Fortæl os det på den måde, der er nemmest for dig:

* [**Udfyld en kort formular**](https://github.com/StrausbergAutomationWorks/LiveTrackCommuterRail/issues/new?template=da.yml)
  på dansk. Du skal have en gratis GitHub-konto.
* **Skriv en e-mail** til
  [StrausbergAutomationWorks@recordwise.org](mailto:StrausbergAutomationWorks@recordwise.org).
  Ingen konto nødvendig.

Uanset hvad hjælper det, hvis du fortæller os:

* hvad du gerne vil se, og hvor i verden;
* et link til, hvor dataene offentliggøres, hvis du kender et (en side med
  åbne data, et offentligt feed, en tjenestes hjemmeside): ikke nødvendigt,
  men det hjælper;
* din Home Assistants sprog, hvis problemet er formuleringen eller en
  oversættelse.

Skriv på engelsk eller på dit eget sprog, hvad der er nemmest for dig.

### Tilføj det selv, med vores hjælp

Vil du selv tilføje noget, hjælper vi dig med det, fra det første spørgsmål
til den færdige udgivelse. Du behøver ikke være udvikler for at begynde:

* **En oversættelse.** Teksterne i opsætningsdialogen er en kort liste af
  sætninger i én tekstfil. Vi viser dig hvilken fil og hvilke linjer.
* **En ny bane.** Fortæl os, hvor dataene offentliggøres. Vi kan skrive
  koden sammen eller se din igennem.
* **Test, hvor du bor.** Installer den, se på din del af kortet, og fortæl os,
  hvad der er rigtigt, og hvad der ikke er.
* **En rettelse til denne README.** Hvis et trin ikke passede med det, du så,
  så fortæl os, hvad du så.

[**Fortæl os, hvad du har i tankerne**](https://github.com/StrausbergAutomationWorks/LiveTrackCommuterRail/issues/new?template=da.yml)
eller skriv til
[StrausbergAutomationWorks@recordwise.org](mailto:StrausbergAutomationWorks@recordwise.org),
så svarer vi med de næste skridt.

---

## Sprog

Denne README: [English](README.md), **Dansk**, [Suomi](README.fi.md),
[Svenska](README.sv.md), [Norsk bokmål](README.nb.md), [Español](README.es.md),
[Nederlands](README.nl.md), [Gaeilge](README.ga.md). Hver oversat README er
komplet. Ingen af dem er endnu læst af en, der har sproget som modersmål. Er
dansk dit modersmål, så fortæl os, om denne README læser godt: se
[Hjælp den med at vokse](#hjælp-den-med-at-vokse).

Opsætningsdialogen og indstillingerne vises på din Home Assistants sprog, når
det er et af disse: English, Dansk, Suomi, Svenska, Norsk bokmål, Español,
Nederlands, Gaeilge. Ethvert andet sprog viser engelsk.

Har du fundet en fejl i en oversættelse, eller har du brug for et andet sprog?
Fortæl os det på
<https://github.com/StrausbergAutomationWorks/LiveTrackCommuterRail/issues>,
eller [oversæt det med vores hjælp](#tilføj-det-selv-med-vores-hjælp).

---

## Tak og licenser

Hver bane læses, mens integrationen kører, af din Home Assistant, fra dens eget
offentliggjorte feed; intet fra et live-feed ligger i dette repository. Hvert
tog krediterer sin kilde i sin attribut `attribution`. Hver banes vilkår binder
dig, som den, der modtager dens data.

* **Metra** (USA): GTFS-Realtime, under
  [Metras licensaftale](https://metra.com/gtfs-realtime-api-key-request-license-agreement),
  som du accepterer, når du beder om en nøgle.
* **South Shore Line** (NICTD, USA): offentligt feed og køreplan, offentliggjort
  for NICTD af ETA SPOT, uden nøgle og uden licensaftale.
* **Translink** (Queensland Government, Australien): data under CC BY 4.0
  ([åbne data](https://translink.com.au/about-translink/open-data)).
* **Fintraffic / digitraffic.fi** (Finland): data under CC BY 4.0. **HSL**
  (Finland): takstzoner, CC BY 4.0.
* **Renfe** (Spanien): data under CC BY 4.0 ([data.renfe.com](https://data.renfe.com/)), ændret.
* **Entur** (Norge): data under den norske licens for åbne offentlige data
  ([NLOD 2.0](https://data.norge.no/nlod/en/2.0)), distribueret af Entur.
* **Trafikverket** (Sverige): data under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/).
* **Irish Rail** (Irland): live-data; Irish Rail offentliggør ingen vilkår.
  Køreplan fra [National Transport Authority](https://www.transportforireland.ie/transitData/PT_Data.html)
  (Irland), CC BY 4.0.
* **NS** (Nederlandene): køretøjsdata, med din egen nøgle, fra
  [NS' API-portal](https://apiportal.ns.nl/). Køreplan og forsinkelser fra
  [OVapi](https://gtfs.ovapi.nl), CC0.
* **Rejseplanen** (Danmark): køreplan, linjer og realtidstider. Data:
  Rejseplanen ([rejseplanen.dk](https://www.rejseplanen.dk/)),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), ændret her: skåret
  ned til togene, og positioner skønnet ud fra tiderne. Realtidstiderne kommer
  gennem [Dataudveksleren](https://du-portal-ui.dataudveksler.app.vd.dk), fra
  Vejdirektoratet, med din egen konto.
* **Transport for NSW** (Australien): data under CC BY 4.0
  ([datalicens](https://opendata.transport.nsw.gov.au/datalicence)).
* **Transport Victoria** (Australien): data under CC BY 4.0
  ([åbne data](https://discover.data.vic.gov.au/dataset/gtfs-realtime)).
* **Adelaide Metro**, Department for Infrastructure and Transport, South
  Australia: data under CC BY 4.0
  ([oplysninger til udviklere](https://www.adelaidemetro.com.au/developer-info)).
* **Public Transport Authority of Western Australia**: køreplansdata, der kan
  fås gratis fra www.transperth.wa.gov.au
  ([spatial data access](https://www.transperth.wa.gov.au/About/Spatial-Data-Access)).
* **Sporfiler, der følger med i `rail/`**: North American Rail Network (United
  States Department of Transportation), offentligt eje; Fintraffics spornet,
  CC BY 4.0, ændret; Flytogets linjer fra Enturs data, NLOD 2.0, ændret; Sveriges
  linjer, lagt langs OpenStreetMap, (c) OpenStreetMaps bidragydere, ODbL 1.0;
  Statistiska centralbyråns indbyggertal, CC0. Hvad der er ændret, står i
  [ATTRIBUTION.md](ATTRIBUTION.md).
* **Kortkortet** er [LiveTrackMapCard](https://github.com/StrausbergAutomationWorks/LiveTrackMapCard),
  MIT, en kopi af [ha-map-card](https://github.com/nathan-gs/ha-map-card) af
  nathan-gs, MIT. Dets kortfliser og deres kreditering står i dets README.

Ingen af disse organisationer har lavet eller godkendt denne integration.

**Kode**: MIT, i [LICENSE](LICENSE).

**For udviklere:** hver bane er én adapter i
`custom_components/live_track_commuter_rail/operators/`; sporfilerne i `rail/`
bygges igen med scripts i `tools/` (`build_rail.py`, `build_tracks.py`,
`build_flytoget_lines.py`, `sweden_lines.py`). Testene køres med
`python -m unittest discover -s tests`.

---

## Nøgleord

Home Assistant tog · Home Assistant togsporing · live togkort · tog på kortet ·
tog i realtid · togtrafik · nærbane · S-tog · Lokaltog · DSB · Rejseplanen ·
GTFS-Realtime · Metra · South Shore Line · Renfe Cercanías · Rodalies · trenes en
tiempo real · lähijunat · HSL · VR · pendeltåg · tåg i realtid · Vy · Flytoget ·
tog i sanntid · NS · Sprinter · treinen live · Irish Rail · traenacha beo ·
Queensland Rail · Translink · NSW TrainLink · V/Line · Adelaide Metro · Perths
tog · geo_location · kortkort · Lovelace · HACS · Markedspladsen · Live Track ·
LiveTrack · StrausbergAutomationWorks

---

**Anerkendelse.** StrausbergAutomationWorks anerkender de oprindelige folk i
alle de lande og farvande, dette kort dækker, over hele verden, og viser sin
respekt for deres ældste, fortidens og nutidens.
