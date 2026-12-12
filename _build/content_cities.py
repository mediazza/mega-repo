"""City pages: local resources per city, grouped under the province slug (English slugs).
Each resource: R(type, name, phone, url, fr=French name, note=(en, fr)).
Only well-established public services; local phone numbers were checked in Dec 2026.
The province's own lines are added to every city page by the build."""

TYPES = {
 "crisis":   ("24/7 local crisis line for mental health and substance use emergencies.",
              "Ligne de crise locale 24 h/24 pour les urgences en santé mentale et en consommation."),
 "intake":   ("Assessment and referral to detox, treatment and counselling.",
              "Évaluation et orientation vers la désintoxication, le traitement et le counselling."),
 "hospital": ("Hospital with a 24/7 emergency department. Ask for the addiction medicine or mental health team.",
              "Hôpital avec urgence 24 h/24. Demandez l'équipe de médecine des dépendances ou de santé mentale."),
 "detox":    ("Withdrawal management (detox) to stop alcohol or drugs safely.",
              "Gestion du sevrage (désintoxication) pour arrêter l'alcool ou les drogues en sécurité."),
 "rehab":    ("Addiction treatment and rehabilitation programs.",
              "Programmes de traitement et de réadaptation en dépendance."),
 "oat":      ("Opioid agonist treatment (Suboxone, methadone) and rapid-access addiction care.",
              "Traitement par agonistes opioïdes (Suboxone, méthadone) et soins d'accès rapide en dépendance."),
 "harm":     ("Harm reduction: sterile supplies, naloxone, testing and support without judgment.",
              "Réduction des méfaits : matériel stérile, naloxone, dépistage et soutien sans jugement."),
 "mh":       ("Public mental health and substance use services for the region.",
              "Services publics de santé mentale et de dépendance de la région."),
 "counsel":  ("Walk-in or community counselling, no referral needed.",
              "Counselling sans rendez-vous ou communautaire, sans référence."),
}


def R(type, name, phone="", url="", fr=None, note=None, addr=""):
    return dict(type=type, name=name, phone=phone, url=url, fr=fr or name, note=note, addr=addr)


VCH, FH, IH, INH, NH = "https://www.vch.ca", "https://www.fraserhealth.ca", "https://www.islandhealth.ca", "https://www.interiorhealth.ca", "https://www.northernhealth.ca"
AB = "https://www.albertahealthservices.ca"
SHA = "https://www.saskhealthauthority.ca"

