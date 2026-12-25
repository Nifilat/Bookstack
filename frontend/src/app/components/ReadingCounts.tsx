'use client';

import Link from 'next/link';
import { useEffect, useState } from 'react';
import { fetchMyBooks, STATUSES } from '../../../lib/my-books';
import { ListedBook } from '../../../types';

export default function ReadingCounts() {
  const [books, setBooks] = useState<ListedBook[]>();

  useEffect(() => {
    fetchMyBooks().then(setBooks).catch(() => {}); // the rest of the profile still works
  }, []);

  return (
    <Link href="/my-books" className="block max-w-md mb-8 p-5 bg-white rounded-lg hover:bg-gray-200">
      <dl className="grid grid-cols-3 gap-4 text-center">
        {STATUSES.map(({ value, label }) => (
          <div key={value} className="flex flex-col-reverse">
            <dt className="text-sm text-gray-600">{label}</dt>
            <dd className="text-2xl font-bold">{books ? books.filter((entry) => entry.status === value).length : '–'}</dd>
          </div>
        ))}
      </dl>
    </Link>
  );
}
