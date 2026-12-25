import Link from 'next/link';

export default function Logo() {
  return (
    <Link href="/" className="flex items-center gap-3">
      <svg className="w-7 h-7" viewBox="6 5 20 21" aria-hidden="true">
        <rect x="7" y="21" width="18" height="4.5" rx="1.2" fill="#f3f4f6" />
        <rect x="9" y="14.5" width="16" height="4.5" rx="1.2" fill="#93c5fd" />
        <rect x="8.5" y="7" width="16" height="4.5" rx="1.2" fill="#f3f4f6" transform="rotate(-8 16.5 9.25)" />
      </svg>
      <span className="text-xl font-semibold tracking-tight">BookStack</span>
    </Link>
  );
}
