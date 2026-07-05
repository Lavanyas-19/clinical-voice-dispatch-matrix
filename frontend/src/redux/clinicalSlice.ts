import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface HistoryItem {
  id: number;
  patient_name: string;
  predicted_tier: string;
  timestamp: string;
}

export interface CurrentEncounter {
  raw_transcript: string;
  structured_clinical_data: {
    demographics: string;
    primary_complaints: string[];
    timeline: string;
    vitals: { bp: string };
  };
  localMlTriageAssessment: {
    predicted_tier: string;
    confidence_score: string;
    extracted_features: {
      age: number;
      systolic_bp: number;
      diastolic_bp: number;
      symptom_count: number;
    };
  };
  clinical_insights_report: {
    differential_diagnoses: string[];
    clinical_red_flags: string[];
    recommended_next_steps: string[];
    assigned_department: string;
  };
  assigned_nurse_id: string;
  assigned_nurse_tag: string;
}

interface ClinicalState {
  currentEncounter: CurrentEncounter | null;
  history: HistoryItem[];
  loading: boolean;
  error: string | null;
}

const initialState: ClinicalState = {
  currentEncounter: null,
  history: [],
  loading: false,
  error: null,
};

export const clinicalSlice = createSlice({
  name: 'clinical',
  initialState,
  reducers: {
    setLoading: (state, action: PayloadAction<boolean>) => {
      state.loading = action.payload;
    },
    setError: (state, action: PayloadAction<string | null>) => {
      state.error = action.payload;
    },
    setEncounterData: (state, action: PayloadAction<CurrentEncounter | null>) => {
      state.currentEncounter = action.payload;
      state.loading = false;
      state.error = null;
    },
    setHistory: (state, action: PayloadAction<HistoryItem[]>) => {
      state.history = action.payload;
    },
  },
});

export const { setLoading, setError, setEncounterData, setHistory } = clinicalSlice.actions;
export default clinicalSlice.reducer;