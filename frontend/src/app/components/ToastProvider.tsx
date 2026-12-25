'use client';

import { createContext, useCallback, useContext, useEffect, useState } from 'react';

const VISIBLE_FOR = 3000;

const ToastContext = createContext<(message: string) => void>(() => {});

export const useToast = () => useContext(ToastContext);

export default function ToastProvider({ children }: { children: React.ReactNode }) {
  const [toast, setToast] = useState<{ id: number; message: string } | null>(null);
  const showToast = useCallback((message: string) => setToast({ id: Date.now(), message }), []);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), VISIBLE_FOR);
    return () => clearTimeout(timer);
  }, [toast]);

  return (
    <ToastContext.Provider value={showToast}>
      {children}
      {/* Stays on the page so screen readers announce each new message */}
      <div role="status" className="fixed top-4 left-1/2 -translate-x-1/2 z-50 w-max max-w-[calc(100vw-2rem)] pointer-events-none">
        {toast && (
          <p key={toast.id} className="toast px-5 py-3 rounded-lg bg-gray-900 text-white font-medium text-center text-balance shadow-lg">
            {toast.message}
          </p>
        )}
      </div>
    </ToastContext.Provider>
  );
}
