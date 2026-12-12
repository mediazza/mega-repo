"""Articles. Body markup: plain HTML plus link tokens resolved at build time:
  [[a:slug|text]] another article   [[p:slug|text]] province page   [[t:path/|text]] site page
  [[chart:name]] a chart from CHARTS
Every article lists `related` slugs; the build also adds previous/next links and a full list,
so every article leads to the others.
"""

CHARTS = {
 "opioid-deaths": dict(type="columns", title="Apparent opioid toxicity deaths in Canada, by year",
   data=[("2016", 3000), ("2017", 4100), ("2018", 4400), ("2019", 3900), ("2020", 6300), ("2021", 7600), ("2022", 7500), ("2023", 8000), ("2024", 7100)],
   unit="deaths", source="Public Health Agency of Canada, Opioid- and Stimulant-related Harms in Canada",
   note="Values rounded to the nearest 100 and subject to revision; see the PHAC dashboard for current figures."),
 "auds-dsm": dict(type="hbar", title="Alcohol use disorder severity by number of DSM-5 criteria met (out of 11)",
   data=[("Mild", 3, "2–3 criteria"), ("Moderate", 5, "4–5 criteria"), ("Severe", 11, "6 or more criteria")],
   unit="criteria", source="American Psychiatric Association, DSM-5-TR", note="Bars show the upper end of each range."),
 "alcohol-guidance": dict(type="hbar", title="Canada's Guidance on Alcohol and Health: risk by standard drinks per week",
   data=[("Low risk", 2, "2 or fewer"), ("Moderate risk", 6, "3 to 6"), ("Increasingly high risk", 10, "7 or more")],
   unit="drinks per week", source="Canadian Centre on Substance Use and Addiction (CCSA), 2023",
   note="Bars show the top of each range (7+ shown as 10). One standard drink = 13.45 g of alcohol."),
 "alcohol-withdrawal-timeline": dict(type="ranges", title="When alcohol withdrawal symptoms usually appear (hours after the last drink)",
   data=[("Tremor, anxiety, sweating, nausea", 6, 36), ("Withdrawal seizures", 6, 48), ("Alcoholic hallucinosis", 12, 48), ("Delirium tremens (DTs)", 48, 96)],
   unit="hours", axis_max=120, source="Typical clinical course (e.g., ASAM Clinical Practice Guideline on Alcohol Withdrawal Management, 2020)",
   note="Typical ranges; timing varies with the person, the amount of alcohol and other medical conditions."),
 "opioid-withdrawal-timeline": dict(type="ranges", title="Typical opioid withdrawal course (hours after the last dose)",
   data=[("Short-acting opioids (heroin, oxycodone): onset", 8, 24), ("Short-acting: peak symptoms", 36, 72), ("Short-acting: acute phase ends", 120, 240), ("Methadone: onset", 24, 48), ("Methadone: acute phase", 48, 480)],
   unit="hours", axis_max=480, source="Typical clinical course (e.g., CRISM National Guideline for the Clinical Management of Opioid Use Disorder)",
   note="Typical ranges. Fentanyl withdrawal can start later and last longer than with other short-acting opioids."),
 "oat-mortality": dict(type="hbar", title="Deaths per 1,000 person-years, in and out of opioid agonist treatment",
   data=[("Methadone — out of treatment", 36.1, "36.1"), ("Methadone — in treatment", 11.3, "11.3"), ("Buprenorphine — out of treatment", 9.5, "9.5"), ("Buprenorphine — in treatment", 4.3, "4.3")],
   unit="deaths per 1,000 person-years", source="Sordo L et al. Mortality risk during and after opioid substitution treatment. BMJ 2017;357:j1550",
   note="All-cause mortality, pooled cohort studies."),
 "who-alcohol-deaths": dict(type="hbar", title="Alcohol-attributable deaths worldwide in 2019, by cause",
   data=[("Noncommunicable diseases", 1.6, "1.6 million"), ("Injuries", 0.72, "724,000"), ("Communicable diseases", 0.28, "284,000")],
   unit="million deaths", source="World Health Organization, Global status report on alcohol and health and treatment of substance use disorders, 2024",
   note="Noncommunicable diseases include about 474,000 cardiovascular and 401,000 cancer deaths."),
 "stimulant-timeline": dict(type="ranges", title="Typical stimulant withdrawal phases (days after last use)",
   data=[("Crash: exhaustion, low mood, hypersomnia", 0, 3), ("Withdrawal: cravings, irritability, poor sleep", 2, 14), ("Extinction: intermittent cravings", 14, 60)],
   unit="days", axis_max=60, source="Typical clinical course of cocaine and methamphetamine withdrawal",
   note="Cravings can return for months, especially with cues and stress."),
 "benzo-taper": dict(type="columns", title="Example only: diazepam dose during a gradual taper (mg/day, every 2 weeks)",
   data=[("Start", 30), ("Wk 2", 27), ("Wk 4", 24), ("Wk 6", 21), ("Wk 8", 19), ("Wk 10", 17), ("Wk 12", 15), ("Wk 14", 13), ("Wk 16", 11)],
   unit="mg/day", source="Illustrative schedule based on the Ashton Manual approach (about 10% reductions)",
   note="Illustrative, not a prescription. Taper speed is set with the prescriber and slowed if withdrawal symptoms appear."),
 "cannabis-risk": dict(type="hbar", title="Approximate share of people who use cannabis who develop cannabis use disorder",
   data=[("All people who use cannabis", 9, "about 1 in 10"), ("Starting in adolescence", 17, "about 1 in 6")],
   unit="%", source="Volkow ND et al. Adverse health effects of marijuana use. NEJM 2014;370:2219-27",
   note="Risk is higher with daily use and high-THC products."),
 "care-intensity": dict(type="hbar", title="Typical hours of structured treatment per week, by level of care",
   data=[("Outpatient counselling", 2, "1–2 h"), ("Intensive outpatient", 12, "9–19 h"), ("Day treatment", 20, "20+ h"), ("Residential treatment", 168, "24/7")],
   unit="hours per week", source="Adapted from ASAM Criteria levels of care",
   note="Ranges vary by program and province."),
 "relapse-rates": dict(type="hbar", title="Relapse rates: addiction compared with other chronic illnesses",
   data=[("Type 1 diabetes", 50, "30–50%"), ("Drug addiction", 60, "40–60%"), ("Hypertension", 70, "50–70%"), ("Asthma", 70, "50–70%")],
   unit="%", source="National Institute on Drug Abuse (NIDA), Drugs, Brains, and Behavior: The Science of Addiction; McLellan AT et al., JAMA 2000",
   note="Bars show the top of each range."),
}

