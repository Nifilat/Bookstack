import { fetchAuthors } from '../../../lib/api';
import BackButton from '../components/BackButton';
import Link from 'next/link';

// Pick up new books without a redeploy
export const revalidate = 3600;

export default async function AuthorsPage() {
  const authors = await fetchAuthors();

  return (
    <div className="max-w-4xl mx-auto p-6">
      <BackButton />
      <h1 className="text-xl font-bold mb-6">Popular Authors</h1>
      <ul className="grid sm:grid-cols-2 md:grid-cols-3 gap-4">
        {authors.map((author) => (
          <li key={author.slug}>
            <Link
              href={`/authors/${encodeURIComponent(author.slug)}`}
              className="block bg-white rounded-lg shadow-md p-4 hover:shadow-lg transition-shadow"
            >
              <span className="block font-medium">{author.name}</span>
              <span className="text-sm text-gray-600">
                {author.book_count} {author.book_count === 1 ? 'book' : 'books'}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
