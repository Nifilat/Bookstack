'use client';

import Link from 'next/link';
import { useSearchParams } from 'next/navigation';
import { Suspense, useEffect, useState } from 'react';
import { coverSrc } from '../../../lib/covers';
import { fetchMyBooks, STATUSES } from '../../../lib/my-books';
import { errorMessage } from '../../../lib/request';
import { ListedBook, ReadingStatus } from '../../../types';
import { useAccount } from '../components/AccountProvider';
import BookCard from '../components/BookCard';
import SignInPrompt from '../components/SignInPrompt';
import { MyBooksSkeleton } from '../components/Skeletons';

const EMPTY: Record<ReadingStatus, string> = {
  want_to_read: 'Nothing waiting to be read.',
  reading: 'You aren’t reading anything right now.',
  finished: 'No finished books yet.',
};

function BookLists() {
  const [books, setBooks] = useState<ListedBook[] | null>(null);
  const [error, setError] = useState('');
  // Links from the profile open one list, e.g. /my-books?list=reading
  const list = useSearchParams().get('list');
  const [status, setStatus] = useState(STATUSES.find(({ value }) => value === list)?.value ?? null);

  useEffect(() => {
    fetchMyBooks().then(setBooks).catch((problem) => setError(errorMessage(problem)));
  }, []);

  if (error) return <p role="alert" className="text-red-700">{error}</p>;
  if (!books) return <MyBooksSkeleton />;
  if (books.length === 0) {
    return (
      <p className="text-gray-600">
        You haven’t saved any books yet. <Link href="/browse" className="text-gray-900 font-medium underline">Find one to read</Link>
      </p>
    );
  }

  const inStatus = (value: ReadingStatus | null) => books.filter((entry) => !value || entry.status === value);
  const shown = inStatus(status);

  return (
    <>
      <div role="group" aria-label="Show" className="flex flex-wrap gap-2 mb-6">
        {[{ value: null, label: 'All' }, ...STATUSES].map(({ value, label }) => (
          <button
            key={label}
            aria-pressed={status === value}
            onClick={() => setStatus(value)}
            className={`px-4 py-2 rounded-full text-sm font-medium cursor-pointer ${status === value ? 'bg-gray-900 text-white' : 'bg-white hover:bg-gray-200'}`}
          >
            {label} {inStatus(value).length}
          </button>
        ))}
      </div>

      {status && shown.length === 0 && <p className="text-gray-600">{EMPTY[status]}</p>}
      <ul className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
        {shown.map(({ book, rating, status: bookStatus }) => (
          <li key={book.id}>
            <BookCard
              id={String(book.id)}
              title={book.title}
              author={book.author}
              coverImage={coverSrc(book.cover_image)}
              rating={book.rating}
            />
            <p className="mt-1 text-sm">
              {rating ? (
                <span role="img" aria-label={`You gave it ${rating} out of 5`}>{'★'.repeat(rating) + '☆'.repeat(5 - rating)}</span>
              ) : (
                !status && STATUSES.find(({ value }) => value === bookStatus)?.label
              )}
            </p>
          </li>
        ))}
      </ul>
    </>
  );
}

export default function MyBooksPage() {
  const { account, loading } = useAccount();

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">My Books</h1>
      {loading ? (
        <MyBooksSkeleton />
      ) : account ? (
        <Suspense fallback={<MyBooksSkeleton />}>
          <BookLists />
        </Suspense>
      ) : (
        <SignInPrompt>Sign in to keep a list of the books you read.</SignInPrompt>
      )}
    </div>
  );
}
