import React, { useState, useEffect } from 'react';
import LeftSidebar, { PastEncounter } from './LeftSidebar';

interface DirectiveItem {
  text: string;
  completed: boolean;
}

interface NurseSessionData {
  name: string;
  age: number;
  gender: string;
  tier: 'URGENT' | 'STANDARD';
  confidence: string;
  allocatedUnit: string;
  routingVector: string;
  transcript: string;
  timeline: string;
  vitals: { systolic: number; diastolic: number; heartRate: number };
  directives: DirectiveItem[];
}

interface NurseDashboardProps {
  encounters: PastEncounter[];
  activeSession: any | null;
  onSwitchToPhysician: () => void;
}

export default function NurseDashboard({
  encounters,
  activeSession,
  onSwitchToPhysician
}: NurseDashboardProps) {
  const [operatorRole, setOperatorRole] = useState<string>('Nurse 6 (CRITICAL EMERGENCY)');
  const [localCases, setLocalCases] = useState<NurseSessionData[]>([]);

  // Automatically load the active session data from the voice pipeline into the interactive queue
  useEffect(() => {
    if (activeSession && !localCases.some(c => c.name === activeSession.name)) {
      // Structure strings into interactive checkbox state objects
      const structuredDirectives: DirectiveItem[] = activeSession.directives.map((d: string) => ({
        text: d,
        completed: false
      }));

      const incomingCase: NurseSessionData = {
        ...activeSession,
        directives: structuredDirectives
      };

      setLocalCases(prev => [incomingCase, ...prev]);
    }
  }, [activeSession]);

  // Handle local checkbox state matrix toggles
  const handleToggleDirective = (caseIndex: number, directiveIndex: number) => {
    setLocalCases(prev => {
      const updated = [...prev];
      const targetCase = { ...updated[caseIndex] };
      targetCase.directives = [...targetCase.directives];
      targetCase.directives[directiveIndex] = {
        ...targetCase.directives[directiveIndex],
        completed: !targetCase.directives[directiveIndex].completed
      };
      updated[caseIndex] = targetCase;
      return updated;
    });
  };

  // ✅ Your Updated Dynamic Clipboard Code
const handleCopyNurseNoteAlert = (profile: NurseSessionData) => {
  // 1. Compile the text formatting header and vitals
  let noteText = `=== CLINICAL HANDOFF NOTE ===\n`;
  noteText += `Patient Name: ${profile.name}\n`;
  noteText += `Demographics: ${profile.age} yrs • ${profile.gender}\n`;
  noteText += `Triage Tier: ${profile.tier} TRIAGE\n`;
  noteText += `Vitals: ${profile.vitals.systolic}/${profile.vitals.diastolic} mmHg | ${profile.vitals.heartRate} BPM\n`;
  noteText += `Timeline: ${profile.timeline}\n`;
  noteText += `-----------------------------------\n`;
  noteText += `DELEGATED DIRECTIVES PROGRESS:\n`;

  // 2. Loop through directives to track Completed vs Pending items
  profile.directives.forEach((directive, idx) => {
    const status = directive.completed ? "[✓] COMPLETED" : "[ ] PENDING";
    noteText += `${idx + 1}. ${directive.text} -> ${status}\n`;
  });

  noteText += `===================================`;

  // 3. Write data straight into the native system clipboard
  navigator.clipboard.writeText(noteText)
    .then(() => {
      alert(`📋 Full clinical handover note for ${profile.name} copied to clipboard!`);
    })
    .catch(err => {
      console.error('Could not copy text: ', err);
    });
};

  return (
    <div className="flex h-screen w-screen bg-[#060b13] overflow-hidden text-slate-100">
      
      {/* PERSISTENT SQLITE DATABASE SIDEBAR LEDGER */}
      <LeftSidebar encounters={encounters} />

      {/* WORKSPACE OPERATIONS WRAPPER */}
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
            <button 
              onClick={onSwitchToPhysician}
              className="px-4 py-2 bg-[#0b1320] hover:bg-[#121f35] border border-slate-800 rounded-lg text-xs font-semibold text-slate-400 uppercase transition-all"
            >
              PHYSICIAN PORTAL
            </button>
            <div className="bg-[#1c1221] border border-purple-900/30 text-purple-400 rounded-lg px-3 py-2 text-xs font-medium font-sans flex items-center gap-2">
              <span>👤 {operatorRole}</span>
            </div>
          </div>
        </div>

        {/* WORKSPACE DYNAMIC APP CONSOLE HUB TITLES */}
        <div className="text-center my-1">
          <h1 className="text-3xl font-black text-sky-400 tracking-normal font-sans">
            Voice-to-Insight Platform
          </h1>
          <p className="text-xs text-slate-300 tracking-wider font-mono mt-0.5 uppercase font-semibold">
            Nursing Live Order Console Queue – NURSE_06
          </p>
        </div>

        {/* ACTIVE DUTY ALLOCATION MATRIX STATUS CONTAINER */}
        <div className="bg-[#09111c] border border-slate-800/80 rounded-xl p-4 flex justify-between items-center max-w-6xl w-full mx-auto shadow-md">
          <div>
            <h3 className="text-xs font-bold font-mono tracking-wider text-purple-400 uppercase">
              ACTIVE DUTY TASK MATRIX ALLOCATION
            </h3>
            <p className="text-[10px] text-slate-500 font-mono mt-0.5">
              Live incoming pipeline stream linked to data model rows
            </p>
          </div>
          <button className="px-3 py-1.5 bg-[#0e1726] hover:bg-[#16243d] border border-slate-800 text-slate-300 font-mono text-[10px] font-bold uppercase rounded tracking-wider transition-colors">
            🔄 SYNC ROSTER QUEUE
          </button>
        </div>

        {/* SIDE-BY-SIDE DOUBLE COMPARISON GRID COLUMN VIEW */}
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-6 items-start max-w-6xl w-full mx-auto">
          {localCases.length === 0 ? (
            <div className="col-span-1 xl:col-span-2 bg-[#09111c]/40 border border-dashed border-slate-800 p-12 text-center rounded-xl opacity-40">
              <span className="text-3xl block mb-2">📋</span>
              <p className="text-xs font-mono text-slate-400">Task Matrix Console Idle</p>
              <p className="text-[10px] text-slate-600 max-w-sm mx-auto mt-1">
                Once a physician completes a voice ingestion, clinical directives checklists map into this console.
              </p>
            </div>
          ) : (
            localCases.slice(0, 1).map((profile, caseIdx) => (
              <div 
                key={caseIdx} 
                className="bg-[#09111c] border border-slate-800/80 rounded-xl p-5 shadow-xl hover:border-slate-700/50 transition-all duration-200"
              >
                {/* PROFILE METADATA BANNER HEADER LINK */}
                <div className="flex items-center justify-between mb-4 border-b border-slate-800/50 pb-3">
                  <div className="flex flex-col">
                    <div className="flex items-center gap-2">
                      <span className="text-slate-400 text-sm">👤</span>
                      <h3 className="text-base font-bold text-slate-100 tracking-wide font-sans">
                        {profile.name}
                      </h3>
                    </div>
                    <span className="text-[10px] font-mono text-slate-500 mt-0.5">
                      Demographics: {profile.age} yrs • {profile.gender}
                    </span>
                  </div>
                  
                  <div className="flex items-center gap-2">
                    <button 
                      onClick={() => handleCopyNurseNoteAlert(profile)}
                      className="text-[9px] uppercase font-mono font-bold border border-slate-700 bg-slate-800/40 text-slate-300 px-2 py-0.5 rounded hover:bg-slate-700/60 transition-all"
                    >
                      COPY NOTE
                    </button>
                    <span className={`text-[9px] font-mono font-bold px-2 py-0.5 rounded border tracking-wider uppercase ${
                      profile.tier === 'URGENT' 
                        ? 'bg-rose-500/10 text-rose-400 border-rose-500/20' 
                        : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                    }`}>
                      {profile.tier} TRIAGE
                    </span>
                  </div>
                </div>

                {/* STANDING DIRECTIVES CHECKLIST CONTAINER */}
                <div className="space-y-3">
                  <span className="text-[9px] font-mono text-slate-500 uppercase tracking-widest block font-bold mb-1">
                    STANDING DIRECTIVES CHECKLIST:
                  </span>
                  
                  <div className="space-y-2">
                    {profile.directives.map((directive, itemIdx) => (
                      <div 
                        key={itemIdx}
                        onClick={() => handleToggleDirective(caseIdx, itemIdx)}
                        className={`flex items-start gap-3 border p-3.5 rounded-lg cursor-pointer transition-all duration-150 select-none group ${
                          directive.completed
                            ? 'bg-emerald-950/10 border-emerald-500/30 text-slate-400'
                            : 'bg-[#0d1624] border-slate-800/60 hover:border-slate-700/60 text-slate-200 hover:bg-[#121f33]'
                        }`}
                      >
                        {/* THE CHECKBOX GLYPH LAYOUT STATE */}
                        <div className={`mt-0.5 shrink-0 w-4 h-4 rounded border flex items-center justify-center font-mono text-[10px] font-black transition-all ${
                          directive.completed
                            ? 'bg-emerald-500 border-emerald-400 text-[#060b13]'
                            : 'border-slate-700 group-hover:border-slate-500 bg-slate-900'
                        }`}>
                          {directive.completed && "✓"}
                        </div>

                        {/* EXPLICIT ACTION LABELS */}
                        <div className="flex flex-col">
                          <span className={`text-xs leading-relaxed font-sans font-medium transition-all ${
                            directive.completed ? 'line-through opacity-50 text-slate-400' : ''
                          }`}>
                            {directive.text}
                          </span>
                          <span className={`text-[8px] font-mono uppercase font-bold tracking-wider mt-1 block transition-all ${
                            directive.completed 
                              ? 'text-emerald-400' 
                              : 'text-amber-500/90'
                          }`}>
                            {directive.completed ? '● VERIFICATION ARCHIVED' : '⚡ DISPATCH ACTION REQUIRED'}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

              </div>
            ))
          )}
        </div>

      </div>
    </div>
  );
}