A = [
 dict(slug="opioid-crisis-in-canada", cat="Opioids", icon="chart",
  title="The opioid crisis in Canada: deaths, fentanyl and what helps",
  desc="How severe is Canada's opioid crisis? Deaths by year, fentanyl's role, who is affected, and what works: naloxone, opioid agonist treatment and harm reduction.",
  stats=[("50,000+", "apparent opioid toxicity deaths in Canada since 2016"), ("≈ 22", "opioid deaths a day in 2023"), ("≈ 8 in 10", "opioid deaths involving fentanyl")],
  related=["naloxone-overdose-response", "suboxone-buprenorphine-treatment", "methadone-treatment", "health-complications-of-drug-use"],
  body="""
<h2>How severe is the opioid crisis?</h2>
<p>Since 2016, more than 50,000 people in Canada have died from apparent opioid toxicity — more than from motor vehicle collisions over the same period. Deaths rose sharply during the COVID-19 pandemic, when supply became more toxic and services were harder to reach, and stayed near record levels through 2023.</p>
[[chart:opioid-deaths]]
<h2>Why fentanyl changed everything</h2>
<p>Fentanyl is a synthetic opioid roughly 50–100 times stronger than morphine. Tiny differences in dose separate a "normal" amount from a fatal one, and fentanyl and its analogues (and increasingly sedatives such as xylazine and benzodiazepine-like drugs) now contaminate much of the unregulated supply. Around 8 in 10 opioid deaths involve fentanyl, and many also involve stimulants such as methamphetamine or cocaine.</p>
<h2>Who is most affected</h2>
<p>Most people who die are men, and most are between 20 and 59 years old — often working-age adults who use alone. British Columbia, Alberta and Ontario report the highest numbers of deaths, but every province and territory is affected. Many deaths follow a period of reduced tolerance, such as release from prison, hospital discharge or a stay in detox.</p>
<h2>What works</h2>
<ul>
<li><strong>Naloxone</strong> reverses an opioid overdose in minutes. Learn the steps in our [[a:naloxone-overdose-response|naloxone guide]].</li>
<li><strong>Opioid agonist treatment (OAT)</strong> with [[a:suboxone-buprenorphine-treatment|buprenorphine (Suboxone)]] or [[a:methadone-treatment|methadone]] cuts the risk of death by more than half.</li>
<li><strong>Never using alone</strong>: supervised consumption sites and the National Overdose Response Service (1-888-688-6677) send help if someone stops responding.</li>
<li><strong>Drug checking</strong> services identify fentanyl and other contaminants before use.</li>
</ul>
<p>The Good Samaritan Drug Overdose Act protects people who call 911 for an overdose from simple possession charges. If you or someone you love uses opioids, find treatment on your [[t:provinces|province's resource page]].</p>
"""),
 dict(slug="alcohol-use-disorder", cat="Alcohol", icon="glass",
  title="Alcohol use disorder: signs, risk levels and diagnosis",
  desc="The 11 DSM-5 criteria for alcohol use disorder, mild to severe, Canada's 2023 drinking guidance, and when it is dangerous to stop drinking on your own.",
  stats=[("2 or fewer", "drinks a week is low risk under Canada's 2023 guidance"), ("11", "DSM-5 criteria for alcohol use disorder"), ("6+", "criteria met means severe alcohol use disorder")],
  related=["alcohol-withdrawal-symptoms", "health-complications-of-alcohol", "addiction-treatment-options", "addiction-recovery-and-relapse"],
  body="""
<h2>What is alcohol use disorder?</h2>
<p>Alcohol use disorder (AUD) is a medical condition in which a person keeps drinking despite harm to their health, relationships or responsibilities. It ranges from mild to severe and is treatable. It is not a moral failing: genetics, stress, trauma, mental health and the environment all shape risk.</p>
<h2>The 11 DSM-5 criteria</h2>
<p>Over the past 12 months, has the person:</p>
<ul>
<li>Drunk more, or for longer, than intended?</li><li>Wanted or tried to cut down without success?</li><li>Spent a lot of time drinking or recovering?</li><li>Had cravings?</li><li>Failed to meet work, school or home obligations?</li><li>Kept drinking despite relationship problems?</li><li>Given up important activities?</li><li>Drunk in dangerous situations, such as driving?</li><li>Kept drinking despite physical or mental health problems?</li><li>Needed more alcohol for the same effect (tolerance)?</li><li>Had withdrawal symptoms, or drunk to relieve them?</li>
</ul>
[[chart:auds-dsm]]
<h2>How much is too much?</h2>
<p>Canada's Guidance on Alcohol and Health (2023) replaced the old low-risk limits. Any drinking carries some risk, and the risk climbs steadily with each additional drink:</p>
[[chart:alcohol-guidance]]
<p>Screening tools help put a number on risk: the [[t:tool:audit-c|AUDIT-C]] and [[t:tool:cage|CAGE]] questionnaires take less than two minutes. Use our [[t:tool:drinks|standard drink calculator]] to convert beer, wine and spirits into standard drinks.</p>
<h2>Why stopping suddenly can be dangerous</h2>
<p>People who drink heavily every day can develop severe [[a:alcohol-withdrawal-symptoms|alcohol withdrawal]], including seizures and delirium tremens. Never stop abruptly without medical advice if you drink daily, have had withdrawal before or have morning shakes. A withdrawal management (detox) service can make it safe.</p>
<h2>Treatment works</h2>
<p>Effective options include counselling (motivational interviewing, cognitive behavioural therapy), peer support and medications such as naltrexone and acamprosate. See [[a:addiction-treatment-options|addiction treatment options]] and the long-term outlook in [[a:addiction-recovery-and-relapse|recovery and relapse]].</p>
"""),
 dict(slug="alcohol-withdrawal-symptoms", cat="Alcohol", icon="clock",
  title="Alcohol withdrawal: symptoms, timeline, seizures and DTs",
  desc="Alcohol withdrawal hour by hour, who is at risk of seizures and delirium tremens, and how CIWA-Ar, PAWSS and thiamine guide safe treatment.",
  stats=[("6–12 h", "after the last drink, the first symptoms often start"), ("48–96 h", "the usual window for delirium tremens"), ("PAWSS ≥ 4", "flags high risk of complicated withdrawal")],
  related=["alcohol-use-disorder", "health-complications-of-alcohol", "addiction-treatment-options", "benzodiazepine-dependence-and-tapering"],
  body="""
<h2>Why withdrawal happens</h2>
<p>Alcohol slows the brain. With daily heavy drinking the brain adapts by turning up its excitatory systems. When alcohol stops suddenly, that over-excited state is unmasked — causing tremor, anxiety, a racing heart and, at worst, seizures and delirium.</p>
<h2>Timeline of alcohol withdrawal</h2>
[[chart:alcohol-withdrawal-timeline]]
<ul>
<li><strong>6–36 hours:</strong> tremor, sweating, anxiety, nausea, headache, insomnia, fast pulse.</li>
<li><strong>6–48 hours:</strong> generalized withdrawal seizures can occur — sometimes as the first sign.</li>
<li><strong>12–48 hours:</strong> hallucinations (often visual or tactile) with a clear mind.</li>
<li><strong>48–96 hours:</strong> delirium tremens: confusion, agitation, fever, severe autonomic instability. DTs are a medical emergency.</li>
</ul>
<h2>Who is at risk of severe withdrawal?</h2>
<p>A previous episode of withdrawal, seizures or DTs; long and heavy daily drinking; older age; liver disease; and use of other sedatives all raise the risk. The [[t:tool:pawss|PAWSS]] predicts complicated withdrawal before it starts — a score of 4 or more means high risk.</p>
<h2>How withdrawal is measured and treated</h2>
<p>Nurses score symptoms with the [[t:tool:ciwa-ar|CIWA-Ar]] scale and give medication — usually a benzodiazepine — when the score climbs. Thiamine (vitamin B1) is given before glucose to prevent [[a:health-complications-of-alcohol|Wernicke's encephalopathy]]. You can score CIWA-Ar instantly with our [[t:tool:ciwa-ar|CIWA-Ar calculator]].</p>
<h2>When to get emergency help</h2>
<p>Call 911 for a seizure, confusion, hallucinations, chest pain, a very high pulse or fever, or if the person cannot keep fluids down. To plan a safe detox, find a withdrawal management service in your [[t:provinces|province]].</p>
"""),
 dict(slug="opioid-withdrawal-timeline", cat="Opioids", icon="clock",
  title="Opioid withdrawal: symptoms, timeline and safe treatment",
  desc="Opioid withdrawal day by day for fentanyl, heroin, oxycodone and methadone, how the COWS score guides care, and why OAT is safer than detox alone.",
  stats=[("8–24 h", "onset after short-acting opioids"), ("36–72 h", "when symptoms usually peak"), ("COWS ≥ 8", "a common threshold to start buprenorphine")],
  related=["suboxone-buprenorphine-treatment", "methadone-treatment", "opioid-crisis-in-canada", "naloxone-overdose-response"],
  body="""
<h2>What opioid withdrawal feels like</h2>
<p>Opioid withdrawal is intensely uncomfortable — aches, chills and sweats, yawning, runny nose and tears, goosebumps, stomach cramps, vomiting, diarrhea, anxiety and powerful cravings. It is rarely life-threatening in healthy adults, but vomiting and diarrhea can cause dangerous dehydration.</p>
<h2>Timeline</h2>
[[chart:opioid-withdrawal-timeline]]
<p>Fentanyl is stored in body fat, so withdrawal can begin later and drag on longer, and standard buprenorphine starts can be harder. Low-dose "micro-induction" approaches help.</p>
<h2>The biggest danger: loss of tolerance</h2>
<p>After a few days without opioids, tolerance drops fast. Using the same amount as before can then be fatal. This is why detox alone, without ongoing treatment, is linked to a higher risk of overdose death. Always carry [[a:naloxone-overdose-response|naloxone]].</p>
<h2>Measuring withdrawal: the COWS</h2>
<p>Clinicians use the [[t:tool:cows|Clinical Opiate Withdrawal Scale (COWS)]], an 11-item score from 0 to 48. Patients can also rate themselves with the [[t:tool:sows|SOWS]]. A COWS of 8 or more with objective signs is commonly used to start buprenorphine.</p>
<h2>Treatment instead of "toughing it out"</h2>
<p>Canadian guidelines recommend [[a:suboxone-buprenorphine-treatment|buprenorphine/naloxone (Suboxone)]] as first-line treatment, with [[a:methadone-treatment|methadone]] as an alternative. Comfort medications (clonidine, anti-nausea and anti-diarrheal drugs) ease symptoms. Rapid-access clinics in most provinces can start treatment the same day — see your [[t:provinces|province]].</p>
"""),
 dict(slug="suboxone-buprenorphine-treatment", cat="Treatment", icon="pill",
  title="Suboxone (buprenorphine): how it works, starting and safety",
  desc="How Suboxone treats opioid use disorder, why it is first-line in Canada, induction and micro-dosing, monthly injections, side effects and safety.",
  stats=[("First-line", "treatment for opioid use disorder in Canadian guidelines"), ("> 50%", "lower risk of death while in treatment"), ("Monthly", "injectable option (Sublocade) available")],
  related=["methadone-treatment", "opioid-withdrawal-timeline", "opioid-crisis-in-canada", "addiction-treatment-options"],
  body="""
<h2>What is Suboxone?</h2>
<p>Suboxone is a film or tablet that dissolves under the tongue and combines <strong>buprenorphine</strong>, a partial opioid agonist, with <strong>naloxone</strong>, which discourages injection. Buprenorphine binds tightly to opioid receptors, relieving withdrawal and cravings while blocking the effect of other opioids.</p>
<h2>Why it is first-line</h2>
<p>Because it is a partial agonist, buprenorphine has a "ceiling effect" on breathing suppression, making overdose much less likely than with full agonists. Canada's national guideline (CRISM, 2018) recommends buprenorphine/naloxone as the preferred first treatment for opioid use disorder. Take-home doses come sooner than with methadone.</p>
[[chart:oat-mortality]]
<h2>Starting treatment (induction)</h2>
<p>A standard start waits until a person is in moderate withdrawal — usually a [[t:tool:cows|COWS]] score of 8 to 12 or more with objective signs — because buprenorphine taken too early can trigger "precipitated withdrawal". With fentanyl, many clinicians now use <strong>micro-dosing</strong> (the Bernese method): tiny doses started while the person keeps using, increased over several days, avoiding withdrawal altogether.</p>
<h2>Forms available in Canada</h2>
<ul><li>Daily sublingual buprenorphine/naloxone (Suboxone and generics).</li><li>Monthly extended-release buprenorphine injection (Sublocade), which removes daily dosing.</li></ul>
<h2>Side effects and safety</h2>
<p>Common effects include constipation, headache, sweating and nausea. Combining it with alcohol, benzodiazepines or other sedatives increases overdose risk. Treatment is long-term: stopping early sharply raises the risk of relapse and overdose.</p>
<p>Compare with [[a:methadone-treatment|methadone treatment]], read about [[a:opioid-withdrawal-timeline|opioid withdrawal]], and find a clinic in your [[t:provinces|province]].</p>
"""),
 dict(slug="methadone-treatment", cat="Treatment", icon="pill",
  title="Methadone treatment for opioid addiction: what to expect",
  desc="Methadone treatment explained: daily dosing and carries, safe titration, side effects, QT and drug interactions, and how it compares with Suboxone.",
  stats=[("≈ 3×", "lower death rate in treatment vs out of treatment"), ("24–36 h", "a single dose controls withdrawal"), ("Daily", "witnessed dosing at the start, then carries")],
  related=["suboxone-buprenorphine-treatment", "opioid-withdrawal-timeline", "opioid-crisis-in-canada", "addiction-recovery-and-relapse"],
  body="""
<h2>What is methadone?</h2>
<p>Methadone is a long-acting full opioid agonist taken once a day as a liquid. A stable dose prevents withdrawal and cravings for 24–36 hours without the highs and crashes of short-acting opioids, letting people rebuild their lives. It has been used for over 50 years and is one of the most studied treatments in medicine.</p>
[[chart:oat-mortality]]
<h2>Who it suits</h2>
<p>Methadone is often preferred when [[a:suboxone-buprenorphine-treatment|buprenorphine]] has not worked, for people with very high opioid tolerance (including fentanyl), or when someone benefits from the structure of daily pharmacy visits. It is also used in pregnancy.</p>
<h2>Starting and adjusting the dose</h2>
<p>Methadone builds up in the body over several days, so the rule is "start low, go slow". Doses are increased gradually, and the first two weeks carry the highest overdose risk — especially combined with alcohol or sedatives. Early doses are swallowed in front of the pharmacist; take-home doses ("carries") are added once treatment is stable.</p>
<h2>Side effects and safety</h2>
<ul><li>Constipation, sweating, drowsiness, weight gain, reduced libido.</li><li>QT prolongation (an ECG may be needed) and many drug interactions.</li><li>Keep doses locked away: a single dose can be fatal for a child.</li></ul>
<h2>Other options in Canada</h2>
<p>Slow-release oral morphine (Kadian) and, in specialized clinics, injectable OAT (hydromorphone or diacetylmorphine) are available for people who have not benefited from methadone or buprenorphine. Learn about the [[a:opioid-crisis-in-canada|opioid crisis]] and how [[a:addiction-recovery-and-relapse|long-term recovery]] works, or find a clinic in your [[t:provinces|province]].</p>
"""),
 dict(slug="naloxone-overdose-response", cat="Harm reduction", icon="shield",
  title="Naloxone: how to recognize and respond to an opioid overdose",
  desc="Signs of an opioid overdose, the SAVE ME steps, how to give nasal or injected naloxone, where to get a free kit in Canada, and the Good Samaritan Act.",
  stats=[("2–5 min", "for naloxone to start working"), ("Free", "naloxone kits at pharmacies in most provinces"), ("2017", "Good Samaritan Drug Overdose Act")],
  related=["opioid-crisis-in-canada", "opioid-withdrawal-timeline", "health-complications-of-drug-use", "suboxone-buprenorphine-treatment"],
  body="""
<h2>Signs of an opioid overdose</h2>
<ul><li>Cannot be woken up, or is very drowsy</li><li>Slow, shallow or no breathing; snoring or gurgling</li><li>Blue or grey lips and fingertips</li><li>Tiny (pinpoint) pupils</li><li>Cold, clammy skin</li></ul>
<h2>Respond with SAVE ME</h2>
<ol>
<li><strong>S</strong>timulate: shout their name, rub the breastbone. No response? Call 911.</li>
<li><strong>A</strong>irway: make sure nothing is in the mouth.</li>
<li><strong>V</strong>entilate: give rescue breaths — one every 5 seconds.</li>
<li><strong>E</strong>valuate: are they breathing on their own?</li>
<li><strong>M</strong>uscular injection or nasal spray: give naloxone (one 4 mg nasal spray, or 0.4 mg injected into the thigh or arm).</li>
<li><strong>E</strong>valuate again: if there is no response after 2–3 minutes, give another dose and keep breathing for them.</li>
</ol>
<p>Stay with the person: naloxone wears off in 30–90 minutes, sooner than many opioids, and the overdose can return. If they are breathing, place them in the recovery position.</p>
<h2>Where to get naloxone</h2>
<p>Free naloxone kits are available without a prescription at most pharmacies and many community agencies in Canada. Each [[t:provinces|province page]] explains local access.</p>
<h2>You are protected when you call 911</h2>
<p>The Good Samaritan Drug Overdose Act protects people who call 911 for an overdose — and anyone at the scene — from charges for simple drug possession.</p>
<p>Read about the [[a:opioid-crisis-in-canada|opioid crisis]], the wider [[a:health-complications-of-drug-use|health effects of drug use]], and treatment with [[a:suboxone-buprenorphine-treatment|Suboxone]].</p>
"""),
 dict(slug="health-complications-of-alcohol", cat="Alcohol", icon="heart",
  title="Health complications of alcohol: liver, heart, brain, cancer",
  desc="How heavy drinking damages the liver, pancreas, heart and brain, the seven cancers linked to alcohol, Wernicke's encephalopathy and what improves.",
  stats=[("2.6 million", "alcohol-attributable deaths worldwide in 2019"), ("7", "types of cancer caused by alcohol"), ("Weeks", "for fatty liver to start reversing after stopping")],
  related=["alcohol-use-disorder", "alcohol-withdrawal-symptoms", "addiction-treatment-options", "addiction-recovery-and-relapse"],
  body="""
<h2>The scale of harm</h2>
<p>Alcohol is one of the leading preventable causes of death and disease. In Canada it causes more hospital stays than heart attacks, and worldwide it was responsible for an estimated 2.6 million deaths in 2019.</p>
[[chart:who-alcohol-deaths]]
<h2>Liver disease</h2>
<p>Heavy drinking first causes fatty liver, then alcoholic hepatitis and, over years, cirrhosis — permanent scarring that can lead to liver failure and liver cancer. Fatty liver often reverses within weeks of stopping; cirrhosis does not, but stopping still improves survival.</p>
<h2>Cancer</h2>
<p>Alcohol causes at least seven cancers: mouth, throat, voice box, esophagus, liver, colorectal and breast. The risk starts at low levels of drinking and rises with every drink — one reason Canada's 2023 guidance (see [[a:alcohol-use-disorder|alcohol use disorder]]) lowered its recommended limits.</p>
<h2>Heart, pancreas and stomach</h2>
<ul><li>High blood pressure, atrial fibrillation, cardiomyopathy and stroke</li><li>Acute and chronic pancreatitis</li><li>Gastritis, ulcers and bleeding from the esophagus</li></ul>
<h2>Brain and nerves</h2>
<p>Thiamine (vitamin B1) deficiency can cause <strong>Wernicke's encephalopathy</strong> — confusion, unsteady walking and abnormal eye movements — which can progress to permanent memory loss (Korsakoff syndrome). It is preventable with thiamine. Heavy drinking also causes nerve damage, brain shrinkage, depression and anxiety, and [[a:alcohol-withdrawal-symptoms|dangerous withdrawal]].</p>
<h2>Pregnancy</h2>
<p>No amount of alcohol is known to be safe in pregnancy. Prenatal exposure can cause Fetal Alcohol Spectrum Disorder (FASD), a lifelong disability.</p>
<p>The good news: blood pressure, sleep, mood and liver tests improve within weeks of cutting down. See [[a:addiction-treatment-options|treatment options]].</p>
"""),
 dict(slug="health-complications-of-drug-use", cat="Drugs", icon="brain",
  title="Health complications of drug use: overdose, infections & more",
  desc="Medical complications of opioids, stimulants and other drugs: overdose, HIV and hepatitis C, endocarditis, heart attack, psychosis and harm reduction.",
  stats=[("≈ 8 in 10", "opioid deaths involve fentanyl"), ("Curable", "hepatitis C, with 8–12 weeks of pills"), ("1 in 2", "people with addiction also have a mental health condition")],
  related=["opioid-crisis-in-canada", "stimulant-addiction", "naloxone-overdose-response", "addiction-treatment-options"],
  body="""
<h2>Overdose</h2>
<p>Overdose is the most immediate danger. The unregulated supply is unpredictable: fentanyl, nitazenes, sedatives and stimulants are often mixed. Using alone, mixing substances and reduced tolerance multiply the risk. Learn the [[a:naloxone-overdose-response|overdose response steps]].</p>
<h2>Infections</h2>
<ul>
<li><strong>HIV and hepatitis C</strong> spread through shared needles and equipment. Hepatitis C is now curable with 8–12 weeks of pills, and HIV treatment prevents transmission.</li>
<li><strong>Endocarditis</strong> (infection of the heart valves), abscesses and bone infections can follow injection.</li>
</ul>
<p>Harm reduction programs provide sterile supplies, testing and treatment without judgment.</p>
<h2>Heart, lungs and brain</h2>
<ul>
<li>Cocaine and methamphetamine raise blood pressure and can cause heart attack, arrhythmia and stroke, even in young people.</li>
<li>Smoking drugs damages the lungs; opioids and sedatives suppress breathing.</li>
<li>Stimulants can cause paranoia and psychosis; see [[a:stimulant-addiction|stimulant addiction]].</li>
</ul>
<h2>Mental health</h2>
<p>About half of people with a substance use disorder also live with depression, anxiety, PTSD or another mental health condition. Treating both together works best.</p>
<h2>Other complications</h2>
<p>Dental disease, malnutrition, kidney injury, injuries, and social harms — job loss, housing instability and legal problems — compound physical health.</p>
<p>See how these fit the national picture in [[a:opioid-crisis-in-canada|the opioid crisis in Canada]] and explore [[a:addiction-treatment-options|treatment options]].</p>
"""),
 dict(slug="stimulant-addiction", cat="Drugs", icon="brain",
  title="Cocaine and meth addiction: effects, withdrawal, treatment",
  desc="How cocaine and methamphetamine addiction develops, the crash and withdrawal timeline, psychosis and heart risks, and contingency management.",
  stats=[("0–3 days", "the crash after a binge"), ("No", "approved medication yet for stimulant use disorder"), ("#1", "contingency management: the most effective therapy")],
  related=["health-complications-of-drug-use", "addiction-treatment-options", "addiction-recovery-and-relapse", "cannabis-use-disorder"],
  body="""
<h2>How stimulants affect the brain</h2>
<p>Cocaine and methamphetamine flood the brain with dopamine, producing energy, euphoria and confidence. Repeated use dulls the reward system, so ordinary pleasures feel flat and cravings grow. Methamphetamine's effects last much longer than cocaine's, often for 8–12 hours.</p>
<h2>Withdrawal timeline</h2>
[[chart:stimulant-timeline]]
<p>Stimulant withdrawal is not usually physically dangerous, but the low mood can be severe. Watch for suicidal thoughts: call or text 988 at any time.</p>
<h2>Serious risks</h2>
<ul><li>Heart attack, arrhythmia, stroke and high blood pressure</li><li>Paranoia, hallucinations and stimulant-induced psychosis</li><li>Severe weight loss, dental disease and skin sores</li><li>Overdose, especially when the supply contains fentanyl — carry [[a:naloxone-overdose-response|naloxone]] even if you only use stimulants</li></ul>
<h2>Treatment that works</h2>
<p><strong>Contingency management</strong> — small, immediate rewards for negative drug tests — has the strongest evidence. Cognitive behavioural therapy, community reinforcement, exercise and treatment of co-occurring depression or ADHD also help. There is no approved medication yet, though research is promising.</p>
<p>Read about the [[a:health-complications-of-drug-use|health complications of drug use]], the [[a:addiction-treatment-options|types of treatment]] and how to stay well long-term in [[a:addiction-recovery-and-relapse|recovery and relapse]].</p>
"""),
 dict(slug="benzodiazepine-dependence-and-tapering", cat="Medications", icon="pill",
  title="Benzodiazepine dependence: withdrawal and safe tapering",
  desc="Why benzodiazepines like lorazepam and alprazolam cause dependence, withdrawal symptoms and seizure risk, and how a gradual diazepam taper works.",
  stats=[("2–4 weeks", "of daily use can cause physical dependence"), ("≈ 10%", "typical dose reduction per step in a gradual taper"), ("Seizures", "possible if stopped suddenly")],
  related=["alcohol-withdrawal-symptoms", "addiction-treatment-options", "opioid-crisis-in-canada", "addiction-recovery-and-relapse"],
  body="""
<h2>What are benzodiazepines?</h2>
<p>Benzodiazepines — such as lorazepam (Ativan), alprazolam (Xanax), clonazepam (Rivotril) and diazepam (Valium) — are prescribed for anxiety, insomnia, seizures and alcohol withdrawal. They work well short-term, but daily use for more than a few weeks can lead to tolerance and physical dependence.</p>
<h2>Withdrawal symptoms</h2>
<p>Anxiety, insomnia, tremor, sweating, irritability, poor concentration, sensitivity to light and sound, and muscle pain. Stopping a high dose suddenly can cause seizures and delirium. Clinicians track symptoms with the [[t:tool:ciwa-b|CIWA-B scale]].</p>
<h2>How a taper works</h2>
<p>The safest approach is a slow, planned reduction, often after switching to the long-acting diazepam. Our [[t:tool:diazepam|benzodiazepine equivalence calculator]] shows diazepam equivalents based on the Ashton Manual.</p>
[[chart:benzo-taper]]
<p>Reductions are typically around 10% of the current dose every 1–4 weeks, slowing down near the end. The pace is set with the prescriber, and pausing is fine if symptoms flare.</p>
<h2>Benzodiazepines in the street supply</h2>
<p>Benzodiazepine-like drugs (such as bromazolam) increasingly appear in the unregulated opioid supply. They deepen sedation and do not respond to naloxone — another reason to call 911 and keep breathing for the person in any [[a:naloxone-overdose-response|overdose]]. See also the [[a:opioid-crisis-in-canada|opioid crisis]].</p>
<p>Benzodiazepine dependence shares mechanisms with [[a:alcohol-withdrawal-symptoms|alcohol withdrawal]]. Explore [[a:addiction-treatment-options|treatment options]].</p>
"""),
 dict(slug="cannabis-use-disorder", cat="Drugs", icon="leaf",
  title="Cannabis use disorder: risk, withdrawal and getting help",
  desc="Who develops cannabis use disorder, withdrawal symptoms and timeline, cannabinoid hyperemesis syndrome, Canada's lower-risk guidelines and treatment.",
  stats=[("≈ 1 in 10", "people who use cannabis develop cannabis use disorder"), ("≈ 1 in 6", "if use starts in adolescence"), ("1–2 weeks", "for withdrawal symptoms to settle")],
  related=["stimulant-addiction", "addiction-treatment-options", "addiction-recovery-and-relapse", "health-complications-of-drug-use"],
  body="""
<h2>Is cannabis addictive?</h2>
<p>Yes, for some people. Cannabis use disorder means continuing to use despite problems with health, work, school or relationships. The risk is higher with daily use, high-THC products and starting young.</p>
[[chart:cannabis-risk]]
<h2>Withdrawal</h2>
<p>Withdrawal starts 1–3 days after stopping, peaks around days 2–6 and settles within 1–2 weeks: irritability, anxiety, sleep problems and vivid dreams, low appetite, restlessness and cravings. The [[t:tool:cannabis-withdrawal-scale|Cannabis Withdrawal Scale]] tracks severity.</p>
<h2>Cannabinoid hyperemesis syndrome</h2>
<p>Long-term heavy use can cause repeated bouts of severe vomiting and abdominal pain, often relieved by hot showers. The only cure is stopping cannabis.</p>
<h2>Lowering risk</h2>
<p>Canada's Lower-Risk Cannabis Use Guidelines advise delaying use until adulthood, choosing lower-THC products, avoiding smoking and synthetic cannabinoids, using less often, and never driving after use. People with a personal or family history of psychosis should avoid cannabis.</p>
<h2>Treatment</h2>
<p>Cognitive behavioural therapy, motivational enhancement and contingency management are effective. Find local services through your [[t:provinces|province page]] and read about [[a:addiction-treatment-options|types of treatment]].</p>
"""),
 dict(slug="addiction-treatment-options", cat="Treatment", icon="people",
  title="Addiction treatment in Canada: detox, rehab, long-term care",
  desc="The continuum of addiction treatment in Canada: detox, outpatient and intensive programs, residential rehab, medications, recovery housing and aftercare.",
  stats=[("Free", "public addiction treatment through provincial health plans"), ("28–90 days", "typical length of residential treatment"), ("Many", "programs accept self-referral")],
  related=["addiction-recovery-and-relapse", "suboxone-buprenorphine-treatment", "alcohol-use-disorder", "stimulant-addiction"],
  body="""
<h2>Treatment is a continuum</h2>
<p>There is no single "rehab". Good care matches the intensity of treatment to the person's needs and steps up or down over time.</p>
[[chart:care-intensity]]
<h2>Withdrawal management (detox)</h2>
<p>Medical or community-based support through the first days without alcohol or drugs. Detox alone is not treatment — it is the start. It matters most for [[a:alcohol-withdrawal-symptoms|alcohol]] and [[a:benzodiazepine-dependence-and-tapering|benzodiazepine]] withdrawal, which can be dangerous.</p>
<h2>Outpatient and intensive programs</h2>
<p>Counselling while living at home, from weekly sessions to intensive day programs several days a week. Evidence-based therapies include motivational interviewing, cognitive behavioural therapy, contingency management and family therapy.</p>
<h2>Residential treatment</h2>
<p>Live-in programs, usually 28 to 90 days, combining group and individual therapy, education and skills for recovery. Public programs are free but may have wait lists; private centres charge fees. Ask about accreditation (Accreditation Canada or CARF) and medication-assisted treatment.</p>
<h2>Medications</h2>
<ul><li><strong>Opioids:</strong> [[a:suboxone-buprenorphine-treatment|buprenorphine/naloxone]], [[a:methadone-treatment|methadone]], slow-release oral morphine.</li>
<li><strong>Alcohol:</strong> naltrexone and acamprosate are first-line in Canada's 2023 guideline; gabapentin, topiramate and disulfiram are alternatives.</li>
<li><strong>Tobacco:</strong> nicotine replacement, varenicline, bupropion.</li></ul>
<h2>Long-term therapy and recovery</h2>
<p>Recovery housing, peer support (12-step, SMART Recovery), ongoing counselling and treatment of mental health conditions protect long-term recovery. Read [[a:addiction-recovery-and-relapse|recovery and relapse]] and find services in your [[t:provinces|province]].</p>
"""),
 dict(slug="addiction-recovery-and-relapse", cat="Recovery", icon="chart",
  title="Addiction recovery and relapse: what to expect long-term",
  desc="Addiction is a chronic, treatable condition. Relapse rates compared with diabetes and asthma, warning signs, relapse prevention and long-term recovery.",
  stats=[("40–60%", "relapse rate, similar to other chronic illnesses"), ("Years", "brain recovery continues long after stopping"), ("Most", "people with addiction eventually recover")],
  related=["addiction-treatment-options", "alcohol-use-disorder", "methadone-treatment", "stimulant-addiction"],
  body="""
<h2>Addiction is a chronic condition</h2>
<p>Like diabetes or high blood pressure, addiction can be managed but often needs long-term care. Relapse does not mean treatment failed — it means the plan needs adjusting.</p>
[[chart:relapse-rates]]
<h2>Warning signs of relapse</h2>
<p>Relapse usually builds over weeks: skipping meetings or appointments, isolating, poor sleep, romanticizing past use, and spending time around old triggers. Spotting these early is the key to stepping back.</p>
<h2>Relapse prevention</h2>
<ul><li>Know your triggers and have a plan for cravings (delay, distract, call someone).</li><li>Stay on medication — [[a:methadone-treatment|methadone]], [[a:suboxone-buprenorphine-treatment|buprenorphine]], naltrexone — as long as it helps.</li><li>Build support: peer groups, counselling, family.</li><li>Look after sleep, food, exercise and mental health.</li></ul>
<h2>If relapse happens</h2>
<p>Reach out quickly. After time away from opioids, tolerance is lower and overdose risk higher — never use alone and carry [[a:naloxone-overdose-response|naloxone]].</p>
<h2>Recovery is the most common outcome</h2>
<p>Studies show that most people who meet criteria for a substance use disorder eventually recover, many without formal treatment and many through it. Explore [[a:addiction-treatment-options|treatment options]] or start with your [[t:provinces|province page]].</p>
"""),
]


