'use client';

import React, { useState, useEffect } from 'react';
import ClinicalDashboard from '@/components/ClinicalDashboard';
import NurseDashboard from '@/components/NurseDashboard';

export default function Home() {
  const [encounters, setEncounters] = useState<any[]>([]);
  const [activeSession, setActiveSession] = useState<any>(null);
  const [currentPortal, setCurrentPortal] = useState<'physician' | 'nurse'>('physician');

  // Load past encounters from the correct endpoint on page load/refresh
  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/v1/platform/history")
      .then((res) => res.json())
      .then((data: any[]) => {
        if (Array.isArray(data) && data.length > 0) {
          const processedHistory = data.map((enc: any) => {
            const rawTier = (enc.predicted_tier || "Standard").toUpperCase();
            const isUrgent = rawTier.includes("URGENT") || rawTier.includes("CRITICAL") || rawTier.includes("EMERGENT");
            return {
              id: String(enc.id),
              name: enc.patient_name || "Unknown Patient",
              time: enc.timestamp
                ? new Date(enc.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
                : "Recorded",
              tier: isUrgent ? "URGENT" : "STANDARD"
            };
          });
          setEncounters(processedHistory);
        }
      })
      .catch((err) => console.error("[HISTORY LOAD ERROR]:", err));
  }, []);

  // When a past encounter card is clicked — fetch and display its full insights
  const handleSelectEncounter = (id: string) => {
    fetch(`http://127.0.0.1:8000/api/v1/platform/history/${id}`)
      .then((res) => res.json())
      .then((enc: any) => {
        const structured = enc.structured_clinical_data || {};
        const triage = enc.local_ml_triage_assessment || {};
        const report = enc.clinical_insights_report || {};
        const features = triage.extracted_features || {};

        // Parse demographics string "Name, Age years old, Gender"
        const demoParts = (structured.demographics || "").split(",");
        const name = demoParts[0]?.trim() || enc.patient_name || "Unknown";
        const ageMatch = (demoParts[1] || "").match(/\d+/);
        const age = ageMatch ? Number(ageMatch[0]) : features.age || 0;
        const gender = demoParts[2]?.trim() || features.gender || "Unspecified";

        // Parse vitals string "120/80 mmHg"
        const bpStr = structured.vitals?.bp || "120/80";
        const bpParts = bpStr.match(/(\d+)\/(\d+)/);

        setActiveSession({
          name,
          age,
          gender,
          timeline: structured.timeline || "Onset duration unconfirmed",
          transcript: enc.raw_transcript || "No transcript available.",
          vitals: {
            systolic: bpParts ? Number(bpParts[1]) : features.systolic_bp || 120,
            diastolic: bpParts ? Number(bpParts[2]) : features.diastolic_bp || 80,
            heartRate: features.heart_rate || 72,
            bodyTemperature: features.body_temperature || 98.6,
          },
          tier: (triage.predicted_tier || "STANDARD").toUpperCase().includes("URGENT") ? "URGENT" : "STANDARD",
          confidence: String(triage.confidence_score || "0.95"),
          allocatedUnit: report.assigned_department || enc.assigned_nurse_tag || "General Triage",
          routingVector: "STANDARD CLINICAL FLOW",
          redFlags: report.clinical_red_flags || [],
          differentials: report.differential_diagnoses || [],
          directives: report.recommended_next_steps || [],
          timestamp: enc.timestamp
            ? new Date(enc.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
            : "Recorded",
        });
      })
      .catch((err) => console.error("[ENCOUNTER LOAD ERROR]:", err));
  };

  // Called after a new voice recording is processed — append to sidebar and show insights
  const handleAddNewSession = (sessionData: any) => {
    setActiveSession(sessionData);

    const newHistoryItem = {
      id: String(Date.now()),
      name: sessionData.name || "Patient",
      time: sessionData.timestamp || new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      tier: sessionData.tier || "STANDARD"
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
          onSelectEncounter={handleSelectEncounter}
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
