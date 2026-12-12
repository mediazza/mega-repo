"""French version of the articles and charts. Keys are the English slugs (content_articles.py);
link tokens use the English slugs and route keys too, the build maps them to French URLs.
Charts: same data as CHARTS, translated labels (same order)."""

CHARTS_FR = {
 "opioid-deaths": dict(title="Décès apparemment liés à une intoxication aux opioïdes au Canada, par année",
   unit="décès", source="Agence de la santé publique du Canada, Méfaits associés aux opioïdes et aux stimulants au Canada",
   note="Valeurs arrondies à la centaine près et sujettes à révision; consultez le tableau de bord de l'ASPC pour les chiffres à jour."),
 "auds-dsm": dict(title="Sévérité du trouble lié à l'usage d'alcool selon le nombre de critères du DSM-5 (sur 11)",
   labels=["Léger", "Modéré", "Sévère"], disp=["2 ou 3 critères", "4 ou 5 critères", "6 critères ou plus"],
   unit="critères", source="American Psychiatric Association, DSM-5-TR", note="Les barres indiquent le haut de chaque intervalle."),
 "alcohol-guidance": dict(title="Repères canadiens sur l'alcool et la santé : risque selon le nombre de verres standard par semaine",
   labels=["Risque faible", "Risque modéré", "Risque de plus en plus élevé"], disp=["2 ou moins", "3 à 6", "7 ou plus"],
   unit="verres par semaine", source="Centre canadien sur les dépendances et l'usage de substances (CCDUS), 2023",
   note="Les barres indiquent le haut de chaque intervalle (7 et plus affiché à 10). Un verre standard = 13,45 g d'alcool."),
 "alcohol-withdrawal-timeline": dict(title="Apparition habituelle des symptômes de sevrage d'alcool (heures après le dernier verre)",
   labels=["Tremblements, anxiété, sueurs, nausées", "Convulsions de sevrage", "Hallucinose alcoolique", "Delirium tremens"],
   unit="heures", source="Évolution clinique typique (p. ex. ligne directrice de l'ASAM sur la prise en charge du sevrage d'alcool, 2020)",
   note="Intervalles typiques; le moment varie selon la personne, la quantité d'alcool et les autres problèmes de santé."),
 "opioid-withdrawal-timeline": dict(title="Évolution typique du sevrage d'opioïdes (heures après la dernière dose)",
   labels=["Opioïdes à courte action (héroïne, oxycodone) : début", "Courte action : pic des symptômes", "Courte action : fin de la phase aiguë", "Méthadone : début", "Méthadone : phase aiguë"],
   unit="heures", source="Évolution clinique typique (p. ex. ligne directrice nationale du CRISM sur la prise en charge clinique du trouble lié à l'usage d'opioïdes)",
   note="Intervalles typiques. Le sevrage du fentanyl peut commencer plus tard et durer plus longtemps qu'avec les autres opioïdes à courte action."),
 "oat-mortality": dict(title="Décès pour 1 000 années-personnes, en traitement par agonistes opioïdes et hors traitement",
   labels=["Méthadone — hors traitement", "Méthadone — en traitement", "Buprénorphine — hors traitement", "Buprénorphine — en traitement"],
   disp=["36,1", "11,3", "9,5", "4,3"],
   unit="décès pour 1 000 années-personnes", source="Sordo L et al. Mortality risk during and after opioid substitution treatment. BMJ 2017;357:j1550",
   note="Mortalité toutes causes confondues, études de cohorte regroupées."),
 "who-alcohol-deaths": dict(title="Décès attribuables à l'alcool dans le monde en 2019, selon la cause",
   labels=["Maladies non transmissibles", "Traumatismes", "Maladies transmissibles"], disp=["1,6 million", "724 000", "284 000"],
   unit="millions de décès", source="Organisation mondiale de la Santé, Rapport de situation mondial sur l'alcool, la santé et le traitement des troubles liés à l'usage de substances, 2024",
   note="Les maladies non transmissibles comprennent environ 474 000 décès cardiovasculaires et 401 000 décès par cancer."),
 "stimulant-timeline": dict(title="Phases typiques du sevrage de stimulants (jours après la dernière consommation)",
   labels=["Crash : épuisement, humeur basse, hypersomnie", "Sevrage : envies, irritabilité, sommeil perturbé", "Extinction : envies intermittentes"],
   unit="jours", source="Évolution clinique typique du sevrage de cocaïne et de méthamphétamine",
   note="Les envies peuvent revenir pendant des mois, surtout avec les déclencheurs et le stress."),
 "benzo-taper": dict(title="Exemple seulement : dose de diazépam pendant une diminution graduelle (mg/jour, toutes les 2 semaines)",
   labels=["Début", "Sem. 2", "Sem. 4", "Sem. 6", "Sem. 8", "Sem. 10", "Sem. 12", "Sem. 14", "Sem. 16"],
   unit="mg/jour", source="Calendrier illustratif inspiré de l'approche du Manuel Ashton (réductions d'environ 10 %)",
   note="Illustratif, ce n'est pas une ordonnance. Le rythme est fixé avec le prescripteur et ralenti si des symptômes de sevrage apparaissent."),
 "cannabis-risk": dict(title="Proportion approximative des personnes qui consomment du cannabis qui développent un trouble lié à son usage",
   labels=["Ensemble des personnes qui consomment", "Début à l'adolescence"], disp=["environ 1 sur 10", "environ 1 sur 6"],
   unit="%", source="Volkow ND et al. Adverse health effects of marijuana use. NEJM 2014;370:2219-27",
   note="Le risque est plus élevé avec un usage quotidien et des produits à forte teneur en THC."),
 "care-intensity": dict(title="Heures typiques de traitement structuré par semaine, selon le niveau de soins",
   labels=["Counselling externe", "Programme externe intensif", "Traitement de jour", "Traitement en résidence"], disp=["1 à 2 h", "9 à 19 h", "20 h et plus", "24 h/24, 7 j/7"],
   unit="heures par semaine", source="Adapté des niveaux de soins des critères de l'ASAM",
   note="Les intervalles varient selon le programme et la province."),
 "relapse-rates": dict(title="Taux de rechute : dépendance comparée à d'autres maladies chroniques",
   labels=["Diabète de type 1", "Dépendance aux drogues", "Hypertension", "Asthme"], disp=["30 à 50 %", "40 à 60 %", "50 à 70 %", "50 à 70 %"],
   unit="%", source="National Institute on Drug Abuse (NIDA), Drugs, Brains, and Behavior: The Science of Addiction; McLellan AT et al., JAMA 2000",
   note="Les barres indiquent le haut de chaque intervalle."),
}

