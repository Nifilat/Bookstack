'use client';

import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { logIn, signUp } from '../../../lib/account';
import { RequestError } from '../../../lib/request';
import { useAccount } from './AccountProvider';

interface FieldProps {
  name: string;
  label: string;
  type?: string;
  autoComplete: string;
  hint?: string;
  error?: string;
}

function Field({ name, label, type = 'text', autoComplete, hint, error }: FieldProps) {
  const note = error || hint;
  return (
    <div>
      <label htmlFor={name} className="block text-sm font-medium mb-1">{label}</label>
      <input
        id={name}
        name={name}
        type={type}
        autoComplete={autoComplete}
        required
        aria-invalid={Boolean(error)}
        aria-describedby={note ? `${name}-note` : undefined}
        className={`w-full p-3 bg-white rounded border ${error ? 'border-red-700' : 'border-gray-300'} focus:outline-2 focus:outline-gray-900`}
      />
      {note && <p id={`${name}-note`} className={`mt-1 text-sm ${error ? 'text-red-700' : 'text-gray-600'}`}>{note}</p>}
    </div>
  );
}

// Only return to pages on this site, never to an address someone put in a link
function safePath(next: string | null): string {
  if (!next || !URL.canParse(next, window.location.origin)) return '/my-books';
  const url = new URL(next, window.location.origin);
  return url.origin === window.location.origin ? url.pathname + url.search : '/my-books';
}

export default function AccountForm({ mode }: { mode: 'sign-in' | 'sign-up' }) {
  const isSignUp = mode === 'sign-up';
  const router = useRouter();
  const next = useSearchParams().get('next');
  const { account, setAccount } = useAccount();
  const [error, setError] = useState<RequestError | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (account) router.replace(safePath(next));
  }, [account, next, router]);

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const email = String(values.get('email'));
    const password = String(values.get('password'));
    setBusy(true);
    setError(null);
    try {
      setAccount(isSignUp
        ? await signUp({ name: String(values.get('name')), email, password })
        : await logIn({ email, password }));
    } catch (problem) {
      setError(problem instanceof RequestError ? problem : new RequestError('Something went wrong. Please try again.'));
      setBusy(false);
    }
  };

  const query = next ? `?next=${encodeURIComponent(next)}` : '';

  return (
    <div className="max-w-sm mx-auto p-6 sm:pt-20">
      <h1 className="text-2xl font-bold mb-2">{isSignUp ? 'Create your account' : 'Sign in'}</h1>
      <p className="text-gray-600 mb-8">
        {isSignUp ? 'Keep track of what you read and want to read.' : 'Welcome back.'}
      </p>

      <form onSubmit={handleSubmit} className="space-y-5">
        {isSignUp && <Field name="name" label="Name" autoComplete="name" error={error?.fields.name} />}
        <Field name="email" label="Email" type="email" autoComplete="email" error={error?.fields.email} />
        <Field
          name="password"
          label="Password"
          type="password"
          autoComplete={isSignUp ? 'new-password' : 'current-password'}
          hint={isSignUp ? 'At least 8 characters, and not a common password.' : undefined}
          error={error?.fields.password}
        />
        <p role="alert" className="text-sm text-red-700 empty:hidden">{error?.message}</p>
        <button
          type="submit"
          disabled={busy}
          className="w-full p-3 rounded bg-gray-900 text-white font-medium hover:bg-gray-700 disabled:opacity-60 cursor-pointer"
        >
          {isSignUp ? (busy ? 'Creating account…' : 'Create account') : (busy ? 'Signing in…' : 'Sign in')}
        </button>
      </form>

      <p className="mt-6 text-sm text-gray-600">
        {isSignUp ? 'Already have an account? ' : 'New here? '}
        <Link href={(isSignUp ? '/sign-in' : '/sign-up') + query} className="text-gray-900 font-medium underline">
          {isSignUp ? 'Sign in' : 'Create an account'}
        </Link>
      </p>
    </div>
  );
}
