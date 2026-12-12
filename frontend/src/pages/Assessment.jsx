import React, { useState, useEffect } from 'react';
import { 
  ArrowLeft, 
  ArrowRight, 
  RotateCcw, 
  Sparkles, 
  Calculator, 
  Loader2, 
  AlertCircle,
  Check
} from 'lucide-react';
import { SAMPLES, fetchApi } from '../services/api';

const OPTION_LABELS = {
  Low_Sugar: 'Low Sugar (<= 10g)',
  Low_Sodium: 'Low Sodium (<= 600mg)',
  High_Sugar: 'Avoid High Sugar (> 10g)',
  High_Sodium: 'Avoid High Sodium (> 600mg)'
};

const STEPS = [
  {
    id: 'personal',
    section: 'A',
    title: 'Personal Information',
    fields: [
      { name: 'age', label: 'Age (years)', type: 'number', min: 18, max: 75, placeholder: '18 - 75' },
      { name: 'gender', label: 'Biological Gender', type: 'select', options: ['Male', 'Female'] },
      { name: 'weight_kg', label: 'Weight (kg)', type: 'number', min: 30, max: 300, step: 0.1, placeholder: '30 - 300' },
      { name: 'height_cm', label: 'Height (cm)', type: 'number', min: 100, max: 230, step: 0.1, placeholder: '100 - 230' },
    ]
  },
  {
    id: 'health',
    section: 'B',
    title: 'Health Profile',
    fields: [
      { name: 'disease_type', label: 'Primary Condition(s) (Select multiple if applicable)', type: 'multiselect', options: ['None', 'Diabetes', 'Hypertension', 'Obesity'] },
      { name: 'severity', label: 'Condition Severity', type: 'select', options: ['None', 'Mild', 'Moderate', 'Severe'] }
    ]
  },
  {
    id: 'lifestyle',
    section: 'C',
    title: 'Lifestyle & Diet',
    fields: [
      { name: 'activity_level', label: 'Physical Activity Level', type: 'select', options: ['Sedentary', 'Moderate', 'Active'] },
      { name: 'dietary_tags', label: 'Dietary Preference', type: 'select', options: ['Non-Vegetarian', 'Vegetarian'] }
    ]
  },
  {
    id: 'restrictions',
    section: 'D',
    title: 'Restrictions & Allergies',
    fields: [
      { name: 'dietary_restrictions', label: 'Clinical Restriction(s) (Select multiple if applicable)', type: 'multiselect', options: ['None', 'Low_Sugar', 'Low_Sodium', 'High_Sugar', 'High_Sodium'] },
      { name: 'allergies', label: 'Known Allergen(s) (Hard Exclusion)', type: 'multiselect', options: ['None', 'Dairy', 'Gluten', 'Peanut'] }
    ]
  },
  {
    id: 'preferences',
    section: 'E',
    title: 'Meal Preferences',
    fields: [
      { name: 'preferred_cuisine', label: 'Preferred Cuisine', type: 'select', options: ['Malaysian', 'Chinese', 'Indian', 'Italian', 'Mexican'] },
      { name: 'meal_type_filter', label: 'Meal Type', type: 'select', options: ['Breakfast', 'Lunch', 'Dinner', 'Snack'] }
    ]
  }
];

