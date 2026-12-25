import BackButton from '../components/BackButton';
import { RecommendationsSkeleton } from '../components/Skeletons';

export default function Loading() {
  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex items-baseline gap-4 mb-2">
        <BackButton />
        <h1 className="text-xl font-medium">RECOMMENDATIONS</h1>
      </div>
      <RecommendationsSkeleton />
    </div>
  );
}
