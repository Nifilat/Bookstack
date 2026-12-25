import BackButton from '../components/BackButton';
import Recommendations from '../components/Recommendations';
import { fetchRecommendations } from '../../../lib/api';

// A new set of books on every visit
export const dynamic = 'force-dynamic';

export default async function RecommendationsPage() {
  const picks = await fetchRecommendations();

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex items-baseline gap-4 mb-2">
        <BackButton />
        <h1 className="text-xl font-medium">RECOMMENDATIONS</h1>
      </div>
      <Recommendations picks={picks} />
    </div>
  );
}
