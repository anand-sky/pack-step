import type { FormEvent } from 'react'
import type { ProductInput } from '../types/api'

interface ProductFormProps {
  values: ProductInput
  loading: boolean
  onChange: (values: ProductInput) => void
  onSubmit: () => void
}

const fields: Array<{
  key: keyof ProductInput
  label: string
  unit: string
  step: number
  max: number
}> = [
  { key: 'length_m', label: 'Length', unit: 'm', step: 0.01, max: 3 },
  { key: 'width_m', label: 'Width', unit: 'm', step: 0.01, max: 3 },
  { key: 'height_m', label: 'Height', unit: 'm', step: 0.01, max: 3 },
  { key: 'weight_kg', label: 'Weight', unit: 'kg', step: 0.1, max: 100 },
]

export function ProductForm({ values, loading, onChange, onSubmit }: ProductFormProps) {
  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    onSubmit()
  }

  return (
    <form className="product-form" onSubmit={handleSubmit}>
      <div className="form-grid">
        {fields.map(({ key, label, unit, step, max }) => (
          <label key={key} className="field">
            <span className="field-label">{label}</span>
            <div className="field-input-wrap">
              <input
                type="number"
                min={step}
                max={max}
                step={step}
                value={values[key]}
                onChange={(event) =>
                  onChange({ ...values, [key]: Number(event.target.value) })
                }
                required
              />
              <span className="field-unit">{unit}</span>
            </div>
            {key !== 'weight_kg' && (
              <span className="field-hint">
                {(values[key] * 1000).toFixed(0)} mm
              </span>
            )}
          </label>
        ))}
      </div>
      <button type="submit" className="primary-button" disabled={loading}>
        {loading ? 'Generating options…' : 'Generate packaging options'}
      </button>
    </form>
  )
}
