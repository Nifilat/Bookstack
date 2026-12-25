'use client';

import Image from 'next/image';
import Link from 'next/link';
import { useEffect, useState } from 'react';
import { coverSrc } from '../../../lib/covers';
import { fetchMyRecommendations } from '../../../lib/my-books';
import { Recommendation } from '../../../types';
import { useAccount } from './AccountProvider';
import Rating from './Rating';
import { RecommendationsSkeleton } from './Skeletons';

// Shows books matched to the reader, or the general picks until we know what they like
export default function Recommendations({ picks }: { picks: Recommendation['book'][] }) {
  const { account, loading } = useAccount();
  const [matched, setMatched] = useState<Recommendation[] | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    if (!account) return;
    fetchMyRecommendations().then(setMatched).catch(() => setFailed(true));
  }, [account]);

  if (loading || (account && !matched && !failed)) return <RecommendationsSkeleton />;

  const personal = Boolean(account && matched?.length);
  const books: Recommendation[] = personal ? matched! : picks.map((book) => ({ book }));

  return (
    <>
      <p className="text-gray-600">
        {personal ? (
          <>Based on <Link href="/my-books" className="underline hover:text-gray-900">the books you’ve saved and rated</Link>.</>
        ) : failed ? (
          'We couldn’t load your recommendations, so here are some books to explore.'
        ) : account ? (
          'Save or rate a few books you like and we’ll find more like them. Until then, here are some to explore.'
        ) : (
          <><Link href="/sign-in?next=/recommendations" className="underline hover:text-gray-900">Sign in</Link> and save books you like to get recommendations made for you. Until then, here are some to explore.</>
        )}
      </p>

      <ul className="mt-8 divide-y divide-gray-300">
        {books.map(({ book, because }, index) => (
          <li key={book.id} className="py-10 first:pt-0">
            <Link href={`/book/${book.id}`} className={`group flex items-center gap-6 sm:gap-10 ${index % 2 ? 'flex-row-reverse' : ''}`}>
              <div className="relative w-2/5 sm:w-1/4 shrink-0">
                <Image
                  src={coverSrc(book.cover_image)}
                  alt=""
                  width={300}
                  height={450}
                  className="w-full aspect-[2/3] object-cover rounded-md shadow-lg"
                />
                <Rating score={Number(book.rating)} />
              </div>
              <div className="min-w-0">
                <h2 className="text-xl font-medium group-hover:underline">{book.title}</h2>
                <p className="text-gray-600">{book.author}</p>
                {because && <p className="mt-3 text-sm text-gray-600">Similar to {because}</p>}
                <span aria-hidden="true" className="block mt-3 text-lg">→</span>
              </div>
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
