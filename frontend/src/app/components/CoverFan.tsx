import Image from 'next/image';
import Link from 'next/link';
import { CSSProperties } from 'react';
import { coverSrc } from '../../../lib/covers';
import { ListedBook } from '../../../types';

// Covers held like a hand of cards
export default function CoverFan({ books }: { books: ListedBook['book'][] }) {
  const middle = (books.length - 1) / 2;

  return (
    <ul className="flex justify-center pt-6 pb-12 lg:pb-6">
      {books.map((book, index) => {
        const fromMiddle = index - middle;
        return (
          <li key={book.id} className="w-24 sm:w-32 -ml-12 sm:-ml-16 first:ml-0">
            <Link
              href={`/book/${book.id}`}
              className="fan-cover block"
              style={{
                '--tilt': `${fromMiddle * 6}deg`,
                '--drop': `${fromMiddle ** 2 * 6}px`,
                animationDelay: `${index * 80}ms`,
              } as CSSProperties}
            >
              <Image
                src={coverSrc(book.cover_image)}
                alt={book.title}
                width={256}
                height={384}
                priority
                className="w-full aspect-[2/3] object-cover rounded-md shadow-xl"
              />
            </Link>
          </li>
        );
      })}
    </ul>
  );
}
