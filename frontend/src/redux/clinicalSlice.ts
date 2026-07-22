import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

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

// 🔄 1. ADD THIS LOADER TO AUTOMATICALLY READ PLATFORM_HISTORY.DB ON REFRESH
export const fetchPermanentHistory = createAsyncThunk(
  'clinical/fetchPermanentHistory',
  async (_, { dispatch }) => {
    dispatch(setLoading(true));
    try {
      const response = await fetch('http://127.0.0.1:8000/api/encounters');
      const data = await response.json();
      if (data.success && data.encounters) {
        // Map database payloads safely onto your exact HistoryItem type shape
        const mappedHistory: HistoryItem[] = data.encounters.map((enc: any, index: number) => ({
          id: index + 1,
          patient_name: enc.structured_clinical_data?.demographics?.split(',')[0] || "Unknown",
          predicted_tier: enc.localMlTriageAssessment?.predicted_tier || "Standard Baseline Sync",
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }));
        dispatch(setHistory(mappedHistory));
      }
      dispatch(setLoading(false));
    } catch (error: any) {
      dispatch(setError(error.message || "Failed loading data"));
      dispatch(setLoading(false));
    }
  }
);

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