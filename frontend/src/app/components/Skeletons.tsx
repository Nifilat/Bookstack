import BackButton from './BackButton';

// Grey shapes the size of what is coming, so the page doesn't jump when it arrives

export function Bone({ className }: { className: string }) {
  return <div className={`animate-pulse motion-reduce:animate-none bg-gray-300/70 ${/\brounded/.test(className) ? '' : 'rounded'} ${className}`} />;
}

function Skeleton({ className, children }: { className?: string; children: React.ReactNode }) {
  return (
    <div role="status" className={className}>
      <span className="sr-only">Loading</span>
      <div aria-hidden="true">{children}</div>
    </div>
  );
}

const several = (count: number) => Array.from({ length: count }, (_, index) => index);

function BookCards({ count }: { count: number }) {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-4">
      {several(count).map((index) => (
        <div key={index}>
          <Bone className="h-64 rounded-md" />
          <Bone className="h-4 w-3/4 mt-3" />
          <Bone className="h-3 w-1/2 mt-2" />
        </div>
      ))}
    </div>
  );
}

export function MyBooksSkeleton() {
  return (
    <Skeleton>
      <div className="flex flex-wrap gap-2 mb-6">
        {['w-16', 'w-32', 'w-24', 'w-24'].map((width, index) => <Bone key={index} className={`h-9 rounded-full ${width}`} />)}
      </div>
      <BookCards count={4} />
    </Skeleton>
  );
}

// Pages that are a back arrow, a heading and a grid of books
export function BookListPageSkeleton() {
  return (
    <div className="max-w-4xl mx-auto p-6">
      <BackButton />
      <Skeleton>
        <Bone className="h-7 w-48 mb-4" />
        <BookCards count={8} />
      </Skeleton>
    </div>
  );
}

export function BookSkeleton() {
  return (
    <div className="max-w-md mx-auto p-6">
      <BackButton />
      <Skeleton className="pt-6">
        <Bone className="w-48 md:w-56 aspect-[2/3] rounded-md mx-auto mb-14" />
        <Bone className="h-4 w-32 mx-auto mb-3" />
        <Bone className="h-7 w-56 mx-auto mb-4" />
        <Bone className="h-4 w-28 mx-auto mb-4" />
        <div className="flex justify-center gap-2 mb-6">
          <Bone className="h-7 w-20 rounded-full" />
          <Bone className="h-7 w-24 rounded-full" />
        </div>
        <Bone className="h-11 mb-8" />
        {['w-full', 'w-11/12', 'w-full', 'w-2/3'].map((width, index) => <Bone key={index} className={`h-4 mb-3 ${width}`} />)}
      </Skeleton>
    </div>
  );
}

export function RecommendationsSkeleton() {
  return (
    <Skeleton>
      <Bone className="h-5 w-72 max-w-full" />
      <div className="mt-8 divide-y divide-gray-300">
        {several(3).map((index) => (
          <div key={index} className={`flex items-center gap-6 sm:gap-10 py-10 first:pt-0 ${index % 2 ? 'flex-row-reverse' : ''}`}>
            <Bone className="w-2/5 sm:w-1/4 shrink-0 aspect-[2/3] rounded-md" />
            <div>
              <Bone className="h-6 w-32 sm:w-48" />
              <Bone className="h-4 w-24 sm:w-32 mt-3" />
            </div>
          </div>
        ))}
      </div>
    </Skeleton>
  );
}

export function CoverFanSkeleton() {
  return (
    <Skeleton>
      <div className="flex justify-center pt-6 pb-12 lg:pb-6">
        <Bone className="w-72 sm:w-96 h-36 sm:h-48 rounded-md" />
      </div>
    </Skeleton>
  );
}

export function ReadingListsSkeleton() {
  return (
    <Skeleton className="mt-10 border-b border-gray-300">
      {several(3).map((index) => (
        <div key={index} className="flex items-center gap-4 border-t border-gray-300 py-5">
          <Bone className="h-9 w-8 mr-4" />
          <Bone className="h-5 w-32" />
        </div>
      ))}
    </Skeleton>
  );
}

export function ProfileSkeleton() {
  return (
    <>
      <div className="flex flex-col-reverse lg:flex-row lg:items-center lg:justify-between gap-4 lg:gap-8 lg:min-h-72">
        <div aria-hidden="true">
          <Bone className="h-10 lg:h-14 w-56 lg:w-72" />
          <Bone className="h-4 w-48 mt-5" />
        </div>
        <CoverFanSkeleton />
      </div>
      <ReadingListsSkeleton />
    </>
  );
}
