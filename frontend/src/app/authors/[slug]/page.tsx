import { fetchBooksByAuthor } from '../../../../lib/api';
import BackButton from '@/app/components/BackButton';
import BookList from '@/app/components/BookList';
import { notFound } from 'next/navigation';

export default async function AuthorPage({ params }: { params: Promise<{ slug: string }> }) {
  const slug = decodeURIComponent((await params).slug);
  const { results } = await fetchBooksByAuthor(slug);
  if (results.length === 0) notFound();

  // A book can have several authors, so use the credit they all share
  const names = results.map((book) => book.author.split(', '));
  const name = names[0].find((candidate) => names.every((list) => list.includes(candidate)));

  return (
    <div className="max-w-4xl mx-auto p-6">
      <BackButton />
      <BookList books={results} title={`Books by ${name}`} />
    </div>
  );
}
