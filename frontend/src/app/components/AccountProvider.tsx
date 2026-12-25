'use client';

import { createContext, useContext, useEffect, useState } from 'react';
import { fetchAccount } from '../../../lib/account';
import { Account } from '../../../types';

interface AccountState {
  account: Account | null;
  loading: boolean;
  setAccount: (account: Account | null) => void;
}

const AccountContext = createContext<AccountState>({ account: null, loading: true, setAccount: () => {} });

export const useAccount = () => useContext(AccountContext);

export default function AccountProvider({ children }: { children: React.ReactNode }) {
  const [account, setAccount] = useState<Account | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAccount()
      .then(setAccount)
      .catch(() => {}) // the site still works signed out
      .finally(() => setLoading(false));
  }, []);

  return <AccountContext.Provider value={{ account, loading, setAccount }}>{children}</AccountContext.Provider>;
}
