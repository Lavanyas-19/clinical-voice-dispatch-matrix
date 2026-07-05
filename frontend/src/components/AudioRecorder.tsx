'use client';

import React, { useState, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { RootState } from '../redux/store';
import { setLoading, setError, setEncounterData, setHistory } from '../redux/clinicalSlice';
import { Mic, Square, Radio } from 'lucide-react';

export default function AudioRecorder() {
  const dispatch = useDispatch();
  const loading = useSelector((state: RootState) => state.clinical.loading);
  
  const [isRecording, setIsRecording] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);

  // 1. Initialize local hardware stream acquisition bindings
  const startRecordingStream = async () => {
    audioChunksRef.current = [];
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      // Target standard m4a audio transport container wrapping
      const mediaRecorder = new MediaRecorder(stream);
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/m4a' });
        await dispatchVoicePayload(audioBlob);
        
        // Cleanly terminate hardware line listeners to free system resources
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorder.start(250); // Slice recording stream packets into 250ms chunks
      setIsRecording(true);
      dispatch(setError(null));
    } catch (err: any) {
      dispatch(setError(`Hardware streaming permission denied: ${err.message}`));
    }
  };

  // 2. Halts stream buffer capture to trigger onstop execution line
  const stopRecordingStream = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  // 3. Serializes audio binary vector into standard network multipart data stream
  const dispatchVoicePayload = async (audioBlob: Blob) => {
    dispatch(setLoading(true));
    const payloadContainer = new FormData();
    payloadContainer.append('file', audioBlob, 'clinical_encounter_node.m4a');

    try {
      // Connects directly to your local FastAPI orchestration microservice endpoint
      const response = await fetch('http://localhost:8000/api/v1/platform/process-voice', {
        method: 'POST',
        body: payloadContainer,
      });

      if (!response.ok) {
        throw new Error('Local server processing failure on Whisper ingestion.');
      }
      
      const structuredData = await response.json();
      dispatch(setEncounterData(structuredData));

      // Instantly query back database registry row mappings to refresh history tracker
      const refreshHistoryResponse = await fetch('http://localhost:8000/api/v1/platform/history');
      if (refreshHistoryResponse.ok) {
        const historyLedgerRows = await refreshHistoryResponse.json();
        dispatch(setHistory(historyLedgerRows));
      }
    } catch (err: any) {
      dispatch(setError(err.message || 'Network trace execution timed out linking backend orchestration node.'));
      dispatch(setLoading(false));
    }
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-6 flex flex-col md:flex-row items-center justify-between gap-4 shadow-xl">
      <div className="flex items-start space-x-3.5">
        <div className={`p-3 rounded-xl ${isRecording ? 'bg-rose-950 text-rose-400 border border-rose-800/50' : 'bg-slate-950 text-teal-400 border border-slate-800'}`}>
          {isRecording ? <Radio className="animate-pulse" size={22} /> : <Mic size={22} />}
        </div>
        <div>
          <h3 className="text-sm font-bold text-slate-200 tracking-wide uppercase">Voice Dictation Ingestion Node</h3>
          <p className="text-xs text-slate-400 mt-0.5 leading-relaxed max-w-md">
            Streams live dictation audio data directly to the local model pipelines for instant transcription and entity classification.
          </p>
        </div>
      </div>

      <div className="w-full md:w-auto shrink-0">
        {!isRecording ? (
          <button
            onClick={startRecordingStream}
            disabled={loading}
            className="w-full md:w-auto flex items-center justify-center space-x-2 px-5 py-3 bg-teal-600 hover:bg-teal-500 disabled:bg-slate-800/80 disabled:text-slate-500 transition duration-200 rounded-lg text-white text-xs font-bold tracking-wider uppercase shadow-md"
          >
            <span>{loading ? 'Analyzing Graph Layer...' : 'Capture Audio Stream'}</span>
          </button>
        ) : (
          <button
            onClick={stopRecordingStream}
            className="w-full md:w-auto flex items-center justify-center space-x-2 px-5 py-3 bg-rose-600 hover:bg-rose-500 transition duration-200 rounded-lg text-white text-xs font-bold tracking-wider uppercase shadow-md animate-pulse"
          >
            <Square size={14} className="fill-current" />
            <span>Terminate Stream</span>
          </button>
        )}
      </div>
    </div>
  );
}