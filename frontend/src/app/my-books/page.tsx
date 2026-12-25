'use client';

import Link from 'next/link';
import { useAccount } from '../components/AccountProvider';
import SignInPrompt from '../components/SignInPrompt';

export default function MyBooksPage() {
  const { account, loading } = useAccount();

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">My Books</h1>
      {loading ? (
        <p className="text-gray-600">Loading...</p>
      ) : account ? (
        <p className="text-gray-600">
          You haven’t saved any books yet. <Link href="/browse" className="text-gray-900 font-medium underline">Find one to read</Link>
        </p>
      ) : (
        <SignInPrompt>Sign in to keep a list of the books you read.</SignInPrompt>
      )}
    </div>
  );
}
