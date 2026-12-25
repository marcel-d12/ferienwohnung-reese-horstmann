#!/usr/bin/env python3
"""Erzeugt die Startseite in drei Sprachen aus einer Vorlage.

    python3 build.py

Schreibt index.html (Deutsch), en/index.html und ru/index.html.
Texte nur hier ändern, nicht in den erzeugten Dateien.
Impressum und Datenschutz sind bewusst nur auf Deutsch (impressum.html, datenschutz.html).
"""
import html
import json
import os

SITE = "https://harz-zu-jeder-jahreszeit.de/"
GOATCOUNTER = "fewoharz"  # Besucherzähler (goatcounter.com, ohne Cookies); leer lassen = aus
DRAFT = False  # Entwurf: gelber Hinweis und noindex. Auf False setzen, wenn die Seite fertig ist.

# Fotos: Datei, Breite, Höhe, Bildunterschrift je Sprache (dient auch als Alt-Text in der Großansicht)
FLAT = {
    "wohnzimmer": ("wohnzimmer.jpg", 1050, 1400, {"de": "Wohnzimmer", "en": "Living room", "ru": "Гостиная"}),
    "tv": ("wohnzimmer-tv.jpg", 1050, 1400, {"de": "Fernsehecke im Wohnzimmer", "en": "TV corner in the living room", "ru": "Телевизор в гостиной"}),
    "schlafzimmer": ("schlafzimmer.jpg", 1400, 1050, {"de": "Schlafzimmer", "en": "Bedroom", "ru": "Спальня"}),
    "kueche": ("kueche.jpg", 1050, 1400, {"de": "Küche", "en": "Kitchen", "ru": "Кухня"}),
    "essecke": ("essecke.jpg", 1050, 1400, {"de": "Essecke", "en": "Dining area", "ru": "Обеденный уголок"}),
    "backofen": ("mini-backofen.jpg", 576, 768, {"de": "Kommode mit Mini-Backofen", "en": "Sideboard with mini oven", "ru": "Комод с мини-духовкой"}),
    "sitzplatz": ("balkon-sitzplatz.jpg", 1400, 933, {"de": "Balkon mit Sitzplatz", "en": "Balcony with seating", "ru": "Балкон со столиком"}),
    "balkon": ("balkon.jpg", 1050, 1400, {"de": "Balkon am Waldrand", "en": "Balcony by the forest", "ru": "Балкон у леса"}),
    "bad": ("bad.jpg", 576, 768, {"de": "Duschbad", "en": "Shower room", "ru": "Ванная с душем"}),
    "grundriss": ("grundriss.jpg", 502, 480, {"de": "Grundriss der Wohnung", "en": "Floor plan", "ru": "План квартиры"}),
    "hallenbad": ("hallenbad.jpg", 1024, 768, {"de": "Hallenbad im Haus", "en": "Indoor pool in the building", "ru": "Крытый бассейн в доме"}),
    "abends": ("hallenbad-abends.jpg", 576, 768, {"de": "Hallenbad am Abend", "en": "Indoor pool in the evening", "ru": "Бассейн вечером"}),
    "haus": ("haus.jpg", 1400, 933, {"de": "Apartmenthaus Kurhausstraße 18", "en": "Apartment building, Kurhausstraße 18", "ru": "Дом на Kurhausstraße 18"}),
}
# Räume auf der Seite, in der Reihenfolge von T[..]["rooms"]: Rasterklasse, Fotos
ROOMS = [
    ("half", ["wohnzimmer", "tv"]),
    ("half", ["schlafzimmer"]),
    ("full", ["kueche", "essecke", "backofen"]),
    ("big", ["sitzplatz", "balkon"]),
    ("narrow", ["bad"]),
]
# Titelbild je Jahreszeit; welches zuerst erscheint, entscheidet das Datum (JAHRESZEIT_JS)
SEASONS = [
    ("spring", "baumwipfelpfad.jpg", 1024, 683),
    ("summer", "see.jpg", 1400, 1050),
    ("autumn", "seilbahn.jpg", 828, 621),
    ("winter", "winter.jpg", 768, 768),
]
TRIPS = [
    ("seilbahn.jpg", 828, 621, {"de": "Burgberg-Seilbahn", "en": "Burgberg cable car", "ru": "Канатная дорога на Бургберг"}),
    ("baumwipfelpfad.jpg", 1024, 683, {"de": "Baumwipfelpfad", "en": "Treetop walk", "ru": "Тропа по верхушкам деревьев"}),
    ("radau-wasserfall.jpg", 584, 768, {"de": "Radau-Wasserfall", "en": "Radau waterfall", "ru": "Водопад Радау"}),
    ("burgruine.jpg", 1050, 1400, {"de": "Alter Baum auf der Burgruine", "en": "Old tree on the castle ruins", "ru": "Старое дерево на руинах замка"}),
    ("see.jpg", 1400, 1050, {"de": "Baden und Spazieren am See", "en": "Lakeside walks", "ru": "Прогулки у озера"}),
    ("wald.jpg", 1050, 1400, {"de": "Wandern im Wald", "en": "Hiking in the forest", "ru": "Прогулки по лесу"}),
    ("walderdbeeren.jpg", 1050, 1400, {"de": "Walderdbeeren am Wegesrand", "en": "Wild strawberries along the trail", "ru": "Земляника у тропы"}),
    ("todtenrode.jpg", 1050, 1400, {"de": "Herz in Todtenrode", "en": "Heart sculpture in Todtenrode", "ru": "Сердце в Тодтенроде"}),
]
WINTER = [
    ("winter.jpg", 768, 768, {"de": "Verschneiter Harz", "en": "The Harz in snow", "ru": "Заснеженный Гарц"}),
    ("lichterbogen.jpg", 1050, 1400, {"de": "Bad Harzburger Wintertreff", "en": "Bad Harzburg winter market", "ru": "Зимняя ярмарка в Бад-Харцбурге"}),
    ("eisbahn.jpg", 1050, 1400, {"de": "Eisbahn", "en": "Ice rink", "ru": "Каток"}),
    ("feuerzangenbowle.jpg", 1400, 933, {"de": "Feuerzangenbowle an der Eisbahn", "en": "Hot punch by the ice rink", "ru": "Пунш у катка"}),
    ("wintertreff.jpg", 1050, 1400, {"de": "Glühwein vom Wintertreff", "en": "Mulled wine at the winter market", "ru": "Глинтвейн на ярмарке"}),
    ("weihnachtsmarkt-getraenke.jpg", 1050, 1400, {"de": "Heiße Getränke am Weihnachtsmarkt", "en": "Hot drinks at the Christmas market", "ru": "Горячие напитки на рождественской ярмарке"}),
]
DIST = ["400 m", "550 m", "600 m", "900 m", "2 km", "2,1 km", "12 km", "16 km"]  # die ersten vier sind zu Fuß

