import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';
import {
  getInteractions,
  postChatMessage,
  postInteraction,
  putInteraction,
} from './interactionAPI';

const initialState = {
  interactions: [],
  chatMessages: [
    {
      id: 'assistant-welcome',
      role: 'assistant',
      content:
        'Hello! Share an HCP interaction in natural language, and I can help capture the details.',
    },
  ],
  loading: false,
  error: null,
};

export const fetchInteractions = createAsyncThunk(
  'interaction/fetchInteractions',
  async (_, { rejectWithValue }) => {
    try {
      return await getInteractions();
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || error.message || 'Failed to fetch interactions.'
      );
    }
  }
);

export const addInteraction = createAsyncThunk(
  'interaction/addInteraction',
  async (interactionData, { rejectWithValue }) => {
    try {
      return await postInteraction(interactionData);
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || error.message || 'Failed to log interaction.'
      );
    }
  }
);

export const sendChatMessage = createAsyncThunk(
  'interaction/sendChatMessage',
  async (message, { dispatch, rejectWithValue }) => {
    try {
      const response = await postChatMessage(message);

      if (['log', 'edit', 'fetch', 'search'].includes(response.intent || '')) {
        dispatch(fetchInteractions());
      }

      return {
        userMessage: {
          id: `user-${Date.now()}`,
          role: 'user',
          content: message,
        },
        assistantMessage: {
          id: `assistant-${Date.now() + 1}`,
          role: 'assistant',
          content: response.message,
          intent: response.intent,
          data: response.data,
        },
      };
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || error.message || 'Failed to send chat message.'
      );
    }
  }
);

export const updateInteraction = createAsyncThunk(
  'interaction/updateInteraction',
  async ({ id, updatedData }, { rejectWithValue }) => {
    try {
      return await putInteraction({ id, updatedData });
    } catch (error) {
      return rejectWithValue(
        error.response?.data?.detail || error.message || 'Failed to update interaction.'
      );
    }
  }
);

const normalizeInteractionRecord = (payload, fallback) => ({
  id: payload?.id ?? fallback?.id ?? Date.now(),
  doctorName: payload?.doctorName ?? payload?.doctor_name ?? fallback?.doctorName ?? '',
  date: payload?.date ?? fallback?.date ?? '',
  time: payload?.time ?? payload?.interaction_time ?? fallback?.time ?? '',
  interactionType:
    payload?.interactionType ??
    payload?.interaction_type ??
    fallback?.interactionType ??
    '',
  attendeesNames:
    payload?.attendeesNames ??
    payload?.attendees_names ??
    fallback?.attendeesNames ??
    '',
  sentiment: payload?.sentiment ?? fallback?.sentiment ?? '',
  productDiscussed:
    payload?.productDiscussed ??
    payload?.product_discussed ??
    payload?.product ??
    fallback?.productDiscussed ??
    '',
  notes: payload?.notes ?? fallback?.notes ?? '',
  outcome: payload?.outcome ?? fallback?.outcome ?? '',
});

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    clearInteractionError: (state) => {
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.interactions = action.payload.map((item) => normalizeInteractionRecord(item));
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(addInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(addInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.interactions.unshift(
          normalizeInteractionRecord(action.payload, action.meta.arg)
        );
      })
      .addCase(addInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      })
      .addCase(sendChatMessage.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        state.chatMessages.push({
          id: `user-${Date.now()}`,
          role: 'user',
          content: action.meta.arg,
        });
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.chatMessages.push(action.payload.assistantMessage);
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.chatMessages.push({
          id: `assistant-error-${Date.now()}`,
          role: 'assistant',
          content: action.payload || 'Unable to generate AI response right now.',
          intent: 'error',
          data: null,
        });
      })
      .addCase(updateInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        state.loading = false;
        const updatedRecord = normalizeInteractionRecord(action.payload);
        state.interactions = state.interactions.map((item) =>
          item.id === updatedRecord.id ? updatedRecord : item
        );
      })
      .addCase(updateInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
      });
  },
});

export const { clearInteractionError } = interactionSlice.actions;

export default interactionSlice.reducer;
