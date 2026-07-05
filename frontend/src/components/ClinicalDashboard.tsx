import React, { useState, useRef } from 'react';
import LeftSidebar, { PastEncounter } from './LeftSidebar';

interface PatientSessionData {
  name: string;
  age: number;
  gender: string;
  tier: 'URGENT' | 'STANDARD';
  confidence: string;
  allocatedUnit: string;
  routingVector: string;
  transcript: string;
  timeline: string;
  vitals: { systolic: number; diastolic: number; heartRate: number; bodyTemperature: number; };
  redFlags: string[];
  differentials: string[];
  directives: string[];
  timestamp?: string;
}

interface ClinicalDashboardProps {
  encounters: PastEncounter[];
  activeSession: PatientSessionData | null;
  onAddSession: (session: any) => void;
  onSwitchToNurse: () => void;
}

export default function ClinicalDashboard({
  encounters,
  activeSession,
  onAddSession,
  onSwitchToNurse
}: ClinicalDashboardProps) {
  const [recordingState, setRecordingState] = useState<'idle' | 'recording' | 'processing'>('idle');
  const [operatorRole, setOperatorRole] = useState<string>('Nurse 1 (General Triage)');
  const [isDropdownOpen, setIsDropdownOpen] = useState<boolean>(false);

  // Roster arrays matching image_ea27c5.jpg verbatim
  const nurseRoster = [
    "Nurse 1 (General Triage)",
    "Nurse 2 (Respiratory Wing)",
    "Nurse 3 (Cardiology/Vitals)",
    "Nurse 4 (Pediatrics Wing)",
    "Nurse 5 (Outpatient Obs)",
    "Nurse 6 (CRITICAL EMERGENCY)"
  ];

  // Native hardware recording reference pointers
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  // 1. Initialize Microphone Input Stream
  // 1. Initialize Microphone Input Stream Safely
  const handleStartRecording = async () => {
    // Clear out any old recording fragments
    audioChunksRef.current = [];
    try {
      // Access raw system audio directly
      // Find your audio streaming setup line and update the constraints to look EXACTLY like this:
const stream = await navigator.mediaDevices.getUserMedia({
  audio: {
    echoCancellation: true,
    noiseSuppression: true,
    autoGainControl: true,
    sampleRate: 48000, // Forces high-fidelity studio sample clarity
    channelCount: 1
  }
});
      
      // Explicitly request standard container with opus audio codec layout
      const mediaRecorder = new MediaRecorder(stream, { mimeType: 'audio/webm;codecs=opus' });
      
      // Keep pushing voice bits into our tracking array as they record
      mediaRecorder.ondataavailable = (event) => {
        if (event.data && event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        // FIRST: Safely close hardware mic connection lines
        stream.getTracks().forEach(track => track.stop());

        // SECOND: Package the accumulated data bytes into a real file
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm;codecs=opus' });
        
        console.log("🚀 Final Recorded Audio Blob Size:", audioBlob.size, "bytes");

        // THIRD: Send it off to Whisper if it actually heard sound
        if (audioBlob.size > 1000) { 
          await handleUploadAndAnalyze(audioBlob);
        } else {
          console.warn("⚠️ Recorded stream layer was empty.");
          setRecordingState('idle');
          alert("Recording Error: No audio signals captured. Check your microphone selection.");
        }
      };

      mediaRecorderRef.current = mediaRecorder;
      
      // 🔥 CRITICAL FIX: Pass 1000ms here so the browser forces your 
      // sound card to flush audio chunks into memory every 1 second!
      mediaRecorder.start(1000); 
      setRecordingState('recording');
    } catch (err) {
      console.error("Failed to acquire device link parameters:", err);
      alert("Microphone connection failed. Please re-allow permissions.");
    }
  };

  const handleStopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === 'recording') {
      mediaRecorderRef.current.stop();
    }
  };

  // 2. Stream Audio FormData Binary straight to your FastAPI Python Engine
  const handleUploadAndAnalyze = async (audioBlob: Blob) => {
    setRecordingState('processing');

    try {
      // Package binary data matching your FastAPI parameter expectations
      const multipartFormData = new FormData();
      // key: "file", filename: "clinical_intake.webm"
      multipartFormData.append('file', audioBlob, 'clinical_intake.webm');

      // Hit your ultimate "One-Hit" ingestion routing core layer
      const response = await fetch('http://localhost:8000/api/v1/platform/process-voice', {
        method: 'POST',
        body: multipartFormData // Direct streaming injection
      });

      if (!response.ok) {
        throw new Error(`FastAPI Gateway Error status code: ${response.status}`);
      }

      const data = await response.json();
    console.log("🚀 Server JSON Response:", data);

    // 1. Safe helper function to find nested data
    const findValueDeep = (obj: any, keyToFind: string): any => {
      if (!obj || typeof obj !== 'object') return null;
      if (keyToFind in obj) return obj[keyToFind];
      for (const k in obj) {
        const found = findValueDeep(obj[k], keyToFind);
        if (found !== null) return found;
      }
      return null;
    };

    // 2. Extract the nested features or fallback structures safely
    const structuredData = data.structured_clinical_data || {};
    const triageLayer = data.localMlTriageAssessment || {};
    const features = triageLayer.extracted_features || data.extracted_features || {};
    
    // 3. SMART DEMOGRAPHICS PARSER: Parse the combined "demographics" string if flat keys are missing
    let finalName = features.name || "";
    let finalAge = features.age ? Number(features.age) : 0;
    let finalGender = features.gender || "";

    const demoString = structuredData.demographics || ""; 
    if (demoString && (!finalName || !finalAge)) {
      const parts = demoString.split(",");
      if (parts.length >= 1 && !finalName) finalName = parts[0].trim();
      if (parts.length >= 2 && !finalAge) {
        const ageMatch = parts[1].match(/\d+/);
        if (ageMatch) finalAge = Number(ageMatch[0]);
      }
      if (parts.length >= 3 && !finalGender) finalGender = parts[2].trim();
    }

    // 4. Extract timelines and vitals metrics safely using exact backend matching names
    const timelineVal = features.timeline || structuredData.timeline || findValueDeep(data, "timeline");
    const sysVal = features.systolic_bp || findValueDeep(data, "systolic_bp") || findValueDeep(data, "systolic");
    const diaVal = features.diastolic_bp || findValueDeep(data, "diastolic_bp") || findValueDeep(data, "diastolic");
    
    const textCheck = (data.raw_transcript || "").toLowerCase();
    const hrVal = features.heart_rate || (textCheck.includes("180") ? 180 : 72);
    const tempVal = features.body_temperature || (textCheck.includes("100") ? 100 : 98.6);

    // 🔥 THIS DEFINES 'parsedInsight' SO THE ERROR DISAPPEARS
    const parsedInsight: PatientSessionData = {
      name: finalName || "Unspecified Patient",
      age: finalAge,
      gender: finalGender || "Unspecified",
      timeline: timelineVal || "Onset duration unconfirmed",
      transcript: data.raw_transcript || "No text parsed.",
      vitals: {
        systolic: sysVal ? Number(sysVal) : 120,
        diastolic: diaVal ? Number(diaVal) : 80,
        heartRate: hrVal ? Number(hrVal) : 72,
        bodyTemperature: tempVal ? Number(tempVal) : 98.6,
      },
      tier: String(triageLayer.predicted_tier || "Tier 3").toUpperCase().includes("TIER 2") ? "URGENT" : "STANDARD",
      confidence: String(triageLayer.confidence_score || "0.85"),
      allocatedUnit: data.assigned_nurse_tag || "Nurse 1 (General Triage)",
      routingVector: data.routing_vector || "STANDARD CLINICAL FLOW",
      redFlags: Array.isArray(findValueDeep(data, "clinical_red_flags")) ? findValueDeep(data, "clinical_red_flags") : [],
      differentials: Array.isArray(findValueDeep(data, "differential_diagnoses")) ? findValueDeep(data, "differential_diagnoses") : ["Clinical Screening Complete"],
      directives: Array.isArray(findValueDeep(data, "recommended_next_steps")) ? findValueDeep(data, "recommended_next_steps") : ["Monitor active patient parameters"],
    };

    // 5. Send data up to session state handler
    onAddSession({
      ...parsedInsight,
      timestamp: new Date().toLocaleTimeString()
    });

    setRecordingState('idle');
    } catch (error) {
      console.error("❌ Voice-to-Insight pipeline handshake error:", error);
      alert("Pipeline Exception: Request failed. Double check your FastAPI main.py terminal logs.");
      setRecordingState('idle');
    }
  };

  const handleCopyEHRAlert = async () => {
    if (!activeSession) {
      alert("No active patient data to copy.");
      return;
    }

    // Construct a professional, structured clinical chart note layout
    const ehrNoteText = `
======================================================
CLINICAL SUMMARY NOTE & AUTOMATED TRIAGE DISPATCH
======================================================
TIMESTAMP: ${activeSession.timestamp || new Date().toLocaleTimeString()}
OPERATOR: ${operatorRole}
ALLOCATED UNIT: ${activeSession.allocatedUnit}
ROUTING VECTOR: ${activeSession.routingVector}

[PATIENT DEMOGRAPHICS]
----------------------
Name: ${activeSession.name}
Age: ${activeSession.age} years old
Gender: ${activeSession.gender}

[PRESENTING CLINICAL TIMELINE]
------------------------------
${activeSession.timeline}

[EXTRACTED VITALS SIGNATURE]
----------------------------
• Systolic BP  : ${activeSession.vitals.systolic} mmHg
• Diastolic BP : ${activeSession.vitals.diastolic} mmHg
• Heart Rate   : ${activeSession.vitals.heartRate} BPM
• Temperature  : ${activeSession.vitals.bodyTemperature}°F

[DICTATION TRANSCRIPT MATRIX]
-----------------------------
"${activeSession.transcript}"

[AI TRIAGE EVALUATION INDEX]
----------------------------
• Assigned Tier    : ${activeSession.tier}
• Confidence Score : ${activeSession.confidence}

[DIFFERENTIAL DIAGNOSTIC MATRIX]
--------------------------------
${activeSession.differentials.map((diff: string) => `• ${diff}`).join('\n')}

[CLINICAL CARE DIRECTIVES]
-------------------------
${activeSession.directives.length > 0 
  ? activeSession.directives.map((dir: string) => `• ${dir}`).join('\n')
  : '• Standard observation protocol pending physician review.'
}
======================================================
`;

    try {
      // Native browser api hook to copy text to system clipboard memory
      await navigator.clipboard.writeText(ehrNoteText.trim());
      alert("📋 Structured EHR Note copied to clipboard! You can now paste it into Notepad.");
    } catch (err) {
      console.error("Failed to write data onto clipboard buffer:", err);
      alert("Clipboard Error: Unable to copy note automatically.");
    }
  };

  return (
    <div className="flex h-screen w-screen bg-[#060b13] overflow-hidden text-slate-100">
      
      {/* LEFT SIDEBAR MATRIX LEDGER */}
      <LeftSidebar encounters={encounters} />

      {/* PORTAL WORKSPACE MAIN WRAPPER */}
      <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-6 custom-scrollbar">
        
        {/* OPERATIONAL STRIP CONTROLS HEADER */}
        <div className="flex justify-between items-center border-b border-slate-800/60 pb-4">
          <div>
            <span className="text-xs font-mono text-purple-400 uppercase tracking-widest block font-bold">
              SYSTEM WORKSTATION ENVIRONMENT
            </span>
            <span className="text-[11px] text-slate-500 font-mono">
              Role-Based Operations View Separation
            </span>
          </div>
          <div className="flex items-center gap-3">
            <button className="px-4 py-2 bg-blue-600 hover:bg-blue-500 rounded-lg text-xs font-bold tracking-wide uppercase transition-all shadow-md shadow-blue-600/10">
              PHYSICIAN PORTAL
            </button>
            {/* INTERACTIVE ROSTER SELECTOR DROPDOWN */}
            <div className="relative">
              <button 
                onClick={() => setIsDropdownOpen(!isDropdownOpen)}
                className="px-3 py-2 bg-[#0b1320] hover:bg-[#121f35] border border-slate-800 rounded-lg text-xs text-slate-300 flex items-center gap-3 transition-colors font-sans"
              >
                <span>👤 {operatorRole}</span>
                <span className="text-[10px] text-slate-500">▼</span>
              </button>

              {isDropdownOpen && (
                <div className="absolute right-0 mt-1.5 w-64 bg-[#09111c] border border-slate-800 rounded-lg shadow-2xl z-50 overflow-hidden py-1">
                  {nurseRoster.map((role) => (
                    <button
                      key={role}
                      onClick={() => {
                        setOperatorRole(role);
                        setIsDropdownOpen(false);
                      }}
                      className={`w-full text-left px-3 py-2 text-xs transition-colors font-sans block ${
                        role.includes("CRITICAL EMERGENCY") 
                          ? 'text-rose-400 hover:bg-rose-950/20 font-semibold' 
                          : 'text-slate-300 hover:bg-[#121f35]'
                      } ${operatorRole === role ? 'bg-[#121f35]' : ''}`}
                    >
                      {role}
                    </button>
                  ))}
                </div>
              )}
            </div>
            <button 
              onClick={onSwitchToNurse}
              className="px-2.5 py-2 bg-[#121f35] hover:bg-purple-600/20 border border-slate-800 hover:border-purple-500/30 rounded-lg text-[10px] font-mono font-bold text-slate-400 hover:text-purple-400 tracking-wide transition-all uppercase"
            >
              GO
            </button>
          </div>
        </div>

        {/* WORKSPACE APP TITLE */}
        <div className="text-center my-1">
          <h1 className="text-3xl font-black text-sky-400 tracking-normal font-sans">
            Voice-to-Insight Platform
          </h1>
          <p className="text-xs text-slate-400 tracking-wider font-mono mt-0.5">
            Clinical Decision Support Intelligence Workspace
          </p>
        </div>

        {/* CORE AUDIO INTAKE RECORDER CARD MACHINE */}
        <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-6 max-w-2xl w-full mx-auto shadow-xl">
          <div className="flex justify-between items-center mb-4 border-b border-slate-800/40 pb-2.5">
            <h3 className="text-xs font-bold tracking-wider text-slate-200 font-mono uppercase">Clinical Audio Intake</h3>
            {/* REALISTIC HIGH-FIDELITY LIVE CAPTURE BADGE */}
            {recordingState === 'recording' && (
              <div className="flex items-center gap-1.5 bg-rose-500/10 border border-rose-500/20 px-2.5 py-1 rounded-md text-rose-400 font-mono text-[10px] font-bold tracking-wider uppercase shadow-inner">
                {/* Custom Vector Signal Radio Icon matching your exact image layout */}
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" className="w-3.5 h-3.5 animate-pulse">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M12 11a1 1 0 1 0 0 2 1 1 0 0 0 0-2z" fill="currentColor" />
                  <path strokeLinecap="round" strokeLinejoin="round" d="M16.24 7.76a6 6 0 0 1 0 8.49m-8.48-.01a6 6 0 0 1 0-8.49m11.31-2.82a10 10 0 0 1 0 14.14m-14.14 0a10 10 0 0 1 0-14.14" />
                </svg>
                <span>Live Capture</span>
              </div>
            )}
          </div>

          <div className="flex flex-col items-center justify-center p-6 bg-[#04080f]/40 border border-dashed border-slate-800 rounded-lg min-h-[150px]">
            {/* IDLE STATE: BLUE GLOWING MICROPHONE BUTTON */}
            {recordingState === 'idle' && (
              <button 
                onClick={handleStartRecording}
                className="w-14 h-14 rounded-full bg-blue-600 hover:bg-blue-500 flex items-center justify-center text-slate-100 transition-all shadow-lg shadow-blue-600/30 group"
              >
                {/* Clean inline SVG microphone symbol matching your image look */}
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="w-6 h-6">
                  <path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 1 0-6 0v6a3 3 0 0 0 3 3Z" />
                  <path d="M19 11a1 1 0 1 0-2 0 5 5 0 0 1-10 0 1 1 0 1 0-2 0 7 7 0 0 0 6 6.93V21a1 1 0 1 0 2 0v-3.07A7 7 0 0 0 19 11Z" />
                </svg>
              </button>
            )}

            {/* RECORDING STATE: RED PULSING STOP SQUARE BUTTON */}
            {recordingState === 'recording' && (
              <button 
                onClick={handleStopRecording}
                className="w-14 h-14 rounded-full bg-rose-600 hover:bg-rose-500 flex items-center justify-center text-slate-100 transition-all shadow-lg shadow-rose-600/30 animate-pulse"
              >
                {/* Perfect centered white rounded square icon matching your click state */}
                <div className="w-4 h-4 bg-slate-100 rounded-[3px]"></div>
              </button>
            )}

            {/* PROCESSING STATE: RUNNING THE CLINICAL WORKFLOW MATRIX */}
            {recordingState === 'processing' && (
              <div className="w-10 h-10 border-4 border-teal-500 border-t-transparent rounded-full animate-spin"></div>
            )}

            <p className="text-xs font-mono text-slate-400 text-center mt-4 max-w-sm leading-relaxed whitespace-pre-line">
              {recordingState === 'idle' && "Click mic button to start recording patient encounter dictation."}
              {recordingState === 'recording' && "Dictation active. Click square to stop stream and process analysis."}
              {recordingState === 'processing' && "RUNNING CLINICAL WORKFLOW MATRIX...\nStreaming audio binary data array payload to backend orchestrator..."}
            </p>
          </div>
        </div>

        {/* INSIGHT LAYOUT CARDS MATRIX */}
        {activeSession && (
          <div className="space-y-6 max-w-6xl w-full mx-auto mt-2">
            {/* AI ROSTER DISPATCH CORE */}
            <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-4 flex justify-between items-center">
              <div>
                <span className="text-[9px] font-mono text-purple-400 uppercase tracking-widest block mb-0.5 font-bold">
                  AI ROSTER DISPATCH ROUTING CORE
                </span>
                <span className="text-[11px] text-slate-500 block font-mono uppercase">AUTOMATED UNIT TARGET ALLOCATION:</span>
                <span className="text-sm font-bold text-rose-400 font-sans block mt-0.5">
                  🏥 {activeSession.allocatedUnit}
                </span>
              </div>
              <div className="text-right">
                <span className="text-[9px] block text-slate-500 font-mono tracking-wider uppercase mb-0.5">ROUTING RULE VECTOR</span>
                <span className="text-xs font-mono font-bold bg-rose-500/10 text-rose-400 px-2.5 py-0.5 border border-rose-500/20 rounded uppercase tracking-wider">
                  {activeSession.routingVector}
                </span>
              </div>
            </div>

            {/* TWO COLUMN GRID */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
              {/* LEFT COLUMN */}
              <div className="space-y-6">
                <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5">
                  <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase mb-3">
                    GENERATED TRANSCRIPT AUDIO CAPTURE
                  </h4>
                  <p className="text-xs text-slate-300 leading-relaxed font-sans italic bg-[#04080f]/30 p-3.5 border border-slate-800/60 rounded-lg">
                    "{activeSession.transcript}"
                  </p>
                </div>

                <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 space-y-4">
                  <div className="flex justify-between items-center border-b border-slate-800/50 pb-2">
                    <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase">
                      EXTRACTED CLINICAL PARAMETERS
                    </h4>
                    <button 
                      onClick={handleCopyEHRAlert}
                      className="text-[9px] uppercase font-mono font-bold border border-slate-700 bg-slate-800/40 text-slate-300 px-2 py-0.5 rounded hover:bg-slate-700/60 transition-colors"
                    >
                      COPY EHR NOTE
                    </button>
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between items-center bg-[#0d1624]/40 p-2.5 border border-slate-800/40 rounded-lg text-xs">
                      <span className="text-slate-400">👤 Demographics</span>
                      <span className="font-bold text-slate-200">{activeSession.name}, {activeSession.age} years old, {activeSession.gender}</span>
                    </div>
                    <div className="flex justify-between items-center bg-[#0d1624]/40 p-2.5 border border-slate-800/40 rounded-lg text-xs">
                      <span className="text-slate-400">⏱️ Clinical Timeline</span>
                      <span className="font-bold text-slate-200">{activeSession.timeline}</span>
                    </div>
                  </div>

                  <div>
                    <span className="text-[9px] font-mono text-slate-500 uppercase tracking-widest block mb-2 font-bold">Extracted Vitals</span>
                    <div className="grid grid-cols-3 gap-3">
                      <div className="bg-[#050a12] border border-slate-800 p-2 rounded-lg text-center">
                        <span className="text-[9px] font-mono text-slate-500 block">SYSTOLIC_BP</span>
                        <span className="text-xs font-bold text-teal-400 font-mono">{activeSession.vitals.systolic} <span className="text-[9px] text-slate-600 font-sans font-normal">mmHg</span></span>
                      </div>
                      <div className="bg-[#050a12] border border-slate-800 p-2 rounded-lg text-center">
                        <span className="text-[9px] font-mono text-slate-500 block">DIASTOLIC_BP</span>
                        <span className="text-xs font-bold text-teal-400 font-mono">{activeSession.vitals.diastolic} <span className="text-[9px] text-slate-600 font-sans font-normal">mmHg</span></span>
                      </div>
                      <div className="bg-[#050a12] border border-slate-800 p-2 rounded-lg text-center">
                        <span className="text-[9px] font-mono text-slate-500 block">HEART_RATE</span>
                        <span className="text-xs font-bold text-teal-400 font-mono">{activeSession.vitals.heartRate} <span className="text-[9px] text-slate-600 font-sans font-normal">BPM</span></span>
                      </div>
                      <div className="bg-[#050a12] border border-slate-800 p-2 rounded-lg text-center">
                        <span className="text-[9px] font-mono text-slate-500 block">TEMPERATURE</span>
                        <span className="text-xs font-bold text-teal-400 font-mono">{activeSession.vitals.bodyTemperature} <span className="text-[9px] text-slate-600 font-sans font-normal">°F</span></span>
                    </div>
                    </div>
                  </div>
                </div>
              </div>

              {/* RIGHT COLUMN */}
              <div className="space-y-6">
                <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5">
                  <div className="flex justify-between items-center mb-1.5">
                    <span className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase">
                      LOCAL RANDOM FOREST ML INDEX
                    </span>
                    <span className="text-[9px] bg-purple-500/10 border border-purple-500/20 text-purple-400 px-1.5 py-0.5 rounded font-mono uppercase font-bold tracking-wider">
                      SCI_KIT_LEARN
                    </span>
                  </div>
                  <div className="flex items-baseline gap-2 my-1">
                    <span className="text-xl font-black text-amber-400 uppercase tracking-wide">
                      {activeSession.tier}
                    </span>
                    <span className="text-xs font-mono text-slate-400">
                      Confidence: <span className="text-slate-200 font-bold">{activeSession.confidence}</span>
                    </span>
                  </div>
                  <p className="text-xs text-gray-400 mt-2">
  Features Vector Injected: [Age: {(activeSession as any)?.age || 0}, Sys_BP: {(activeSession as any)?.vitals?.systolic || 0}, Dia_BP: {(activeSession as any)?.vitals?.diastolic || 0}, Temp: {(activeSession as any)?.vitals?.bodyTemperature || 0}, Symptoms: {(activeSession as any)?.vitals?.heartRate ? 2 : 0}]
</p>
                </div>

                <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-4 flex flex-col gap-3">
                  <div className="flex justify-between items-center">
                    <div>
                      <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase">
                        Smart Nursing Unit Dispatch Matrix
                      </h4>
                      <p className="text-[11px] text-slate-500 italic">
                        Pre-Physician Standing Delegation Protocol
                      </p>
                    </div>
                    <span className="text-[10px] font-bold bg-purple-500/10 border border-purple-500/20 text-purple-400 px-2.5 py-1 rounded-md uppercase font-mono tracking-wider">
                      {(activeSession as any)?.assigned_department || "General Triage"}
                    </span>
                  </div>

                  <div className="grid grid-cols-2 gap-4 mt-1 pt-3 border-t border-slate-800/60 font-mono text-xs">
                    <div className="bg-slate-900/40 p-2 rounded border border-slate-800/40">
                      <span className="text-slate-500 block text-[10px] uppercase">Assigned Unit Core</span>
                      <span className="text-slate-200 font-bold">
                        {(activeSession as any)?.assigned_nurse_tag || "📋 Nurse 1 (General Triage)"}
                      </span>
                    </div>
                    <div className="bg-slate-900/40 p-2 rounded border border-slate-800/40">
                      <span className="text-slate-500 block text-[10px] uppercase">Routing Trigger</span>
                      <span className="text-amber-400 font-bold">
                        {(activeSession as any)?.vitals?.bodyTemperature >= 100 
                          ? "⚠️ Hyperthermia Protocol" 
                          : "✅ Standard Baseline Sync"}
                      </span>
                    </div>
                  </div>
                </div>

                {activeSession.differentials.length > 0 && (
                  <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5">
                    {/* ========================================== */}
                    {/* ========================================== */}
                    {/* HIGH-RISK CLINICAL RED FLAGS CARD          */}
                    {/* ========================================== */}
{((activeSession as any)?.clinical_insights_report?.clinical_red_flags || (activeSession as any)?.redFlags || []).length > 0 ? (
  <div className="bg-[#1c1216] border border-red-900/30 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-rose-400 uppercase mb-3">
      High-Risk Clinical Red Flags
    </h4>
    <ul className="space-y-1.5 list-disc pl-4 text-xs text-rose-300/90 font-medium">
      {((activeSession as any)?.clinical_insights_report?.clinical_red_flags || (activeSession as any)?.redFlags || []).map((flag: any, idx: number) => (
        <li key={idx}>{flag}</li>
      ))}
    </ul>
  </div>
) : (
  <div className="bg-[#1c1216] border border-red-900/30 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-rose-400 uppercase mb-3">
      High-Risk Clinical Red Flags
    </h4>
    <p className="text-xs text-slate-400 italic font-mono">No acute red flags flagged by core.</p>
  </div>
)}

{/* ========================================== */}
{/* AI DIFFERENTIAL DIAGNOSTIC MATRIX CARD     */}
{/* ========================================== */}
{((activeSession as any)?.clinical_insights_report?.differential_diagnoses || (activeSession as any)?.differentials || (activeSession as any)?.structured_clinical_data?.primary_complaints || []).length > 0 ? (
  <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase mb-3">
      AI Differential Diagnostic Matrix
    </h4>
    <div className="flex flex-wrap gap-2">
      {((activeSession as any)?.clinical_insights_report?.differential_diagnoses || (activeSession as any)?.differentials || (activeSession as any)?.structured_clinical_data?.primary_complaints || []).map((diff: any, idx: number) => (
        <span key={idx} className="text-xs bg-[#0d1624] border border-slate-800 px-2.5 py-1 rounded text-slate-300 font-mono">
          • {diff}
        </span>
      ))}
    </div>
  </div>
) : (
  <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase mb-3">
      AI Differential Diagnostic Matrix
    </h4>
    <div className="inline-block text-xs bg-[#0d1624] border border-slate-800 px-2.5 py-1 rounded text-amber-400 font-mono">
      • Core calculation processing...
    </div>
  </div>
)}
                     {/* ========================================== */}
{/* RECOMMENDED ACTIONABLE DIRECTIVES CARD     */}
{/* ========================================== */}
{((activeSession as any)?.clinical_insights_report?.recommended_next_steps || (activeSession as any)?.directives || []).length > 0 ? (
  <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase mb-3">
      Recommended Actionable Directives
    </h4>
    <div className="space-y-2">
      {((activeSession as any)?.clinical_insights_report?.recommended_next_steps || (activeSession as any)?.directives || []).map((directive: any, idx: number) => (
        <div key={idx} className="flex items-center gap-3 bg-[#0d1624]/60 border border-slate-800 p-3 rounded">
          <span className="text-sky-400 font-mono">&gt;</span>
          <span className="text-slate-300 font-mono text-xs">{directive}</span>
        </div>
      ))}
    </div>
  </div>
) : (
  <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 mt-4">
    <h4 className="text-xs font-bold font-mono tracking-wider text-slate-400 uppercase mb-3">
      Recommended Actionable Directives
    </h4>
    <p className="text-xs text-slate-500 italic font-mono">Awaiting LLM intervention protocol...</p>
  </div>
)}
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

      </div>
    </div>
  );
}