export default function Assessment({ onComplete }) {
  const [currentStep, setCurrentStep] = useState(0);
  const [formData, setFormData] = useState({
    age: '',
    gender: 'Female',
    weight_kg: '',
    height_cm: '',
    disease_type: ['None'],
    severity: 'None',
    activity_level: 'Moderate',
    dietary_tags: 'Non-Vegetarian',
    dietary_restrictions: ['None'],
    allergies: ['None'],
    preferred_cuisine: 'Malaysian',
    meal_type_filter: 'Lunch'
  });

  const [errors, setErrors] = useState({});
  const [calculatedPreview, setCalculatedPreview] = useState(null);
  const [loading, setLoading] = useState(false);

  // Auto-recalculate BMI and BMR preview when physical stats change
  useEffect(() => {
    const { age, gender, weight_kg, height_cm, activity_level } = formData;
    if (age && weight_kg && height_cm && gender && activity_level) {
      const a = parseInt(age);
      const w = parseFloat(weight_kg);
      const h = parseFloat(height_cm);
      if (a >= 18 && a <= 75 && w >= 30 && w <= 300 && h >= 100 && h <= 230) {
        fetchApi('/api/users/assessment', {
          method: 'POST',
          body: JSON.stringify({ age: a, gender, weight_kg: w, height_cm: h, activity_level })
        })
          .then(res => setCalculatedPreview(res.results))
          .catch(() => setCalculatedPreview(null));
      }
    }
  }, [formData.age, formData.gender, formData.weight_kg, formData.height_cm, formData.activity_level]);

  const handleChange = (name, value) => {
    setFormData(prev => ({ ...prev, [name]: value }));

    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const handleMultiToggle = (name, option) => {
    setFormData(prev => {
      const current = Array.isArray(prev[name]) ? prev[name] : [prev[name]];
      let next;

      if (option === 'None') {
        next = ['None'];
      } else {
        const withoutNone = current.filter(item => item !== 'None');
        if (withoutNone.includes(option)) {
          next = withoutNone.filter(item => item !== option);
        } else {
          next = [...withoutNone, option];
        }
        if (next.length === 0) {
          next = ['None'];
        }
      }

      const updated = { ...prev, [name]: next };

      // Keep disease & severity in sync
      if (name === 'disease_type') {
        const isNoneOnly = next.length === 1 && next[0] === 'None';
        if (isNoneOnly) updated.severity = 'None';
        else if (updated.severity === 'None') updated.severity = 'Mild';
      }

      return updated;
    });

    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const loadSample = (sampleName) => {
    const sample = SAMPLES[sampleName];
    if (sample) {
      setFormData({
        ...sample,
        disease_type: Array.isArray(sample.disease_type)
          ? sample.disease_type
          : String(sample.disease_type).split(',').map(s => s.trim()),
        dietary_restrictions: Array.isArray(sample.dietary_restrictions)
          ? sample.dietary_restrictions
          : String(sample.dietary_restrictions).split(',').map(s => s.trim()),
        allergies: Array.isArray(sample.allergies)
          ? sample.allergies
          : String(sample.allergies).split(',').map(s => s.trim())
      });
      setErrors({});
      setCurrentStep(STEPS.length - 1);
    }
  };

  const handleReset = () => {
    setFormData({
      age: '',
      gender: 'Female',
      weight_kg: '',
      height_cm: '',
      disease_type: ['None'],
      severity: 'None',
      activity_level: 'Moderate',
      dietary_tags: 'Non-Vegetarian',
      dietary_restrictions: ['None'],
      allergies: ['None'],
      preferred_cuisine: 'Malaysian',
      meal_type_filter: 'Lunch'
    });
    setErrors({});
    setCurrentStep(0);
    setCalculatedPreview(null);
  };

  const validateStep = (stepIdx) => {
    const stepObj = STEPS[stepIdx];
    const newErrors = {};

    stepObj.fields.forEach(f => {
      const val = formData[f.name];
      if (f.type === 'multiselect') {
        if (!Array.isArray(val) || val.length === 0) {
          newErrors[f.name] = `Please select at least one option for ${f.label.toLowerCase()}.`;
        }
      } else if (val === undefined || val === '') {
        newErrors[f.name] = `Please provide ${f.label.toLowerCase()}.`;
      } else if (f.type === 'number') {
        const num = parseFloat(val);
        if (isNaN(num) || num < f.min || num > f.max) {
          newErrors[f.name] = `${f.label} must be between ${f.min} and ${f.max}.`;
        }
      }
    });

    if (stepIdx === 1) { // Disease step
      const isNoneOnly = formData.disease_type.length === 1 && formData.disease_type[0] === 'None';
      if (isNoneOnly && formData.severity !== 'None') {
        newErrors.severity = "Severity must be 'None' when Disease is 'None'.";
      } else if (!isNoneOnly && formData.severity === 'None') {
        newErrors.severity = "Select Mild, Moderate, or Severe for this condition.";
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleNext = () => {
    if (validateStep(currentStep)) {
      setCurrentStep(prev => Math.min(prev + 1, STEPS.length - 1));
    }
  };

  const handleBack = () => {
    setCurrentStep(prev => Math.max(prev - 1, 0));
  };

  const handleSubmit = async () => {
    for (let i = 0; i < STEPS.length; i++) {
      if (!validateStep(i)) {
        setCurrentStep(i);
        return;
      }
    }

    setLoading(true);
    try {
      const payload = {
        age: parseInt(formData.age),
        gender: formData.gender,
        weight_kg: parseFloat(formData.weight_kg),
        height_cm: parseFloat(formData.height_cm),
        disease_type: formData.disease_type,
        severity: formData.severity,
        activity_level: formData.activity_level,
        dietary_tags: formData.dietary_tags,
        dietary_restrictions: formData.dietary_restrictions,
        allergies: formData.allergies,
        preferred_cuisine: formData.preferred_cuisine,
        meal_type_filter: formData.meal_type_filter
      };

      const result = await fetchApi('/api/recommendations', {
        method: 'POST',
        body: JSON.stringify(payload)
      });

      onComplete(result);
    } catch (err) {
      setErrors({ form: err.message || 'Failed to execute inference engine' });
    } finally {
      setLoading(false);
    }
  };

  const currentStepObj = STEPS[currentStep];

  return (
    <div className="max-w-3xl mx-auto py-6 space-y-6">
      {/* Sample Presets */}
      <div className="bg-white dark:bg-[#17261c] p-4 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-2 text-[#5a6f60] dark:text-[#9db3a3]">
          <Sparkles className="w-4 h-4 text-[#2a7d4f]" />
          <span className="font-semibold">Test Profiles:</span>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {Object.keys(SAMPLES).map(sName => (
            <button
              key={sName}
              onClick={() => loadSample(sName)}
              className="px-3 py-1.5 rounded-lg bg-[#f5f9f5] dark:bg-[#1c3626] hover:bg-[#e2f2e8] text-[#17301f] dark:text-[#e6f2e8] border border-[#d9e6db] dark:border-[#2a3d30] font-medium transition-colors"
            >
              {sName}
            </button>
          ))}
          <button
            onClick={handleReset}
            className="px-2.5 py-1.5 rounded-lg text-red-600 hover:bg-red-50 dark:hover:bg-red-950/30 flex items-center gap-1 font-medium transition-colors"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            Reset
          </button>
        </div>
      </div>

      {/* Main Assessment Card */}
      <div className="bg-white dark:bg-[#17261c] p-6 md:p-8 rounded-3xl border border-[#d9e6db] dark:border-[#2a3d30] shadow-sm space-y-6">
        {/* Progress Bar */}
        <div className="space-y-2">
          <div className="flex justify-between items-center text-xs font-semibold text-[#5a6f60] dark:text-[#9db3a3]">
            <span>Section {currentStepObj.section} of {STEPS.length}</span>
            <span>{currentStepObj.title}</span>
          </div>
          <div className="grid grid-cols-5 gap-2">
            {STEPS.map((s, idx) => (
              <div 
                key={s.id}
                className={`h-2 rounded-full transition-all ${
                  idx <= currentStep 
                    ? 'bg-[#2a7d4f]' 
                    : 'bg-[#d9e6db] dark:bg-[#2a3d30]'
                }`}
              />
            ))}
          </div>
        </div>

        {/* Form Fields */}
        <div className="space-y-5 pt-2">
          <h2 className="text-xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8]">
            {currentStepObj.title}
          </h2>

          {errors.form && (
            <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-900/50 text-red-700 dark:text-red-300 text-xs flex items-center gap-2">
              <AlertCircle className="w-4 h-4 flex-shrink-0" />
              <span>{errors.form}</span>
            </div>
          )}

          <div className="grid sm:grid-cols-2 gap-4">
            {currentStepObj.fields.map(field => (
              <div key={field.name} className="space-y-1.5">
                <label className="block text-xs font-semibold text-[#17301f] dark:text-[#e6f2e8]">
                  {field.label}
                </label>
                {field.type === 'multiselect' ? (
                  <div className="flex flex-wrap gap-2 pt-0.5">
                    {field.options.map(opt => {
                      const selected = Array.isArray(formData[field.name]) && formData[field.name].includes(opt);
                      return (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => handleMultiToggle(field.name, opt)}
                          className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border text-xs font-semibold transition-all ${
                            selected
                              ? 'bg-[#2a7d4f] text-white border-[#2a7d4f] shadow-sm'
                              : 'bg-[#f5f9f5] dark:bg-[#0f1a13] text-[#17301f] dark:text-[#e6f2e8] border-[#d9e6db] dark:border-[#2a3d30] hover:bg-[#e2f2e8] dark:hover:bg-[#1c3626]'
                          }`}
                        >
                          <span className={`w-3.5 h-3.5 rounded flex items-center justify-center border ${
                            selected ? 'bg-white text-[#2a7d4f] border-white' : 'border-[#9db3a3]'
                          }`}>
                            {selected && <Check className="w-2.5 h-2.5 stroke-[3]" />}
                          </span>
                          {OPTION_LABELS[opt] || opt.replace(/_/g, ' ')}
                        </button>
                      );
                    })}
                  </div>
                ) : field.type === 'select' ? (
                  <select
                    value={formData[field.name]}
                    disabled={field.name === 'severity' && formData.disease_type.length === 1 && formData.disease_type[0] === 'None'}
                    onChange={(e) => handleChange(field.name, e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] text-[#17301f] dark:text-[#e6f2e8] text-sm focus:outline-none focus:ring-2 focus:ring-[#2a7d4f] disabled:opacity-60 disabled:cursor-not-allowed"
                  >
                    {(field.name === 'severity'
                      ? (formData.disease_type.length === 1 && formData.disease_type[0] === 'None' ? ['None'] : ['Mild', 'Moderate', 'Severe'])
                      : field.options
                    ).map(opt => (
                      <option key={opt} value={opt}>
                        {opt.replace(/_/g, ' ')}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    type="number"
                    min={field.min}
                    max={field.max}
                    step={field.step || 1}
                    placeholder={field.placeholder}
                    value={formData[field.name]}
                    onChange={(e) => handleChange(field.name, e.target.value)}
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] text-[#17301f] dark:text-[#e6f2e8] text-sm focus:outline-none focus:ring-2 focus:ring-[#2a7d4f]"
                  />
                )}
                {errors[field.name] && (
                  <p className="text-[11px] text-red-600 dark:text-red-400">
                    {errors[field.name]}
                  </p>
                )}
              </div>
            ))}
          </div>
        </div>

        {/* Automated Clinical Preview Box (Shown on step 5 or when calculated) */}
        {calculatedPreview && (
          <div className="p-4 rounded-2xl bg-[#e2f2e8] dark:bg-[#1c3626] border border-[#2a7d4f]/30 space-y-3">
            <div className="flex items-center gap-2 text-xs font-bold text-[#2a7d4f] dark:text-[#5fc58a]">
              <Calculator className="w-4 h-4" />
              Automated Clinical Baseline Calculations
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
              <div className="p-2.5 bg-white dark:bg-[#17261c] rounded-xl border border-[#d9e6db]/60">
                <span className="block text-xs text-[#5a6f60] dark:text-[#9db3a3]">BMI</span>
                <span className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">
                  {calculatedPreview.bmi}
                </span>
              </div>
              <div className="p-2.5 bg-white dark:bg-[#17261c] rounded-xl border border-[#d9e6db]/60">
                <span className="block text-xs text-[#5a6f60] dark:text-[#9db3a3]">Category ({calculatedPreview.bmi_rule_id})</span>
                <span className="font-semibold text-xs text-[#2a7d4f] dark:text-[#5fc58a] block mt-0.5">
                  {calculatedPreview.bmi_category}
                </span>
              </div>
              <div className="p-2.5 bg-white dark:bg-[#17261c] rounded-xl border border-[#d9e6db]/60">
                <span className="block text-xs text-[#5a6f60] dark:text-[#9db3a3]">BMR</span>
                <span className="font-serif font-bold text-base text-[#17301f] dark:text-[#e6f2e8]">
                  {calculatedPreview.bmr} <span className="text-[10px] font-sans font-normal">kcal</span>
                </span>
              </div>
              <div className="p-2.5 bg-white dark:bg-[#17261c] rounded-xl border border-[#d9e6db]/60">
                <span className="block text-xs text-[#5a6f60] dark:text-[#9db3a3]">TDEE Target</span>
                <span className="font-serif font-bold text-base text-[#2a7d4f] dark:text-[#5fc58a]">
                  {calculatedPreview.tdee} <span className="text-[10px] font-sans font-normal">kcal</span>
                </span>
              </div>
            </div>
            <p className="text-[11px] text-[#5a6f60] dark:text-[#9db3a3] italic text-center">
              *TDEE calculated using Mifflin-St Jeor formula with a provisional {calculatedPreview.activity_factor}x activity factor.
            </p>
          </div>
        )}

        {/* Navigation Buttons */}
        <div className="flex justify-between items-center pt-4 border-t border-[#d9e6db] dark:border-[#2a3d30]">
          <button
            type="button"
            disabled={currentStep === 0 || loading}
            onClick={handleBack}
            className="px-5 py-2.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] text-sm font-semibold text-[#17301f] dark:text-[#e6f2e8] hover:bg-[#f5f9f5] dark:hover:bg-[#0f1a13] disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          {currentStep < STEPS.length - 1 ? (
            <button
              type="button"
              onClick={handleNext}
              className="px-6 py-2.5 rounded-xl bg-[#2a7d4f] hover:bg-[#226941] text-white text-sm font-semibold flex items-center gap-2 shadow"
            >
              Next
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              type="button"
              disabled={loading}
              onClick={handleSubmit}
              className="px-6 py-2.5 rounded-xl bg-[#2a7d4f] hover:bg-[#226941] text-white text-sm font-semibold flex items-center gap-2 shadow disabled:opacity-50"
            >
              {loading ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Running Inference Engine…
                </>
              ) : (
                <>
                  Generate Recommendations
                  <Sparkles className="w-4 h-4" />
                </>
              )}
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
