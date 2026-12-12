import React, { useState, useEffect } from 'react';
import { 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer 
} from 'recharts';
import { 
  CheckCircle2, 
  Download, 
  MessageSquare, 
  AlertCircle,
  Lock,
  ArrowRight
} from 'lucide-react';
import { fetchApi } from '../services/api';

const SUS_QUESTIONS = [
  "I think that I would like to use this system frequently.",
  "I found the system unnecessarily complex.",
  "I thought the system was easy to use.",
  "I think that I would need the support of a technical person to be able to use this system.",
  "I found the various functions in this system were well integrated.",
  "I thought there was too much inconsistency in this system.",
  "I would imagine that most people would learn to use this system very quickly.",
  "I found the system very cumbersome to use.",
  "I felt very confident using the system.",
  "I needed to learn a lot of things before I could get going with this system."
];

const QUALITY_QUESTIONS = [
  "The recommended meals matched my cuisine and meal preferences.",
  "The explanation provided for each food was clear and easy to understand.",
  "I trust the system's allergy and dietary restriction exclusions.",
  "The system is useful for helping me choose healthier meal options.",
  "The BMI and daily calorie estimations were understandable and helpful."
];

export default function FeedbackSurvey({ expertMode, onNavigate }) {
  // If expertMode is on, default to summary dashboard; otherwise survey
  const [mode, setMode] = useState(expertMode ? 'summary' : 'survey');
  const [consent, setConsent] = useState(false);
  const [respondentType, setRespondentType] = useState('Student');
  const [susAnswers, setSusAnswers] = useState(Array(10).fill(3));
  const [qualityAnswers, setQualityAnswers] = useState(Array(5).fill(4));
  const [strengths, setStrengths] = useState('');
  const [improvements, setImprovements] = useState('');
  
  const [submitting, setSubmitting] = useState(false);
  const [submittedScore, setSubmittedScore] = useState(null);
  const [summaryData, setSummaryData] = useState(null);
  const [error, setError] = useState(null);

  const loadSummary = () => {
    fetchApi('/api/feedback/summary')
      .then(setSummaryData)
      .catch(console.error);
  };

  useEffect(() => {
    if (mode === 'summary') {
      loadSummary();
    }
  }, [mode]);

  useEffect(() => {
    if (expertMode) {
      setMode('summary');
    }
  }, [expertMode]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!consent) {
      setError("Please check the consent box to submit anonymous research feedback.");
      return;
    }

    setSubmitting(true);
    setError(null);

    const payload = {
      consent: true,
      respondent_type: respondentType,
      sus_1: susAnswers[0],
      sus_2: susAnswers[1],
      sus_3: susAnswers[2],
      sus_4: susAnswers[3],
      sus_5: susAnswers[4],
      sus_6: susAnswers[5],
      sus_7: susAnswers[6],
      sus_8: susAnswers[7],
      sus_9: susAnswers[8],
      sus_10: susAnswers[9],
      quality_1: qualityAnswers[0],
      quality_2: qualityAnswers[1],
      quality_3: qualityAnswers[2],
      quality_4: qualityAnswers[3],
      quality_5: qualityAnswers[4],
      comment_strengths: strengths,
      comment_improvements: improvements
    };

    try {
      const res = await fetchApi('/api/feedback', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
      setSubmittedScore(res.sus_score);
      // If admin, go to summary, otherwise show thank you screen
      if (expertMode) {
        setMode('summary');
      }
    } catch (err) {
      setError(err.message || "Failed to submit survey");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-6 space-y-6">
      {/* View Header */}
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#d9e6db] dark:border-[#2a3d30] pb-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
            {mode === 'summary' ? 'Admin Evaluation Analytics' : 'System Usability & Quality Evaluation'}
          </h1>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] mt-1">
            {mode === 'summary' 
              ? 'Academic aggregate responses, SUS score metrics, and CSV downloads.' 
              : 'Anonymous survey instrument adhering to Brooke (1996) System Usability Scale (SUS) standard.'}
          </p>
        </div>
        
        {/* Only Admin / Expert Mode users can toggle between Survey and Analytics Summary */}
        {expertMode && (
          <div className="flex gap-2">
            <button
              onClick={() => setMode('summary')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold ${
                mode === 'summary'
                  ? 'bg-[#2a7d4f] text-white shadow-sm'
                  : 'bg-white dark:bg-[#17261c] border border-[#d9e6db] dark:border-[#2a3d30]'
              }`}
            >
              Analytics Summary
            </button>
            <button
              onClick={() => setMode('survey')}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold ${
                mode === 'survey'
                  ? 'bg-[#2a7d4f] text-white shadow-sm'
                  : 'bg-white dark:bg-[#17261c] border border-[#d9e6db] dark:border-[#2a3d30]'
              }`}
            >
              Fill Survey
            </button>
          </div>
        )}
      </div>

      {mode === 'survey' ? (
        submittedScore !== null && !expertMode ? (
          // Thank you screen for general users
          <div className="bg-white dark:bg-[#17261c] p-8 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] text-center space-y-4">
            <div className="w-16 h-16 rounded-full bg-[#e2f2e8] dark:bg-[#1c3626] text-[#2a7d4f] dark:text-[#5fc58a] mx-auto flex items-center justify-center">
              <CheckCircle2 className="w-8 h-8" />
            </div>
            <h2 className="text-2xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
              Thank You for Your Feedback!
            </h2>
            <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] max-w-md mx-auto">
              Your evaluation responses have been anonymously recorded to the project research log. The analytics dashboard is restricted to academic administrators.
            </p>
            <div className="pt-2">
              <button
                onClick={() => onNavigate('home')}
                className="px-6 py-2.5 rounded-xl bg-[#2a7d4f] text-white text-xs font-semibold shadow"
              >
                Return to Home
              </button>
            </div>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="bg-white dark:bg-[#17261c] p-6 md:p-8 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] shadow-sm space-y-8">
            {error && (
              <div className="p-4 rounded-xl bg-red-50 text-red-700 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{error}</span>
              </div>
            )}

            {/* Consent and Respondent Type */}
            <div className="p-5 rounded-2xl bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
              <label className="flex items-start gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                  className="mt-1 w-4 h-4 rounded text-[#2a7d4f] focus:ring-[#2a7d4f]"
                />
                <span className="text-xs text-[#17301f] dark:text-[#e6f2e8] leading-relaxed">
                  <b>Consent Line:</b> I agree to participate in this evaluation of NutriWise for university research (ISP543). My responses are completely anonymous. No names, emails, or personal identifiers are collected.
                </span>
              </label>

              <div className="pt-2">
                <label className="block text-xs font-semibold mb-2">
                  Respondent Background
                </label>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
                  {[
                    { value: 'Student', label: 'Student', sub: 'CS / IT / Health Science' },
                    { value: 'General user', label: 'General User', sub: 'General Public / Consumer' },
                    { value: 'Health-related background', label: 'Health Specialist', sub: 'Healthcare / Nutrition' }
                  ].map((opt) => {
                    const active = respondentType === opt.value;
                    return (
                      <button
                        key={opt.value}
                        type="button"
                        onClick={() => setRespondentType(opt.value)}
                        className={`p-3 rounded-xl border text-left transition-all ${
                          active
                            ? 'bg-[#2a7d4f] text-white border-[#2a7d4f] shadow-sm'
                            : 'bg-white dark:bg-[#17261c] text-[#17301f] dark:text-[#e6f2e8] border-[#d9e6db] dark:border-[#2a3d30] hover:bg-[#e2f2e8] dark:hover:bg-[#1c3626]'
                        }`}
                      >
                        <div className="text-xs font-bold">{opt.label}</div>
                        <div className={`text-[10px] mt-0.5 ${active ? 'text-[#e2f2e8]' : 'text-[#5a6f60] dark:text-[#9db3a3]'}`}>
                          {opt.sub}
                        </div>
                      </button>
                    );
                  })}
                </div>
              </div>
            </div>

            {/* 10 Standard SUS Items */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8]">
                  Part 1: System Usability Scale (SUS)
                </h2>
                <span className="text-[11px] text-[#5a6f60] dark:text-[#9db3a3]">
                  1 (Strongly Disagree) to 5 (Strongly Agree)
                </span>
              </div>

              <div className="space-y-3">
                {SUS_QUESTIONS.map((question, idx) => (
                  <div 
                    key={idx}
                    className="p-3.5 rounded-xl bg-[#f5f9f5] dark:bg-[#0f1a13] flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
                  >
                    <span className="font-medium text-[#17301f] dark:text-[#e6f2e8] flex-1">
                      {idx + 1}. {question}
                    </span>
                    <div className="flex items-center gap-2 self-end sm:self-auto">
                      {[1, 2, 3, 4, 5].map(rating => (
                        <label 
                          key={rating}
                          className={`w-8 h-8 rounded-lg flex items-center justify-center cursor-pointer border font-semibold text-xs transition-colors ${
                            susAnswers[idx] === rating
                              ? 'bg-[#2a7d4f] text-white border-[#2a7d4f]'
                              : 'bg-white dark:bg-[#17261c] text-[#17301f] dark:text-[#e6f2e8] border-[#d9e6db] hover:bg-[#e2f2e8]'
                          }`}
                        >
                          <input
                            type="radio"
                            name={`sus_${idx}`}
                            value={rating}
                            checked={susAnswers[idx] === rating}
                            onChange={() => {
                              const newArr = [...susAnswers];
                              newArr[idx] = rating;
                              setSusAnswers(newArr);
                            }}
                            className="sr-only"
                          />
                          {rating}
                        </label>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* 5 System-Quality Domain Items */}
            <div className="space-y-4">
              <h2 className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8]">
                Part 2: Expert System Decision Quality
              </h2>
              <div className="space-y-3">
                {QUALITY_QUESTIONS.map((question, idx) => (
                  <div 
                    key={idx}
                    className="p-3.5 rounded-xl bg-[#f5f9f5] dark:bg-[#0f1a13] flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
                  >
                    <span className="font-medium text-[#17301f] dark:text-[#e6f2e8] flex-1">
                      {idx + 1}. {question}
                    </span>
                    <div className="flex items-center gap-2 self-end sm:self-auto">
                      {[1, 2, 3, 4, 5].map(rating => (
                        <label 
                          key={rating}
                          className={`w-8 h-8 rounded-lg flex items-center justify-center cursor-pointer border font-semibold text-xs transition-colors ${
                            qualityAnswers[idx] === rating
                              ? 'bg-[#2a7d4f] text-white border-[#2a7d4f]'
                              : 'bg-white dark:bg-[#17261c] text-[#17301f] dark:text-[#e6f2e8] border-[#d9e6db] hover:bg-[#e2f2e8]'
                          }`}
                        >
                          <input
                            type="radio"
                            name={`quality_${idx}`}
                            value={rating}
                            checked={qualityAnswers[idx] === rating}
                            onChange={() => {
                              const newArr = [...qualityAnswers];
                              newArr[idx] = rating;
                              setQualityAnswers(newArr);
                            }}
                            className="sr-only"
                          />
                          {rating}
                        </label>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Qualitative Open-Ended Questions */}
            <div className="space-y-4">
              <h2 className="font-serif font-bold text-lg text-[#17301f] dark:text-[#e6f2e8]">
                Part 3: Qualitative Feedback
              </h2>
              <div className="space-y-3 text-xs">
                <div>
                  <label className="block font-semibold mb-1">
                    What did you find most effective about the rule explanations and recommendation layout?
                  </label>
                  <textarea
                    rows="3"
                    value={strengths}
                    onChange={(e) => setStrengths(e.target.value)}
                    placeholder="e.g. Clear transparency of allergen exclusions, explicit nutrient comparisons…"
                    className="w-full p-3 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] focus:ring-2 focus:ring-[#2a7d4f]"
                  />
                </div>

                <div>
                  <label className="block font-semibold mb-1">
                    What features or nutritional aspects could be improved?
                  </label>
                  <textarea
                    rows="3"
                    value={improvements}
                    onChange={(e) => setImprovements(e.target.value)}
                    placeholder="e.g. Daily meal combination builder, photo assets…"
                    className="w-full p-3 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] focus:ring-2 focus:ring-[#2a7d4f]"
                  />
                </div>
              </div>
            </div>

            <div className="pt-2">
              <button
                type="submit"
                disabled={submitting}
                className="w-full py-3.5 rounded-xl bg-[#2a7d4f] hover:bg-[#226941] text-white font-semibold text-sm shadow transition-all hover:scale-[1.01] disabled:opacity-50"
              >
                {submitting ? 'Calculating SUS Score & Saving…' : 'Submit Academic Evaluation'}
              </button>
            </div>
          </form>
        )
      ) : (
        /* Analytics Summary View (Protected) */
        <div className="space-y-6">
          {!summaryData ? (
            <p className="text-center py-10 text-xs">Loading feedback dataset statistics…</p>
          ) : (
            <>
              {/* Metric Cards */}
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="bg-white dark:bg-[#17261c] p-5 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30]">
                  <span className="text-xs text-[#5a6f60] block">Total Respondents</span>
                  <span className="text-3xl font-serif font-bold text-[#2a7d4f]">
                    {summaryData.total_respondents}
                  </span>
                  <span className="text-[11px] text-[#5a6f60] block mt-1">Goal: 10 - 30 participants</span>
                </div>
                <div className="bg-white dark:bg-[#17261c] p-5 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30]">
                  <span className="text-xs text-[#5a6f60] block">Mean SUS Usability Score</span>
                  <span className="text-3xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
                    {summaryData.mean_sus_score}
                  </span>
                  <span className="text-[11px] text-[#5a6f60] block mt-1">± {summaryData.std_dev_sus_score} std dev</span>
                </div>
                <div className="bg-white dark:bg-[#17261c] p-5 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] flex flex-col justify-between">
                  <div>
                    <span className="text-xs text-[#5a6f60] block">Dataset Export</span>
                    <span className="text-xs font-semibold block mt-1">Raw CSV format</span>
                  </div>
                  <a
                    href="/api/feedback/csv"
                    download="nutriwise_feedback.csv"
                    className="mt-2 inline-flex items-center justify-center gap-1.5 px-3 py-2 rounded-xl bg-[#2a7d4f] text-white text-xs font-semibold"
                  >
                    <Download className="w-4 h-4" />
                    Download CSV
                  </a>
                </div>
              </div>

              {/* Recharts Bar Chart: SUS Items Mean */}
              <div className="bg-white dark:bg-[#17261c] p-6 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
                <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">
                  Mean Response by SUS Question (1–5 Scale)
                </h3>
                <div className="h-64 w-full text-xs">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={summaryData.sus_item_stats}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                      <XAxis dataKey="item_number" tickFormatter={(v) => `Q${v}`} />
                      <YAxis domain={[0, 5]} />
                      <Tooltip 
                        formatter={(val) => [val, 'Mean Score']}
                        labelFormatter={(lbl) => `SUS Question #${lbl}`}
                      />
                      <Bar dataKey="mean" fill="#2a7d4f" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Respondent Type Distribution */}
              <div className="bg-white dark:bg-[#17261c] p-6 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-3">
                <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">
                  Cohort Distribution
                </h3>
                <div className="grid sm:grid-cols-3 gap-3 text-xs">
                  {Object.entries(summaryData.by_respondent_type).map(([cohort, info]) => (
                    <div key={cohort} className="p-3.5 bg-[#f5f9f5] dark:bg-[#0f1a13] rounded-xl border border-[#d9e6db]">
                      <span className="font-semibold block">{cohort}</span>
                      <span className="text-xl font-bold font-serif text-[#2a7d4f] mt-1 block">
                        {info.count} <span className="text-xs font-normal text-[#5a6f60]">({info.percentage}%)</span>
                      </span>
                      <span className="text-[11px] text-[#5a6f60]">Cohort SUS: {info.mean_sus}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Qualitative Comments */}
              <div className="bg-white dark:bg-[#17261c] p-6 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] space-y-4">
                <h3 className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8] flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-[#2a7d4f]" />
                  Respondent Qualitative Remarks ({summaryData.comments.length})
                </h3>
                <div className="space-y-3 max-h-80 overflow-y-auto">
                  {summaryData.comments.map((c, i) => (
                    <div key={i} className="p-3.5 rounded-xl bg-[#f5f9f5] dark:bg-[#0f1a13] border border-[#d9e6db] text-xs space-y-1">
                      <div className="flex justify-between font-semibold text-[#2a7d4f]">
                        <span>{c.respondent_type}</span>
                        {c.sus_score && <span>SUS: {c.sus_score}</span>}
                      </div>
                      {c.strengths && <div><b>Strengths:</b> {c.strengths}</div>}
                      {c.improvements && <div><b>Suggested Improvements:</b> {c.improvements}</div>}
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
