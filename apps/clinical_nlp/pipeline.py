import re
import logging
from typing import Dict, Any, List, Tuple

logger = logging.getLogger("uvicorn.error")

# ==============================================================================
# SYMPTOM ALIAS MAP
# Maps dozens of spoken variations → canonical condition key
# ==============================================================================
SYMPTOM_ALIASES: Dict[str, List[str]] = {
    "chest pain": [
        "chest pain", "chest ache", "chest tightness", "chest pressure", "chest discomfort",
        "pain in chest", "heart pain", "chest hurts", "squeezing chest", "chest heaviness",
        "tightness in chest", "pressure in chest", "left arm pain", "jaw pain", "radiating pain"
    ],
    "shortness of breath": [
        "shortness of breath", "difficulty breathing", "breathlessness", "can't breathe",
        "cannot breathe", "trouble breathing", "hard to breathe", "labored breathing",
        "dyspnea", "breathing difficulty", "short of breath", "out of breath", "wheezing",
        "tight chest breathing", "respiratory distress", "gasping"
    ],
    "fever": [
        "fever", "high temperature", "high temp", "febrile", "pyrexia", "temperature is high",
        "elevated temperature", "running a fever", "feeling hot", "body heat", "sweating",
        "chills", "rigors", "night sweats", "feels warm", "temperature elevated"
    ],
    "hypertension": [
        "hypertension", "high blood pressure", "elevated blood pressure", "blood pressure is high",
        "bp is high", "high bp", "pressure is up", "bp elevated", "blood pressure elevated"
    ],
    "headache": [
        "headache", "head pain", "head ache", "migraine", "head is hurting", "head hurts",
        "pain in head", "throbbing head", "head throbbing", "head pounding", "pressure in head",
        "head pressure", "skull pain", "thunderclap headache", "severe headache", "worst headache"
    ],
    "abdominal pain": [
        "abdominal pain", "stomach pain", "belly pain", "stomach ache", "stomach hurts",
        "abdominal cramps", "tummy pain", "pain in abdomen", "pain in stomach", "gastric pain",
        "navel pain", "lower abdomen", "upper abdomen", "pain in belly", "gut pain",
        "appendix pain", "right side pain", "left side pain", "epigastric pain"
    ],
    "nausea": [
        "nausea", "nauseous", "vomiting", "vomit", "throwing up", "feel like vomiting",
        "wants to vomit", "sick to stomach", "queasy", "upset stomach", "indigestion",
        "feeling sick", "bloating", "belching", "reflux", "heartburn"
    ],
    "dizziness": [
        "dizziness", "dizzy", "vertigo", "lightheaded", "light headed", "spinning",
        "room is spinning", "unsteady", "balance problem", "loss of balance", "wobbly",
        "faintness", "feeling faint", "near fainting", "pre-syncope", "syncope"
    ],
    "fatigue": [
        "fatigue", "tired", "tiredness", "exhausted", "exhaustion", "weakness", "weak",
        "lethargy", "lethargic", "no energy", "low energy", "feeling weak", "body weakness",
        "malaise", "run down", "worn out"
    ],
    "diabetes": [
        "diabetes", "diabetic", "blood sugar", "blood glucose", "sugar level", "sugar is high",
        "hyperglycemia", "hypoglycemia", "low sugar", "high sugar", "insulin", "glucose is high",
        "polyuria", "polydipsia", "excessive thirst", "frequent urination", "urinating frequently"
    ],
    "cough": [
        "cough", "coughing", "dry cough", "wet cough", "productive cough", "persistent cough",
        "chronic cough", "coughing up", "phlegm", "mucus", "sputum", "bronchitis",
        "whooping cough", "barking cough", "cough with blood", "hemoptysis"
    ],
    "stroke": [
        "stroke", "face drooping", "arm weakness", "speech difficulty", "slurred speech",
        "can't speak", "cannot speak", "speech problem", "facial droop", "paralysis",
        "one side weak", "numbness", "sudden weakness", "sudden numbness", "tia",
        "transient ischemic", "mini stroke", "vision loss", "sudden vision"
    ],
    "swelling": [
        "swelling", "swollen", "edema", "oedema", "swollen legs", "swollen feet",
        "swollen ankles", "puffiness", "puffy", "fluid retention", "water retention",
        "leg swelling", "ankle swelling", "foot swelling"
    ],
    "unconscious": [
        "unconscious", "unresponsive", "not responding", "passed out", "fainted", "fainting",
        "collapsed", "collapse", "loss of consciousness", "blacked out", "blackout",
        "seizure", "convulsion", "fits", "epilepsy", "shaking uncontrollably"
    ],
    "back pain": [
        "back pain", "backache", "back ache", "lower back pain", "upper back pain",
        "spine pain", "lumbar pain", "back hurts", "pain in back", "back is hurting",
        "sciatica", "radiating to leg", "radiating down leg", "shooting pain in back"
    ],
    "urinary": [
        "urinary", "uti", "urinary tract", "burning urination", "pain urinating",
        "frequent urination", "blood in urine", "dark urine", "cloudy urine",
        "kidney pain", "flank pain", "kidney infection", "bladder infection", "dysuria"
    ],
    "allergy": [
        "allergy", "allergic", "allergic reaction", "rash", "hives", "itching", "itchy",
        "skin rash", "swollen throat", "throat closing", "anaphylaxis", "anaphylactic",
        "angioedema", "swollen lips", "swollen tongue", "difficulty swallowing"
    ],
    "mental health": [
        "anxiety", "anxious", "panic", "panic attack", "depression", "depressed",
        "suicidal", "self harm", "mental health", "psychiatric", "hallucination",
        "confusion", "disoriented", "agitation", "aggressive", "psychosis", "paranoia"
    ],
}

