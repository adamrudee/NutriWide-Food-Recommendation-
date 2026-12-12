import React, { useState } from 'react';
import { 
  AlertTriangle, 
  Search, 
  Printer, 
  ChevronDown, 
  ChevronUp, 
  ShieldAlert, 
  ArrowRight,
  CheckCircle2,
  Eye,
  Lock,
  Sparkles
} from 'lucide-react';

const CATEGORY_ICONS = {
  'Grain': '🍚',
  'Protein/Meat': '🍗',
  'Dairy': '🧀'
};

export default function Results({ resultsData, onSelectFood, onNavigate, expertMode }) {
  const [searchQuery, setSearchQuery] = useState('');
  const [expandedCards, setExpandedCards] = useState({});
  const [showAudit, setShowAudit] = useState(false);

  if (!resultsData) {
    return (
      <div className="text-center py-16 space-y-4">
        <p className="text-[#5a6f60] dark:text-[#9db3a3]">No active assessment results found.</p>
        <button
          onClick={() => onNavigate('assessment')}
          className="bg-[#2a7d4f] text-white px-5 py-2.5 rounded-xl font-semibold text-sm"
        >
          Take Assessment
        </button>
      </div>
    );
  }

  const { 
    user, 
    calculated, 
    profile_rules, 
    severe_warning, 
    funnel, 
    recommendations, 
    allergy_audit,
    session_id 
  } = resultsData;

  const toggleDetails = (foodId) => {
    setExpandedCards(prev => ({ ...prev, [foodId]: !prev[foodId] }));
  };

  const filteredRecs = recommendations.filter(f => 
    f.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    f.ingredients.some(ing => ing.toLowerCase().includes(searchQuery.toLowerCase()))
  );

  return (
    <div className="max-w-5xl mx-auto py-6 space-y-8">
      {/* Header Actions */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#d9e6db] dark:border-[#2a3d30] pb-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
            Clinical Recommendations
          </h1>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] mt-1">
            Session ID: <span className="font-mono text-[11px]">{session_id}</span>
          </p>
        </div>
        <div className="flex items-center gap-2.5 no-print">
          <button
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-white dark:bg-[#17261c] text-xs font-semibold hover:bg-[#f5f9f5]"
          >
            <Printer className="w-4 h-4" />
            Print Report
          </button>
          <button
            onClick={() => onNavigate('feedback')}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-[#2a7d4f] text-white text-xs font-semibold hover:bg-[#226941] shadow"
          >
            Feedback Survey
            <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Severe Advisory Alert (R11) */}
      {severe_warning && (
        <div className="p-4 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-300 dark:border-amber-800 text-amber-900 dark:text-amber-200 flex items-start gap-3 text-sm">
          <AlertTriangle className="w-5 h-5 flex-shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
          <div>
            <span className="font-bold">Clinical Advisory (Rule R11):</span> Your condition severity is recorded as <span className="underline font-semibold">Severe</span>. This system provides academic estimations and screening. Please consult a qualified clinical dietitian or medical specialist before undertaking individualised nutritional changes.
          </div>
        </div>
      )}

      {/* Summary Metrics Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-8 gap-2.5 bg-white dark:bg-[#17261c] p-4 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] text-center shadow-sm">
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">BMI</span>
          <span className="font-bold text-xs">{calculated.bmi} · {calculated.bmi_category}</span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Condition</span>
          <span className="font-bold text-xs">{user.disease_type} {user.disease_type !== 'None' ? `(${user.severity})` : ''}</span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Restriction</span>
          <span className="font-bold text-xs">
            {String(user.dietary_restrictions)
              .replace(/High_Sugar/g, 'Avoid High Sugar')
              .replace(/High_Sodium/g, 'Avoid High Sodium')
              .replace(/_/g, ' ')}
          </span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Allergy</span>
          <span className="font-bold text-xs">{user.allergies}</span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Cuisine</span>
          <span className="font-bold text-xs">{user.preferred_cuisine}</span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Meal Type</span>
          <span className="font-bold text-xs">{user.meal_type_filter}</span>
        </div>
        <div className="p-2 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl">
          <span className="text-[10px] uppercase tracking-wider text-[#5a6f60] dark:text-[#9db3a3] block">Daily Energy</span>
          <span className="font-bold text-xs">{Math.round(calculated.tdee)} kcal</span>
        </div>
        <div className="p-2 bg-[#e2f2e8] dark:bg-[#1c3626] rounded-xl text-[#2a7d4f] dark:text-[#5fc58a]">
          <span className="text-[10px] uppercase tracking-wider block">Recommended</span>
          <span className="font-bold text-xs">{recommendations.length} Meals</span>
        </div>
      </div>

      {/* Activated Profile Rules (Visible ONLY when Expert Mode is ON) */}
      {expertMode && (
        <div className="bg-white dark:bg-[#17261c] p-5 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-3">
          <div className="flex items-center gap-2 text-xs font-bold text-[#2a7d4f] dark:text-[#5fc58a]">
            <CheckCircle2 className="w-4 h-4" />
            Activated Profile Rules (Inference Triggers)
          </div>
          <div className="space-y-2">
            {profile_rules.map(pr => (
              <div 
                key={pr.rule_id}
                className="flex items-start gap-2.5 p-2.5 rounded-xl bg-[#f5f9f5] dark:bg-[#0f1a13] border-l-4 border-[#2a7d4f] text-xs"
              >
                <span className="font-mono font-bold text-[#2a7d4f]">{pr.rule_id}</span>
                <span className="px-2 py-0.5 rounded-full bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] font-semibold text-[10px]">
                  {pr.category}
                </span>
                <span className="text-[#17301f] dark:text-[#e6f2e8]">{pr.text}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Screening Funnel (EXPERT MODE ONLY) */}
      {expertMode ? (
        <div className="bg-white dark:bg-[#17261c] p-6 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
          <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8] flex items-center justify-between">
            <span>Sequential Rule Screening Funnel (500 Foods)</span>
            <span className="text-xs font-sans font-normal text-[#5a6f60] dark:text-[#9db3a3]">
              Survival Rate: {((recommendations.length / 500) * 100).toFixed(1)}%
            </span>
          </h3>
          <div className="space-y-2.5">
            {funnel.map(stage => (
              <div key={stage.stage} className="grid grid-cols-12 gap-3 items-center text-xs">
                <span className="col-span-3 font-medium text-[#5a6f60] dark:text-[#9db3a3] truncate">
                  {stage.label}
                </span>
                <div className="col-span-8 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-full h-3.5 overflow-hidden p-0.5 border border-[#d9e6db] dark:border-[#2a3d30]">
                  <div 
                    className="bg-[#2a7d4f] dark:bg-[#5fc58a] h-full rounded-full transition-all duration-500"
                    style={{ width: `${Math.max((stage.count / 500) * 100, 2)}%` }}
                  />
                </div>
                <span className="col-span-1 font-mono font-bold text-right">
                  {stage.count}
                </span>
              </div>
            ))}
          </div>
        </div>
      ) : null}

      {/* Search and Food Cards */}
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
            Recommended Meals ({filteredRecs.length})
          </h2>
          {recommendations.length > 4 && (
            <div className="relative min-w-[240px]">
              <Search className="w-4 h-4 absolute left-3 top-3 text-[#5a6f60]" />
              <input
                type="text"
                placeholder="Filter meals or ingredients…"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-3.5 py-2 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-white dark:bg-[#17261c] text-xs focus:ring-2 focus:ring-[#2a7d4f] focus:outline-none"
              />
            </div>
          )}
        </div>

        {filteredRecs.length === 0 ? (
          <div className="p-8 rounded-2xl bg-white dark:bg-[#17261c] border border-[#d9e6db] dark:border-[#2a3d30] text-center space-y-3">
            <h3 className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8]">
              No Suitable Food Found {expertMode && '(Rule R35)'}
            </h3>
            <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] max-w-md mx-auto">
              No dish satisfied all combined criteria for your chosen meal type, cuisine, and calorie limit. Try choosing another meal type or cuisine. Allergen exclusion rules are never bypassed.
            </p>
            <button
              onClick={() => onNavigate('assessment')}
              className="bg-[#2a7d4f] text-white px-5 py-2 rounded-xl text-xs font-semibold"
            >
              Adjust Preferences
            </button>
          </div>
        ) : (
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            {filteredRecs.map(food => (
              <div 
                key={food.id}
                className="bg-white dark:bg-[#17261c] rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] overflow-hidden flex flex-col justify-between shadow-sm hover:shadow-md transition-shadow"
              >
                <div>
                  {/* Category Placeholder Icon Banner */}
                  <div className="h-20 bg-[#e2f2e8] dark:bg-[#1c3626] flex items-center justify-center text-3xl">
                    <span title="Illustrative food placeholder">{CATEGORY_ICONS[food.category] || '🍽️'}</span>
                  </div>

                  <div className="p-4 space-y-3">
                    <div className="flex items-center justify-between gap-2">
                      <span className="px-2.5 py-0.5 rounded-full bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] font-bold text-xs">
                        #{food.rank} Priority
                      </span>
                      {expertMode && (
                        <span className="text-[11px] font-mono text-[#5a6f60] dark:text-[#9db3a3]">
                          {food.id}
                        </span>
                      )}
                    </div>

                    <h3 className="font-serif font-bold text-sm text-[#17301f] dark:text-[#e6f2e8] line-clamp-2">
                      {food.name}
                    </h3>

                    {/* Tag Badges */}
                    <div className="flex flex-wrap gap-1 text-[11px]">
                      <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] dark:border-[#2a3d30]">
                        {food.cuisine}
                      </span>
                      <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] dark:border-[#2a3d30]">
                        {food.meal_type}
                      </span>
                      <span className="px-2 py-0.5 rounded-md bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] dark:border-[#2a3d30]">
                        {food.dietary_tags}
                      </span>
                    </div>

                    {/* Core Nutritional Grid */}
                    <div className="grid grid-cols-2 gap-1.5 text-[11px] bg-[#f5f9f5] dark:bg-[#0f1a13] p-2.5 rounded-xl">
                      <div><span className="text-[#5a6f60]">Calories:</span> <b>{food.calories} kcal</b></div>
                      <div><span className="text-[#5a6f60]">Protein:</span> <b>{food.protein} g</b></div>
                      <div><span className="text-[#5a6f60]">Carbs:</span> <b>{food.carbs} g</b></div>
                      <div><span className="text-[#5a6f60]">Fat:</span> <b>{food.fat} g</b></div>
                    </div>

                    {/* Secondary details collapsible */}
                    {expandedCards[food.id] && (
                      <div className="space-y-2 pt-2 border-t border-[#d9e6db] dark:border-[#2a3d30] text-[11px]">
                        <div className="grid grid-cols-2 gap-1 text-[#5a6f60]">
                          <div>Fiber: <b>{food.fiber} g</b></div>
                          <div>Sugars: <b>{food.sugars} g</b></div>
                          <div>Sodium: <b>{food.sodium} mg</b></div>
                          <div>Cholesterol: <b>{food.cholesterol} mg</b></div>
                        </div>
                        <div>
                          <span className="font-semibold text-[#17301f] dark:text-[#e6f2e8]">Ingredients:</span>
                          <p className="text-[#5a6f60] dark:text-[#9db3a3] mt-0.5">
                            {food.ingredients.join(', ')}
                          </p>
                        </div>
                        <div>
                          <span className="font-semibold text-[#17301f] dark:text-[#e6f2e8]">Allergen Tags:</span>{' '}
                          <span className="text-[#5a6f60] dark:text-[#9db3a3]">{food.allergen_tags_raw}</span>
                        </div>
                      </div>
                    )}
                  </div>
                </div>

                {/* Card Footer Actions */}
                <div className="p-4 pt-0 flex gap-2">
                  <button
                    onClick={() => toggleDetails(food.id)}
                    className="flex-1 py-1.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] text-xs font-semibold hover:bg-[#f5f9f5] dark:hover:bg-[#0f1a13]"
                  >
                    {expandedCards[food.id] ? 'Hide' : 'Nutrients'}
                  </button>
                  <button
                    onClick={() => onSelectFood(food.id)}
                    className="flex-1 py-1.5 rounded-xl bg-[#2a7d4f] hover:bg-[#226941] text-white text-xs font-semibold flex items-center justify-center gap-1"
                  >
                    <Eye className="w-3.5 h-3.5" />
                    Why This?
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Allergy Safety Audit Section (EXPERT MODE ONLY) */}
      {expertMode && (
        <div className="bg-white dark:bg-[#17261c] rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] overflow-hidden">
          <button
            onClick={() => setShowAudit(!showAudit)}
            className="w-full p-4 flex items-center justify-between text-left hover:bg-[#f5f9f5] dark:hover:bg-[#0f1a13] transition-colors"
          >
            <div className="flex items-center gap-2.5">
              <ShieldAlert className="w-4 h-4 text-red-600" />
              <span className="text-xs font-bold text-[#17301f] dark:text-[#e6f2e8]">
                Allergy Hard-Filter Audit ({allergy_audit.length} Foods Blocked Solely by Allergy Rule)
              </span>
            </div>
            {showAudit ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>

          {showAudit && (
            <div className="p-4 border-t border-[#d9e6db] dark:border-[#2a3d30] space-y-3 bg-[#f5f9f5] dark:bg-[#0f1a13]">
              <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3]">
                These foods satisfied your dietary tag, preferred cuisine, meal type, restrictions, and calorie cap, but were strictly rejected because they contained your declared allergen tag.
              </p>
              {allergy_audit.length === 0 ? (
                <p className="text-xs italic text-[#5a6f60]">No candidate foods were excluded exclusively by allergy screening for this query.</p>
              ) : (
                <div className="space-y-2">
                  {allergy_audit.map(item => (
                    <div 
                      key={item.id} 
                      className="p-3 bg-white dark:bg-[#17261c] rounded-xl border border-red-200 dark:border-red-900/40 flex items-center justify-between text-xs"
                    >
                      <div>
                        <span className="font-semibold text-red-700 dark:text-red-400">Blocked: {item.name}</span>
                        <span className="block text-[11px] text-[#5a6f60]">Allergen Tags: {item.allergen_tags}</span>
                      </div>
                      <button
                        onClick={() => onSelectFood(item.id)}
                        className="px-2.5 py-1 rounded-lg border border-[#d9e6db] text-[11px] hover:bg-gray-50 dark:hover:bg-gray-800"
                      >
                        Rule Trace
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
