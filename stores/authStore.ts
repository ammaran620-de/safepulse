import { create } from 'zustand';
import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

export interface UserProfile {
  id: string;
  auth_id: string;
  name: string;
  blood_group: string;
  qr_unique_id: string;
  medical_notes: string;
  profile_photo?: string | null;
}

interface AuthStore {
  token: string | null;
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (token: string, user: UserProfile) => Promise<void>;
  logout: () => Promise<void>;
  loadAuth: () => Promise<void>;
  updateUser: (user: Partial<UserProfile>) => void;
}

// ── PLATFORM ROBUST STORAGE ──────────────────────────────────────────
const setSecureItem = async (key: string, value: string) => {
  try {
    if (Platform.OS === 'web') {
      localStorage.setItem(key, value);
    } else {
      await SecureStore.setItemAsync(key, value);
    }
  } catch (e) {
    console.error(`Error saving key ${key} to storage`, e);
  }
};

const getSecureItem = async (key: string): Promise<string | null> => {
  try {
    if (Platform.OS === 'web') {
      return localStorage.getItem(key);
    } else {
      return await SecureStore.getItemAsync(key);
    }
  } catch (e) {
    console.error(`Error loading key ${key} from storage`, e);
    return null;
  }
};

const deleteSecureItem = async (key: string) => {
  try {
    if (Platform.OS === 'web') {
      localStorage.removeItem(key);
    } else {
      await SecureStore.deleteItemAsync(key);
    }
  } catch (e) {
    console.error(`Error deleting key ${key} from storage`, e);
  }
};

export const useAuthStore = create<AuthStore>((set, get) => ({
  token: null,
  user: null,
  isAuthenticated: false,
  isLoading: true,

  login: async (token, user) => {
    await setSecureItem('safepulse_token', token);
    await setSecureItem('safepulse_user', JSON.stringify(user));
    set({ token, user, isAuthenticated: true });
  },

  logout: async () => {
    await deleteSecureItem('safepulse_token');
    await deleteSecureItem('safepulse_user');
    set({ token: null, user: null, isAuthenticated: false });
  },

  loadAuth: async () => {
    const token = await getSecureItem('safepulse_token');
    const userStr = await getSecureItem('safepulse_user');
    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        set({ token, user, isAuthenticated: true });
      } catch (e) {
        console.error('Failed to parse cached user profile', e);
      }
    }
    set({ isLoading: false });
  },

  updateUser: (updatedFields) => {
    const { user } = get();
    if (user) {
      const newUser = { ...user, ...updatedFields };
      setSecureItem('safepulse_user', JSON.stringify(newUser));
      set({ user: newUser });
    }
  }
}));
