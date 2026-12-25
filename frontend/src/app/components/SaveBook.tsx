'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { fetchSavedBook, removeBook, saveBook, STATUSES } from '../../../lib/my-books';
import { errorMessage } from '../../../lib/request';
import { SavedBook } from '../../../types';
import { useAccount } from './AccountProvider';
import { Bone } from './Skeletons';
import { useToast } from './ToastProvider';

export default function SaveBook({ id, title }: { id: number; title: string }) {
  const { account, loading } = useAccount();
  const showToast = useToast();
  const [saved, setSaved] = useState<SavedBook | null>(null);
  const [loaded, setLoaded] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!account) return;
    fetchSavedBook(id)
      .then(setSaved)
      .catch((problem) => showToast(errorMessage(problem)))
      .finally(() => setLoaded(true));
  }, [account, id, showToast]);

  // Shows the change at once, and puts things back if it couldn't be saved
  const change = async (next: SavedBook | null, save: () => Promise<unknown>, message: string) => {
    const previous = saved;
    setSaved(next);
    setBusy(true);
    try {
      await save();
      showToast(message);
    } catch (problem) {
      setSaved(previous);
      showToast(errorMessage(problem));
    } finally {
      setBusy(false);
    }
  };

  if (loading || (account && !loaded)) return <Bone className="h-11 mb-8" />;

  if (!account) {
    return (
      <Link
        href={`/sign-in?next=/book/${id}`}
        className="inline-block px-5 py-2.5 mb-8 rounded bg-gray-900 text-white font-medium hover:bg-gray-700"
      >
        Save to My Books
      </Link>
    );
  }

  return (
    <div className="mb-8">
      <div role="group" aria-label="Your list" className="grid grid-cols-3 rounded border border-gray-900 overflow-hidden">
        {STATUSES.map(({ value, label }) => {
          const chosen = saved?.status === value;
          return (
            <button
              key={value}
              aria-pressed={chosen}
              disabled={busy}
              onClick={() => !chosen && change(
                { rating: null, ...saved, status: value },
                () => saveBook(id, { status: value }),
                `${title} added to ${label}`,
              )}
              className={`px-2 py-2.5 text-sm font-medium cursor-pointer ${chosen ? 'bg-gray-900 text-white' : 'hover:bg-gray-200'}`}
            >
              {label}
            </button>
          );
        })}
      </div>

      {saved?.status === 'finished' && (
        <div role="group" aria-label="Your rating" className="flex justify-center mt-4">
          {[1, 2, 3, 4, 5].map((stars) => (
            <button
              key={stars}
              aria-label={`${stars} ${stars === 1 ? 'star' : 'stars'}`}
              aria-pressed={saved.rating === stars}
              disabled={busy}
              onClick={() => saved.rating !== stars && change(
                { ...saved, rating: stars },
                () => saveBook(id, { rating: stars }),
                `You gave ${title} ${stars} ${stars === 1 ? 'star' : 'stars'}`,
              )}
              className="w-11 h-11 text-3xl leading-none cursor-pointer"
            >
              {stars <= (saved.rating ?? 0) ? '★' : '☆'}
            </button>
          ))}
        </div>
      )}

      {saved && (
        <button
          disabled={busy}
          onClick={() => change(null, () => removeBook(id), `${title} removed from My Books`)}
          className="mt-3 text-sm text-gray-600 underline hover:text-gray-900 cursor-pointer"
        >
          Remove from My Books
        </button>
      )}
    </div>
  );
}
