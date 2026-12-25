import type { Metadata } from 'next';
import { Suspense } from 'react';
import AccountForm from '../components/AccountForm';

export const metadata: Metadata = { title: 'Create your account | BookStack' };

export default function Page() {
  return (
    <Suspense>
      <AccountForm mode="sign-up" />
    </Suspense>
  );
}
