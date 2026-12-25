'use client';

import BackButton from '@/app/components/BackButton';
import SaveBook from '@/app/components/SaveBook';
import React from 'react';
import { Book } from '../../../../types';
import { coverSrc } from '../../../../lib/covers';
import { useState, useEffect } from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { fetchBookById, genreSlug } from '../../../../lib/api';
import { notFound } from 'next/navigation';

export default function BookPage({ params }: { params: Promise<{ id: string }> }) {
  const [isDescriptionExpanded, setIsDescriptionExpanded] = useState(false);
  const [book, setBook] = useState<Book | null>(null);
  const [loading, setLoading] = useState(true);
  const unwrappedParams = React.use(params);

  // Fetch book data on component mount
  useEffect(() => {
    const getBook = async () => {
      try {
        const bookData = await fetchBookById(unwrappedParams.id);
        setBook(bookData);
      } catch {
        notFound();
      } finally {
        setLoading(false);
      }
    };
    
    getBook();
  }, [unwrappedParams.id]);

  if (loading || !book) {
    return <div className="max-w-2xl mx-auto p-6">Loading...</div>;
  }

  const toggleDescription = () => {
    setIsDescriptionExpanded(!isDescriptionExpanded);
  };


return (
    <div className="max-w-md mx-auto p-6">
      <div className="flex items-center justify-between mb-6">
      <BackButton />
      </div>
      
      <div className="flex flex-col items-center mb-8">
        <div className="relative w-48 md:w-56 aspect-[2/3] rounded-md overflow-hidden mb-6">
          <Image 
            src={coverSrc(book.cover_image)}
            alt={book.title}
            width={300}
            height={450}
            priority
            className="w-full h-full object-contain"
          />
          <div className="absolute top-0 right-0 bg-white rounded-full w-8 h-8 flex items-center justify-center shadow-md">
            <span className="text-sm font-medium">{Number(book.rating).toFixed(1)}</span>
          </div>
        </div>
      </div>
      
      <div className="text-center mb-8">
        <p className="text-gray-600 mb-2">{book.author}</p>
        <h1 className="text-2xl font-medium mb-3">{book.title}</h1>
        <p className="text-sm text-gray-600 mb-3">
          {[book.published_year, book.pages && `${book.pages} pages`].filter(Boolean).join(' · ')}
        </p>
        <ul className="flex flex-wrap justify-center gap-2 mb-6">
          {book.genres.map((genre) => (
            <li key={genre}>
              <Link href={`/genre/${genreSlug(genre)}`} className="px-3 py-1 text-sm bg-white rounded-full hover:bg-gray-200 transition-colors">
                {genre}
              </Link>
            </li>
          ))}
        </ul>
        <SaveBook id={book.id} title={book.title} />
        
        {/* Description container with conditional height and fade effect */}
        <div className="relative">
          <div 
            className={`text-gray-800 text-left mx-auto max-w-prose ${
              isDescriptionExpanded ? '' : 'max-h-32 overflow-hidden'
            }`}
          >
            <p className="leading-relaxed whitespace-pre-line">{book.description}</p>
          </div>
          
          {/* Fade effect - only shows when description is collapsed */}
          {!isDescriptionExpanded && (
            <div className="absolute bottom-0 left-0 right-0 h-16 bg-gradient-to-t from-gray-100 to-transparent"></div>
          )}
        </div>
      </div>
      
      <div className="flex justify-center">
        <button 
          onClick={toggleDescription}
          className="h-12 w-12 rounded-full bg-gray-900 flex items-center justify-center cursor-pointer"
          aria-label={isDescriptionExpanded ? "Show less" : "Show more"}
        >
          {isDescriptionExpanded ? (
            // Less/collapse icon
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 15l7-7 7 7" />
            </svg>
          ) : (
            // More/expand icon
            <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
            </svg>
          )}
        </button>
      </div>
    </div>
  );
}
