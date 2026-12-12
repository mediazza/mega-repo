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


def R(type, name, phone="", url="", fr=None, note=None):
    return dict(type=type, name=name, phone=phone, url=url, fr=fr or name, note=note)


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
   R("mh", "CISSS de l'Outaouais — services en dépendance", "", "https://cisss-outaouais.gouv.qc.ca"),
   R("rehab", "Centre Jellinek", "", "",
     note=("Addiction rehabilitation in the Outaouais.", "Réadaptation en dépendance en Outaouais.")),
   R("harm", "CIPTO (Centre d'intervention et de prévention en toxicomanie de l'Outaouais)", "", ""),
   R("hospital", "Hôpital de Gatineau", "", ""),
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