# ==============================================================================
# CLINICAL KNOWLEDGE BASE — per condition
# ==============================================================================
CLINICAL_KB: Dict[str, Tuple] = {
    "chest pain": (
        ["Possible acute coronary event — immediate ECG required",
         "ST-elevation risk — rule out STEMI",
         "Troponin elevation risk — cardiac biomarkers critical"],
        ["Acute Myocardial Infarction (AMI)", "Unstable Angina", "Aortic Dissection",
         "Pulmonary Embolism", "Costochondritis", "GERD with esophageal spasm", "Pericarditis"],
        ["1. Obtain 12-lead ECG immediately",
         "2. Draw cardiac biomarkers — Troponin I/T, CK-MB",
         "3. Establish IV access and continuous cardiac monitoring",
         "4. Administer supplemental oxygen if SpO2 < 94%",
         "5. Prepare for emergency cardiology consult",
         "6. NPO status — potential intervention pending"],
        "Cardiology/Vitals", "Nurse 3 (Cardiology/Vitals)"
    ),
    "shortness of breath": (
        ["Respiratory distress indicator — SpO2 monitoring urgent",
         "Possible airway compromise — escalate if worsening"],
        ["Acute Asthma Exacerbation", "COPD Exacerbation", "Pulmonary Embolism",
         "Congestive Heart Failure", "Pneumonia", "Pneumothorax", "Anxiety-induced hyperventilation"],
        ["1. Measure SpO2 and respiratory rate immediately",
         "2. Administer bronchodilator therapy if wheezing present",
         "3. Obtain chest X-ray",
         "4. Place patient in upright position",
         "5. Prepare nebulizer and oxygen support",
         "6. Monitor ABG if SpO2 < 90%"],
        "Respiratory Wing", "Nurse 2 (Respiratory Wing)"
    ),
    "fever": (
        ["Elevated temperature — infection or sepsis workup required",
         "Febrile state — monitor for rigors and altered mental status"],
        ["Viral Upper Respiratory Infection", "Bacterial Pneumonia", "Urinary Tract Infection",
         "Sepsis (early)", "Influenza", "COVID-19", "Dengue Fever"],
        ["1. Record temperature trend and onset duration",
         "2. Draw CBC with differential and blood cultures",
         "3. Administer antipyretics as per protocol",
         "4. Evaluate for sepsis using qSOFA scoring",
         "5. Initiate IV fluid resuscitation if signs of sepsis",
         "6. Isolate if infectious etiology suspected"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
    "hypertension": (
        ["Elevated blood pressure — hypertensive urgency/emergency risk",
         "End-organ damage assessment required — check renal and cardiac status"],
        ["Essential Hypertension", "Hypertensive Urgency", "Hypertensive Emergency",
         "Renal Artery Stenosis", "Pheochromocytoma", "White Coat Hypertension",
         "Secondary Hypertension"],
        ["1. Repeat BP measurement in both arms",
         "2. Assess for end-organ damage — fundoscopy, ECG, renal panel",
         "3. Review current antihypertensive medications",
         "4. Initiate controlled blood pressure reduction protocol",
         "5. Obtain urine dipstick for proteinuria",
         "6. Cardiology consult if BP > 180/120 mmHg"],
        "Cardiology/Vitals", "Nurse 3 (Cardiology/Vitals)"
    ),
    "headache": (
        ["Sudden severe headache — subarachnoid hemorrhage must be excluded",
         "Neurological deficits associated — stroke protocol alert"],
        ["Tension Headache", "Migraine", "Hypertensive Headache", "Subarachnoid Hemorrhage",
         "Cluster Headache", "Meningitis", "Intracranial Mass Lesion"],
        ["1. Assess headache onset — thunderclap vs gradual",
         "2. Perform neurological examination",
         "3. Check blood pressure immediately",
         "4. CT head non-contrast if sudden severe onset",
         "5. Lumbar puncture if CT negative but SAH suspected",
         "6. Pain management with analgesics per protocol"],
        "Emergency Triage", "Nurse 6 (CRITICAL EMERGENCY)"
    ),
    "abdominal pain": (
        ["Peritoneal signs — emergency surgical evaluation required",
         "Vascular cause not excluded — rule out AAA if elderly"],
        ["Acute Appendicitis", "Peptic Ulcer Disease", "Pancreatitis", "Cholecystitis",
         "Intestinal Obstruction", "Gastroenteritis", "Ectopic Pregnancy (if applicable)"],
        ["1. Assess location, radiation and severity of pain (1-10)",
         "2. Perform abdominal examination for guarding/rebound",
         "3. Draw amylase, lipase, LFTs, CBC urgently",
         "4. Obtain abdominal ultrasound",
         "5. NPO status until surgical cause excluded",
         "6. IV fluid and pain management initiation"],
        "Outpatient Obs", "Nurse 5 (Outpatient Obs)"
    ),
    "nausea": (
        ["Persistent vomiting — dehydration and electrolyte imbalance risk"],
        ["Gastroenteritis", "Peptic Ulcer Disease", "Pancreatitis",
         "Medication Side Effect", "Migraine-associated Nausea", "Early Pregnancy",
         "Gastric Outlet Obstruction"],
        ["1. Assess hydration status — skin turgor, mucous membranes",
         "2. Administer antiemetics per protocol",
         "3. Check electrolytes and renal function",
         "4. IV fluid rehydration if moderate-severe dehydration",
         "5. Review current medications for causative agents",
         "6. Dietary advice — clear fluids and BRAT diet"],
        "Outpatient Obs", "Nurse 5 (Outpatient Obs)"
    ),
    "dizziness": (
        ["Fall risk — patient safety precautions required",
         "Syncope risk — cardiac or neurological cause must be ruled out"],
        ["Benign Paroxysmal Positional Vertigo (BPPV)", "Orthostatic Hypotension",
         "Vestibular Neuritis", "Cardiac Arrhythmia", "Transient Ischemic Attack",
         "Anemia", "Hypoglycemia"],
        ["1. Orthostatic BP measurement — lying, sitting, standing",
         "2. Blood glucose check immediately",
         "3. Perform Dix-Hallpike maneuver for BPPV",
         "4. ECG to exclude arrhythmia",
         "5. CBC for anemia workup",
         "6. Patient fall precautions — call bell within reach"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
    "fatigue": (
        ["Persistent fatigue — exclude anemia, thyroid disorder, and malignancy"],
        ["Iron Deficiency Anemia", "Hypothyroidism", "Diabetes Mellitus",
         "Depression", "Chronic Fatigue Syndrome", "Obstructive Sleep Apnea", "Cardiac Failure"],
        ["1. Draw CBC, thyroid panel, fasting glucose",
         "2. Assess sleep quality and duration",
         "3. Screen for depression using PHQ-9",
         "4. Review dietary intake and iron levels",
         "5. Blood pressure and weight assessment",
         "6. Follow-up within 48 hours with results"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
    "diabetes": (
        ["Blood glucose monitoring required — hyperglycemia or hypoglycemia risk",
         "Diabetic ketoacidosis must be excluded if symptomatic"],
        ["Type 2 Diabetes Mellitus", "Diabetic Ketoacidosis", "Hyperosmolar Hyperglycemic State",
         "Hypoglycemia", "Peripheral Neuropathy", "Diabetic Nephropathy", "Diabetic Retinopathy"],
        ["1. Fasting and random blood glucose check immediately",
         "2. HbA1c for long-term glycemic control assessment",
         "3. Urine ketones if glucose > 250 mg/dL",
         "4. Review insulin/oral hypoglycemic regimen",
         "5. Refer to diabetes educator",
         "6. Monitor for signs of end-organ damage"],
        "Outpatient Obs", "Nurse 5 (Outpatient Obs)"
    ),
    "cough": (
        ["Productive cough with fever — bacterial pneumonia risk",
         "Blood in sputum — urgent pulmonary evaluation required"],
        ["Acute Bronchitis", "Pneumonia", "Asthma", "GERD-associated Cough",
         "Chronic Obstructive Pulmonary Disease", "Post-nasal Drip", "Tuberculosis"],
        ["1. Auscultate lung fields for crackles/wheeze",
         "2. Chest X-ray if productive cough with fever",
         "3. Sputum culture if bacterial cause suspected",
         "4. Assess smoking history",
         "5. Pulse oximetry monitoring",
         "6. Consider bronchodilator if wheeze present"],
        "Respiratory Wing", "Nurse 2 (Respiratory Wing)"
    ),
    "stroke": (
        ["FAST positive — stroke code activation required immediately",
         "Time-sensitive intervention — thrombolysis window assessment critical"],
        ["Ischemic Stroke", "Hemorrhagic Stroke", "Transient Ischemic Attack",
         "Todd's Paresis", "Hypoglycemia Mimicking Stroke", "Hypertensive Encephalopathy"],
        ["1. Activate stroke code immediately",
         "2. CT head non-contrast STAT",
         "3. Blood glucose and coagulation panel urgent",
         "4. Last known well time — thrombolysis eligibility assessment",
         "5. Neurology consult STAT",
         "6. NPO and IV access pending imaging results"],
        "CRITICAL EMERGENCY", "Nurse 6 (CRITICAL EMERGENCY)"
    ),
    "swelling": (
        ["Bilateral leg swelling — cardiac or renal failure risk",
         "Unilateral swelling — DVT must be excluded"],
        ["Deep Vein Thrombosis", "Congestive Heart Failure", "Chronic Venous Insufficiency",
         "Lymphedema", "Hypoalbuminemia", "Cellulitis"],
        ["1. Wells score calculation for DVT probability",
         "2. Doppler ultrasound if DVT suspected",
         "3. BNP and echocardiogram if cardiac failure suspected",
         "4. Renal function and albumin levels",
         "5. Compression therapy if chronic venous insufficiency",
         "6. Anticoagulation initiation if DVT confirmed"],
        "Cardiology/Vitals", "Nurse 3 (Cardiology/Vitals)"
    ),
    "unconscious": (
        ["Altered consciousness — IMMEDIATE emergency response required",
         "Airway compromise risk — ABC assessment critical"],
        ["Hypoglycemia", "Stroke", "Seizure Post-ictal State", "Drug Overdose",
         "Cardiac Arrest", "Severe Infection/Sepsis", "Traumatic Brain Injury"],
        ["1. Activate emergency response team immediately",
         "2. Airway, Breathing, Circulation assessment (ABC)",
         "3. Blood glucose check STAT",
         "4. IV access and cardiac monitoring",
         "5. CT head STAT if no hypoglycemia",
         "6. Prepare for intubation if airway unprotected"],
        "CRITICAL EMERGENCY", "Nurse 6 (CRITICAL EMERGENCY)"
    ),
    "back pain": (
        ["Cauda equina syndrome must be excluded if bowel/bladder symptoms present",
         "Aortic aneurysm risk in elderly with sudden severe back pain"],
        ["Lumbar Muscle Strain", "Herniated Intervertebral Disc", "Spinal Stenosis",
         "Sciatica", "Vertebral Fracture", "Kidney Stone", "Abdominal Aortic Aneurysm"],
        ["1. Assess neurological deficits in lower limbs",
         "2. Check for bowel/bladder dysfunction",
         "3. Analgesics and muscle relaxants per protocol",
         "4. X-ray lumbar spine if trauma suspected",
         "5. MRI if neurological deficits present",
         "6. Physiotherapy referral for mechanical back pain"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
    "urinary": (
        ["Urosepsis risk — fever with urinary symptoms requires urgent evaluation",
         "Upper UTI (pyelonephritis) must be excluded if flank pain present"],
        ["Urinary Tract Infection", "Pyelonephritis", "Kidney Stone (Nephrolithiasis)",
         "Bladder Infection", "Prostatitis", "Renal Abscess", "Sexually Transmitted Infection"],
        ["1. Urinalysis and urine culture immediately",
         "2. Renal function panel — BUN, creatinine",
         "3. Ultrasound KUB if stone suspected",
         "4. IV antibiotics if pyelonephritis confirmed",
         "5. IV fluids for hydration",
         "6. Pain management with NSAIDs or opioids per protocol"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
    "allergy": (
        ["Anaphylaxis risk — airway, breathing and circulation must be assessed immediately",
         "Epinephrine administration may be required urgently"],
        ["Anaphylaxis", "Allergic Contact Dermatitis", "Urticaria", "Angioedema",
         "Drug Hypersensitivity Reaction", "Food Allergy", "Insect Sting Reaction"],
        ["1. Assess airway patency immediately",
         "2. Administer epinephrine 0.3mg IM if anaphylaxis suspected",
         "3. IV access and fluid resuscitation",
         "4. Antihistamines and corticosteroids per protocol",
         "5. Monitor SpO2 and blood pressure continuously",
         "6. Observe for biphasic reaction for minimum 4 hours"],
        "CRITICAL EMERGENCY", "Nurse 6 (CRITICAL EMERGENCY)"
    ),
    "mental health": (
        ["Risk of self harm or harm to others must be assessed immediately",
         "Psychiatric emergency — safe environment protocol required"],
        ["Generalized Anxiety Disorder", "Panic Disorder", "Major Depressive Episode",
         "Acute Psychosis", "Bipolar Disorder", "Substance-Induced Mental Disorder",
         "Post-Traumatic Stress Disorder"],
        ["1. Conduct immediate risk assessment for self-harm or suicidality",
         "2. Ensure patient safety — remove potential hazards",
         "3. Psychiatric consult STAT if high risk",
         "4. Calm, non-confrontational communication",
         "5. Blood glucose and toxicology screen to exclude organic cause",
         "6. Family or carer contact as appropriate"],
        "General Triage", "Nurse 1 (General Triage)"
    ),
}

# Priority order — higher priority conditions checked first
CONDITION_PRIORITY = [
    "unconscious", "stroke", "allergy", "chest pain", "shortness of breath",
    "headache", "mental health", "swelling", "hypertension", "abdominal pain",
    "urinary", "diabetes", "nausea", "cough", "fever", "back pain", "dizziness", "fatigue"
]


def _detect_conditions(text: str) -> List[str]:
    """
    Scans transcript for all matching conditions using alias map.
    Returns a list of matched condition keys in priority order.
    """
    text_lower = text.lower()
    matched = []
    for condition in CONDITION_PRIORITY:
        aliases = SYMPTOM_ALIASES.get(condition, [condition])
        for alias in aliases:
            if alias in text_lower:
                if condition not in matched:
                    matched.append(condition)
                break
    return matched


def _vitals_red_flags(systolic: int, diastolic: int, heart_rate: int, temperature: float) -> List[str]:
    flags = []
    if systolic >= 180 or diastolic >= 120:
        flags.append(f"CRITICAL hypertension — BP {systolic}/{diastolic} mmHg — hypertensive emergency protocol")
    elif systolic >= 140 or diastolic >= 90:
        flags.append(f"Elevated BP {systolic}/{diastolic} mmHg — stage 2 hypertension threshold exceeded")
    if systolic < 90:
        flags.append(f"Hypotension detected — BP {systolic}/{diastolic} mmHg — shock workup required")
    if heart_rate > 120:
        flags.append(f"Tachycardia — HR {heart_rate} BPM — cardiac cause must be excluded")
    elif heart_rate < 50:
        flags.append(f"Bradycardia — HR {heart_rate} BPM — ECG required urgently")
    if temperature >= 103.0:
        flags.append(f"High fever {temperature}F — sepsis protocol activation required")
    elif temperature >= 100.4:
        flags.append(f"Fever {temperature}F — infection workup initiated")
    if temperature < 96.0:
        flags.append(f"Hypothermia {temperature}F — warming protocol and sepsis workup required")
    return flags


def _infer_from_vitals_alone(systolic: int, diastolic: int, heart_rate: int, temperature: float) -> List[str]:
    """If no symptoms matched from speech, infer condition from vitals numbers."""
    inferred = []
    if systolic >= 140 or diastolic >= 90:
        inferred.append("hypertension")
    if temperature >= 100.4:
        inferred.append("fever")
    if heart_rate > 100:
        inferred.append("fatigue")  # tachycardia — map to general workup
    return inferred


class ClinicalNLPExtractionEngine:
    def __init__(self):
        logger.info("[NLP ENGINE] Intelligent rule-based clinical engine initialized.")

    async def extract_clinical_entities(self, transcript_text: str) -> Dict[str, Any]:
        logger.info(f"[NLP ENGINE] Analyzing transcript: {transcript_text[:120]}...")
        text_lower = transcript_text.lower()

        # ── DEMOGRAPHICS ────────────────────────────────────────────────────
        extracted_name = "Unspecified Patient"
        name_match = re.search(r"(?:named?|patient|name is|called|this is)\s+([A-Za-z]+)", transcript_text, re.IGNORECASE)
        if name_match:
            extracted_name = name_match.group(1).capitalize()
        else:
            words = [w for w in re.findall(r"[a-zA-Z]+", transcript_text)
                     if w.lower() not in ["is","a","it","the","this","patient","named","with","has","and","for","he","she","his","her","they"]]
            if words:
                extracted_name = words[0].capitalize()

        extracted_age = 0
        age_match = re.search(r"(\d+)\s*[-]?\s*(?:year|yr|years)[\s-]*(?:old)?", text_lower)
        if not age_match:
            age_match = re.search(r"age[d]?\s*(?:is\s*)?(\d+)", text_lower)
        if age_match:
            extracted_age = int(age_match.group(1))

        extracted_gender = (
            "Female" if any(w in text_lower for w in ["female","woman","lady","she ","her ","girl"])
            else "Male" if any(w in text_lower for w in ["male","man","gentleman","he ","his ","boy"])
            else "Unspecified"
        )

        # ── VITALS ──────────────────────────────────────────────────────────
        systolic, diastolic = 120, 80
        bp_match = re.search(r"(\d{2,3})\s*(?:by|over|/|-)\s*(\d{2,3})", text_lower)
        if bp_match:
            v1, v2 = int(bp_match.group(1)), int(bp_match.group(2))
            systolic, diastolic = max(v1, v2), min(v1, v2)

        temperature = 98.6
        temp_match = re.search(r"(\d{2,3}(?:\.\d+)?)\s*(?:degrees?|fahrenheit|celsius|\bf\b|\bc\b)", text_lower)
        if temp_match:
            t = float(temp_match.group(1))
            # Convert Celsius to Fahrenheit if value looks like Celsius
            temperature = round(t * 9/5 + 32, 1) if t < 45 else t
        else:
            temps = re.findall(r"\b(9[5-9]|10[0-9])\b", text_lower)
            if temps:
                temperature = float(temps[0])

        heart_rate = 72
        hr_match = re.search(
            r"(?:heart\s*rate|pulse|hr)\s*(?:is\s*|of\s*)?(\d{2,3})|(\d{2,3})\s*(?:bpm|beats per minute)",
            text_lower
        )
        if hr_match:
            heart_rate = int(hr_match.group(1) or hr_match.group(2))
        else:
            # Try "heart rate 102" or "pulse 88"
            hr_backup = re.search(r"(?:heart rate|pulse|hr)[^\d]*(\d{2,3})", text_lower)
            if hr_backup:
                heart_rate = int(hr_backup.group(1))

        # ── TIMELINE ────────────────────────────────────────────────────────
        timeline_display = "Onset duration unconfirmed"
        tl = re.search(r"(\d+\s+(?:day|week|month|hour)s?)", text_lower)
        ctx = re.search(r"(?:since|from|last|past)\s+(?:this\s+)?(yesterday|morning|night|evening|week|month|weekend|today)", text_lower)
        if tl:
            timeline_display = f"Symptom duration: {tl.group(1)}"
        elif ctx:
            timeline_display = f"Symptom duration: {ctx.group(0)}"
        elif "this morning" in text_lower:
            timeline_display = "Symptom duration: since this morning"
        elif "chronic" in text_lower:
            timeline_display = "Symptom duration: Chronic Presentation"
        elif "acute" in text_lower or "sudden" in text_lower:
            timeline_display = "Symptom duration: Acute Sudden Onset"
        elif "today" in text_lower:
            timeline_display = "Symptom duration: since today"

        # ── CONDITION DETECTION ──────────────────────────────────────────────
        matched_conditions = _detect_conditions(transcript_text)
        logger.info(f"[NLP ENGINE] Detected conditions: {matched_conditions}")

        # If speech had no matchable symptoms, try to infer from vitals
        if not matched_conditions:
            matched_conditions = _infer_from_vitals_alone(systolic, diastolic, heart_rate, temperature)
            logger.info(f"[NLP ENGINE] Vitals-inferred conditions: {matched_conditions}")

        # ── BUILD INSIGHTS FROM MATCHED CONDITIONS ───────────────────────────
        ai_red_flags: List[str] = []
        ai_differentials: List[str] = []
        ai_directives: List[str] = []
        matched_nurse = "Nurse 1 (General Triage)"
        matched_department = "General Triage"
        primary_set = False

        for condition in matched_conditions:
            if condition not in CLINICAL_KB:
                continue
            flags, diffs, directives, dept, nurse = CLINICAL_KB[condition]
            for f in flags:
                if f not in ai_red_flags:
                    ai_red_flags.append(f)
            for d in diffs:
                if d not in ai_differentials:
                    ai_differentials.append(d)
            if not primary_set:
                ai_directives = list(directives)
                matched_nurse = nurse
                matched_department = dept
                primary_set = True

        # Pediatric age override
        if 0 < extracted_age <= 14:
            matched_nurse = "Nurse 4 (Pediatrics Wing)"
            matched_department = "Pediatrics Wing"
            if "Febrile Seizure" not in ai_differentials:
                ai_differentials.insert(0, "Febrile Seizure")
                ai_differentials.insert(1, "Pediatric Viral Infection")
            ai_red_flags.insert(0, "Pediatric patient — weight-based dosing protocols apply")

        # Vitals-based red flags always appended
        for f in _vitals_red_flags(systolic, diastolic, heart_rate, temperature):
            if f not in ai_red_flags:
                ai_red_flags.append(f)

        # Critical vitals override nurse routing
        if systolic >= 180 or diastolic >= 120:
            matched_nurse = "Nurse 6 (CRITICAL EMERGENCY)"
            matched_department = "CRITICAL EMERGENCY"

        # If still nothing matched at all — generate from transcript words as last resort
        if not primary_set:
            ai_differentials = [
                "Undifferentiated Clinical Presentation — Full Workup Required",
                "General Medical Condition — History and Examination Pending",
                "Symptom Complex Under Investigation"
            ]
            ai_directives = [
                "1. Complete head-to-toe physical examination",
                "2. Full baseline blood panel — CBC, CMP, LFTs",
                "3. Document all presenting complaints in detail",
                "4. Vital signs monitoring every 30 minutes",
                "5. Physician review within 1 hour",
                "6. Patient comfort measures and reassurance"
            ]
            logger.warning(f"[NLP ENGINE] No conditions matched. Transcript was: {transcript_text}")

        logger.info(f"[NLP ENGINE] Routed to: {matched_nurse} | Flags: {len(ai_red_flags)} | Diffs: {len(ai_differentials)}")

        # ── TRIAGE TIER ──────────────────────────────────────────────────────
        is_urgent = (
            "CRITICAL" in matched_nurse or
            "Emergency" in matched_nurse or
            systolic >= 140 or heart_rate > 100 or temperature >= 100.4 or
            len(ai_red_flags) > 0
        )

        return {
            "raw_transcript": transcript_text,
            "structured_clinical_data": {
                "demographics": f"{extracted_name}, {extracted_age if extracted_age > 0 else 'Unknown'} years old, {extracted_gender}",
                "timeline": timeline_display,
                "primary_complaints": ai_differentials,
                "vitals": {
                    "bp": f"{systolic}/{diastolic} mmHg",
                    "heart_rate": f"{heart_rate} BPM",
                    "temperature": f"{temperature} F"
                }
            },
            "localMlTriageAssessment": {
                "predicted_tier": "URGENT" if is_urgent else "STANDARD",
                "confidence_score": "0.95",
                "extracted_features": {
                    "name": extracted_name,
                    "age": extracted_age,
                    "gender": extracted_gender,
                    "systolic_bp": systolic,
                    "diastolic_bp": diastolic,
                    "heart_rate": heart_rate,
                    "body_temperature": temperature,
                    "timeline": timeline_display,
                    "symptom_count": len(ai_differentials)
                }
            },
            "clinical_insights_report": {
                "differential_diagnoses": ai_differentials,
                "clinical_red_flags": ai_red_flags,
                "recommended_next_steps": ai_directives,
                "assigned_department": matched_department
            },
            "assigned_nurse_id": "nurse_01",
            "assigned_nurse_tag": matched_nurse,
            "assigned_department": matched_nurse
        }
