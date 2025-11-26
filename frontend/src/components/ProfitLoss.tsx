import { useState } from 'react';
import { Search, TrendingUp, TrendingDown, DollarSign } from 'lucide-react';

interface ProfitLossProps {
  user: { uid: number; password: string };
}

interface PnLData {
  year: number;
  total_income: number;
  total_cogs: number;
  gross_profit: number;
  total_expense: number;
  total_depreciation: number;
  operating_income: number;
  net_income: number;
}

export default function ProfitLoss({ user }: ProfitLossProps) {
  const [year, setYear] = useState(new Date().getFullYear());
  const [data, setData] = useState<PnLData | null>(null);
  const [loading, setLoading] = useState(false);

  const fetchData = async () => {
    setLoading(true);
    try {
      const response = await fetch('http://localhost:8000/api/profit-loss', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ year, uid: user.uid, password: user.password }),
      });
      const result = await response.json();
      setData(result);
    } catch (error) {
      console.error('Error fetching P&L:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 2,
    }).format(value);
  };

  const MetricCard = ({ label, value, icon: Icon, positive }: { label: string; value: number; icon: any; positive?: boolean }) => (
    <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10 hover:bg-white/10 transition-all duration-300 hover:scale-105 hover:shadow-lg hover:shadow-cyan-500/20">
      <div className="flex items-center justify-between mb-3">
        <span className="text-gray-400 text-sm font-medium">{label}</span>
        <Icon className={`w-5 h-5 ${value >= 0 ? 'text-green-400' : 'text-red-400'}`} />
      </div>
      <div className={`text-2xl font-bold ${value >= 0 ? 'text-green-400' : 'text-red-400'}`}>
        {formatCurrency(value)}
      </div>
    </div>
  );

  return (
    <div className="space-y-6 animate-fadeIn">
      <div className="bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-6 border border-white/20">
        <div className="flex gap-4 items-end">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-200 mb-2">Select Year</label>
            <input
              type="number"
              value={year}
              onChange={(e) => setYear(parseInt(e.target.value))}
              className="w-full px-4 py-3 bg-white/5 border border-white/10 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-cyan-500 transition-all duration-300"
              min="2000"
              max="2100"
            />
          </div>
          <button
            onClick={fetchData}
            disabled={loading}
            className="px-6 py-3 bg-gradient-to-r from-blue-500 to-cyan-500 text-white font-semibold rounded-lg shadow-lg hover:shadow-cyan-500/50 transform hover:scale-105 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none flex items-center gap-2"
          >
            {loading ? (
              <>
                <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Loading...
              </>
            ) : (
              <>
                <Search className="w-5 h-5" />
                Generate Report
              </>
            )}
          </button>
        </div>
      </div>

      {data && (
        <div className="space-y-6 animate-slideUp">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <MetricCard label="Total Income" value={data.total_income} icon={DollarSign} positive />
            <MetricCard label="Cost of Goods Sold" value={-data.total_cogs} icon={TrendingDown} />
            <MetricCard label="Gross Profit" value={data.gross_profit} icon={TrendingUp} positive />
            <MetricCard label="Operating Expenses" value={-data.total_expense} icon={TrendingDown} />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <MetricCard label="Depreciation" value={-data.total_depreciation} icon={TrendingDown} />
            <MetricCard label="Operating Income" value={data.operating_income} icon={TrendingUp} positive />
            <div className="bg-gradient-to-br from-cyan-500/20 to-blue-500/20 backdrop-blur-sm rounded-xl p-6 border-2 border-cyan-500/50 hover:scale-105 transition-all duration-300 shadow-lg shadow-cyan-500/30">
              <div className="flex items-center justify-between mb-3">
                <span className="text-white text-sm font-bold">NET INCOME</span>
                {data.net_income >= 0 ? (
                  <TrendingUp className="w-6 h-6 text-green-400" />
                ) : (
                  <TrendingDown className="w-6 h-6 text-red-400" />
                )}
              </div>
              <div className={`text-3xl font-bold ${data.net_income >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {formatCurrency(data.net_income)}
              </div>
            </div>
          </div>

          <div className="bg-white/5 backdrop-blur-sm rounded-xl p-6 border border-white/10">
            <h3 className="text-xl font-semibold text-white mb-4">Detailed Breakdown</h3>
            <div className="space-y-3">
              {[
                { label: 'Revenue', value: data.total_income },
                { label: 'Less: Cost of Goods Sold', value: -data.total_cogs, indent: true },
                { label: 'Gross Profit', value: data.gross_profit, bold: true },
                { label: 'Less: Operating Expenses', value: -data.total_expense, indent: true },
                { label: 'Operating Income', value: data.operating_income, bold: true },
                { label: 'Less: Depreciation', value: -data.total_depreciation, indent: true },
                { label: 'Net Income', value: data.net_income, bold: true, highlight: true },
              ].map((item, index) => (
                <div
                  key={index}
                  className={`flex justify-between items-center py-3 border-b border-white/5 transition-all duration-300 hover:bg-white/5 hover:px-2 rounded ${
                    item.indent ? 'pl-6' : ''
                  } ${item.highlight ? 'bg-gradient-to-r from-cyan-500/10 to-transparent' : ''}`}
                >
                  <span className={`${item.bold ? 'font-bold text-white' : 'text-gray-300'}`}>
                    {item.label}
                  </span>
                  <span className={`${item.bold ? 'font-bold' : ''} ${item.value >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {formatCurrency(item.value)}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
