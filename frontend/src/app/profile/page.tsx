'use client';

import { useState } from 'react';
import { logOut } from '../../../lib/account';
import { errorMessage } from '../../../lib/request';
import { useAccount } from '../components/AccountProvider';
import ReadingCounts from '../components/ReadingCounts';
import SignInPrompt from '../components/SignInPrompt';

export default function ProfilePage() {
  const { account, loading, setAccount } = useAccount();
  const [error, setError] = useState('');

  const handleLogOut = async () => {
    try {
      await logOut();
      setAccount(null);
    } catch (problem) {
      setError(errorMessage(problem));
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Profile</h1>
      {loading ? (
        <p className="text-gray-600">Loading...</p>
      ) : account ? (
        <>
          <dl className="grid gap-4 mb-8">
            <div><dt className="text-sm text-gray-600">Name</dt><dd className="font-medium break-words">{account.name}</dd></div>
            <div><dt className="text-sm text-gray-600">Email</dt><dd className="font-medium break-words">{account.email}</dd></div>
            <div>
              <dt className="text-sm text-gray-600">Joined</dt>
              <dd className="font-medium">
                {new Date(account.date_joined).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}
              </dd>
            </div>
          </dl>
          <ReadingCounts />
          <button onClick={handleLogOut} className="px-5 py-2.5 rounded border border-gray-900 font-medium hover:bg-gray-200 cursor-pointer">
            Log out
          </button>
          <p role="alert" className="mt-3 text-sm text-red-700 empty:hidden">{error}</p>
        </>
      ) : (
        <SignInPrompt>Sign in to see your profile.</SignInPrompt>
      )}
    </div>
  );
}