CITIES = {
 "british-columbia": [
  dict(slug="vancouver", name="Vancouver", auth=("Vancouver Coastal Health", VCH), res=[
   R("intake", "Access Central (Vancouver Coastal Health)", "1-866-658-1221", VCH, fr="Access Central (Vancouver Coastal Health)",
     note=("Same-day assessment and detox referral, 9 a.m. to 7:45 p.m. every day.", "Évaluation le jour même et orientation vers la désintoxication, de 9 h à 19 h 45, tous les jours.")),
   R("crisis", "Crisis Centre BC", "604-872-3311", "https://crisiscentre.bc.ca"),
   R("hospital", "St. Paul's Hospital", "", "https://www.providencehealthcare.org", fr="Hôpital St. Paul's",
     note=("Emergency department and a Rapid Access Addiction Clinic (RAAC).", "Urgence et clinique d'accès rapide en dépendance (RAAC).")),
   R("hospital", "Vancouver General Hospital", "", VCH, fr="Hôpital général de Vancouver"),
   R("harm", "Insite supervised consumption site", "", VCH, fr="Site de consommation supervisée Insite",
     note=("North America's first supervised injection site, in the Downtown Eastside.", "Premier site d'injection supervisée en Amérique du Nord, dans le Downtown Eastside.")),
  ]),
  dict(slug="surrey", name="Surrey", auth=("Fraser Health", FH), res=[
   R("crisis", "Fraser Health Crisis Line", "604-951-8855", FH, fr="Ligne de crise de Fraser Health"),
   R("mh", "Fraser Health Mental Health and Substance Use Services", "", FH, fr="Services de santé mentale et de dépendance de Fraser Health"),
   R("hospital", "Surrey Memorial Hospital", "", FH, fr="Hôpital Surrey Memorial"),
  ]),
  dict(slug="victoria", name="Victoria", auth=("Island Health", IH), res=[
   R("crisis", "Vancouver Island Crisis Line", "1-888-494-3888", "https://www.vicrisis.ca", fr="Ligne de crise de l'île de Vancouver"),
   R("mh", "Island Health Mental Health and Substance Use Services", "", IH, fr="Services de santé mentale et de dépendance d'Island Health"),
   R("hospital", "Royal Jubilee Hospital", "", IH, fr="Hôpital Royal Jubilee"),
   R("hospital", "Victoria General Hospital", "", IH, fr="Hôpital général de Victoria"),
  ]),
  dict(slug="nanaimo", name="Nanaimo", auth=("Island Health", IH), res=[
   R("crisis", "Vancouver Island Crisis Line", "1-888-494-3888", "https://www.vicrisis.ca", fr="Ligne de crise de l'île de Vancouver"),
   R("mh", "Island Health Mental Health and Substance Use Services", "", IH, fr="Services de santé mentale et de dépendance d'Island Health"),
   R("hospital", "Nanaimo Regional General Hospital", "", IH, fr="Hôpital général régional de Nanaimo"),
  ]),
  dict(slug="kelowna", name="Kelowna", auth=("Interior Health", INH), res=[
   R("crisis", "Interior Crisis Line Network", "1-888-353-2273", "", fr="Réseau de lignes de crise de l'Intérieur"),
   R("mh", "Interior Health Mental Health and Substance Use Services", "", INH, fr="Services de santé mentale et de dépendance d'Interior Health"),
   R("hospital", "Kelowna General Hospital", "", INH, fr="Hôpital général de Kelowna"),
  ]),
  dict(slug="kamloops", name="Kamloops", auth=("Interior Health", INH), res=[
   R("crisis", "Interior Crisis Line Network", "1-888-353-2273", "", fr="Réseau de lignes de crise de l'Intérieur"),
   R("mh", "Interior Health Mental Health and Substance Use Services", "", INH, fr="Services de santé mentale et de dépendance d'Interior Health"),
   R("hospital", "Royal Inland Hospital", "", INH, fr="Hôpital Royal Inland"),
  ]),
  dict(slug="prince-george", name="Prince George", auth=("Northern Health", NH), res=[
   R("crisis", "Northern BC Crisis Line", "1-888-562-1214", "", fr="Ligne de crise du Nord de la C.-B."),
   R("mh", "Northern Health Mental Health and Substance Use Services", "", NH, fr="Services de santé mentale et de dépendance de Northern Health"),
   R("hospital", "University Hospital of Northern British Columbia", "", NH, fr="Hôpital universitaire du Nord de la Colombie-Britannique"),
  ]),
 ],
 "alberta": [
  dict(slug="calgary", name="Calgary", auth=("Recovery Alberta", AB), res=[
   R("crisis", "Distress Centre Calgary", "403-266-4357", "https://www.distresscentre.com", fr="Distress Centre Calgary",
     note=("24/7 crisis support by phone, text or chat.", "Soutien en cas de crise 24 h/24 par téléphone, texto ou clavardage.")),
   R("detox", "Renfrew Recovery Centre", "", AB, fr="Renfrew Recovery Centre"),
   R("hospital", "Foothills Medical Centre", "", AB, fr="Centre médical Foothills"),
   R("hospital", "Peter Lougheed Centre", "", AB, fr="Centre Peter Lougheed"),
  ]),
  dict(slug="edmonton", name="Edmonton", auth=("Recovery Alberta", AB), res=[
   R("crisis", "Edmonton Distress Line (CMHA)", "780-482-4357", "", fr="Ligne de détresse d'Edmonton (ACSM)"),
   R("harm", "Boyle Street Community Services", "", "", fr="Boyle Street Community Services"),
   R("hospital", "Royal Alexandra Hospital", "", AB, fr="Hôpital Royal Alexandra"),
   R("hospital", "University of Alberta Hospital", "", AB, fr="Hôpital de l'Université de l'Alberta"),
  ]),
  dict(slug="red-deer", name="Red Deer", auth=("Recovery Alberta", AB), res=[
   R("hospital", "Red Deer Regional Hospital Centre", "", AB, fr="Centre hospitalier régional de Red Deer"),
  ]),
  dict(slug="lethbridge", name="Lethbridge", auth=("Recovery Alberta", AB), res=[
   R("hospital", "Chinook Regional Hospital", "", AB, fr="Hôpital régional Chinook"),
  ]),
 ],
 "saskatchewan": [
  dict(slug="saskatoon", name="Saskatoon", auth=("Saskatchewan Health Authority", SHA), res=[
   R("crisis", "Saskatoon Crisis Intervention Service", "306-933-6200", "", fr="Service d'intervention de crise de Saskatoon"),
   R("rehab", "Calder Centre", "", SHA, fr="Centre Calder",
     note=("Saskatchewan Health Authority addiction treatment centre with withdrawal management.", "Centre de traitement des dépendances de la Saskatchewan Health Authority, avec gestion du sevrage.")),
   R("harm", "Prairie Harm Reduction", "", "", fr="Prairie Harm Reduction"),
   R("hospital", "Royal University Hospital", "", SHA, fr="Hôpital Royal University"),
   R("hospital", "St. Paul's Hospital (Saskatoon)", "", SHA, fr="Hôpital St. Paul's (Saskatoon)"),
  ]),
  dict(slug="regina", name="Regina", auth=("Saskatchewan Health Authority", SHA), res=[
   R("crisis", "Regina Mobile Crisis Services", "306-757-0127", "", fr="Services mobiles de crise de Regina"),
   R("hospital", "Regina General Hospital", "", SHA, fr="Hôpital général de Regina"),
   R("hospital", "Pasqua Hospital", "", SHA, fr="Hôpital Pasqua"),
  ]),
  dict(slug="prince-albert", name="Prince Albert", auth=("Saskatchewan Health Authority", SHA), res=[
   R("crisis", "Prince Albert Mobile Crisis Unit", "306-764-1011", "", fr="Unité mobile de crise de Prince Albert",
     note=("After-hours crisis support (evenings, nights and weekends). Daytime: call 811.", "Soutien en cas de crise en dehors des heures (soirs, nuits et fins de semaine). Le jour : composez le 811.")),
   R("hospital", "Victoria Hospital (Prince Albert)", "", SHA, fr="Hôpital Victoria (Prince Albert)"),
  ]),
 ],
 "manitoba": [
  dict(slug="winnipeg", name="Winnipeg", auth=("Shared Health / Winnipeg Regional Health Authority", "https://sharedhealthmb.ca"), res=[
   R("crisis", "Klinic Crisis Line", "204-786-8686", "https://klinic.mb.ca", fr="Ligne de crise Klinic"),
   R("crisis", "Mobile Crisis Service (adults)", "204-940-1781", "", fr="Service mobile de crise (adultes)"),
   R("oat", "Rapid Access to Addictions Medicine (RAAM) clinic", "", "https://sharedhealthmb.ca", fr="Clinique d'accès rapide à la médecine des dépendances (RAAM)",
     note=("Walk in without an appointment or referral.", "Sans rendez-vous ni référence.")),
   R("detox", "Main Street Project", "", "", fr="Main Street Project",
     note=("Withdrawal management, shelter and drop-in support.", "Gestion du sevrage, hébergement d'urgence et soutien sans rendez-vous.")),
   R("hospital", "Health Sciences Centre Winnipeg", "", "https://sharedhealthmb.ca", fr="Centre des sciences de la santé de Winnipeg"),
  ]),
  dict(slug="brandon", name="Brandon", auth=("Prairie Mountain Health", "https://prairiemountainhealth.ca"), res=[
   R("crisis", "Prairie Mountain Health crisis line", "1-888-379-7699", "https://prairiemountainhealth.ca", fr="Ligne de crise de Prairie Mountain Health"),
   R("oat", "RAAM clinic Brandon", "", "https://prairiemountainhealth.ca", fr="Clinique RAAM de Brandon"),
   R("hospital", "Brandon Regional Health Centre", "", "https://prairiemountainhealth.ca", fr="Centre de santé régional de Brandon"),
  ]),
  dict(slug="thompson", name="Thompson", auth=("Northern Health Region", "https://sharedhealthmb.ca"), res=[
   R("oat", "RAAM clinic Thompson", "", "", fr="Clinique RAAM de Thompson"),
   R("hospital", "Thompson General Hospital", "", "", fr="Hôpital général de Thompson"),
  ]),
 ],
 "ontario": [
  dict(slug="toronto", name="Toronto", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("intake", "Centre for Addiction and Mental Health (CAMH)", "416-535-8501", "https://www.camh.ca", fr="Centre de toxicomanie et de santé mentale (CAMH)",
     note=("Canada's largest mental health and addiction hospital, with a 24/7 emergency department.", "Le plus grand hôpital de santé mentale et de dépendance au Canada, avec urgence 24 h/24.")),
   R("crisis", "Distress Centres of Greater Toronto", "416-408-4357", "", fr="Distress Centres of Greater Toronto"),
   R("crisis", "Gerstein Crisis Centre", "416-929-5200", "", fr="Centre de crise Gerstein"),
   R("hospital", "St. Michael's Hospital", "", "", fr="Hôpital St. Michael's"),
  ]),
  dict(slug="ottawa", name="Ottawa", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "Mental Health Crisis Line (Ottawa)", "613-722-6914", "", fr="Ligne de crise en santé mentale (Ottawa)"),
   R("crisis", "Distress Centre of Ottawa", "613-238-3311", "", fr="Centre de détresse d'Ottawa"),
   R("hospital", "The Royal Ottawa Mental Health Centre", "", "https://www.theroyal.ca", fr="Le Royal, Centre de santé mentale",
     note=("Substance use and concurrent disorders program.", "Programme de troubles liés à l'usage de substances et de troubles concomitants.")),
   R("rehab", "Rideauwood Addiction and Family Services", "", "", fr="Rideauwood Addiction and Family Services"),
   R("rehab", "Montfort Renaissance", "", "", fr="Montfort Renaissance",
     note=("French-language addiction and mental health services.", "Services en français en dépendance et en santé mentale.")),
  ]),
  dict(slug="hamilton", name="Hamilton", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "COAST Hamilton (Crisis Outreach and Support Team)", "905-972-8338", "https://www.stjoes.ca", fr="COAST Hamilton (équipe d'intervention de crise)"),
   R("hospital", "St. Joseph's Healthcare Hamilton", "", "https://www.stjoes.ca", fr="St. Joseph's Healthcare Hamilton",
     note=("Addiction services, including rapid-access addiction medicine.", "Services en dépendance, dont la médecine des dépendances en accès rapide.")),
  ]),
  dict(slug="london", name="London", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "Reach Out (London–Middlesex, Elgin, Oxford)", "519-433-2023", "https://reachout247.ca", fr="Reach Out (London–Middlesex, Elgin, Oxford)"),
   R("hospital", "London Health Sciences Centre", "", "https://www.lhsc.on.ca", fr="Centre des sciences de la santé de London"),
  ]),
  dict(slug="kitchener", name="Kitchener-Waterloo", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "Here 24/7", "1-844-437-3247", "https://here247.ca", fr="Here 24/7",
     note=("Addiction, mental health and crisis services for Waterloo-Wellington.", "Services de dépendance, de santé mentale et de crise pour Waterloo-Wellington.")),
   R("hospital", "Grand River Hospital", "", "", fr="Hôpital Grand River"),
  ]),
  dict(slug="windsor", name="Windsor", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "Hôtel-Dieu Grace Healthcare 24-hour crisis line", "519-973-4435", "https://www.hdgh.org", fr="Ligne de crise 24 h de Hôtel-Dieu Grace Healthcare"),
   R("hospital", "Windsor Regional Hospital", "", "", fr="Hôpital régional de Windsor"),
  ]),
  dict(slug="sudbury", name="Greater Sudbury", fr_name="Grand Sudbury", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "Health Sciences North Crisis Intervention", "705-675-4760", "https://hsnsudbury.ca", fr="Intervention de crise d'Horizon Santé-Nord"),
   R("hospital", "Health Sciences North", "", "https://hsnsudbury.ca", fr="Horizon Santé-Nord"),
  ]),
  dict(slug="thunder-bay", name="Thunder Bay", auth=("Ontario Health", "https://www.connexontario.ca"), res=[
   R("crisis", "CMHA Thunder Bay Crisis Line", "807-346-8282", "", fr="Ligne de crise de l'ACSM Thunder Bay",
     note=("24/7, call or text.", "24 h/24, appel ou texto.")),
   R("detox", "Balmoral Centre (St. Joseph's Care Group)", "", "https://sjcg.net", fr="Centre Balmoral (St. Joseph's Care Group)"),
   R("hospital", "Thunder Bay Regional Health Sciences Centre", "", "", fr="Centre régional des sciences de la santé de Thunder Bay"),
  ]),
 ],
 "quebec": [
  dict(slug="montreal", name="Montreal", fr_name="Montréal", auth=("CIUSSS du Centre-Sud-de-l'Île-de-Montréal", "https://ciusss-centresudmtl.gouv.qc.ca"), res=[
   R("rehab", "Centre de réadaptation en dépendance de Montréal (CRDM)", "514-385-1232", "https://ciusss-centresudmtl.gouv.qc.ca",
     note=("Public addiction centre: access desk, withdrawal management, outpatient and residential rehabilitation.", "Centre public en dépendance : guichet d'accès, gestion du sevrage, réadaptation externe et avec hébergement.")),
   R("intake", "Urgence-dépendance (CRDM)", "514-288-1515", "",
     note=("Urgent addiction assessment and referral in Montréal.", "Évaluation et orientation urgentes en dépendance à Montréal.")),
   R("intake", "Drogue : aide et référence (Montréal)", "514-527-2626", "https://www.aidedrogue.ca"),
   R("harm", "CACTUS Montréal", "", "https://cactusmontreal.org",
     note=("Supervised consumption, sterile supplies and naloxone.", "Consommation supervisée, matériel stérile et naloxone.")),
   R("rehab", "Portage", "", "https://portage.ca",
     note=("Non-profit residential addiction treatment.", "Traitement des dépendances avec hébergement, sans but lucratif.")),
   R("hospital", "Centre hospitalier de l'Université de Montréal (CHUM)", "", ""),
  ]),
  dict(slug="quebec-city", slug_fr="ville-de-quebec", name="Quebec City", fr_name="Québec (ville)", auth=("CIUSSS de la Capitale-Nationale", "https://www.ciusss-capitalenationale.gouv.qc.ca"), res=[
   R("rehab", "Centre de réadaptation en dépendance de Québec (CIUSSS de la Capitale-Nationale)", "", "https://www.ciusss-capitalenationale.gouv.qc.ca"),
   R("harm", "Point de Repères", "", "",
     note=("Harm reduction and sterile supplies in Québec City.", "Réduction des méfaits et matériel stérile à Québec.")),
   R("hospital", "CHU de Québec – Université Laval", "", ""),
  ]),
  dict(slug="laval", name="Laval", auth=("CISSS de Laval", "https://www.lavalensante.com"), res=[
   R("mh", "CISSS de Laval — services en dépendance", "", "https://www.lavalensante.com", fr="CISSS de Laval — services en dépendance"),
   R("hospital", "Hôpital de la Cité-de-la-Santé", "", ""),
  ]),
   dict(slug="gatineau", name="Gatineau", auth=("CISSS de l'Outaouais", "https://cisss-outaouais.gouv.qc.ca"), res=[
   R("rehab", "Centre de réadaptation en dépendance de l'Outaouais (Centre Jellinek)", "819-776-5584", "https://cisss-outaouais.gouv.qc.ca",
     addr="25, rue Saint-François, Gatineau (Québec) J9A 1B1",
     note=("The Outaouais public addiction centre (formerly Centre Jellinek): access desk, withdrawal management and rehabilitation. After hours: 811, option 2.",
           "Le centre public en dépendance de l'Outaouais (anciennement Centre Jellinek) : guichet d'accès, gestion du sevrage et réadaptation. Après les heures d'ouverture : 811, option 2.")),
   R("detox", "Urgences Dépendances : Dégrisement", "819-208-6317", "",
     addr="25, rue Saint-François, Gatineau (Québec) J9A 1B1",
     note=("New 24/7 addiction emergency service with a sobering unit (24 to 72 hours), an alternative to the hospital emergency room.",
           "Nouveau service d'urgence en dépendance 24 h/24 avec dégrisement (24 à 72 h), une solution de rechange à l'urgence de l'hôpital.")),
   R("harm", "CIPTO (Centre d'intervention et de prévention en toxicomanie de l'Outaouais)", "819-770-7249", "https://cipto.qc.ca",
     addr="145, rue Eddy, Gatineau (Québec)",
     note=("Harm reduction, sterile supplies, naloxone and street outreach. Call before going in person.",
           "Réduction des méfaits, matériel stérile, naloxone et travail de rue. Appelez avant de vous déplacer.")),
   R("hospital", "Hôpital de Gatineau", "819-966-6100", "https://cisss-outaouais.gouv.qc.ca", addr="909, boulevard La Vérendrye Ouest, Gatineau (Québec) J8P 7H2"),
  ]),
 dict(slug="sherbrooke", name="Sherbrooke", auth=("CIUSSS de l'Estrie – CHUS", "https://www.santeestrie.qc.ca"), res=[
   R("mh", "CIUSSS de l'Estrie – CHUS — services en dépendance", "", "https://www.santeestrie.qc.ca"),
   R("hospital", "CHUS – Hôpital Fleurimont", "", ""),
  ]),
  dict(slug="trois-rivieres", name="Trois-Rivières", auth=("CIUSSS de la Mauricie-et-du-Centre-du-Québec", "https://ciusssmcq.ca"), res=[
   R("rehab", "Centre de réadaptation en dépendance Domrémy (CIUSSS MCQ)", "", "https://ciusssmcq.ca"),
   R("hospital", "Centre hospitalier affilié universitaire régional (CHAUR)", "", ""),
  ]),
 ],
 "new-brunswick": [
  dict(slug="moncton", name="Moncton", auth=("Horizon and Vitalité health networks", "https://www.vitalitenb.ca"), res=[
   R("hospital", "The Moncton Hospital (Horizon)", "", "https://horizonnb.ca", fr="L'Hôpital de Moncton (Horizon)"),
   R("hospital", "Centre hospitalier universitaire Dr-Georges-L.-Dumont (Vitalité)", "", "https://www.vitalitenb.ca"),
   R("harm", "Ensemble Greater Moncton", "", "", fr="Ensemble Grand Moncton"),
  ]),
  dict(slug="saint-john", name="Saint John", auth=("Horizon Health Network", "https://horizonnb.ca"), res=[
   R("detox", "Ridgewood Addiction Services (Horizon)", "", "https://horizonnb.ca", fr="Services de traitement des dépendances Ridgewood (Horizon)",
     note=("Withdrawal management and addiction treatment.", "Gestion du sevrage et traitement des dépendances.")),
   R("harm", "Avenue B Harm Reduction", "", "", fr="Avenue B Harm Reduction"),
   R("hospital", "Saint John Regional Hospital", "", "https://horizonnb.ca", fr="Hôpital régional de Saint John"),
  ]),
  dict(slug="fredericton", name="Fredericton", auth=("Horizon Health Network", "https://horizonnb.ca"), res=[
   R("hospital", "Dr. Everett Chalmers Regional Hospital", "", "https://horizonnb.ca", fr="Hôpital régional Dr-Everett-Chalmers"),
  ]),
 ],
 "nova-scotia": [
  dict(slug="halifax", name="Halifax", auth=("Nova Scotia Health", "https://mha.nshealth.ca"), res=[
   R("crisis", "Mental Health Mobile Crisis Team (Halifax)", "902-429-8167", "", fr="Équipe mobile de crise en santé mentale (Halifax)"),
   R("oat", "Direction 180", "", "",
     note=("Community opioid treatment program in Halifax.", "Programme communautaire de traitement des opioïdes à Halifax.")),
   R("harm", "Mainline Needle Exchange", "", "", fr="Mainline Needle Exchange"),
   R("hospital", "QEII Health Sciences Centre (Halifax Infirmary)", "", "", fr="Centre des sciences de la santé QEII (Halifax Infirmary)"),
  ]),
  dict(slug="sydney", name="Sydney (Cape Breton)", fr_name="Sydney (Cap-Breton)", auth=("Nova Scotia Health", "https://mha.nshealth.ca"), res=[
   R("hospital", "Cape Breton Regional Hospital", "", "", fr="Hôpital régional du Cap-Breton"),
  ]),
 ],
 "prince-edward-island": [
  dict(slug="charlottetown", name="Charlottetown", auth=("Health PEI", ""), res=[
   R("rehab", "Provincial Addictions Treatment Facility (Mount Herbert)", "", "", fr="Établissement provincial de traitement des dépendances (Mount Herbert)"),
   R("hospital", "Queen Elizabeth Hospital", "", "", fr="Hôpital Queen Elizabeth"),
  ]),
  dict(slug="summerside", name="Summerside", auth=("Health PEI", ""), res=[
   R("hospital", "Prince County Hospital", "", "", fr="Hôpital du comté de Prince"),
  ]),
 ],
 "newfoundland-and-labrador": [
  dict(slug="st-johns", name="St. John's", auth=("NL Health Services", "https://nlhealthservices.ca"), res=[
   R("detox", "The Recovery Centre (St. John's)", "", "", fr="The Recovery Centre (St. John's)"),
   R("counsel", "Doorways walk-in counselling", "", "", fr="Counselling sans rendez-vous Doorways"),
   R("hospital", "Health Sciences Centre", "", "", fr="Centre des sciences de la santé"),
  ]),
  dict(slug="corner-brook", name="Corner Brook", auth=("NL Health Services", "https://nlhealthservices.ca"), res=[
   R("rehab", "Humberwood Treatment Centre", "", "", fr="Centre de traitement Humberwood",
     note=("Provincial residential addiction treatment centre.", "Centre provincial de traitement des dépendances avec hébergement.")),
   R("counsel", "Doorways walk-in counselling", "", "", fr="Counselling sans rendez-vous Doorways"),
   R("hospital", "Western Memorial Regional Hospital", "", "", fr="Hôpital régional Western Memorial"),
  ]),
 ],
 "yukon": [
  dict(slug="whitehorse", name="Whitehorse", auth=("Government of Yukon", "https://yukon.ca"), res=[
   R("mh", "Mental Wellness and Substance Use Services", "", "https://yukon.ca", fr="Services de mieux-être mental et de toxicomanie"),
   R("oat", "Referred Care Clinic", "", "", fr="Referred Care Clinic"),
   R("harm", "Blood Ties Four Directions Centre", "", "", fr="Blood Ties Four Directions Centre"),
   R("hospital", "Whitehorse General Hospital", "", "", fr="Hôpital général de Whitehorse"),
  ]),
 ],
 "northwest-territories": [
  dict(slug="yellowknife", name="Yellowknife", auth=("NWT Health and Social Services Authority", "https://www.nthssa.ca"), res=[
   R("counsel", "Community Counselling Program", "", "https://www.nthssa.ca", fr="Programme de counselling communautaire"),
   R("hospital", "Stanton Territorial Hospital", "", "", fr="Hôpital territorial Stanton"),
  ]),
 ],
 "nunavut": [
  dict(slug="iqaluit", name="Iqaluit", auth=("Government of Nunavut, Department of Health", "https://www.gov.nu.ca"), res=[
   R("mh", "Mental Health and Addictions Services (Iqaluit)", "", "https://www.gov.nu.ca", fr="Services de santé mentale et de dépendances (Iqaluit)"),
   R("hospital", "Qikiqtani General Hospital", "", "", fr="Hôpital général Qikiqtani"),
  ]),
 ],
}