A_FR = {
 "opioid-crisis-in-canada": dict(slug="crise-des-opioides-au-canada", cat="Opioïdes",
  title="La crise des opioïdes au Canada : décès, fentanyl et solutions",
  desc="La crise des opioïdes au Canada : décès par année, rôle du fentanyl, personnes touchées et ce qui fonctionne (naloxone, TAO, réduction des méfaits).",
  stats=[("50 000+", "décès apparemment liés aux opioïdes au Canada depuis 2016"), ("≈ 22", "décès par jour liés aux opioïdes en 2023"), ("≈ 8 sur 10", "décès liés aux opioïdes impliquant le fentanyl")],
  body="""
<h2>Quelle est la gravité de la crise des opioïdes?</h2>
<p>Depuis 2016, plus de 50 000 personnes au Canada sont mortes d'une intoxication apparente aux opioïdes — davantage que dans les accidents de la route au cours de la même période. Les décès ont bondi pendant la pandémie de COVID-19, quand l'approvisionnement est devenu plus toxique et les services plus difficiles d'accès, et sont restés près des sommets jusqu'en 2023.</p>
[[chart:opioid-deaths]]
<h2>Pourquoi le fentanyl a tout changé</h2>
<p>Le fentanyl est un opioïde de synthèse environ 50 à 100 fois plus puissant que la morphine. De minuscules écarts de dose séparent une quantité « habituelle » d'une quantité mortelle, et le fentanyl et ses analogues (et de plus en plus des sédatifs comme la xylazine et des drogues apparentées aux benzodiazépines) contaminent maintenant une grande partie de l'approvisionnement non réglementé. Environ 8 décès sur 10 liés aux opioïdes impliquent le fentanyl, et beaucoup impliquent aussi des stimulants comme la méthamphétamine ou la cocaïne.</p>
<h2>Qui est le plus touché</h2>
<p>La plupart des personnes qui meurent sont des hommes, et la plupart ont entre 20 et 59 ans — souvent des adultes en âge de travailler qui consomment seuls. La Colombie-Britannique, l'Alberta et l'Ontario comptent le plus de décès, mais chaque province et territoire est touché. Beaucoup de décès suivent une période de baisse de la tolérance, comme une sortie de prison, un congé de l'hôpital ou un séjour en désintoxication.</p>
<h2>Ce qui fonctionne</h2>
<ul>
<li>La <strong>naloxone</strong> renverse une surdose d'opioïdes en quelques minutes. Apprenez les étapes dans notre [[a:naloxone-overdose-response|guide sur la naloxone]].</li>
<li>Le <strong>traitement par agonistes opioïdes (TAO)</strong> avec la [[a:suboxone-buprenorphine-treatment|buprénorphine (Suboxone)]] ou la [[a:methadone-treatment|méthadone]] réduit de plus de moitié le risque de décès.</li>
<li><strong>Ne jamais consommer seul</strong> : les sites de consommation supervisée et le Service national d'intervention en cas de surdose (1-888-688-6677) envoient de l'aide si une personne cesse de répondre.</li>
<li>Les services d'<strong>analyse de drogues</strong> détectent le fentanyl et d'autres contaminants avant la consommation.</li>
</ul>
<p>La Loi sur les bons samaritains secourant les victimes de surdose protège les personnes qui appellent le 911 lors d'une surdose contre les accusations de simple possession. Si vous ou un proche consommez des opioïdes, trouvez un traitement sur la [[t:provinces|page de ressources de votre province]].</p>
"""),
 "alcohol-use-disorder": dict(slug="trouble-lie-a-l-usage-d-alcool", cat="Alcool",
  title="Trouble lié à l'usage d'alcool : signes, risques et diagnostic",
  desc="Les 11 critères du DSM-5 pour le trouble lié à l'usage d'alcool, de léger à sévère, les repères canadiens de 2023, et quand il est dangereux d'arrêter seul.",
  stats=[("2 ou moins", "verres par semaine : risque faible selon les repères canadiens de 2023"), ("11", "critères du DSM-5 pour le trouble lié à l'usage d'alcool"), ("6+", "critères remplis : trouble sévère")],
  body="""
<h2>Qu'est-ce que le trouble lié à l'usage d'alcool?</h2>
<p>Le trouble lié à l'usage d'alcool (TUA) est un problème de santé dans lequel une personne continue de boire malgré les torts causés à sa santé, à ses relations ou à ses responsabilités. Il va de léger à sévère et se traite. Ce n'est pas un échec moral : la génétique, le stress, les traumatismes, la santé mentale et l'environnement influencent tous le risque.</p>
<h2>Les 11 critères du DSM-5</h2>
<p>Au cours des 12 derniers mois, la personne a-t-elle :</p>
<ul>
<li>Bu plus, ou plus longtemps, que prévu?</li><li>Voulu ou tenté de diminuer sans succès?</li><li>Passé beaucoup de temps à boire ou à s'en remettre?</li><li>Eu des envies irrépressibles (craving)?</li><li>Manqué à ses obligations au travail, à l'école ou à la maison?</li><li>Continué de boire malgré des problèmes relationnels?</li><li>Abandonné des activités importantes?</li><li>Bu dans des situations dangereuses, comme au volant?</li><li>Continué de boire malgré des problèmes de santé physique ou mentale?</li><li>Eu besoin de plus d'alcool pour le même effet (tolérance)?</li><li>Eu des symptômes de sevrage, ou bu pour les soulager?</li>
</ul>
[[chart:auds-dsm]]
<h2>Combien, c'est trop?</h2>
<p>Les Repères canadiens sur l'alcool et la santé (2023) ont remplacé les anciennes limites de consommation à faible risque. Toute consommation comporte un certain risque, et ce risque augmente avec chaque verre supplémentaire :</p>
[[chart:alcohol-guidance]]
<p>Des outils de dépistage aident à chiffrer le risque : les questionnaires [[t:tool:audit-c|AUDIT-C]] et [[t:tool:cage|CAGE]] prennent moins de deux minutes. Utilisez notre [[t:tool:drinks|calculateur de verres standard]] pour convertir la bière, le vin et les spiritueux en verres standard.</p>
<h2>Pourquoi arrêter brusquement peut être dangereux</h2>
<p>Les personnes qui boivent beaucoup chaque jour peuvent développer un [[a:alcohol-withdrawal-symptoms|sevrage d'alcool]] sévère, avec convulsions et delirium tremens. N'arrêtez jamais brusquement sans avis médical si vous buvez tous les jours, si vous avez déjà eu un sevrage ou si vous tremblez le matin. Un service de gestion du sevrage (désintoxication) peut rendre l'arrêt sécuritaire.</p>
<h2>Le traitement fonctionne</h2>
<p>Les options efficaces comprennent le counselling (entretien motivationnel, thérapie cognitivo-comportementale), le soutien par les pairs et des médicaments comme la naltrexone et l'acamprosate. Voyez les [[a:addiction-treatment-options|options de traitement des dépendances]] et les perspectives à long terme dans [[a:addiction-recovery-and-relapse|rétablissement et rechute]].</p>
"""),
 "alcohol-withdrawal-symptoms": dict(slug="sevrage-alcool-symptomes", cat="Alcool",
  title="Sevrage d'alcool : symptômes, évolution, convulsions et DT",
  desc="Le sevrage d'alcool heure par heure, le risque de convulsions et de delirium tremens, et le rôle de la CIWA-Ar, de la PAWSS et de la thiamine.",
  stats=[("6 à 12 h", "après le dernier verre, les premiers symptômes apparaissent souvent"), ("48 à 96 h", "la période habituelle du delirium tremens"), ("PAWSS ≥ 4", "risque élevé de sevrage compliqué")],
  body="""
<h2>Pourquoi le sevrage se produit</h2>
<p>L'alcool ralentit le cerveau. Avec une consommation forte et quotidienne, le cerveau s'adapte en augmentant ses systèmes excitateurs. Quand l'alcool cesse brusquement, cet état de surexcitation se révèle — tremblements, anxiété, cœur qui s'emballe et, au pire, convulsions et délirium.</p>
<h2>Évolution du sevrage d'alcool</h2>
[[chart:alcohol-withdrawal-timeline]]
<ul>
<li><strong>6 à 36 heures :</strong> tremblements, sueurs, anxiété, nausées, maux de tête, insomnie, pouls rapide.</li>
<li><strong>6 à 48 heures :</strong> des convulsions de sevrage généralisées peuvent survenir — parfois comme premier signe.</li>
<li><strong>12 à 48 heures :</strong> hallucinations (souvent visuelles ou tactiles) avec un esprit clair.</li>
<li><strong>48 à 96 heures :</strong> delirium tremens : confusion, agitation, fièvre, instabilité autonomique sévère. Le DT est une urgence médicale.</li>
</ul>
<h2>Qui est à risque de sevrage sévère?</h2>
<p>Un épisode antérieur de sevrage, de convulsions ou de DT; une consommation quotidienne forte et prolongée; l'âge avancé; une maladie du foie; et l'usage d'autres sédatifs augmentent le risque. La [[t:tool:pawss|PAWSS]] prédit le sevrage compliqué avant qu'il commence — un score de 4 ou plus signifie un risque élevé.</p>
<h2>Comment le sevrage est mesuré et traité</h2>
<p>Les infirmières cotent les symptômes avec l'échelle [[t:tool:ciwa-ar|CIWA-Ar]] et donnent un médicament — habituellement une benzodiazépine — quand le score augmente. La thiamine (vitamine B1) est donnée avant le glucose pour prévenir l'[[a:health-complications-of-alcohol|encéphalopathie de Wernicke]]. Vous pouvez calculer la CIWA-Ar instantanément avec notre [[t:tool:ciwa-ar|calculateur CIWA-Ar]].</p>
<h2>Quand obtenir de l'aide d'urgence</h2>
<p>Appelez le 911 en cas de convulsion, de confusion, d'hallucinations, de douleur thoracique, de pouls ou de fièvre très élevés, ou si la personne ne garde pas les liquides. Pour planifier une désintoxication sécuritaire, trouvez un service de gestion du sevrage dans votre [[t:provinces|province]].</p>
"""),
 "opioid-withdrawal-timeline": dict(slug="sevrage-opioides-symptomes", cat="Opioïdes",
  title="Sevrage d'opioïdes : symptômes, évolution et traitement",
  desc="Le sevrage d'opioïdes jour après jour (fentanyl, héroïne, oxycodone, méthadone), le score COWS, et pourquoi le TAO est plus sûr qu'un sevrage seul.",
  stats=[("8 à 24 h", "début après des opioïdes à courte action"), ("36 à 72 h", "moment habituel du pic des symptômes"), ("COWS ≥ 8", "seuil courant pour commencer la buprénorphine")],
  body="""
<h2>À quoi ressemble le sevrage d'opioïdes</h2>
<p>Le sevrage d'opioïdes est très pénible — courbatures, frissons et sueurs, bâillements, nez qui coule et larmoiement, chair de poule, crampes abdominales, vomissements, diarrhée, anxiété et envies intenses. Il met rarement la vie en danger chez un adulte en bonne santé, mais les vomissements et la diarrhée peuvent causer une déshydratation dangereuse.</p>
<h2>Évolution</h2>
[[chart:opioid-withdrawal-timeline]]
<p>Le fentanyl s'accumule dans les graisses : le sevrage peut commencer plus tard et durer plus longtemps, et l'induction standard à la buprénorphine peut être plus difficile. Les approches de « micro-induction » à faibles doses aident.</p>
<h2>Le plus grand danger : la perte de tolérance</h2>
<p>Après quelques jours sans opioïdes, la tolérance chute rapidement. Consommer la même quantité qu'avant peut alors être mortel. C'est pourquoi un sevrage seul, sans traitement continu, est associé à un risque plus élevé de décès par surdose. Ayez toujours de la [[a:naloxone-overdose-response|naloxone]] sur vous.</p>
<h2>Mesurer le sevrage : la COWS</h2>
<p>Les cliniciens utilisent l'[[t:tool:cows|échelle clinique de sevrage des opiacés (COWS)]], un score de 0 à 48 en 11 items. Les patients peuvent aussi s'auto-évaluer avec la [[t:tool:sows|SOWS]]. Une COWS de 8 ou plus avec des signes objectifs sert couramment de seuil pour commencer la buprénorphine.</p>
<h2>Se traiter plutôt que « passer au travers »</h2>
<p>Les lignes directrices canadiennes recommandent la [[a:suboxone-buprenorphine-treatment|buprénorphine-naloxone (Suboxone)]] en premier choix, et la [[a:methadone-treatment|méthadone]] comme solution de rechange. Des médicaments de confort (clonidine, antinauséeux, antidiarrhéiques) soulagent les symptômes. Des cliniques d'accès rapide dans la plupart des provinces peuvent commencer le traitement le jour même — voyez votre [[t:provinces|province]].</p>
"""),
 "suboxone-buprenorphine-treatment": dict(slug="suboxone-buprenorphine-traitement", cat="Traitement",
  title="Suboxone (buprénorphine) : fonctionnement, début et sécurité",
  desc="Comment le Suboxone traite la dépendance aux opioïdes, pourquoi il est le premier choix au Canada, induction, microdosage, injection mensuelle et sécurité.",
  stats=[("1er choix", "de traitement du trouble lié aux opioïdes au Canada"), ("> 50 %", "de baisse du risque de décès en traitement"), ("Mensuel", "option injectable (Sublocade) offerte")],
  body="""
<h2>Qu'est-ce que le Suboxone?</h2>
<p>Le Suboxone est une pellicule ou un comprimé qui fond sous la langue et qui combine la <strong>buprénorphine</strong>, un agoniste opioïde partiel, et la <strong>naloxone</strong>, qui décourage l'injection. La buprénorphine se lie fortement aux récepteurs opioïdes : elle soulage le sevrage et les envies tout en bloquant l'effet des autres opioïdes.</p>
<h2>Pourquoi c'est le premier choix</h2>
<p>Comme c'est un agoniste partiel, la buprénorphine a un « effet plafond » sur la dépression respiratoire, ce qui rend la surdose beaucoup moins probable qu'avec les agonistes complets. La ligne directrice nationale (CRISM, 2018) recommande la buprénorphine-naloxone comme premier traitement du trouble lié à l'usage d'opioïdes. Les doses à emporter arrivent plus tôt qu'avec la méthadone.</p>
[[chart:oat-mortality]]
<h2>Commencer le traitement (induction)</h2>
<p>Une induction standard attend que la personne soit en sevrage modéré — habituellement un score [[t:tool:cows|COWS]] de 8 à 12 ou plus avec des signes objectifs — car la buprénorphine prise trop tôt peut déclencher un « sevrage précipité ». Avec le fentanyl, beaucoup de cliniciens utilisent maintenant le <strong>microdosage</strong> (méthode bernoise) : de très petites doses commencées pendant que la personne continue de consommer, augmentées sur plusieurs jours, ce qui évite le sevrage.</p>
<h2>Formes offertes au Canada</h2>
<ul><li>Buprénorphine-naloxone sublinguale quotidienne (Suboxone et génériques).</li><li>Injection mensuelle de buprénorphine à libération prolongée (Sublocade), qui élimine la prise quotidienne.</li></ul>
<h2>Effets secondaires et sécurité</h2>
<p>Les effets courants sont la constipation, les maux de tête, les sueurs et les nausées. La combinaison avec l'alcool, les benzodiazépines ou d'autres sédatifs augmente le risque de surdose. Le traitement est à long terme : l'arrêter tôt augmente fortement le risque de rechute et de surdose.</p>
<p>Comparez avec le [[a:methadone-treatment|traitement à la méthadone]], lisez sur le [[a:opioid-withdrawal-timeline|sevrage d'opioïdes]] et trouvez une clinique dans votre [[t:provinces|province]].</p>
"""),
 "methadone-treatment": dict(slug="traitement-methadone", cat="Traitement",
  title="Traitement à la méthadone pour la dépendance aux opioïdes",
  desc="La méthadone expliquée : prise quotidienne et doses à emporter, ajustement sécuritaire, effets secondaires, QT, interactions et comparaison avec le Suboxone.",
  stats=[("≈ 3×", "moins de décès en traitement que hors traitement"), ("24 à 36 h", "une seule dose contrôle le sevrage"), ("Quotidien", "dose prise devant le pharmacien au début, puis doses à emporter")],
  body="""
<h2>Qu'est-ce que la méthadone?</h2>
<p>La méthadone est un agoniste opioïde complet à longue action, pris une fois par jour sous forme liquide. Une dose stable prévient le sevrage et les envies pendant 24 à 36 heures, sans les hauts et les bas des opioïdes à courte action, ce qui permet aux personnes de rebâtir leur vie. Elle est utilisée depuis plus de 50 ans et compte parmi les traitements les plus étudiés en médecine.</p>
[[chart:oat-mortality]]
<h2>À qui elle convient</h2>
<p>La méthadone est souvent préférée quand la [[a:suboxone-buprenorphine-treatment|buprénorphine]] n'a pas fonctionné, chez les personnes ayant une très forte tolérance aux opioïdes (y compris au fentanyl), ou quand la structure des visites quotidiennes à la pharmacie est bénéfique. Elle est aussi utilisée pendant la grossesse.</p>
<h2>Commencer et ajuster la dose</h2>
<p>La méthadone s'accumule dans le corps pendant plusieurs jours, d'où la règle « commencer bas, augmenter lentement ». Les doses sont augmentées graduellement, et les deux premières semaines comportent le plus haut risque de surdose — surtout avec l'alcool ou des sédatifs. Les premières doses sont avalées devant le pharmacien; les doses à emporter s'ajoutent une fois le traitement stable.</p>
<h2>Effets secondaires et sécurité</h2>
<ul><li>Constipation, sueurs, somnolence, prise de poids, baisse de la libido.</li><li>Allongement de l'intervalle QT (un ECG peut être nécessaire) et nombreuses interactions médicamenteuses.</li><li>Gardez les doses sous clé : une seule dose peut être mortelle pour un enfant.</li></ul>
<h2>Autres options au Canada</h2>
<p>La morphine orale à libération lente (Kadian) et, dans des cliniques spécialisées, le TAO injectable (hydromorphone ou diacétylmorphine) sont offerts aux personnes qui n'ont pas bénéficié de la méthadone ou de la buprénorphine. Informez-vous sur la [[a:opioid-crisis-in-canada|crise des opioïdes]] et sur le [[a:addiction-recovery-and-relapse|rétablissement à long terme]], ou trouvez une clinique dans votre [[t:provinces|province]].</p>
"""),
 "naloxone-overdose-response": dict(slug="naloxone-surdose", cat="Réduction des méfaits",
  title="Naloxone : reconnaître et intervenir lors d'une surdose",
  desc="Signes d'une surdose d'opioïdes, étapes d'intervention, naloxone nasale ou injectable, où obtenir une trousse gratuite et la Loi des bons samaritains.",
  stats=[("2 à 5 min", "pour que la naloxone commence à agir"), ("Gratuite", "en pharmacie dans la plupart des provinces"), ("2017", "Loi sur les bons samaritains secourant les victimes de surdose")],
  body="""
<h2>Signes d'une surdose d'opioïdes</h2>
<ul><li>Impossible à réveiller, ou très somnolent</li><li>Respiration lente, superficielle ou absente; ronflements ou gargouillements</li><li>Lèvres et bouts des doigts bleus ou gris</li><li>Pupilles très petites (en tête d'épingle)</li><li>Peau froide et moite</li></ul>
<h2>Intervenir étape par étape</h2>
<ol>
<li><strong>Stimuler :</strong> criez son nom, frottez le sternum. Aucune réaction? Appelez le 911.</li>
<li><strong>Voies respiratoires :</strong> assurez-vous que rien n'obstrue la bouche.</li>
<li><strong>Ventiler :</strong> donnez des insufflations — une toutes les 5 secondes.</li>
<li><strong>Évaluer :</strong> respire-t-elle par elle-même?</li>
<li><strong>Naloxone :</strong> donnez une dose (un vaporisateur nasal de 4 mg, ou 0,4 mg injecté dans la cuisse ou le bras).</li>
<li><strong>Réévaluer :</strong> sans réaction après 2 à 3 minutes, donnez une autre dose et continuez de respirer pour elle.</li>
</ol>
<p>Restez avec la personne : l'effet de la naloxone dure de 30 à 90 minutes, moins longtemps que beaucoup d'opioïdes, et la surdose peut revenir. Si elle respire, placez-la en position latérale de sécurité.</p>
<h2>Où obtenir de la naloxone</h2>
<p>Des trousses de naloxone gratuites sont offertes sans ordonnance dans la plupart des pharmacies et de nombreux organismes communautaires au Canada. Chaque [[t:provinces|page provinciale]] explique l'accès local.</p>
<h2>Vous êtes protégé quand vous appelez le 911</h2>
<p>La Loi sur les bons samaritains secourant les victimes de surdose protège les personnes qui appellent le 911 lors d'une surdose — et toute personne sur les lieux — contre les accusations de simple possession de drogue.</p>
<p>Lisez sur la [[a:opioid-crisis-in-canada|crise des opioïdes]], les [[a:health-complications-of-drug-use|effets des drogues sur la santé]] et le traitement avec le [[a:suboxone-buprenorphine-treatment|Suboxone]].</p>
"""),
 "health-complications-of-alcohol": dict(slug="complications-alcool-sante", cat="Alcool",
  title="Complications de l'alcool : foie, cœur, cerveau et cancer",
  desc="Comment l'alcool endommage le foie, le pancréas, le cœur et le cerveau, les sept cancers liés à l'alcool, l'encéphalopathie de Wernicke et le rétablissement.",
  stats=[("2,6 millions", "décès attribuables à l'alcool dans le monde en 2019"), ("7", "types de cancer causés par l'alcool"), ("Semaines", "pour que la stéatose hépatique commence à régresser")],
  body="""
<h2>L'ampleur des méfaits</h2>
<p>L'alcool est l'une des principales causes évitables de décès et de maladie. Au Canada, il cause plus d'hospitalisations que les crises cardiaques, et dans le monde, il a été responsable d'environ 2,6 millions de décès en 2019.</p>
[[chart:who-alcohol-deaths]]
<h2>Maladies du foie</h2>
<p>La forte consommation cause d'abord une stéatose (foie gras), puis une hépatite alcoolique et, au fil des ans, une cirrhose — une cicatrisation permanente qui peut mener à l'insuffisance hépatique et au cancer du foie. La stéatose régresse souvent en quelques semaines après l'arrêt; la cirrhose non, mais arrêter améliore tout de même la survie.</p>
<h2>Cancer</h2>
<p>L'alcool cause au moins sept cancers : bouche, gorge, larynx, œsophage, foie, côlon-rectum et sein. Le risque commence à de faibles niveaux de consommation et augmente avec chaque verre — une des raisons pour lesquelles les repères canadiens de 2023 (voir [[a:alcohol-use-disorder|trouble lié à l'usage d'alcool]]) ont abaissé les limites recommandées.</p>
<h2>Cœur, pancréas et estomac</h2>
<ul><li>Hypertension, fibrillation auriculaire, cardiomyopathie et AVC</li><li>Pancréatite aiguë et chronique</li><li>Gastrite, ulcères et saignements de l'œsophage</li></ul>
<h2>Cerveau et nerfs</h2>
<p>Une carence en thiamine (vitamine B1) peut causer l'<strong>encéphalopathie de Wernicke</strong> — confusion, démarche instable et mouvements anormaux des yeux — qui peut évoluer vers une perte de mémoire permanente (syndrome de Korsakoff). Elle se prévient avec la thiamine. La forte consommation cause aussi des atteintes nerveuses, une atrophie cérébrale, de la dépression et de l'anxiété, et un [[a:alcohol-withdrawal-symptoms|sevrage dangereux]].</p>
<h2>Grossesse</h2>
<p>Aucune quantité d'alcool n'est reconnue comme sûre pendant la grossesse. L'exposition prénatale peut causer l'ensemble des troubles causés par l'alcoolisation fœtale (ETCAF), une incapacité permanente.</p>
<p>La bonne nouvelle : la tension artérielle, le sommeil, l'humeur et les tests du foie s'améliorent en quelques semaines après une réduction. Voyez les [[a:addiction-treatment-options|options de traitement]].</p>
"""),
 "health-complications-of-drug-use": dict(slug="complications-drogues-sante", cat="Drogues",
  title="Complications des drogues : surdose, infections et plus",
  desc="Complications des opioïdes, des stimulants et d'autres drogues : surdose, VIH et hépatite C, endocardite, infarctus, psychose et réduction des méfaits.",
  stats=[("≈ 8 sur 10", "décès liés aux opioïdes impliquent le fentanyl"), ("Guérissable", "l'hépatite C, avec 8 à 12 semaines de comprimés"), ("1 sur 2", "personnes dépendantes ont aussi un trouble de santé mentale")],
  body="""
<h2>Surdose</h2>
<p>La surdose est le danger le plus immédiat. L'approvisionnement non réglementé est imprévisible : fentanyl, nitazènes, sédatifs et stimulants sont souvent mélangés. Consommer seul, mélanger les substances et une tolérance réduite multiplient le risque. Apprenez les [[a:naloxone-overdose-response|étapes d'intervention en cas de surdose]].</p>
<h2>Infections</h2>
<ul>
<li>Le <strong>VIH et l'hépatite C</strong> se transmettent par le partage d'aiguilles et de matériel. L'hépatite C se guérit maintenant avec 8 à 12 semaines de comprimés, et le traitement du VIH empêche la transmission.</li>
<li>L'<strong>endocardite</strong> (infection des valves cardiaques), les abcès et les infections osseuses peuvent suivre l'injection.</li>
</ul>
<p>Les programmes de réduction des méfaits offrent du matériel stérile, du dépistage et des traitements, sans jugement.</p>
<h2>Cœur, poumons et cerveau</h2>
<ul>
<li>La cocaïne et la méthamphétamine font monter la tension artérielle et peuvent causer infarctus, arythmie et AVC, même chez les jeunes.</li>
<li>Fumer des drogues endommage les poumons; les opioïdes et les sédatifs ralentissent la respiration.</li>
<li>Les stimulants peuvent causer de la paranoïa et une psychose; voyez [[a:stimulant-addiction|dépendance aux stimulants]].</li>
</ul>
<h2>Santé mentale</h2>
<p>Environ la moitié des personnes ayant un trouble lié à l'usage de substances vivent aussi avec une dépression, de l'anxiété, un TSPT ou un autre trouble de santé mentale. Traiter les deux ensemble donne les meilleurs résultats.</p>
<h2>Autres complications</h2>
<p>Les maladies dentaires, la malnutrition, les atteintes rénales, les blessures et les méfaits sociaux — perte d'emploi, instabilité du logement et problèmes judiciaires — aggravent la santé physique.</p>
<p>Voyez comment cela s'inscrit dans le portrait national dans [[a:opioid-crisis-in-canada|la crise des opioïdes au Canada]] et explorez les [[a:addiction-treatment-options|options de traitement]].</p>
"""),
 "stimulant-addiction": dict(slug="dependance-cocaine-methamphetamine", cat="Drogues",
  title="Dépendance à la cocaïne et au crystal meth : effets, traitement",
  desc="Dépendance à la cocaïne et à la méthamphétamine : le crash et le sevrage, les risques de psychose et cardiaques, et la gestion des contingences.",
  stats=[("0 à 3 jours", "le crash après une période de consommation intense"), ("Aucun", "médicament approuvé pour le trouble lié aux stimulants"), ("N° 1", "la gestion des contingences : la thérapie la plus efficace")],
  body="""
<h2>L'effet des stimulants sur le cerveau</h2>
<p>La cocaïne et la méthamphétamine inondent le cerveau de dopamine, ce qui procure énergie, euphorie et confiance. La consommation répétée émousse le système de récompense : les plaisirs ordinaires semblent fades et les envies augmentent. Les effets de la méthamphétamine durent beaucoup plus longtemps que ceux de la cocaïne, souvent 8 à 12 heures.</p>
<h2>Évolution du sevrage</h2>
[[chart:stimulant-timeline]]
<p>Le sevrage de stimulants n'est habituellement pas dangereux physiquement, mais la baisse d'humeur peut être sévère. Soyez attentif aux idées suicidaires : obtenez de l'aide en tout temps (988, ou 811 au Québec).</p>
<h2>Risques graves</h2>
<ul><li>Infarctus, arythmie, AVC et hypertension</li><li>Paranoïa, hallucinations et psychose induite par les stimulants</li><li>Perte de poids importante, maladies dentaires et plaies cutanées</li><li>Surdose, surtout quand l'approvisionnement contient du fentanyl — ayez de la [[a:naloxone-overdose-response|naloxone]] même si vous consommez seulement des stimulants</li></ul>
<h2>Les traitements qui fonctionnent</h2>
<p>La <strong>gestion des contingences</strong> — de petites récompenses immédiates pour des tests de dépistage négatifs — a les meilleures données probantes. La thérapie cognitivo-comportementale, l'approche de renforcement communautaire, l'exercice et le traitement d'une dépression ou d'un TDAH associés aident aussi. Il n'existe pas encore de médicament approuvé, mais la recherche est prometteuse.</p>
<p>Lisez sur les [[a:health-complications-of-drug-use|complications des drogues]], les [[a:addiction-treatment-options|types de traitement]] et comment rester en santé à long terme dans [[a:addiction-recovery-and-relapse|rétablissement et rechute]].</p>
"""),
 "benzodiazepine-dependence-and-tapering": dict(slug="benzodiazepines-dependance-sevrage", cat="Médicaments",
  title="Benzodiazépines : dépendance, sevrage et diminution sécuritaire",
  desc="Pourquoi le lorazépam, l'alprazolam et les autres benzodiazépines causent une dépendance, le risque de convulsions et comment diminuer avec le diazépam.",
  stats=[("2 à 4 semaines", "d'usage quotidien peuvent causer une dépendance physique"), ("≈ 10 %", "de réduction de dose par étape lors d'une diminution graduelle"), ("Convulsions", "possibles en cas d'arrêt brusque")],
  body="""
<h2>Que sont les benzodiazépines?</h2>
<p>Les benzodiazépines — comme le lorazépam (Ativan), l'alprazolam (Xanax), le clonazépam (Rivotril) et le diazépam (Valium) — sont prescrites pour l'anxiété, l'insomnie, les convulsions et le sevrage d'alcool. Elles sont efficaces à court terme, mais un usage quotidien de plus de quelques semaines peut entraîner une tolérance et une dépendance physique.</p>
<h2>Symptômes de sevrage</h2>
<p>Anxiété, insomnie, tremblements, sueurs, irritabilité, difficultés de concentration, sensibilité à la lumière et au bruit, et douleurs musculaires. L'arrêt brusque d'une dose élevée peut causer des convulsions et un délirium. Les cliniciens suivent les symptômes avec l'[[t:tool:ciwa-b|échelle CIWA-B]].</p>
<h2>Comment fonctionne une diminution</h2>
<p>L'approche la plus sûre est une réduction lente et planifiée, souvent après un passage au diazépam, à longue action. Notre [[t:tool:diazepam|calculateur d'équivalence des benzodiazépines]] donne les équivalents en diazépam selon le Manuel Ashton.</p>
[[chart:benzo-taper]]
<p>Les réductions sont habituellement d'environ 10 % de la dose actuelle toutes les 1 à 4 semaines, en ralentissant vers la fin. Le rythme est fixé avec le prescripteur, et il est correct de faire une pause si les symptômes augmentent.</p>
<h2>Les benzodiazépines dans l'approvisionnement de rue</h2>
<p>Des drogues apparentées aux benzodiazépines (comme le bromazolam) apparaissent de plus en plus dans l'approvisionnement non réglementé d'opioïdes. Elles accentuent la sédation et ne répondent pas à la naloxone — une raison de plus d'appeler le 911 et de continuer à respirer pour la personne lors de toute [[a:naloxone-overdose-response|surdose]]. Voyez aussi la [[a:opioid-crisis-in-canada|crise des opioïdes]].</p>
<p>La dépendance aux benzodiazépines partage des mécanismes avec le [[a:alcohol-withdrawal-symptoms|sevrage d'alcool]]. Explorez les [[a:addiction-treatment-options|options de traitement]].</p>
"""),
 "cannabis-use-disorder": dict(slug="trouble-usage-cannabis", cat="Drogues",
  title="Trouble lié à l'usage du cannabis : risque, sevrage et aide",
  desc="Qui développe un trouble lié au cannabis, l'évolution du sevrage, le syndrome d'hyperémèse cannabinoïde, les repères canadiens et le traitement.",
  stats=[("≈ 1 sur 10", "personnes qui consomment du cannabis développent un trouble"), ("≈ 1 sur 6", "si la consommation commence à l'adolescence"), ("1 à 2 semaines", "pour que les symptômes de sevrage se résorbent")],
  body="""
<h2>Le cannabis crée-t-il une dépendance?</h2>
<p>Oui, chez certaines personnes. Le trouble lié à l'usage du cannabis signifie continuer de consommer malgré des problèmes de santé, au travail, à l'école ou dans les relations. Le risque est plus élevé avec un usage quotidien, des produits à forte teneur en THC et un début précoce.</p>
[[chart:cannabis-risk]]
<h2>Sevrage</h2>
<p>Le sevrage commence 1 à 3 jours après l'arrêt, culmine vers les jours 2 à 6 et se résorbe en 1 à 2 semaines : irritabilité, anxiété, troubles du sommeil et rêves intenses, perte d'appétit, agitation et envies. L'[[t:tool:cannabis-withdrawal-scale|échelle de sevrage du cannabis]] mesure la sévérité.</p>
<h2>Syndrome d'hyperémèse cannabinoïde</h2>
<p>Une consommation forte et prolongée peut causer des épisodes répétés de vomissements sévères et de douleurs abdominales, souvent soulagés par des douches chaudes. Le seul remède est l'arrêt du cannabis.</p>
<h2>Réduire les risques</h2>
<p>Les Recommandations canadiennes pour l'usage du cannabis à moindre risque conseillent de retarder la consommation jusqu'à l'âge adulte, de choisir des produits plus faibles en THC, d'éviter de fumer et les cannabinoïdes de synthèse, de consommer moins souvent et de ne jamais conduire après avoir consommé. Les personnes ayant des antécédents personnels ou familiaux de psychose devraient éviter le cannabis.</p>
<h2>Traitement</h2>
<p>La thérapie cognitivo-comportementale, l'entretien motivationnel et la gestion des contingences sont efficaces. Trouvez des services locaux sur votre [[t:provinces|page provinciale]] et lisez sur les [[a:addiction-treatment-options|types de traitement]].</p>
"""),
 "addiction-treatment-options": dict(slug="traitement-dependances-canada", cat="Traitement",
  title="Traitement des dépendances au Canada : désintox, thérapie, suivi",
  desc="Le traitement des dépendances au Canada : désintoxication, programmes externes et intensifs, thérapie en résidence, médicaments et suivi à long terme.",
  stats=[("Gratuit", "traitement public par les régimes de santé provinciaux"), ("28 à 90 jours", "durée typique d'un traitement en résidence"), ("Nombreux", "programmes acceptant l'autoréférence")],
  body="""
<h2>Le traitement est un continuum</h2>
<p>Il n'existe pas une seule « thérapie ». De bons soins ajustent l'intensité du traitement aux besoins de la personne et l'augmentent ou la diminuent avec le temps.</p>
[[chart:care-intensity]]
<h2>Gestion du sevrage (désintoxication)</h2>
<p>Un soutien médical ou communautaire pendant les premiers jours sans alcool ni drogue. La désintoxication seule n'est pas un traitement — c'est le début. Elle est surtout importante pour le sevrage d'[[a:alcohol-withdrawal-symptoms|alcool]] et de [[a:benzodiazepine-dependence-and-tapering|benzodiazépines]], qui peut être dangereux.</p>
<h2>Programmes externes et intensifs</h2>
<p>Du counselling en vivant à la maison, des rencontres hebdomadaires aux programmes de jour intensifs plusieurs jours par semaine. Les thérapies fondées sur les données probantes comprennent l'entretien motivationnel, la thérapie cognitivo-comportementale, la gestion des contingences et la thérapie familiale.</p>
<h2>Traitement en résidence</h2>
<p>Des programmes avec hébergement, habituellement de 28 à 90 jours, qui combinent thérapie de groupe et individuelle, éducation et habiletés pour le rétablissement. Les programmes publics sont gratuits mais peuvent avoir des listes d'attente; les centres privés sont payants. Informez-vous sur l'agrément (Agrément Canada ou CARF) et sur le soutien aux traitements médicamenteux.</p>
<h2>Médicaments</h2>
<ul><li><strong>Opioïdes :</strong> [[a:suboxone-buprenorphine-treatment|buprénorphine-naloxone]], [[a:methadone-treatment|méthadone]], morphine orale à libération lente.</li>
<li><strong>Alcool :</strong> la naltrexone et l'acamprosate sont les premiers choix de la ligne directrice canadienne de 2023; la gabapentine, le topiramate et le disulfirame sont des solutions de rechange.</li>
<li><strong>Tabac :</strong> thérapie de remplacement de la nicotine, varénicline, bupropion.</li></ul>
<h2>Thérapie à long terme et rétablissement</h2>
<p>Le logement de transition, le soutien par les pairs (12 étapes, SMART Recovery), le counselling continu et le traitement des troubles de santé mentale protègent le rétablissement à long terme. Lisez [[a:addiction-recovery-and-relapse|rétablissement et rechute]] et trouvez des services dans votre [[t:provinces|province]].</p>
"""),
 "addiction-recovery-and-relapse": dict(slug="retablissement-et-rechute", cat="Rétablissement",
  title="Rétablissement et rechute : à quoi s'attendre à long terme",
  desc="La dépendance est une maladie chronique qui se traite. Taux de rechute comparés au diabète et à l'asthme, signes avant-coureurs, prévention et rétablissement.",
  stats=[("40 à 60 %", "taux de rechute, semblable aux autres maladies chroniques"), ("Années", "le cerveau continue de se rétablir longtemps après l'arrêt"), ("La plupart", "des personnes dépendantes finissent par se rétablir")],
  body="""
<h2>La dépendance est une maladie chronique</h2>
<p>Comme le diabète ou l'hypertension, la dépendance peut être maîtrisée, mais exige souvent des soins à long terme. Une rechute ne signifie pas que le traitement a échoué — elle signifie que le plan doit être ajusté.</p>
[[chart:relapse-rates]]
<h2>Signes avant-coureurs d'une rechute</h2>
<p>La rechute se construit habituellement sur des semaines : rendez-vous ou rencontres manqués, isolement, mauvais sommeil, idéalisation de la consommation passée et temps passé près des anciens déclencheurs. Les repérer tôt est la clé pour reculer d'un pas.</p>
<h2>Prévenir la rechute</h2>
<ul><li>Connaissez vos déclencheurs et ayez un plan pour les envies (retarder, se distraire, appeler quelqu'un).</li><li>Poursuivez la médication — [[a:methadone-treatment|méthadone]], [[a:suboxone-buprenorphine-treatment|buprénorphine]], naltrexone — tant qu'elle aide.</li><li>Bâtissez du soutien : groupes de pairs, counselling, famille.</li><li>Prenez soin du sommeil, de l'alimentation, de l'activité physique et de la santé mentale.</li></ul>
<h2>Si une rechute survient</h2>
<p>Demandez de l'aide rapidement. Après un arrêt des opioïdes, la tolérance est plus basse et le risque de surdose plus élevé — ne consommez jamais seul et ayez de la [[a:naloxone-overdose-response|naloxone]].</p>
<h2>Le rétablissement est l'issue la plus fréquente</h2>
<p>Les études montrent que la plupart des personnes qui répondent aux critères d'un trouble lié à l'usage de substances finissent par se rétablir, beaucoup sans traitement formel et beaucoup grâce à lui. Explorez les [[a:addiction-treatment-options|options de traitement]] ou commencez par votre [[t:provinces|page provinciale]].</p>
"""),
}