T = {}

T["de"] = dict(
    lang="de", path="", up="",
    title="Ferienwohnung Reese-Horstmann · Bad Harzburg mit Hallenbad und Saunen",
    desc="Gemütliche Ferienwohnung für bis zu 4 Personen in Bad Harzburg: am Waldrand, mit Hallenbad und zwei Saunen im Haus, großem Balkon und kostenlosem Parkplatz. Direkt bei den Gastgebern anfragen.",
    draft="Entwurf – noch nicht freigegeben.",
    brand="Ferienwohnung Reese-Horstmann", brand_sub="Bad Harzburg · Harz zu jeder Jahreszeit",
    nav=["Wohnung", "Hallenbad", "Ausflüge", "Bewertungen", "Preise"], ask="Anfragen",
    hero_h1="Harz zu jeder Jahreszeit",
    hero_lead="Ruhige Ferienwohnung für bis zu 4 Personen am Waldrand von Bad Harzburg, mit Hallenbad und zwei Saunen im Haus.",
    btn_direct="Direkt anfragen", btn_view="Wohnung ansehen",
    rating="Hervorragend, 38 Bewertungen auf Booking.com",
    seasons_label="Jahreszeit wählen",
    seasons=[("Frühling", "Frisches Grün auf dem Baumwipfelpfad, danach Kaffee auf dem Balkon.", "Baumwipfelpfad in Bad Harzburg"),
             ("Sommer", "Baden und Spazieren am See, abends draußen auf dem Balkon sitzen.", "Baden und Spazieren am See"),
             ("Herbst", "Mit der Seilbahn durch bunte Wälder hinauf auf den Burgberg.", "Burgberg-Seilbahn im Herbst"),
             ("Winter", "Durch den Schnee wandern, danach in die Sauna oder zum Wintertreff.", "Verschneiter Harz")],
    facts=[("52 m²", "renoviert, 3. Etage mit Fahrstuhl"),
           ("4 Gäste", "Doppelbett und Schlafsofa"),
           ("400 m", "zu Fuß zur Sole-Therme"),
           ("0 €", "für Hallenbad, Saunen, Parkplatz und WLAN")],
    w_h2="Gemütlich und komplett ausgestattet",
    w_lead="Alle Räume sind renoviert, ein Großteil der Möbel ist neu. Nur die ganz gemütlichen sind geblieben.",
    rooms=[("Wohnzimmer", "Schlafsofa für zwei weitere Gäste, Flachbild-TV, DVD- und CD-Player."),
           ("Schlafzimmer", "Doppelbett 180 × 200 cm und ein eigener Fernseher."),
           ("Küche und Essecke", "Helle Küchenzeile mit Mini-Backofen, Mikrowelle, Kühlschrank mit Gefrierfach, Kaffeemaschine, Wasserkocher, Toaster und Eierkocher. Die Essecke lädt zum Sitzenbleiben ein."),
           ("Großer Balkon", "Süd-West-Lage mit Blick ins Grüne, der Wald beginnt gleich nebenan."),
           ("Duschbad", "Mit Haartrockner.")],
    extras_h="Das ist alles schon da",
    extras=[("Parkplatz und WLAN", "beides kostenlos, geparkt wird direkt am Haus"),
            ("Gästekarte", "kostenlos Bus fahren, vergünstigter Eintritt"),
            ("Bücher und Spiele", "dazu Ausflugstipps und Material zum Harz im Schrank"),
            ("Kissen und Decken", "Bettwäsche bringen Sie mit oder buchen das Wäschepaket"),
            ("Für den Haushalt", "Spülmittel, Seife und Reinigungsmittel"),
            ("Waschmaschine", "im Haus, gegen Gebühr")],
    pool_h2="Schwimmen, so oft Sie möchten",
    pool_lead="Hallenbad und zwei Saunen sind im selben Haus und für unsere Gäste kostenlos. Sie brauchen keine Anmeldung.",
    pool=[("7 bis 21 Uhr", "Hallenbad, täglich, mit Mittagspause"),
          ("2 Saunen", "an bestimmten Tagen geöffnet, Saunatuch bitte mitbringen"),
          ("Eigener Transponder", "damit kommen Sie jederzeit während der Öffnungszeiten hinein")],
    l_h2="Der Wald beginnt hinter dem Haus",
    l_lead="Die Wohnung liegt ruhig am Ende einer Sackgasse. Restaurants erreichen Sie zu Fuß, der Nationalpark Harz ist 2 km entfernt.",
    season=["Frühling bis Herbst", "Winter"],
    trips_h="Unsere Ausflugstipps",
    trips=["Burgberg mit Seilbahn", "Baumwipfelpfad und Baumschwebebahn", "Radau-Wasserfall und Rabenklippen",
           "Sole-Therme und Kurpark", "Goslar mit Kaiserpfalz und Altstadt", "Wandern, im Winter Skifahren"],
    dist_h=["Zu Fuß", "Etwas weiter"],
    dist=["Sole-Therme (Solebad)", "Restaurant Hexenklause", "Restaurant Salz &amp; Seele", "Restaurant Tauts",
          "Nationalpark Harz", "Bahnhof Bad Harzburg", "Goslar, Altstadt", "Bergwerk Rammelsberg (Welterbe)"],
    approx="ca.", map="Auf der Karte ansehen (OpenStreetMap)",
    s_h2="9,0 von 10 aus 38 Bewertungen",
    quotes=["„Der unkomplizierte Zugang zu dem Schwimmbad war für uns alle eine große Bereicherung.“",
            "„Zentral gelegen, sehr guter Ausgangspunkt für Ausflüge. Sauber, gut ausgestattet.“",
            "„Die Wohnung war durchweg sauber und super eingerichtet. Der Kontakt zum Vermieter war freundlich und kompetent.“"],
    scores=["Gastgeber", "Preis-Leistung", "Komfort", "Ausstattung", "Sauberkeit", "Lage"],
    s_src="Gästebewertungen auf Booking.com, Stand Oktober 2026. Ausgezeichnet mit dem Traveller Review Award 2023 von Booking.com.",
    p_h2="Direkt bei uns buchen",
    p_text="Schreiben Sie uns einfach, wann Sie kommen möchten. Wir melden uns persönlich mit Preis und Verfügbarkeit. Wer direkt bucht, zahlt keine Portalgebühr.",
    steps=[("Anfrage", "per E-Mail oder WhatsApp"), ("Bestätigung", "mit Preis von uns"),
           ("Anzahlung", "von 100 € innerhalb einer Woche"), ("Restzahlung", "30 Tage vor Anreise, per Überweisung oder PayPal"),
           ("Anreiseinfos", "und Gästekarte per Post, sobald alles bezahlt ist"),
           ("Schlüsselsafe", "Code einen Tag vor Anreise per WhatsApp")],
    info_h="Gut zu wissen",
    info=[("Preis", "auf Anfrage, je nach Saison und Dauer"),
          ("Bearbeitungsgebühr inkl. Endreinigung", "einmalig 60 € pro Aufenthalt"),
          ("Mindestaufenthalt", "2 Nächte"),
          ("Gästebeitrag (Kurtaxe) Bad Harzburg", "3 € pro Erwachsenem und Nacht, Kinder frei"),
          ("Bettwäsche und Handtücher", "bitte mitbringen oder als Wäschepaket buchen: 20 € pro Person für Bettwäsche, Handtuch und Badetuch (ohne Saunatuch)"),
          ("Parken", "kostenlos auf dem Parkplatz oder Parkdeck direkt am Haus"),
          ("Stornierung", "bis 30 Tage vor Anreise kostenlos"),
          ("Anreise", "14:00 bis 19:00 Uhr"),
          ("Abreise", "08:30 bis 10:00 Uhr"),
          ("Kinder", "ab 3 Jahren willkommen"),
          ("Rauchen", "nur auf dem Balkon"),
          ("Haustiere, Grillen, Partys", "leider nicht möglich"),
          ("Ruhezeiten", "13:00 bis 15:00 und 22:00 bis 07:00 Uhr")],
    a_h2="Wir freuen uns auf Sie",
    a_text="Ihre Gastgeber, Familie Reese. Wir wohnen in Bramsche bei Osnabrück; Bad Harzburg ist unser Ausgleich zu Job und Alltag geworden. Wir sprechen Deutsch, Englisch und Russisch.",
    mobile_label="Mobil und WhatsApp", mobile_no="0174 4283147", phone_no="05468 8068890", phone_label="Telefon", mail_label="E-Mail",
    booking_hint='Auch auf <a href="https://www.booking.com/hotel/de/ferienwohnung-reese-horstmann.de.html" rel="noopener">Booking.com</a> buchbar.',
    f_von="Anreise", f_bis="Abreise", f_erw="Erwachsene", f_kind="Kinder (ab 3 J.)", f_name="Ihr Name",
    f_msg="Nachricht (optional)", f_msg_ph="z. B. ungefähre Ankunftszeit",
    f_linen="Wäschepaket dazu (20 € pro Person)",
    btn_wa="Per WhatsApp anfragen", btn_mail="Per E-Mail anfragen",
    f_hint="Ihre Angaben werden nicht auf dieser Website gespeichert. Die Knöpfe öffnen Ihr E-Mail-Programm oder WhatsApp mit einer fertigen Nachricht.",
    legal=["Impressum", "Datenschutz"],
    visits="Besucher",
    lb=["Fotoansicht", "Schließen", "Vorheriges Foto", "Nächstes Foto"],
    js=dict(hello="Hallo Familie Reese,", interest="wir interessieren uns für Ihre Ferienwohnung in Bad Harzburg.",
            period="Zeitraum", guests="Gäste", adults="Erwachsene", child="Kind", children="Kinder",
            linen="Wäschepaket", yes="ja, bitte", night="Nacht", nights="Nächte", eur="{} €",
            fee="Bearbeitungsgebühr inkl. Endreinigung", tax="Gästebeitrag", sum="Feste Nebenkosten",
            note="Dazu kommt der Preis für die Übernachtungen, den wir Ihnen persönlich nennen.",
            err_dates="Bitte wählen Sie An- und Abreise aus.", err_min="Der Mindestaufenthalt beträgt 2 Nächte.",
            err_guests="Die Wohnung ist für höchstens 4 Personen.",
            regards="Viele Grüße", subject="Anfrage Ferienwohnung Bad Harzburg"),
)

