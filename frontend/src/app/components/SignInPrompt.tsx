'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function SignInPrompt({ children }: { children: React.ReactNode }) {
  const next = `?next=${encodeURIComponent(usePathname())}`;
  return (
    <>
      <p className="text-gray-600 mb-6">{children}</p>
      <div className="flex gap-3">
        <Link href={`/sign-in${next}`} className="px-5 py-2.5 rounded bg-gray-900 text-white font-medium hover:bg-gray-700">Sign in</Link>
        <Link href={`/sign-up${next}`} className="px-5 py-2.5 rounded border border-gray-900 font-medium hover:bg-gray-200">Create an account</Link>
      </div>
    </>
  );
}
