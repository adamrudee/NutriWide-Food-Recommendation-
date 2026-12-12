import React, { useState, useEffect } from 'react';
import { 
  ArrowLeft, 
  CheckCircle2, 
  XCircle, 
  FileText, 
  AlertCircle,
  Loader2,
  Lock,
  KeyRound
} from 'lucide-react';
import { fetchApi } from '../services/api';

export default function Explanation({ sessionId, foodId, onBack, expertMode, onOpenExpertLogin }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!sessionId || !foodId) return;
    setLoading(true);
    fetchApi(`/api/recommendations/${sessionId}/explanation/${foodId}`)
      .then(res => {
        setData(res);
        setError(null);
      })
      .catch(err => setError(err.message || 'Failed to retrieve explanation'))
      .finally(() => setLoading(false));
  }, [sessionId, foodId]);

  if (loading) {
    return (
      <div className="text-center py-20 space-y-3">
        <Loader2 className="w-6 h-6 animate-spin mx-auto text-[#2a7d4f]" />
        <p className="text-xs text-[#5a6f60]">Loading nutritional reasoning…</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center space-y-4">
        <AlertCircle className="w-8 h-8 text-red-500 mx-auto" />
        <p className="text-sm text-red-600">{error || 'Could not find explanation'}</p>
        <button
          onClick={onBack}
          className="px-4 py-2 bg-[#2a7d4f] text-white rounded-xl text-xs font-semibold"
        >
          Return to Results
        </button>
      </div>
    );
  }

  const { food, evaluation } = data;
  const isRecommended = evaluation.is_recommended;
  const trace = evaluation.trace || [];

  const passedRules = trace.filter(t => t.result === 'PASSED');
  const rejectedRules = trace.filter(t => t.result === 'REJECTED');
  const naRules = trace.filter(t => t.result === 'NA');

  return (
    <div className="max-w-3xl mx-auto py-6 space-y-6">
      <button
        onClick={onBack}
        className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] text-xs font-semibold text-[#17301f] dark:text-[#e6f2e8] hover:bg-white"
      >
        <ArrowLeft className="w-3.5 h-3.5" />
        Back to Results
      </button>

      {/* Dish Summary Banner */}
      <div className="bg-white dark:bg-[#17261c] p-6 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className={`px-3 py-1 rounded-full text-xs font-bold ${
              isRecommended 
                ? 'bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a]'
                : 'bg-red-50 dark:bg-red-950/30 text-red-700 dark:text-red-400'
            }`}>
              {isRecommended ? `Recommended · Rank #${evaluation.rank}` : 'Rejected from Recommendations'}
            </span>
            {expertMode && <span className="font-mono text-xs text-[#5a6f60]">{food.id}</span>}
          </div>
          <div className="flex gap-1.5 text-xs">
            <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db]">
              {food.cuisine}
            </span>
            <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db]">
              {food.meal_type}
            </span>
            <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db]">
              {food.dietary_tags}
            </span>
          </div>
        </div>

        <h1 className="text-2xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
          {food.name}
        </h1>

        {/* Nutritional Breakdown Bar */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs bg-[#f5f9f5] dark:bg-[#0f1a13] p-3 rounded-2xl">
          <div><span className="text-[#5a6f60]">Calories:</span> <b>{food.calories} kcal</b></div>
          <div><span className="text-[#5a6f60]">Protein:</span> <b>{food.protein} g</b></div>
          <div><span className="text-[#5a6f60]">Carbohydrates:</span> <b>{food.carbs} g</b></div>
          <div><span className="text-[#5a6f60]">Fat:</span> <b>{food.fat} g</b></div>
          <div><span className="text-[#5a6f60]">Dietary Fiber:</span> <b>{food.fiber} g</b></div>
          <div><span className="text-[#5a6f60]">Sugars:</span> <b>{food.sugars} g</b></div>
          <div><span className="text-[#5a6f60]">Sodium:</span> <b>{food.sodium} mg</b></div>
          <div><span className="text-[#5a6f60]">Cholesterol:</span> <b>{food.cholesterol} mg</b></div>
        </div>

        <div className="text-xs text-[#5a6f60] dark:text-[#9db3a3] space-y-1">
          <div><span className="font-semibold text-[#17301f] dark:text-[#e6f2e8]">Ingredients:</span> {food.ingredients.join(', ')}</div>
          <div><span className="font-semibold text-[#17301f] dark:text-[#e6f2e8]">Allergen Tags:</span> {food.allergen_tags_raw}</div>
        </div>
      </div>

      {/* Dynamic Natural Language Explanation Sentence (Visible to Everyone) */}
      <div className={`p-5 rounded-2xl border ${
        isRecommended 
          ? 'bg-[#e2f2e8] dark:bg-[#1c3626] border-[#2a7d4f]/30'
          : 'bg-red-50 dark:bg-red-950/30 border-red-200 dark:border-red-900/40'
      }`}>
        <h3 className="text-xs font-bold uppercase tracking-wider mb-2 flex items-center gap-2 text-[#17301f] dark:text-[#e6f2e8]">
          <FileText className="w-4 h-4 text-[#2a7d4f]" />
          {isRecommended ? 'Nutritional Recommendation Reason' : 'Exclusion Reason'}
        </h3>
        <p className="text-sm font-medium leading-relaxed text-[#17301f] dark:text-[#e6f2e8]">
          {evaluation.explanation}
        </p>
      </div>

      {/* Sequential Rule Evaluation Trace (EXPERT MODE ONLY) */}
      {expertMode ? (
        <div className="bg-white dark:bg-[#17261c] p-6 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
          <div className="flex items-center justify-between border-b border-[#d9e6db] dark:border-[#2a3d30] pb-3">
            <h2 className="text-lg font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
              Sequential Rule Evaluation Trace (Academic Verification)
            </h2>
            <span className="text-xs text-[#5a6f60] font-mono">
              {trace.length} Rule Checks
            </span>
          </div>

          <div className="space-y-3">
            {trace.map((step, idx) => {
              const isPassed = step.result === 'PASSED';
              const isRejected = step.result === 'REJECTED';
              return (
                <div 
                  key={idx}
                  className={`p-3.5 rounded-xl border text-xs space-y-1.5 transition-colors ${
                    isPassed
                      ? 'border-emerald-200 dark:border-emerald-950/50 bg-emerald-50/40 dark:bg-emerald-950/20'
                      : isRejected
                      ? 'border-red-300 dark:border-red-900/60 bg-red-50/60 dark:bg-red-950/30'
                      : 'border-gray-200 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-900/20'
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span className="font-mono font-bold text-sm">{step.rule_id}</span>
                      <span className="px-2 py-0.5 rounded-full bg-white dark:bg-[#17261c] border border-gray-200 dark:border-gray-700 text-[10px] font-semibold">
                        {step.category}
                      </span>
                    </div>
                    <span className={`inline-flex items-center gap-1 font-bold text-[11px] ${
                      isPassed ? 'text-emerald-700 dark:text-emerald-400' :
                      isRejected ? 'text-red-700 dark:text-red-400' :
                      'text-gray-500'
                    }`}>
                      {isPassed && <CheckCircle2 className="w-3.5 h-3.5" />}
                      {isRejected && <XCircle className="w-3.5 h-3.5" />}
                      {step.result === 'NA' ? 'NOT APPLICABLE' : step.result}
                    </span>
                  </div>

                  <div className="text-[11px] space-y-0.5 pt-1 text-[#5a6f60] dark:text-[#9db3a3]">
                    <div><span className="font-semibold text-gray-700 dark:text-gray-300">IF:</span> {step.if_condition}</div>
                    <div><span className="font-semibold text-gray-700 dark:text-gray-300">Actual Values:</span> {step.actual_food_value} (User: {step.actual_user_value})</div>
                    <div><span className="font-semibold text-gray-700 dark:text-gray-300">THEN:</span> {step.then_action}</div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Rule Transparency Summary List */}
          <div className="p-4 rounded-2xl bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] dark:border-[#2a3d30] text-xs space-y-2 mt-4">
            <h4 className="font-bold text-[#17301f] dark:text-[#e6f2e8]">Rule Execution Ledger</h4>
            <div className="space-y-1 font-mono text-[11px]">
              <div><b className="font-sans text-emerald-700">Passed ({passedRules.length}):</b> {passedRules.map(r => r.rule_id).join(', ') || 'None'}</div>
              <div><b className="font-sans text-red-700">Failed ({rejectedRules.length}):</b> {rejectedRules.map(r => r.rule_id).join(', ') || 'None'}</div>
              <div><b className="font-sans text-gray-500">Not Applicable ({naRules.length}):</b> {naRules.map(r => r.rule_id).join(', ') || 'None'}</div>
            </div>
          </div>
        </div>
      ) : (
        /* Prompt for Lecturer / Admin to login to view full IF/THEN propositional rules */
        <div className="p-5 rounded-2xl border border-dashed border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2.5 text-[#5a6f60] dark:text-[#9db3a3]">
            <Lock className="w-4 h-4 text-[#2a7d4f]" />
            <span>Looking for the sequential propositional IF-THEN rule trace? Log in as Expert / Lecturer.</span>
          </div>
          <button
            onClick={onOpenExpertLogin}
            className="px-3.5 py-1.5 rounded-xl bg-[#2a7d4f] text-white font-semibold text-xs whitespace-nowrap hover:bg-[#226941]"
          >
            Unlock Expert View
          </button>
        </div>
      )}
    </div>
  );
}
