# ClinicalVoice Matrix
## Autonomous Dictation Processing and Triage Dispatch Infrastructure

An intelligent, full-stack medical orchestration gateway that captures real-time clinician audio dictation, runs local speech-to-text transcriptions, extracts complex diagnostic entities, and dispatches actionable, prioritized standing directives checklists to dedicated clinical nurse triaging units.

---

## Core Value Proposition
In fast-paced medical environments, the transition from physician dictation to nurse action usually suffers from communication lag. This platform completely bridges that gap by running local processing pipelines that automatically turn spoken streams into organized, structured patient chart files that persist across system reboots.

---

## Target Users and Audience

The platform serves two primary user roles within a hospital, clinic, or emergency room environment, creating a continuous loop of clinical communication:

### 1. The Attending Physician / Medical Officer
Operating in fast-paced environments like the Emergency Department, Intensive Care Units, or high-volume outpatient clinics. Traditional clinical charting forces doctors to spend hours typing out patient encounters into clunky medical record software, pulling their attention away from direct patient care. VIP resolves this by translating their spoken diagnostic summaries into structured checklists instantly.

### 2. The Triage and Charge Nurse Staff
Managing active patient flow on the floor, administering medications, coordinating diagnostic scans, and executing immediate care plans. Instead of waiting for a physician to finish writing, printing, or verbally communicating orders before they can safely begin administering specialized treatment protocols, nurses receive automated floor assignments and clear checklists instantly.

---

## Operational Workflow

The system operates as a seamless, three-step clinical handoff assistant:

### Step 1: Rapid Ingestion (The Doctor)
When checking a patient, the doctor simply taps the microphone button on the workstation screen and speaks naturally about the patient status, including symptoms, vitals like blood pressure or heart rate, and history elements. The doctor stops the recording, and the backend instantly processes the audio.

### Step 2: Autonomous Synthesis (The Backend Core)
The local machine learning pipeline strips away standard speech filler, generates an instant transcript text block, and extracts vital metadata. It then acts as an automated router. It reads the severity markers and vitals, classifies the clinical case based on keywords, saves the full case package permanently to the SQLite database, and pushes the entire file directly to the corresponding Nurse dashboard room queue without requiring any manual data entry from the doctor.

### Step 3: Actionable Execution (The Nurse)
The assigned nurse logs into their screen workspace room. They immediately see the patient's record populated on their active task list alongside a ready-made, prioritized Standing Directives Checklist generated straight from the doctor's diagnostic intent. As the nurse carries out each task on the floor, they check off the boxes. When their shift ends, they click COPY NOTE to generate a perfectly formatted text summary of what has been completed, ready to paste directly into the main hospital database or share with the incoming shift team.

---


## Technical Architecture and Workflow Ledger

* Audio Ingestion: The client records an audio file using the Web Audio API and streams it to the FastAPI orchestration layer.
* Local Transcription Engine: A localized OpenAI Whisper deployment processes the binary stream into plain clinical transcript text.
* Structured Entity Extraction: A native local Ollama inference core parses the transcript text through deep-learning matrices, outputting rich JSON objects with clinical red flags, probabilities, and differential diagnostics.
* Automated Triage Routing: The platform tracks patient data points, such as heart rate and blood pressure, and assigns the record to a targeted care tier.
* Disk Ledger Persistence: Every intake record is securely logged as a JSON payload entry within a persistent SQLite database, ensuring zero data loss upon page reloads.

---

## Repository Directory Structure

VOICE-TO-INSIGHT-PLATFORM/
├── apps/
│   ├── api_gateway/        
│   ├── audio_processing/     
│   └── clinical_nlp/         
│       ├── pipeline.py     
│       └── routes.py       
├── config/                  
├── data/
│   └── platform_history.db  
└── frontend/                 
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx   
    │   │   └── page.tsx      
    │   ├── components/
    │   │   ├── AudioRecorder.tsx      
    │   │   ├── ClinicalDashboard.tsx  
    │   │   ├── LeftSidebar.tsx        
    │   │   └── NurseDashboard.tsx   
    │   └── redux/
    │       ├── clinicalSlice.ts       
    │       └── store.ts              

---

## Installation and Local Environment Setup

Follow these steps to get your local environment running on your machine.

### Prerequisites
* Python 3.10 or higher installed
* Node.js 18 or higher installed
* Ollama running locally with your chosen clinical model weights packed

---

### 1. Backend Service Configuration (FastAPI)

Navigate to the project root directory and set up an isolated virtual environment to manage dependencies securely:

1. cd voice-to-insight-platform
2. python -m venv .venv
3. On Windows run: .venv\Scripts\activate
4. On macOS or Linux run: source .venv/bin/activate
5. pip install fastapi uvicorn httpx pydantic
6. python main.py

The backend will boot up locally at http://127.0.0.1:8000

---

### 2. Frontend Interface Configuration (Next.js and React)

Open a second terminal window to configure and launch the web interface server framework:

1. cd voice-to-insight-platform/frontend
2. npm install
3. npm run dev

Open your web browser and navigate to http://localhost:3000

---

## Deep-Dive Implementation Details

### Crash-Proof Dictionary Pipeline Parsing
The extraction routine handles highly structured, modern JSON nested data shapes. To prevent standard string concatenation routine crashes where expected string instances are replaced by dictionary items, the data extraction layers implement intelligent runtime validation checks to strip nested tags safely into clean lower-case search blocks.

### Safe Hydration State Lifecycle Sync
To ensure that client dashboards never wipe data out of memory upon refreshing the browser tab, the top-level application root triggers an absolute database synchronization lifecycle hook during the component mount frame. This ensures that the state fetches all history from the database right as the UI loads.

### Nurse Clipboard Handoff Utility
Includes a professional handover tool that compiles full patient summaries, vitals metrics, and specific completed vs pending task items directly to the native operating system clipboard for error-free clinician transition workflows.

---
Developed as a high-contrast, professional-grade Clinical Decision Support Environment.
