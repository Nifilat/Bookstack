import { fetchBooksByGenre, fetchGenres, genreSlug } from '../../../lib/api';
import { coverSrc } from '../../../lib/covers';
import BookCard from '../components/BookCard';
import Link from 'next/link';
import { Book } from '../../../types';

// Pick up new books without a redeploy
export const revalidate = 3600;

export default async function BrowsePage() {
  const genres = await fetchGenres();
  const shelves = await Promise.all(
    genres.map(async (genre) => ({
      genre,
      books: (await fetchBooksByGenre(genre)).results.slice(0, 4),
    })),
  );

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-8">Browse Books</h1>
      
      {/* Genre Categories Grid */}
      <div className="mb-12">
        <h2 className="text-xl font-semibold mb-4">Categories</h2>
        <div className="grid grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-4">
          {genres.map((genre) => (
            <Link
              key={genre}
              href={`/genre/${genreSlug(genre)}`}
              className="bg-white rounded-lg shadow-md px-2 py-4 hover:shadow-lg transition-shadow"
            >
              <div className="text-center">
                <div className="w-12 h-12 mx-auto mb-2 rounded-full bg-blue-100 flex items-center justify-center">
                  <span className="text-blue-800 font-bold">{genre.charAt(0)}</span>
                </div>
                <span className="font-medium">{genre}</span>
              </div>
            </Link>
          ))}
        </div>
      </div>
      
      {/* Featured Books by Genre */}
      {shelves.map(({ genre, books }) => (
        <div key={genre} className="mb-12">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold">{genre}</h2>
            <Link 
              href={`/genre/${genreSlug(genre)}`}
              className="text-blue-600 hover:underline flex items-center"
            >
              See all <span className="ml-1">→</span>
            </Link>
          </div>
          
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-6">
            {books.map((book: Book) => (
              <BookCard
                key={book.id}
                id={book.id.toString()}
                title={book.title}
                author={book.author}
                coverImage={coverSrc(book.cover_image)}
                rating={book.rating}
              />
            ))}
          </div>
        </div>
      ))}

      {/* Popular Authors Section */}
      <div className="mt-12 mb-8">
        <h2 className="text-xl font-semibold mb-4">Popular Authors</h2>
        <div className="bg-white rounded-lg shadow p-6">
          <p className="text-gray-600">
            Discover books from bestselling authors across various genres.
          </p>
          <Link 
            href="/authors" 
            className="inline-block mt-4 text-blue-600 hover:underline"
          >
            View popular authors →
          </Link>
        </div>
      </div>
    </div>
  );
}
