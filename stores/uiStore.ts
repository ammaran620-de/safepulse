import { create } from 'zustand';

interface ToastState {
  visible: boolean;
  message: string;
  type: 'success' | 'warning' | 'danger' | 'info';
}

interface UIStore {
  toast: ToastState;
  showToast: (message: string, type?: ToastState['type']) => void;
  hideToast: () => void;
}

export const useUIStore = create<UIStore>((set) => ({
  toast: {
    visible: false,
    message: '',
    type: 'info',
  },
  showToast: (message, type = 'info') => {
    set({
      toast: {
        visible: true,
        message,
        type,
      },
    });
  },
  hideToast: () => {
    set((state) => ({
      toast: {
        ...state.toast,
        visible: false,
      },
    }));
  },
}));
