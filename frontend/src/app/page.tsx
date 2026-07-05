'use client';

import React, { useState } from 'react';
import ClinicalDashboard from '@/components/ClinicalDashboard';
import NurseDashboard from '@/components/NurseDashboard';

export default function Home() {
  // 1. The absolute source of truth for the dynamic database ledger (Starts at 0)
  const [encounters, setEncounters] = useState<any[]>([]);
  
  // 2. Active session state that holds the AI-extracted insights from your speech
  const [activeSession, setActiveSession] = useState<any>(null);
  
  // 3. Current active operator portal view ('physician' or 'nurse')
  const [currentPortal, setCurrentPortal] = useState<'physician' | 'nurse'>('physician');

  // Callback to append a brand-new dynamic record when your voice engine completes execution
  const handleAddNewSession = (sessionData: any) => {
    setActiveSession(sessionData);
    
    // Increment count and append to the persistent history ledger array
    const newHistoryItem = {
      id: String(Date.now()),
      name: sessionData.name,
      time: sessionData.timestamp,
      tier: sessionData.tier
    };
    setEncounters(prev => [newHistoryItem, ...prev]);
  };

  return (
    <main className="w-screen h-screen bg-[#060b13] overflow-hidden select-none text-slate-100">
      {currentPortal === 'physician' ? (
        <ClinicalDashboard 
          encounters={encounters}
          activeSession={activeSession}
          onAddSession={handleAddNewSession}
          onSwitchToNurse={() => setCurrentPortal('nurse')}
        />
      ) : (
        <NurseDashboard 
          encounters={encounters}
          activeSession={activeSession}
          onSwitchToPhysician={() => setCurrentPortal('physician')}
        />
      )}
    </main>
  );
}