T["en"] = dict(
    lang="en", path="en/", up="../",
    title="Holiday apartment Reese-Horstmann · Bad Harzburg with indoor pool and saunas",
    desc="Cosy holiday apartment for up to 4 guests in Bad Harzburg, Germany: by the forest, with an indoor pool and two saunas in the building, a large balcony and free parking. Contact the hosts directly.",
    draft="Draft – not yet published.",
    brand="Holiday apartment Reese-Horstmann", brand_sub="Bad Harzburg · The Harz in every season",
    nav=["Apartment", "Pool", "Days out", "Reviews", "Prices"], ask="Enquire",
    hero_h1="The Harz in every season",
    hero_lead="A quiet holiday apartment for up to 4 guests at the edge of the forest in Bad Harzburg, with an indoor pool and two saunas in the building.",
    btn_direct="Enquire directly", btn_view="See the apartment",
    rating="Excellent, 38 reviews on Booking.com",
    seasons_label="Choose a season",
    seasons=[("Spring", "Fresh green on the treetop walk, then coffee on the balcony.", "Treetop walk in Bad Harzburg"),
             ("Summer", "Swimming and walking by the lake, evenings out on the balcony.", "Lakeside walks"),
             ("Autumn", "Take the cable car up the Burgberg through golden forests.", "Burgberg cable car in autumn"),
             ("Winter", "Hike through the snow, then warm up in the sauna or at the winter market.", "The Harz in snow")],
    facts=[("52 m²", "renovated, 3rd floor with lift"),
           ("4 guests", "double bed and sofa bed"),
           ("400 m", "on foot to the brine spa"),
           ("€0", "for pool, saunas, parking and Wi-Fi")],
    w_h2="Cosy and fully equipped",
    w_lead="All rooms have been renovated and most of the furniture is new. Only the really comfortable pieces stayed.",
    rooms=[("Living room", "Sofa bed for two more guests, flat-screen TV, DVD and CD player."),
           ("Bedroom", "Double bed, 180 × 200 cm, and its own TV."),
           ("Kitchen and dining area", "Bright kitchenette with mini oven, microwave, fridge with freezer compartment, coffee maker, kettle, toaster and egg cooker. The dining area invites you to linger."),
           ("Large balcony", "Facing south-west into the greenery, with the forest right next door."),
           ("Shower room", "With hairdryer.")],
    extras_h="Already there for you",
    extras=[("Parking and Wi-Fi", "both free, parking is right by the building"),
            ("Guest card", "free buses and reduced admission"),
            ("Books and board games", "plus tips and guides for trips in the Harz"),
            ("Pillows and blankets", "bring your own bed linen or book the linen package"),
            ("Household basics", "washing-up liquid, soap and cleaning supplies"),
            ("Washing machine", "in the building, for a fee")],
    pool_h2="Swim as often as you like",
    pool_lead="The indoor pool and two saunas are in the same building and free for our guests. No booking needed.",
    pool=[("7 am to 9 pm", "indoor pool, daily, with a midday break"),
          ("2 saunas", "open on certain days, please bring a sauna towel"),
          ("Your own transponder", "lets you in at any time during opening hours")],
    l_h2="The forest starts behind the house",
    l_lead="The apartment is in a quiet spot at the end of a cul-de-sac. Restaurants are within walking distance and the Harz National Park is 2 km away.",
    season=["Spring to autumn", "Winter"],
    trips_h="Our tips for days out",
    trips=["Burgberg hill with cable car", "Treetop walk and suspended forest railway", "Radau waterfall and Rabenklippen cliffs",
           "Brine spa and spa park", "Goslar with its imperial palace and old town", "Hiking, and skiing in winter"],
    dist_h=["On foot", "A little further"],
    dist=["Brine spa (Sole-Therme)", "Restaurant Hexenklause", "Restaurant Salz &amp; Seele", "Restaurant Tauts",
          "Harz National Park", "Bad Harzburg station", "Goslar old town", "Rammelsberg mine (UNESCO World Heritage)"],
    approx="approx.", map="View on the map (OpenStreetMap)",
    s_h2="9.0 out of 10 from 38 reviews",
    quotes=["“The easy access to the swimming pool was a real highlight for all of us.”",
            "“Central location, a great base for trips. Clean and well equipped.”",
            "“The apartment was spotless and beautifully furnished. The hosts were friendly and helpful.”"],
    scores=["Host", "Value for money", "Comfort", "Facilities", "Cleanliness", "Location"],
    s_src="Guest reviews on Booking.com, translated from German, as of October 2026. Winner of the Booking.com Traveller Review Award 2023.",
    p_h2="Book directly with us",
    p_text="Just tell us when you would like to come. We will reply personally with the price and availability. Booking directly means no platform fees.",
    steps=[("Enquiry", "by email or WhatsApp"), ("Confirmation", "with the price from us"),
           ("Deposit", "of €100 within one week"), ("Balance", "30 days before arrival, by bank transfer or PayPal"),
           ("Arrival details", "and guest card by post once payment is complete"),
           ("Key safe", "code via WhatsApp one day before arrival")],
    info_h="Good to know",
    info=[("Price", "on request, depending on season and length of stay"),
          ("Service fee incl. final cleaning", "€60 once per stay"),
          ("Minimum stay", "2 nights"),
          ("Visitor tax (Kurtaxe) Bad Harzburg", "€3 per adult per night, children free"),
          ("Bed linen and towels", "please bring your own or book the linen package: €20 per person for bed linen, hand towel and bath towel (no sauna towel)"),
          ("Parking", "free, in the car park or parking deck right by the building"),
          ("Cancellation", "free up to 30 days before arrival"),
          ("Check-in", "2 pm to 7 pm"),
          ("Check-out", "8:30 am to 10 am"),
          ("Children", "welcome from age 3"),
          ("Smoking", "on the balcony only"),
          ("Pets, barbecues, parties", "not allowed"),
          ("Quiet hours", "1 pm to 3 pm and 10 pm to 7 am")],
    a_h2="We look forward to welcoming you",
    a_text="Your hosts, the Reese family. We live in Bramsche near Osnabrück; Bad Harzburg has become our place to unwind. We speak German, English and Russian.",
    mobile_label="Mobile and WhatsApp", mobile_no="+49 174 4283147", phone_no="+49 5468 8068890", phone_label="Landline", mail_label="Email",
    booking_hint='Also bookable on <a href="https://www.booking.com/hotel/de/ferienwohnung-reese-horstmann.en-gb.html" rel="noopener">Booking.com</a>.',
    f_von="Arrival", f_bis="Departure", f_erw="Adults", f_kind="Children (age 3+)", f_name="Your name",
    f_msg="Message (optional)", f_msg_ph="e.g. your approximate arrival time",
    f_linen="Add the linen package (€20 per person)",
    btn_wa="Enquire via WhatsApp", btn_mail="Enquire by email",
    f_hint="Your details are not stored on this website. The buttons open your email app or WhatsApp with a ready-made message.",
    legal=["Impressum (legal notice)", "Datenschutz (privacy)"],
    visits="Visitors",
    lb=["Photo viewer", "Close", "Previous photo", "Next photo"],
    js=dict(hello="Dear Reese family,", interest="we are interested in your holiday apartment in Bad Harzburg.",
            period="Dates", guests="Guests", adults="adults", child="child", children="children",
            linen="Linen package", yes="yes, please", night="night", nights="nights", eur="€{}",
            fee="Service fee incl. final cleaning", tax="Visitor tax", sum="Fixed extras",
            note="The price for the nights comes on top; we will send it to you personally.",
            err_dates="Please choose your arrival and departure dates.", err_min="The minimum stay is 2 nights.",
            err_guests="The apartment is for up to 4 people.",
            regards="Kind regards", subject="Enquiry holiday apartment Bad Harzburg"),
)

