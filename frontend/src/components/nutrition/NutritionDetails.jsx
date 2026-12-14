import Disclaimer from './Disclaimer'
import MacroChart from './MacroChart'
import NutritionCard from './NutritionCard'

export default function NutritionDetails({ record }) {
  return (
    <div className="nutrition-details">
      <div className="nutrition-grid">
        <NutritionCard record={record} />
        <MacroChart record={record} />
      </div>
      <Disclaimer />
    </div>
  )
}
