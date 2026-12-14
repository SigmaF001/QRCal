import { ArcElement, Chart as ChartJS, Tooltip } from 'chart.js'
import { Sparkles } from 'lucide-react'
import { Doughnut } from 'react-chartjs-2'
import { formatNumber, MACROS, macroPercentages } from '../../utils/nutrition'
import './nutrition.css'

ChartJS.register(ArcElement, Tooltip)

const EMPTY_COLOR = '#e5e7eb'

export default function MacroChart({ record }) {
  const pct = macroPercentages(record)
  const empty = MACROS.every((m) => pct[m.key] === 0)
  const label = `สัดส่วนสารอาหาร: ${MACROS.map((m) => `${m.label} ${pct[m.key]}%`).join(', ')}`

  const data = empty
    ? { labels: ['ไม่มีข้อมูล'], datasets: [{ data: [1], backgroundColor: [EMPTY_COLOR], borderWidth: 0 }] }
    : {
        labels: MACROS.map((m) => m.label),
        datasets: [
          {
            data: MACROS.map((m) => pct[m.key]),
            backgroundColor: MACROS.map((m) => m.hex),
            borderWidth: 0,
          },
        ],
      }

  const options = {
    cutout: '68%',
    responsive: true,
    maintainAspectRatio: true,
    plugins: {
      legend: { display: false },
      tooltip: {
        enabled: !empty,
        callbacks: { label: (ctx) => ` ${ctx.label} ${ctx.parsed}%` },
      },
    },
  }

  return (
    <section className="sub-card macro-chart" aria-labelledby="macro-title">
      <h3 className="sub-title" id="macro-title">
        <Sparkles size={22} aria-hidden="true" />
        สัดส่วนสารอาหาร
      </h3>
      <div className="macro-chart-body">
        <div className="doughnut" role="img" aria-label={label}>
          <Doughnut data={data} options={options} />
          <div className="doughnut-center" aria-hidden="true">
            <span className="doughnut-kcal">{formatNumber(record.calories_kcal, 0)}</span>
            <span className="doughnut-unit">kcal</span>
          </div>
        </div>
        <ul className="legend">
          {MACROS.map((m) => (
            <li key={m.key}>
              <span className="legend-dot" style={{ background: m.color }} aria-hidden="true" />
              <span className="legend-label">{m.label}</span>
              <span className="legend-value">{`${pct[m.key]}%`}</span>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}