T["ru"] = dict(
    lang="ru", path="ru/", up="../",
    title="Апартаменты Reese-Horstmann · Бад-Харцбург, бассейн и сауны",
    desc="Уютные апартаменты для отдыха до 4 человек в Бад-Харцбурге (Германия): у леса, с крытым бассейном и двумя саунами в доме, большим балконом и бесплатной парковкой. Пишите хозяевам напрямую.",
    draft="Черновик – ещё не опубликовано.",
    brand="Апартаменты Reese-Horstmann", brand_sub="Бад-Харцбург · Гарц в любое время года",
    nav=["Квартира", "Бассейн", "Прогулки", "Отзывы", "Цены"], ask="Запрос",
    hero_h1="Гарц в любое время года",
    hero_lead="Тихая квартира для отдыха до 4 человек у самого леса в Бад-Харцбурге, с крытым бассейном и двумя саунами в доме.",
    btn_direct="Написать напрямую", btn_view="Посмотреть квартиру",
    rating="Превосходно, 38 отзывов на Booking.com",
    seasons_label="Выберите время года",
    seasons=[("Весна", "Свежая зелень на тропе по верхушкам деревьев, потом кофе на балконе.", "Тропа по верхушкам деревьев в Бад-Харцбурге"),
             ("Лето", "Купание и прогулки у озера, а вечером отдых на балконе.", "Прогулки у озера"),
             ("Осень", "По канатной дороге на гору Бургберг над золотым лесом.", "Канатная дорога на Бургберг осенью"),
             ("Зима", "Прогулка по снегу, а потом сауна или зимняя ярмарка.", "Заснеженный Гарц")],
    facts=[("52 м²", "после ремонта, 3-й этаж, есть лифт"),
           ("4 гостя", "двуспальная кровать и диван-кровать"),
           ("400 м", "пешком до соляных терм"),
           ("0 €", "за бассейн, сауны, парковку и Wi-Fi")],
    w_h2="Уютно, и есть всё необходимое",
    w_lead="Все комнаты отремонтированы, большая часть мебели новая. Остались только самые уютные вещи.",
    rooms=[("Гостиная", "Диван-кровать ещё для двух гостей, плоский телевизор, DVD- и CD-плеер."),
           ("Спальня", "Двуспальная кровать 180 × 200 см и отдельный телевизор."),
           ("Кухня и обеденный уголок", "Светлая кухня: мини-духовка, микроволновка, холодильник с морозилкой, кофеварка, чайник, тостер и яйцеварка. В обеденном уголке хочется посидеть подольше."),
           ("Большой балкон", "Выходит на юго-запад, в зелень, лес начинается совсем рядом."),
           ("Ванная с душем", "Есть фен.")],
    extras_h="Всё это уже есть",
    extras=[("Парковка и Wi-Fi", "бесплатно, парковка прямо у дома"),
            ("Карта гостя", "бесплатные автобусы, скидки на входные билеты"),
            ("Книги и настольные игры", "а также советы и материалы для поездок по Гарцу"),
            ("Подушки и одеяла", "постельное бельё возьмите с собой или закажите комплект"),
            ("Для хозяйства", "средство для мытья посуды, мыло и чистящие средства"),
            ("Стиральная машина", "в доме, платно")],
    pool_h2="Плавайте сколько угодно",
    pool_lead="Крытый бассейн и две сауны находятся в этом же доме и бесплатны для наших гостей. Записываться не нужно.",
    pool=[("С 7:00 до 21:00", "бассейн, ежедневно, с обеденным перерывом"),
          ("2 сауны", "открыты в определённые дни, полотенце для сауны возьмите с собой"),
          ("Свой транспондер", "с ним вы войдёте в любое время в часы работы")],
    l_h2="Лес начинается сразу за домом",
    l_lead="Квартира расположена в тихом месте, в конце тупиковой улицы. До ресторанов можно дойти пешком, до национального парка Гарц 2 км.",
    season=["С весны до осени", "Зима"],
    trips_h="Наши советы для прогулок",
    trips=["Гора Бургберг с канатной дорогой", "Тропа по верхушкам деревьев и подвесная дорога", "Водопад Радау и скалы Рабенклиппен",
           "Соляные термы и курортный парк", "Гослар: императорский дворец и старый город", "Пешие прогулки, зимой лыжи"],
    dist_h=["Пешком", "Чуть дальше"],
    dist=["Соляные термы (Sole-Therme)", "Ресторан Hexenklause", "Ресторан Salz &amp; Seele", "Ресторан Tauts",
          "Национальный парк Гарц", "Вокзал Бад-Харцбург", "Гослар, старый город", "Рудник Раммельсберг (наследие ЮНЕСКО)"],
    approx="ок.", map="Посмотреть на карте (OpenStreetMap)",
    s_h2="9,0 из 10 по 38 отзывам",
    quotes=["«Удобный доступ к бассейну очень порадовал всех нас.»",
            "«Центральное расположение, отличная отправная точка для поездок. Чисто, хорошо оборудовано.»",
            "«Квартира была очень чистой и прекрасно обставленной. Хозяева приветливые и компетентные.»"],
    scores=["Хозяева", "Цена/качество", "Комфорт", "Оснащение", "Чистота", "Расположение"],
    s_src="Отзывы гостей на Booking.com, перевод с немецкого, октябрь 2026. Награда Booking.com Traveller Review Award 2023.",
    p_h2="Бронируйте напрямую у нас",
    p_text="Просто напишите, когда вы хотите приехать. Мы лично ответим с ценой и наличием свободных дат. При прямом бронировании нет комиссии платформы.",
    steps=[("Запрос", "по электронной почте или в WhatsApp"), ("Подтверждение", "с ценой от нас"),
           ("Предоплата", "100 € в течение недели"), ("Остаток", "за 30 дней до заезда, банковским переводом или через PayPal"),
           ("Информация о заезде", "и карта гостя по почте после полной оплаты"),
           ("Сейф для ключей", "код в WhatsApp за день до заезда")],
    info_h="Полезно знать",
    info=[("Цена", "по запросу, в зависимости от сезона и срока"),
          ("Сервисный сбор, включая финальную уборку", "60 € единоразово за проживание"),
          ("Минимальный срок", "2 ночи"),
          ("Курортный сбор Бад-Харцбурга", "3 € со взрослого за ночь, дети бесплатно"),
          ("Постельное бельё и полотенца", "возьмите с собой или закажите комплект: 20 € на человека (постельное бельё, полотенце и банное полотенце, без полотенца для сауны)"),
          ("Парковка", "бесплатно, на стоянке или парковочной палубе рядом с домом"),
          ("Отмена", "бесплатно до 30 дней до заезда"),
          ("Заезд", "с 14:00 до 19:00"),
          ("Выезд", "с 08:30 до 10:00"),
          ("Дети", "с 3 лет"),
          ("Курение", "только на балконе"),
          ("Животные, гриль, вечеринки", "к сожалению, нельзя"),
          ("Время тишины", "с 13:00 до 15:00 и с 22:00 до 07:00")],
    a_h2="Будем рады вас видеть",
    a_text="Ваши хозяева, семья Reese. Мы живём в Брамше под Оснабрюком, а Бад-Харцбург стал для нас местом отдыха от работы и будней. Мы говорим по-немецки, по-английски и по-русски.",
    mobile_label="Мобильный и WhatsApp", mobile_no="+49 174 4283147", phone_no="+49 5468 8068890", phone_label="Телефон", mail_label="Эл. почта",
    booking_hint='Также можно забронировать на <a href="https://www.booking.com/hotel/de/ferienwohnung-reese-horstmann.ru.html" rel="noopener">Booking.com</a>.',
    f_von="Заезд", f_bis="Выезд", f_erw="Взрослые", f_kind="Дети (от 3 лет)", f_name="Ваше имя",
    f_msg="Сообщение (по желанию)", f_msg_ph="например, примерное время приезда",
    f_linen="Добавить комплект белья (20 € на человека)",
    btn_wa="Написать в WhatsApp", btn_mail="Написать на почту",
    f_hint="Ваши данные не сохраняются на этом сайте. Кнопки открывают почтовую программу или WhatsApp с готовым сообщением.",
    legal=["Impressum (выходные данные)", "Datenschutz (конфиденциальность)"],
    visits="Посетители",
    lb=["Просмотр фото", "Закрыть", "Предыдущее фото", "Следующее фото"],
    js=dict(hello="Здравствуйте, семья Reese!", interest="Нас интересуют ваши апартаменты в Бад-Харцбурге.",
            period="Даты", guests="Гости", adults="взр.", child="реб.", children="дет.",
            linen="Комплект белья", yes="да, пожалуйста", night="ноч.", nights="ноч.", eur="{} €",
            fee="Сервисный сбор, включая уборку", tax="Курортный сбор", sum="Фиксированные доплаты",
            note="К этому добавляется цена за проживание, её мы сообщим вам лично.",
            err_dates="Пожалуйста, выберите даты заезда и выезда.", err_min="Минимальный срок проживания: 2 ночи.",
            err_guests="Квартира рассчитана максимум на 4 человек.",
            regards="С уважением", subject="Запрос: апартаменты в Бад-Харцбурге"),
)

