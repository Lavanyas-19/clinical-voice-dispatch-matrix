import React from 'react';

export interface PastEncounter {
  id: string;
  name: string;
  time: string;
  tier: 'URGENT' | 'STANDARD';
}

interface LeftSidebarProps {
  encounters: PastEncounter[];
  onSelectEncounter?: (id: string) => void;
}

export default function LeftSidebar({ encounters, onSelectEncounter }: LeftSidebarProps) {
  return (
    <div className="w-80 h-screen bg-[#04080f] border-r border-slate-800/60 flex flex-col shrink-0 overflow-hidden">
      
      {/* SIDEBAR HEADER LEDGER CONTAINER */}
      <div className="p-4 border-b border-slate-800/50">
        <div className="flex items-center gap-2 text-slate-100 font-bold tracking-wide">
          <span className="text-purple-400">⏱</span>
          <h3 className="uppercase tracking-tight text-sm font-sans">
            Past Encounters ({encounters.length})
          </h3>
        </div>
        <p className="text-[10px] text-slate-500 font-mono mt-0.5">Persistent SQLite Registry</p>
      </div>

      {/* SCROLLABLE HISTORICAL LIST BOX */}
      <div className="flex-1 overflow-y-auto p-2 space-y-1 custom-scrollbar">
        {encounters.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-6 opacity-40">
            <span className="text-2xl mb-2">📥</span>
            <p className="text-xs text-slate-400 font-mono">Registry Empty</p>
            <p className="text-[10px] text-slate-600 max-w-[200px] mt-1 font-sans leading-relaxed">
              Awaiting live audio capture streams to commit records to the backend database.
            </p>
          </div>
        ) : (
          encounters.map((record) => (
            <button
              key={record.id}
              onClick={() => onSelectEncounter && onSelectEncounter(record.id)}
              className="w-full text-left bg-[#070d17]/40 hover:bg-[#0b1424]/80 border border-transparent hover:border-slate-800 p-3 rounded-lg flex items-center justify-between group transition-all duration-150"
            >
              <div className="flex flex-col gap-1">
                <div className="flex items-center gap-2">
                  <span className="text-slate-500 text-xs">👤</span>
                  <span className="text-sm font-semibold text-slate-200 group-hover:text-slate-100 font-sans">
                    {record.name}
                  </span>
                </div>
                <span className="text-[10px] font-mono text-slate-500 ml-5">{record.time}</span>
              </div>

              <div className="flex items-center gap-2">
                <span className={`text-[9px] font-bold font-mono px-2 py-0.5 rounded tracking-wider uppercase border ${
                  record.tier === 'URGENT'
                    ? 'bg-rose-500/10 text-rose-400 border-rose-500/20'
                    : 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                }`}>
                  {record.tier}
                </span>
                <span className="text-slate-600 text-xs group-hover:text-slate-400 transition-colors">
                  &gt;
                </span>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  );
}