# ---- articles added Dec. 2026 ----
CHARTS.update({
 "pgsi": {"type": "hbar", "title": "Problem Gambling Severity Index (PGSI): score categories",
          "data": [["Non-problem gambling", 0.4, "0"], ["Low risk", 2, "1–2"], ["Moderate risk", 7, "3–7"], ["Problem gambling", 12, "8 or more"]],
          "unit": "PGSI score (0 to 27)", "source": "Ferris J, Wynne H. The Canadian Problem Gambling Index: Final Report. Canadian Centre on Substance Abuse, 2001",
          "note": "Bars show the top of each range (8+ shown as 12). The PGSI has nine questions scored 0 to 3."},
 "qc-centres": {"type": "hbar", "title": "Long-term residential therapy centres in Quebec, by funding and clientele",
          "data": [["Social assistance — men and mixed", 30, "30"], ["Social assistance — women", 5, "5"], ["First Nations and Inuit", 3, "3"], ["Private (not covered)", 7, "7"]],
          "unit": "centres", "source": "Addicto.ca map of long-term therapy centres, from a regional directory (December 2026)",
          "note": "Centres offering residential programs of one month or more."},
 "craft": {"type": "hbar", "title": "Share of reluctant loved ones who entered treatment, by family approach",
          "data": [["Al-Anon facilitation", 13, "13%"], ["Johnson-style confrontational intervention", 30, "30%"], ["CRAFT (Community Reinforcement and Family Training)", 64, "64%"]],
          "unit": "%", "source": "Miller WR, Meyers RJ, Tonigan JS. J Consult Clin Psychol 1999;67(5):688–697",
          "note": "Randomized trial of 130 family members of treatment-refusing adults with alcohol problems."},
 "aud-nnt": {"type": "hbar", "title": "Number needed to treat (NNT) to prevent one person from returning to drinking",
          "data": [["Acamprosate — any drinking", 12, "NNT 12"], ["Naltrexone 50 mg — heavy drinking", 12, "NNT 12"], ["Naltrexone 50 mg — any drinking", 20, "NNT 20"]],
          "unit": "people treated", "source": "Jonas DE et al. Pharmacotherapy for adults with alcohol use disorders in outpatient settings. JAMA 2014;311(18):1889–1900",
          "note": "A lower NNT means a larger effect. Both medications work best combined with counselling or peer support."},
})