WA_ICON = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.2-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 11.9 11.9 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2s.2-1.1.1-1.2l-.5-.3z"/></svg>'
FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%2314382d'/%3E%3Cpath d='M12 46 26 24l8 12 6-8 12 18z' fill='%23ffc94d'/%3E%3C/svg%3E"
LANGS = [("de", "DE"), ("en", "EN"), ("ru", "RU")]
OG_LOCALE = {"de": "de_DE", "en": "en_GB", "ru": "ru_RU"}
SCORES = ["9,7", "9,6", "9,5", "9,3", "9,2", "9,2"]


def a(s):
    """Text für HTML-Attribute."""
    return html.escape(s, quote=True)


# Vor dem ersten Zeichnen: Jahreszeit nach Datum setzen (März–Mai, Juni–August, September–November, Dezember–Februar)
JAHRESZEIT_JS = ('document.documentElement.dataset.season='
                 '["winter","spring","summer","autumn"][Math.floor(((new Date().getMonth()+1)%12)/3)]')


def img(up, f, w, h, alt, sizes, lazy=True):
    """<img> mit den kleinen WebP-Fassungen aus fotos/klein/ (erzeugt mit bilder.py)."""
    name = f.rsplit(".", 1)[0]
    srcset = f"{up}fotos/klein/{name}-480.webp 480w"
    if w > 480:
        srcset += f", {up}fotos/klein/{name}-960.webp {min(960, w)}w"
    return (f'<img src="{up}fotos/klein/{name}-960.webp" srcset="{srcset}" sizes="{sizes}" alt="{a(alt)}" '
            f'width="{w}" height="{h}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""} decoding="async">')


