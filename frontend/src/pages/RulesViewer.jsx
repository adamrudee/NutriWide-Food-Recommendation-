import React, { useState, useEffect } from 'react';
import { BookOpen, Search, ShieldCheck, Filter } from 'lucide-react';
import { fetchApi } from '../services/api';

export default function RulesViewer() {
  const [rules, setRules] = useState([]);
  const [search, setSearch] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchApi('/api/rules')
      .then(res => setRules(res.rules || []))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  const categories = ['All', ...new Set(rules.map(r => r.category))];

  const filteredRules = rules.filter(r => {
    const matchesCat = selectedCategory === 'All' || r.category === selectedCategory;
    const matchesSearch = 
      r.rule_id.toLowerCase().includes(search.toLowerCase()) ||
      r.name.toLowerCase().includes(search.toLowerCase()) ||
      r.if_condition.toLowerCase().includes(search.toLowerCase()) ||
      r.then_action.toLowerCase().includes(search.toLowerCase());
    return matchesCat && matchesSearch;
  });

  return (
    <div className="max-w-5xl mx-auto py-6 space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4 border-b border-[#d9e6db] dark:border-[#2a3d30] pb-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-serif font-bold text-[#17301f] dark:text-[#e6f2e8] flex items-center gap-2">
            <BookOpen className="w-6 h-6 text-[#2a7d4f]" />
            Knowledge Base: 35 Clinical Rules + DS
          </h1>
          <p className="text-xs text-[#5a6f60] dark:text-[#9db3a3] mt-1">
            Exact propositional logic expressions loaded directly from the Excel Knowledge Base sheet.
          </p>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-white dark:bg-[#17261c] p-4 rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30]">
        <div className="flex items-center gap-2 overflow-x-auto py-1 max-w-full">
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-colors ${
                selectedCategory === cat
                  ? 'bg-[#2a7d4f] text-white'
                  : 'bg-[#f5f9f5] dark:bg-[#0f1a13] text-[#17301f] dark:text-[#e6f2e8] hover:bg-[#e2f2e8]'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="relative min-w-[220px]">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-[#5a6f60]" />
          <input
            type="text"
            placeholder="Search rules…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-9 pr-3 py-1.5 rounded-xl border border-[#d9e6db] dark:border-[#2a3d30] bg-[#f5f9f5] dark:bg-[#0f1a13] text-xs focus:ring-2 focus:ring-[#2a7d4f] focus:outline-none"
          />
        </div>
      </div>

      {/* Table */}
      <div className="bg-white dark:bg-[#17261c] rounded-2xl border border-[#d9e6db] dark:border-[#2a3d30] overflow-hidden shadow-sm">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="bg-[#e2f2e8] dark:bg-[#1c3626] text-[#17301f] dark:text-[#e6f2e8] font-semibold border-b border-[#d9e6db] dark:border-[#2a3d30]">
                <th className="p-3 w-16">ID</th>
                <th className="p-3 w-32">Category</th>
                <th className="p-3 w-40">Rule Name</th>
                <th className="p-3">IF Condition</th>
                <th className="p-3">THEN Action</th>
                <th className="p-3 w-20 text-center">Type</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#d9e6db] dark:divide-[#2a3d30]">
              {filteredRules.map(r => (
                <tr key={r.rule_id} className="hover:bg-[#f5f9f5] dark:hover:bg-[#0f1a13]/60 transition-colors">
                  <td className="p-3 font-mono font-bold text-[#2a7d4f]">{r.rule_id}</td>
                  <td className="p-3 font-medium text-[#5a6f60] dark:text-[#9db3a3]">{r.category}</td>
                  <td className="p-3 font-semibold">{r.name}</td>
                  <td className="p-3 font-mono text-[11px] text-gray-700 dark:text-gray-300">{r.if_condition}</td>
                  <td className="p-3">{r.then_action}</td>
                  <td className="p-3 text-center">
                    <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${
                      r.rule_type === 'hard_filter' ? 'bg-red-100 text-red-800 dark:bg-red-950/60 dark:text-red-300' :
                      r.rule_type === 'ranking' ? 'bg-blue-100 text-blue-800 dark:bg-blue-950/60 dark:text-blue-300' :
                      r.rule_type === 'classification' ? 'bg-purple-100 text-purple-800 dark:bg-purple-950/60 dark:text-purple-300' :
                      'bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-300'
                    }`}>
                      {r.rule_type}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