A += [
 dict(slug="gambling-addiction", cat="Recovery", icon="calc",
  title="Gambling addiction: signs, the PGSI test and where to get help",
  desc="Problem gambling is a treatable addiction. Warning signs, the Problem Gambling Severity Index (PGSI), treatment that works and free helplines in Canada.",
  stats=[("9", "questions in the Problem Gambling Severity Index"), ("8+", "PGSI score that indicates problem gambling"), ("24/7", "free, confidential gambling helplines")],
  related=["addiction-treatment-options", "addiction-recovery-and-relapse", "supporting-a-loved-one-with-addiction", "alcohol-use-disorder"],
  body="""
<h2>What is problem gambling?</h2>
<p>Gambling disorder is recognized in the DSM-5 alongside substance use disorders: it involves the same brain reward pathways, the same loss of control and the same cycle of craving and relief. It is not about how much money a person has, but about what gambling costs them — money, time, relationships, sleep and mental health.</p>
<h2>Warning signs</h2>
<ul><li>Betting more, or for longer, than planned, and needing bigger bets for the same excitement.</li><li>Chasing losses: going back to win back money.</li><li>Lying about gambling, borrowing money or selling things to gamble.</li><li>Feeling restless or irritable when trying to cut down.</li><li>Gambling to escape stress, loneliness or low mood.</li></ul>
<h2>The PGSI self-test</h2>
<p>The Problem Gambling Severity Index, developed in Canada, asks nine questions about the past 12 months (for example, betting more than you can afford to lose, or feeling guilty about gambling). Each answer scores 0 (never) to 3 (almost always).</p>
[[chart:pgsi]]
<h2>Treatment works</h2>
<p>Cognitive behavioural therapy, motivational interviewing and peer groups such as Gamblers Anonymous help most people reduce or stop. Practical steps help too: self-exclusion from casinos and gambling sites, handing over control of money for a while, and blocking apps. Depression, anxiety, alcohol use and suicidal thoughts are common alongside problem gambling and should be treated at the same time.</p>
<h2>Free help in Canada</h2>
<p>Every province funds free gambling counselling. In Quebec, call <a href="tel:18004610140">Jeu : aide et référence</a> at 1-800-461-0140 (514-527-0140 in Montréal), 24/7. In Ontario, ConnexOntario (1-866-531-2600) connects people to gambling services. Elsewhere, call 211 or the addiction line on your [[t:provinces|province page]]. If you are thinking about suicide, call or text 988 (811, option 2, in Quebec).</p>
"""),
 dict(slug="choosing-residential-therapy-quebec", cat="Treatment", icon="building",
  title="Choosing a long-term residential therapy in Quebec",
  desc="How residential addiction therapy works in Quebec: certified centres, social assistance coverage, what to ask before calling, and a map of 45 centres.",
  stats=[("45", "long-term centres on our Quebec map"), ("35", "covered by social assistance"), ("1 month+", "typical length of a residential program")],
  related=["addiction-treatment-options", "addiction-recovery-and-relapse", "alcohol-withdrawal-symptoms", "supporting-a-loved-one-with-addiction"],
  body="""
<h2>When is residential therapy a good fit?</h2>
<p>Residential (live-in) therapy suits people whose substance use has not improved with outpatient care, who need distance from a high-risk environment, or who want an intensive start to recovery. It usually follows detox: a closed therapy is not a place to go through dangerous [[a:alcohol-withdrawal-symptoms|alcohol]] or [[a:benzodiazepine-dependence-and-tapering|benzodiazepine]] withdrawal.</p>
<h2>Public, community and private centres</h2>
<p>In Quebec, the public addiction rehabilitation centres (CRD) of each health region offer free assessment, withdrawal management and rehabilitation. Community and private centres that offer lodging must be certified by the Ministère de la Santé et des Services sociaux. Many of them accept people on last-resort financial assistance (social assistance), which can cover the stay; others charge fees.</p>
[[chart:qc-centres]]
<p>See all the centres, with addresses, phone numbers, costs and capacity, on the [[t:qc-therapy|map of long-term therapy centres in Quebec]].</p>
<h2>Questions to ask before you choose</h2>
<ul><li><b>Admission:</b> Is there a wait list? Which documents or referrals are needed? Do you accept people with court orders or legal conditions?</li>
<li><b>Program:</b> How long is it? What does a typical day look like? Are there individual sessions as well as groups? Do you work with mental health conditions, trauma or PTSD?</li>
<li><b>Daily life:</b> Private or shared rooms? Rules for outings, visits and cell phones? What can I bring?</li>
<li><b>Medical care:</b> Is medical follow-up available on site? How are medications handled? Do you accept people on [[a:methadone-treatment|methadone]] or [[a:suboxone-buprenorphine-treatment|Suboxone]]? What happens in a medical emergency?</li>
<li><b>Costs:</b> What are the fees, and is financial help available?</li>
<li><b>Family and aftercare:</b> Are there family meetings? Is there follow-up and maintenance groups after the program?</li></ul>
<h2>After the program</h2>
<p>The weeks after leaving are a high-risk time. Plan aftercare before discharge: outpatient follow-up with your CRD, peer groups, housing, and medication if it helps. After time without opioids, tolerance is lower: never use alone and carry [[a:naloxone-overdose-response|naloxone]].</p>
"""),
 dict(slug="supporting-a-loved-one-with-addiction", cat="Recovery", icon="people",
  title="How to help a loved one with addiction (the CRAFT approach)",
  desc="What helps when someone you love has an addiction: the evidence-based CRAFT approach, what to say, what to avoid, and support for families in Canada.",
  stats=[("64%", "of loved ones entered treatment with CRAFT in a trial"), ("2×", "more than confrontational interventions"), ("You", "deserve support too")],
  related=["addiction-treatment-options", "addiction-recovery-and-relapse", "naloxone-overdose-response", "alcohol-use-disorder"],
  body="""
<h2>You are not powerless</h2>
<p>Families are often told to wait for "rock bottom" or to stage a confrontation. Research points elsewhere: calm, consistent and positive communication is more likely to bring someone into treatment, and it improves the family's own well-being whether or not the person changes.</p>
[[chart:craft]]
<h2>What CRAFT teaches</h2>
<ul><li><b>Understand the pattern:</b> notice when, where and why use happens, and what the person gets out of it.</li>
<li><b>Communicate positively:</b> use "I" statements, short and specific, at calm moments — not during or right after use.</li>
<li><b>Reward sober time:</b> spend time together and show appreciation when the person is not using.</li>
<li><b>Let natural consequences happen:</b> stop covering, paying off debts or making excuses, without punishing.</li>
<li><b>Pick the moment:</b> suggest help when the person shows regret or is open, and have a phone number ready.</li>
<li><b>Stay safe:</b> have a plan if there is violence, and call 911 in danger.</li></ul>
<h2>What tends to backfire</h2>
<p>Lecturing, labelling, threats you will not carry out, and arguing with someone who is intoxicated. Shame pushes use underground.</p>
<h2>Keep them alive</h2>
<p>If your loved one uses opioids or street drugs, get a free [[a:naloxone-overdose-response|naloxone kit]] and learn the signs of overdose. Medications such as [[a:suboxone-buprenorphine-treatment|Suboxone]] and [[a:methadone-treatment|methadone]] save lives — support them, they are not "replacing one drug with another".</p>
<h2>Support for you</h2>
<p>Al-Anon, Nar-Anon and family programs offered by public addiction services help relatives cope. In Quebec, Drogue : aide et référence (1-800-265-2626) also answers family members. Find local services on your [[t:provinces|province page]].</p>
"""),
 dict(slug="medications-for-alcohol-use-disorder", cat="Medications", icon="pill",
  title="Medications for alcohol use disorder: naltrexone, acamprosate",
  desc="Naltrexone and acamprosate reduce drinking, yet few people are offered them. How they work, how well, side effects and who can prescribe them in Canada.",
  stats=[("12", "number needed to treat with acamprosate"), ("2", "first-line medications in Canadian guidelines"), ("<5%", "of people with AUD receive a medication")],
  related=["alcohol-use-disorder", "alcohol-withdrawal-symptoms", "health-complications-of-alcohol", "addiction-treatment-options"],
  body="""
<h2>An underused treatment</h2>
<p>Medications for alcohol use disorder (AUD) are safe, effective and inexpensive, yet fewer than 1 in 20 people with AUD receive one. Canada's national guideline on high-risk drinking and AUD (CRISM, 2023) recommends offering naltrexone or acamprosate to adults with moderate to severe AUD, alongside psychosocial support.</p>
[[chart:aud-nnt]]
<h2>Naltrexone</h2>
<p>Naltrexone blocks opioid receptors and dampens the "reward" of drinking, which reduces heavy drinking days and cravings. It is taken as a 50 mg tablet once a day, and can be started while still drinking. It must not be taken with opioids (including methadone or Suboxone, or opioid pain medication) and is avoided in severe liver failure. Common side effects are nausea and headache, usually mild.</p>
<h2>Acamprosate</h2>
<p>Acamprosate helps maintain abstinence after stopping, by calming the brain's glutamate system. It is taken three times a day, is safe in liver disease, but the dose must be reduced in kidney disease. Diarrhea is the most common side effect.</p>
<h2>Other options</h2>
<p>Gabapentin and topiramate are second-line options with evidence of benefit. Disulfiram (which causes a severe reaction with alcohol) is not first-line and requires close supervision. Benzodiazepines are used for [[a:alcohol-withdrawal-symptoms|withdrawal]], not for long-term treatment.</p>
<h2>How to get started</h2>
<p>Family doctors, nurse practitioners and addiction clinics can prescribe these medications. Ask for a blood test of liver and kidney function first. Medications work best with counselling or peer support; see [[a:addiction-treatment-options|treatment options]] and check your drinking with the [[t:tool:audit-c|AUDIT-C screening tool]].</p>
"""),
]