def foto(up, lang, item, sizes, cls="", caption=True):
    """Foto, das per Klick groß aufgeht; ohne JavaScript öffnet der Link das Original."""
    f, w, h, cap = item
    c = cap[lang]
    return (f'<figure class="foto{" " + cls if cls else ""}" style="--r:{w / h:.3f}"><a href="{up}fotos/{f}">'
            f'{img(up, f, w, h, c, sizes)}</a>' + (f"<figcaption>{c}</figcaption>" if caption else "") + "</figure>")


def page(t):
    up, lang = t["up"], t["lang"]
    dec = (lambda s: s.replace(",", ".")) if lang == "en" else (lambda s: s)
    unit = (lambda s: s.replace("km", "км").replace("m", "м")) if lang == "ru" else (lambda s: s)
    F = lambda key, sizes, cls="", caption=True: foto(up, lang, FLAT[key], sizes, cls, caption)

    switch = " ".join(
        f'<a href="{up}{"" if code == "de" else code + "/"}" hreflang="{code}" lang="{code}"'
        + (' aria-current="true"' if code == lang else "") + f">{label}</a>"
        for code, label in LANGS)
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{code}" href="{SITE}{"" if code == "de" else code + "/"}">' for code, _ in LANGS)
    nav = "\n".join(f'      <a href="#{i}">{n}</a>'
                    for i, n in zip(("wohnung", "hallenbad", "ausfluege", "bewertungen", "preise"), t["nav"]))

    # loading="lazy" sorgt dafür, dass nur das Bild der gezeigten Jahreszeit geladen wird
    hero_imgs = "\n".join(
        f'    <figure data-s="{key}">{img(up, f, w, h, cap, "(min-width: 900px) 58vw, 100vw")}<figcaption>{cap}</figcaption></figure>'
        for (key, f, w, h), (_, _, cap) in zip(SEASONS, t["seasons"]))
    hero_btns = "\n".join(
        f'        <button type="button" data-set="{key}" aria-pressed="false">{n}</button>'
        for (key, *_), (n, _, _) in zip(SEASONS, t["seasons"]))
    hero_txt = "\n".join(
        f'        <p data-s="{key}">{txt}</p>' for (key, *_), (_, txt, _) in zip(SEASONS, t["seasons"]))

    facts = "\n".join(f"    <li><b>{k}</b> {v}</li>" for k, v in t["facts"])
    rooms = "\n".join(
        f'      <article class="room {cls}">\n        <div class="pics">'
        + "".join(F(k, "(min-width: 900px) 420px, 60vw", caption=False) for k in keys)
        + f"</div>\n        <h3>{h}</h3>\n        <p>{p}</p>\n      </article>"
        for (cls, keys), (h, p) in zip(ROOMS, t["rooms"]))
    pairs = lambda items: "\n".join(f"        <div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in items)
    strip = lambda items: "\n".join("      " + foto(up, lang, x, "(min-width: 900px) 420px, 70vw") for x in items)
    trips = "\n".join(f"          <li>{x}</li>" for x in t["trips"])
    dist = [f'<li><b>{(t["approx"] + " ") if d == "12 km" else ""}{unit(dec(d))}</b> {n}</li>'
            for n, d in zip(t["dist"], DIST)]
    scores = "\n".join(
        f'        <li><span>{n}</span><i style="--v:{float(v.replace(",", ".")) * 10:.0f}%"></i><b>{dec(v)}</b></li>'
        for n, v in zip(t["scores"], SCORES))
    quotes = "\n".join(f"      <blockquote>{q}</blockquote>" for q in t["quotes"])
    steps = "\n".join(f"      <li><b>{b}</b> {r}</li>" for b, r in t["steps"])
    erw = "".join(f"<option{' selected' if n == 2 else ''}>{n}</option>" for n in range(1, 5))
    kind = "".join(f"<option{' selected' if n == 0 else ''}>{n}</option>" for n in range(0, 4))

    ld = json.dumps({
        "@context": "https://schema.org", "@type": "VacationRental",
        "name": t["brand"], "description": t["desc"], "url": SITE + t["path"],
        "image": [SITE + "fotos/" + f for f in ("hallenbad.jpg", "wohnzimmer.jpg", "schlafzimmer.jpg", "bank-aussicht.jpg")],
        "telephone": "+49 174 4283147", "email": "harz.fewo@web.de",
        "address": {"@type": "PostalAddress", "streetAddress": "Kurhausstraße 18", "postalCode": "38667",
                    "addressLocality": "Bad Harzburg", "addressCountry": "DE"},
        "containsPlace": {"@type": "Accommodation", "occupancy": {"@type": "QuantitativeValue", "maxValue": 4},
                          "numberOfBedrooms": 1},
        "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                           for n in ("Indoor pool", "Saunas", "Free parking", "Free Wi-Fi", "Balcony")],
        "checkinTime": "14:00", "checkoutTime": "10:00", "petsAllowed": False,
    }, ensure_ascii=False)
    counter = (f'<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
               if GOATCOUNTER else "")
    draft_bar = f'<div class="draft">{t["draft"]}</div>\n\n' if DRAFT else ""
    robots = '<meta name="robots" content="noindex, nofollow">\n' if DRAFT else ""

    return f"""<!doctype html>
<html lang="{lang}" data-season="autumn">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t['title']}</title>
<meta name="description" content="{a(t['desc'])}">
{robots}<meta name="theme-color" content="#14382d">
<link rel="canonical" href="{SITE}{t['path']}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{SITE}">
<meta property="og:type" content="website">
<meta property="og:title" content="{a(t['title'])}">
<meta property="og:description" content="{a(t['desc'])}">
<meta property="og:url" content="{SITE}{t['path']}">
<meta property="og:image" content="{SITE}fotos/hallenbad.jpg">
<meta property="og:locale" content="{OG_LOCALE[lang]}">
<script>{JAHRESZEIT_JS}</script>
<script type="application/ld+json">{ld}</script>
<link rel="preload" href="{up}schriften/vollkorn-{'cyrillic' if lang == 'ru' else 'latin'}-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}style.css">
<link rel="icon" href="{FAVICON}">
{counter}
</head>
<body class="has-mbar">
<!-- Erzeugt mit build.py – Änderungen bitte dort machen. -->

{draft_bar}<header class="top">
  <div class="wrap">
    <a class="brand" href="#start">{t['brand'].replace('Reese-Horstmann', '<span>Reese-Horstmann</span>')}<small>Bad Harzburg</small></a>
    <nav class="nav">
{nav}
    </nav>
    <nav class="langs" aria-label="Sprache / Language / Язык">{switch}</nav>
    <a class="btn btn-fir btn-sm" href="#anfrage">{t['ask']}</a>
  </div>
</header>

<main id="start">

<section class="hero">
  <div class="hero-text">
    <h1>{t['hero_h1']}</h1>
    <p class="lead">{t['hero_lead']}</p>
    <div class="seasons">
      <div class="tabs" role="group" aria-label="{a(t['seasons_label'])}">
{hero_btns}
      </div>
      <div class="season-text" aria-live="polite">
{hero_txt}
      </div>
    </div>
    <div class="actions">
      <a class="btn btn-accent" href="#anfrage">{t['btn_direct']}</a>
      <a class="btn btn-line" href="#wohnung">{t['btn_view']}</a>
    </div>
    <a class="rating" href="#bewertungen"><b>{dec('9,0')}</b> {t['rating']}</a>
  </div>
  <div class="hero-pics">
{hero_imgs}
  </div>
</section>

<section class="facts">
  <ul class="wrap">
{facts}
  </ul>
</section>

<section id="wohnung">
  <div class="wrap">
    <h2>{t['w_h2']}</h2>
    <p class="lead">{t['w_lead']}</p>
    <div class="rooms">
{rooms}
    </div>
    <div class="inside">
      <div>
        <h3>{t['extras_h']}</h3>
        <dl class="pairs">
{pairs(t['extras'])}
        </dl>
      </div>
      {F("grundriss", "360px", "plan")}
    </div>
  </div>
</section>

<section id="hallenbad" class="pool">
  <div class="pool-main">{F("hallenbad", "(min-width: 900px) 58vw, 100vw", caption=False)}</div>
  <div class="pool-text">
    <h2>{t['pool_h2']}</h2>
    <p class="lead">{t['pool_lead']}</p>
    <div class="pool-more">
      <dl class="pairs">
{pairs(t['pool'])}
      </dl>
      {F("abends", "(min-width: 900px) 200px, 40vw", caption=False)}
    </div>
  </div>
</section>

<section id="ausfluege">
  <div class="wrap">
    <h2>{t['l_h2']}</h2>
    <p class="lead">{t['l_lead']}</p>
    <h3>{t['season'][0]}</h3>
    <div class="strip" style="--h:270px">
{strip(TRIPS[:4])}
    </div>
    <div class="strip" style="--h:320px">
{strip(TRIPS[4:])}
    </div>
    <h3>{t['season'][1]}</h3>
    <div class="strip" style="--h:210px">
{strip(WINTER)}
    </div>
    <div class="where">
      {F("haus", "(min-width: 900px) 300px, 100vw")}
      <div>
        <h3>{t['trips_h']}</h3>
        <ul class="tips">
{trips}
        </ul>
      </div>
      <div>
        <h3>{t['dist_h'][0]}</h3>
        <ul class="dist">{"".join(dist[:4])}</ul>
      </div>
      <div>
        <h3>{t['dist_h'][1]}</h3>
        <ul class="dist">{"".join(dist[4:])}</ul>
        <p><a href="https://www.openstreetmap.org/search?query=Kurhausstra%C3%9Fe%2018%2C%2038667%20Bad%20Harzburg" rel="noopener">{t['map']}</a></p>
      </div>
    </div>
  </div>
</section>

<section id="bewertungen" class="soft">
  <div class="wrap">
    <h2>{t['s_h2']}</h2>
    <div class="reviews">
      <ul class="scores">
{scores}
      </ul>
      <div class="quotes">
{quotes}
      </div>
    </div>
    <p class="small">{t['s_src']}</p>
  </div>
</section>

<section id="preise">
  <div class="wrap">
    <h2>{t['p_h2']}</h2>
    <p class="lead">{t['p_text']}</p>
    <ol class="steps">
{steps}
    </ol>
    <h3>{t['info_h']}</h3>
    <dl class="pairs info">
{pairs(t['info'])}
    </dl>
  </div>
</section>

<section id="anfrage" class="fir">
  <div class="wrap ask-grid">
    <div>
      <h2>{t['a_h2']}</h2>
      <p>{t['a_text']}</p>
      <dl class="pairs">
        <div><dt>{t['mobile_label']}</dt><dd><a href="tel:+491744283147">{t['mobile_no']}</a></dd></div>
        <div><dt>{t['phone_label']}</dt><dd><a href="tel:+4954688068890">{t['phone_no']}</a></dd></div>
        <div><dt>{t['mail_label']}</dt><dd><a href="mailto:harz.fewo@web.de">harz.fewo@web.de</a></dd></div>
      </dl>
      <p class="small">{t['booking_hint']}</p>
    </div>
    <form class="ask" id="ask" novalidate>
      <div class="two">
        <div><label for="von">{t['f_von']}</label><input type="date" id="von" required></div>
        <div><label for="bis">{t['f_bis']}</label><input type="date" id="bis" required></div>
      </div>
      <div class="two">
        <div><label for="erw">{t['f_erw']}</label><select id="erw">{erw}</select></div>
        <div><label for="kind">{t['f_kind']}</label><select id="kind">{kind}</select></div>
      </div>
      <label class="check"><input type="checkbox" id="linen"> {t['f_linen']}</label>
      <div id="costs" class="costs" aria-live="polite" hidden></div>
      <div><label for="name">{t['f_name']}</label><input id="name" autocomplete="name"></div>
      <div><label for="msg">{t['f_msg']}</label><textarea id="msg" placeholder="{a(t['f_msg_ph'])}"></textarea></div>
      <p id="err" class="err" role="alert" hidden></p>
      <div class="actions">
        <button class="btn btn-wa" type="button" data-send="wa">
          {WA_ICON}
          {t['btn_wa']}
        </button>
        <button class="btn btn-fir" type="button" data-send="mail">{t['btn_mail']}</button>
      </div>
      <p class="small">{t['f_hint']}</p>
    </form>
  </div>
</section>

</main>

<footer>
  <div class="wrap">
    <div>{t['brand']} · Kurhausstraße 18 · 38667 Bad Harzburg</div>
    <div><a href="{up}impressum.html">{t['legal'][0]}</a> · <a href="{up}datenschutz.html">{t['legal'][1]}</a></div>
    <div id="visits" data-gc="{GOATCOUNTER}" hidden>{t['visits']}: <span></span></div>
  </div>
</footer>

<div class="mbar">
  <a class="btn btn-wa" href="https://wa.me/491744283147" rel="noopener">{WA_ICON} WhatsApp</a>
  <a class="btn btn-fir" href="#anfrage">{t['ask']}</a>
</div>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="{a(t['lb'][0])}">
  <div class="lb-scroll"><img alt=""></div>
  <button class="x" type="button" aria-label="{a(t['lb'][1])}">×</button>
  <button class="prev" type="button" aria-label="{a(t['lb'][2])}">‹</button>
  <button class="next" type="button" aria-label="{a(t['lb'][3])}">›</button>
  <div class="cap"></div>
</div>

<script>window.FEWO = {json.dumps(t['js'], ensure_ascii=False)};</script>
<script src="{up}site.js"></script>
</body>
</html>
"""


if __name__ == "__main__":
    root = os.path.dirname(os.path.abspath(__file__))
    for code, t in T.items():
        out = os.path.join(root, t["path"], "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(page(t))
        print("geschrieben:", os.path.relpath(out, root))
