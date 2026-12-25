import type { Metadata } from 'next';
import { Suspense } from 'react';
import AccountForm from '../components/AccountForm';

export const metadata: Metadata = { title: 'Sign in | BookStack' };

export default function Page() {
  return (
    <Suspense>
      <AccountForm mode="sign-in" />
    </Suspense>
  );
}