# Phone numbers and addresses checked against official listings (health authority, hospital or
# government directories) in Dec. 2026. Keys: (city slug, start of the English name).
# A value of None for the phone keeps the existing one; "rename"/"fr"/"note" replace those fields.
CONTACTS = {
 ("montreal", "Centre de réadaptation en dépendance de Montréal"): dict(addr="950, rue de Louvain Est, Montréal (Québec) H2M 2E8"),
 ("montreal", "Urgence-dépendance"): dict(addr="110, rue Prince-Arthur Ouest, Montréal (Québec)"),
 ("montreal", "CACTUS"): dict(addr="1300, rue Sanguinet, Montréal (Québec)"),
 ("montreal", "Portage"): dict(phone="514-939-0202", addr="1640, rue Saint-Antoine Ouest, Montréal (Québec) H3J 1A1"),
 ("montreal", "Centre hospitalier de l'Université"): dict(phone="514-890-8000", addr="1000, rue Saint-Denis, Montréal (Québec) H2X 0C1", url="https://www.chumontreal.qc.ca"),
 ("quebec-city", "Centre de réadaptation en dépendance de Québec"): dict(addr="2525, chemin de la Canardière, Québec (Québec) G1J 2G2"),
 ("quebec-city", "Point de Repères"): dict(phone="418-648-8042", addr="225, rue Dorchester, Québec (Québec) G1K 5Z4"),
 ("quebec-city", "CHU de Québec"): dict(phone="418-525-4444", addr="Hôpital de l'Enfant-Jésus, 1401, 18e Rue, Québec (Québec) G1J 1Z4", url="https://www.chudequebec.ca"),
 ("laval", "Hôpital de la Cité-de-la-Santé"): dict(phone="450-668-1010", addr="1755, boulevard René-Laennec, Laval (Québec) H7M 3L9"),
 ("sherbrooke", "CIUSSS de l'Estrie"): dict(rename="Centre Jean-Patrice-Chiasson (réadaptation en dépendance de l'Estrie)", type="rehab",
     phone="819-821-2500", addr="1930, rue King Ouest, Sherbrooke (Québec) J1J 2E2"),
 ("sherbrooke", "CHUS"): dict(phone="819-346-1110", addr="3001, 12e Avenue Nord, Sherbrooke (Québec) J1H 5N4"),
 ("trois-rivieres", "Centre de réadaptation en dépendance Domrémy"): dict(rename="Centre de réadaptation en dépendance de Pointe-du-Lac (CIUSSS MCQ)",
     note=("Public addiction rehabilitation for Mauricie and Centre-du-Québec (formerly Domrémy). Call 811, option 2, for access.",
           "Réadaptation publique en dépendance pour la Mauricie et le Centre-du-Québec (anciennement Domrémy). Appelez le 811, option 2, pour l'accès.")),
 ("trois-rivieres", "Centre hospitalier affilié"): dict(phone="819-697-3333", addr="1991, boulevard du Carmel, Trois-Rivières (Québec) G8Z 3R9"),
 ("vancouver", "St. Paul's"): dict(phone="604-682-2344", addr="1081 Burrard Street, Vancouver, BC V6Z 1Y6"),
 ("vancouver", "Vancouver General"): dict(phone="604-875-4111", addr="855 West 12th Avenue, Vancouver, BC V5Z 1M9"),
 ("vancouver", "Insite"): dict(phone="604-687-7483", addr="139 East Hastings Street, Vancouver, BC"),
 ("surrey", "Surrey Memorial"): dict(phone="604-581-2211", addr="13750 96 Avenue, Surrey, BC V3V 1Z2"),
 ("victoria", "Royal Jubilee"): dict(phone="250-370-8000", addr="1952 Bay Street, Victoria, BC V8R 1J8"),
 ("victoria", "Victoria General"): dict(phone="250-727-4212", addr="1 Hospital Way, Victoria, BC V8Z 6R5"),
 ("nanaimo", "Nanaimo Regional"): dict(phone="250-755-7691", addr="1200 Dufferin Crescent, Nanaimo, BC V9S 2B7"),
 ("kelowna", "Kelowna General"): dict(phone="250-862-4000", addr="2268 Pandosy Street, Kelowna, BC V1Y 1T2"),
 ("kamloops", "Royal Inland"): dict(phone="250-374-5111", addr="311 Columbia Street, Kamloops, BC V2C 2T1"),
 ("prince-george", "University Hospital of Northern"): dict(phone="250-565-2000", addr="1475 Edmonton Street, Prince George, BC V2M 1S2"),
 ("calgary", "Renfrew"): dict(phone="403-297-3337", addr="1611 Remington Road NE, Calgary, AB T2E 5K6"),
 ("calgary", "Foothills"): dict(phone="403-944-1110", addr="1403 29 Street NW, Calgary, AB T2N 2T9"),
 ("calgary", "Peter Lougheed"): dict(phone="403-943-4555", addr="3500 26 Avenue NE, Calgary, AB T1Y 6J4"),
 ("edmonton", "Boyle Street"): dict(phone="780-424-4106", addr="10363 104 Street NW, Edmonton, AB T5J 1B9"),
 ("edmonton", "Royal Alexandra"): dict(phone="780-735-4111", addr="10240 Kingsway NW, Edmonton, AB T5H 3V9"),
 ("edmonton", "University of Alberta"): dict(phone="780-407-8822", addr="8440 112 Street NW, Edmonton, AB T6G 2B7"),
 ("red-deer", "Red Deer Regional"): dict(phone="403-343-4422", addr="3942 50A Avenue, Red Deer, AB T4N 4E7"),
 ("lethbridge", "Chinook Regional"): dict(phone="403-388-6111", addr="960 19 Street South, Lethbridge, AB T1J 1W5"),
 ("saskatoon", "Calder Centre"): dict(addr="2003 Arlington Avenue, Saskatoon, SK"),
 ("saskatoon", "Prairie Harm Reduction"): dict(phone="306-242-5005", addr="1516 20th Street West, Saskatoon, SK"),
 ("saskatoon", "Royal University"): dict(phone="306-655-1000", addr="103 Hospital Drive, Saskatoon, SK S7N 0W8"),
 ("saskatoon", "St. Paul's Hospital (Saskatoon)"): dict(phone="306-655-5000", addr="1702 20th Street West, Saskatoon, SK S7M 0Z9"),
 ("regina", "Regina General"): dict(phone="306-766-4444", addr="1440 14th Avenue, Regina, SK"),
 ("regina", "Pasqua"): dict(phone="306-766-2222", addr="4101 Dewdney Avenue, Regina, SK"),
 ("prince-albert", "Victoria Hospital"): dict(addr="1200 24th Street West, Prince Albert, SK S6V 5R2"),
 ("winnipeg", "Rapid Access"): dict(phone="204-560-7927", addr="Crisis Response Centre, 817 Bannatyne Avenue, Winnipeg, MB",
     note=("Walk-in addiction clinic (Suboxone, alcohol medications) on Tuesday, Wednesday and Friday; register in the morning.",
           "Clinique sans rendez-vous en dépendance (Suboxone, médicaments pour l'alcool) les mardis, mercredis et vendredis; inscription le matin.")),
 ("winnipeg", "Main Street Project"): dict(phone="204-982-8267", addr="637 Main Street, Winnipeg, MB"),
 ("winnipeg", "Health Sciences Centre"): dict(addr="820 Sherbrook Street, Winnipeg, MB"),
 ("brandon", "RAAM clinic Brandon"): dict(phone="204-578-4800", addr="7th Street Health Access Centre, 20 7th Street, Brandon, MB"),
 ("brandon", "Brandon Regional"): dict(phone="204-578-4000", addr="150 McTavish Avenue East, Brandon, MB R7A 2B3"),
 ("thompson", "RAAM clinic Thompson"): dict(phone="204-677-7300", addr="Eaglewood Treatment Centre, 90 Princeton Drive, Thompson, MB"),
 ("thompson", "Thompson General"): dict(phone="204-677-2381", addr="871 Thompson Drive South, Thompson, MB R8N 0C8"),
 ("toronto", "St. Michael's"): dict(phone="416-360-4000", addr="30 Bond Street, Toronto, ON"),
 ("ottawa", "The Royal"): dict(phone="613-722-6521", addr="1145 Carling Avenue, Ottawa, ON K1Z 7K4"),
 ("ottawa", "Rideauwood"): dict(phone="613-724-4881", addr="312 Parkdale Avenue, Ottawa, ON K1Y 4X5"),
 ("ottawa", "Montfort Renaissance"): dict(phone="613-241-5202", addr="338, chemin de Montréal, Ottawa, ON K1L 6B3",
     note=("Service Access to Recovery (SAR): assessment and referral to addiction treatment. 24/7 withdrawal management centre: 613-241-1525 (1777 Montreal Road).",
           "Service d'accès au rétablissement : évaluation et orientation en dépendance. Centre de gestion du sevrage 24 h/24 : 613-241-1525 (1777, chemin de Montréal).")),
 ("hamilton", "St. Joseph's Healthcare"): dict(phone="905-522-1155", addr="50 Charlton Avenue East, Hamilton, ON L8N 4A6"),
 ("london", "London Health Sciences"): dict(phone="519-685-8500", addr="Victoria Hospital, 800 Commissioners Road East, London, ON N6A 5W9"),
 ("kitchener", "Grand River"): dict(phone="519-742-3611", addr="835 King Street West, Kitchener, ON"),
 ("windsor", "Windsor Regional"): dict(phone="519-254-5577", addr="Ouellette Campus, 1030 Ouellette Avenue, Windsor, ON"),
 ("sudbury", "Health Sciences North"): dict(phone="705-523-7100", addr="41 Ramsey Lake Road, Sudbury, ON"),
 ("thunder-bay", "Balmoral"): dict(rename="Withdrawal Management Services (St. Joseph's Care Group)", fr="Services de gestion du sevrage (St. Joseph's Care Group)",
     addr="500 Oliver Road, Thunder Bay, ON"),
 ("thunder-bay", "Thunder Bay Regional"): dict(phone="807-684-6000", addr="980 Oliver Road, Thunder Bay, ON P7B 6V4"),
 ("moncton", "The Moncton Hospital"): dict(phone="506-857-5111", addr="135 MacBeath Avenue, Moncton, NB"),
 ("moncton", "Centre hospitalier universitaire Dr-Georges"): dict(phone="506-862-4000", addr="330, avenue Université, Moncton (N.-B.) E1C 2Z3"),
 ("moncton", "Ensemble"): dict(phone="506-859-9616", addr="80 Weldon Street, Moncton, NB"),
 ("saint-john", "Ridgewood"): dict(phone="506-674-4300", addr="416 Bay Street, Building 3, Saint John, NB"),
 ("saint-john", "Saint John Regional"): dict(phone="506-648-6000", addr="400 University Avenue, Saint John, NB"),
 ("fredericton", "Dr. Everett Chalmers"): dict(phone="506-452-5400", addr="700 Priestman Street, Fredericton, NB"),
 ("halifax", "Direction 180"): dict(phone="902-420-0566", addr="2151 Gottingen Street, Halifax, NS"),
 ("halifax", "Mainline"): dict(phone="902-423-9991", addr="5367 Cogswell Street, Halifax, NS"),
 ("halifax", "QEII"): dict(phone="902-473-2700", addr="1799 Robie Street, Halifax, NS B3H 3G1"),
 ("sydney", "Cape Breton Regional"): dict(phone="902-567-8000", addr="1482 George Street, Sydney, NS B1P 1P3"),
 ("charlottetown", "Provincial Addictions"): dict(phone="902-368-4120", addr="2814 Route 215, Mount Herbert, PE"),
 ("charlottetown", "Queen Elizabeth"): dict(phone="902-894-2111", addr="60 Riverside Drive, Charlottetown, PE C1A 8T5"),
 ("summerside", "Prince County"): dict(phone="902-438-4200", addr="65 Roy Boates Avenue, Summerside, PE C1N 2A9"),
 ("st-johns", "The Recovery Centre"): dict(phone="709-752-4980", addr="80 Charter Avenue, St. John's, NL A1B 4A4"),
 ("st-johns", "Doorways"): dict(phone="709-752-4903"),
 ("st-johns", "Health Sciences Centre"): dict(addr="300 Prince Philip Drive, St. John's, NL A1B 3V6"),
 ("corner-brook", "Humberwood"): dict(phone="709-634-4506", addr="35 Boone's Road, Corner Brook, NL A2H 7E5"),
 ("corner-brook", "Doorways"): dict(phone="709-634-4506", addr="35 Boone's Road, Corner Brook, NL A2H 7E5"),
 ("corner-brook", "Western Memorial"): dict(phone="709-637-5000", addr="100 Health Care Crescent, Corner Brook, NL A2H 0J4"),
 ("whitehorse", "Mental Wellness"): dict(phone="867-456-3838"),
 ("whitehorse", "Referred Care"): dict(phone="867-456-3838", note=("Clinic for adults with complex substance use and mental health needs; by referral from Mental Wellness and Substance Use Services.",
     "Clinique pour adultes ayant des besoins complexes en consommation et en santé mentale; sur référence des Services de mieux-être mental et de consommation.")),
 ("whitehorse", "Blood Ties"): dict(phone="867-633-2437", addr="405 Ogilvie Street, Whitehorse, YT"),
 ("whitehorse", "Whitehorse General"): dict(phone="867-393-8700", addr="5 Hospital Road, Whitehorse, YT Y1A 3H7"),
 ("yellowknife", "Stanton"): dict(phone="867-669-4111", addr="550 Byrne Road, Yellowknife, NT"),
 ("iqaluit", "Mental Health and Addictions"): dict(phone="867-975-5999"),
 ("iqaluit", "Qikiqtani"): dict(phone="867-975-8600"),
}

_hit = set()
for _cs in CITIES.values():
    for _c in _cs:
        for _r in _c["res"]:
            for (_slug, _start), _v in CONTACTS.items():
                if _c["slug"] == _slug and _r["name"].startswith(_start):
                    _hit.add((_slug, _start))
                    _v = dict(_v)
                    if "rename" in _v:
                        _r["name"] = _v.pop("rename"); _r["fr"] = _v.pop("fr", _r["name"])
                    _r.update({k: x for k, x in _v.items() if x is not None})
assert _hit == set(CONTACTS), set(CONTACTS) - _hit
