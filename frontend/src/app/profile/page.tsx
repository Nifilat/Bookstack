'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { logOut } from '../../../lib/account';
import { genreSlug } from '../../../lib/api';
import { coverSrc } from '../../../lib/covers';
import { fetchMyBooks, STATUSES } from '../../../lib/my-books';
import { errorMessage } from '../../../lib/request';
import { Account, ListedBook } from '../../../types';
import { useAccount } from '../components/AccountProvider';
import BookCard from '../components/BookCard';
import CoverFan from '../components/CoverFan';
import SignInPrompt from '../components/SignInPrompt';
import { CoverFanSkeleton, ProfileSkeleton, ReadingListsSkeleton } from '../components/Skeletons';

const FAN_SIZE = 5;
const TOP_GENRES = 5;
const FAVOURITES = 4;

function topGenres(books: ListedBook[]) {
  const counts = new Map<string, number>();
  books.forEach(({ book }) => book.genres.forEach((genre) => counts.set(genre, (counts.get(genre) ?? 0) + 1)));
  return [...counts].sort((one, other) => other[1] - one[1]).slice(0, TOP_GENRES);
}

function Profile({ account }: { account: Account }) {
  const { setAccount } = useAccount();
  const [books, setBooks] = useState<ListedBook[] | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchMyBooks().then(setBooks).catch((problem) => setError(errorMessage(problem)));
  }, []);

  const handleLogOut = async () => {
    try {
      await logOut();
      setAccount(null);
    } catch (problem) {
      setError(errorMessage(problem));
    }
  };

  const genres = topGenres(books ?? []);
  const favourites = (books ?? [])
    .filter(({ rating }) => rating && rating >= 4)
    .sort((one, other) => other.rating! - one.rating!)
    .slice(0, FAVOURITES);

  return (
    <>
      <header className="flex flex-col-reverse lg:flex-row lg:items-center lg:justify-between gap-4 lg:gap-8 lg:min-h-72">
        <div className="min-w-0">
          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-medium uppercase tracking-tight leading-none break-words">{account.name}</h1>
          <p className="mt-4 text-gray-600">
            Reading with BookStack since {new Date(account.date_joined).toLocaleDateString('en-GB', { month: 'long', year: 'numeric' })}
          </p>
        </div>
        {!books && !error && <CoverFanSkeleton />}
        {books && books.length > 0 && (
          <div className="shrink-0 lg:pr-4">
            <CoverFan books={books.slice(0, FAN_SIZE).map(({ book }) => book)} />
          </div>
        )}
      </header>

      {!books && !error && <ReadingListsSkeleton />}
      {books && (
        <nav aria-label="Your lists" className="mt-10 border-b border-gray-300">
          {books.length === 0 ? (
            <Link href="/browse" className="group flex items-center justify-between border-t border-gray-300 py-5 text-lg font-medium">
              FIND YOUR FIRST BOOK
              <span aria-hidden="true" className="transition-transform group-hover:translate-x-1">→</span>
            </Link>
          ) : STATUSES.map(({ value, label }) => (
            <Link key={value} href={`/my-books?list=${value}`} className="group flex items-center gap-4 border-t border-gray-300 py-5">
              <span className="w-12 text-3xl font-medium tabular-nums">{books.filter((entry) => entry.status === value).length}</span>
              <span className="flex-1 text-lg font-medium uppercase">{label}</span>
              <span aria-hidden="true" className="text-lg transition-transform group-hover:translate-x-1">→</span>
            </Link>
          ))}
        </nav>
      )}

      {favourites.length > 0 && (
        <section className="mt-14">
          <h2 className="text-lg font-medium uppercase mb-5">Your favourites</h2>
          <ul className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {favourites.map(({ book, rating }) => (
              <li key={book.id}>
                <BookCard id={String(book.id)} title={book.title} author={book.author} coverImage={coverSrc(book.cover_image)} />
                <p role="img" aria-label={`You gave it ${rating} out of 5`} className="mt-1 text-sm">{'★'.repeat(rating!) + '☆'.repeat(5 - rating!)}</p>
              </li>
            ))}
          </ul>
        </section>
      )}

      {genres.length > 0 && (
        <section className="mt-14">
          <h2 className="text-lg font-medium uppercase mb-5">Your genres</h2>
          <ul className="space-y-4">
            {genres.map(([genre, count], index) => (
              <li key={genre}>
                <Link href={`/genre/${genreSlug(genre)}`} className="group block">
                  <span className="flex justify-between mb-2">
                    <span className="group-hover:underline">{genre}</span>
                    <span className="text-gray-600">{count} {count === 1 ? 'book' : 'books'}</span>
                  </span>
                  <span className="block h-1.5 rounded-full bg-gray-200">
                    <span
                      className="grow-bar block h-full rounded-full bg-gray-900"
                      style={{ width: `${(count / genres[0][1]) * 100}%`, animationDelay: `${index * 80}ms` }}
                    />
                  </span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <footer className="mt-14 pt-6 border-t border-gray-300 flex flex-wrap items-center justify-between gap-4">
        <p className="min-w-0 text-gray-600 break-words">Signed in as {account.email}</p>
        <button onClick={handleLogOut} className="px-5 py-2.5 rounded border border-gray-900 font-medium hover:bg-gray-200 cursor-pointer">
          Log out
        </button>
      </footer>
      <p role="alert" className="mt-3 text-sm text-red-700 empty:hidden">{error}</p>
    </>
  );
}

export default function ProfilePage() {
  const { account, loading } = useAccount();

  return (
    <div className="max-w-4xl mx-auto p-6">
      {account ? (
        <Profile account={account} />
      ) : loading ? (
        <ProfileSkeleton />
      ) : (
        <>
          <h1 className="text-2xl font-bold mb-6">Profile</h1>
          <SignInPrompt>Sign in to see your profile.</SignInPrompt>
        </>
      )}
    </div>
  );
}
