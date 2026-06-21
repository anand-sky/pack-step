import type { FormEvent } from 'react'
import type {
  ProductInput,
  ProductMaterial,
  ProductShape,
  WrappingMedium,
} from '../types/api'

interface ProductFormProps {
  values: ProductInput
  loading: boolean
  onChange: (values: ProductInput) => void
  onSubmit: () => void
}

const dimensionFields: Array<{
  key: 'length_m' | 'width_m' | 'height_m' | 'weight_kg'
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

const materialOptions: Array<{ value: ProductMaterial; label: string }> = [
  { value: 'metal', label: 'Metal' },
  { value: 'wood', label: 'Wood' },
  { value: 'ceramic', label: 'Ceramic' },
  { value: 'glass', label: 'Glass' },
  { value: 'plastic', label: 'Plastic' },
  { value: 'rubber', label: 'Rubber' },
  { value: 'textile', label: 'Textile' },
  { value: 'composite', label: 'Composite' },
  { value: 'other', label: 'Other' },
]

const shapeOptions: Array<{ value: ProductShape; label: string }> = [
  { value: 'rectangular', label: 'Rectangular' },
  { value: 'cylindrical', label: 'Cylindrical' },
  { value: 'irregular', label: 'Irregular' },
]

const wrappingOptions: Array<{ value: WrappingMedium; label: string; hint: string }> = [
  {
    value: 'paper',
    label: 'Paper',
    hint: 'GSM chosen from industry-standard kraft grades',
  },
  {
    value: 'plastic_film',
    label: 'Plastic film',
    hint: 'Thickness in microns per stretch-wrap standards',
  },
  {
    value: 'flute_medium',
    label: 'Flute',
    hint: 'Corrugated flute type and board grammage',
  },
]

export function ProductForm({ values, loading, onChange, onSubmit }: ProductFormProps) {
  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    onSubmit()
  }

  return (
    <form className="product-form" onSubmit={handleSubmit}>
      <fieldset className="form-section">
        <legend>Dimensions</legend>
        <div className="form-grid">
          {dimensionFields.map(({ key, label, unit, step, max }) => (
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
      </fieldset>

      <fieldset className="form-section">
        <legend>Product</legend>
        <div className="form-grid">
          <label className="field">
            <span className="field-label">Material</span>
            <div className="field-input-wrap select-wrap">
              <select
                value={values.product_material}
                onChange={(event) =>
                  onChange({
                    ...values,
                    product_material: event.target.value as ProductMaterial,
                  })
                }
                required
              >
                {materialOptions.map(({ value, label }) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
          </label>

          <label className="field">
            <span className="field-label">Shape</span>
            <div className="field-input-wrap select-wrap">
              <select
                value={values.product_shape}
                onChange={(event) =>
                  onChange({
                    ...values,
                    product_shape: event.target.value as ProductShape,
                  })
                }
                required
              >
                {shapeOptions.map(({ value, label }) => (
                  <option key={value} value={value}>
                    {label}
                  </option>
                ))}
              </select>
            </div>
          </label>
        </div>
      </fieldset>

      <fieldset className="form-section">
        <legend>Wrapping</legend>
        <label className="field">
          <span className="field-label">Wrapping material</span>
          <div className="field-input-wrap select-wrap">
            <select
              value={values.wrapping_material}
              onChange={(event) =>
                onChange({
                  ...values,
                  wrapping_material: event.target.value as WrappingMedium,
                })
              }
              required
            >
              {wrappingOptions.map(({ value, label }) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </div>
          <span className="field-hint">
            {wrappingOptions.find((option) => option.value === values.wrapping_material)
              ?.hint ?? ''}
          </span>
        </label>
      </fieldset>

      <button type="submit" className="primary-button" disabled={loading}>
        {loading ? 'Generating options…' : 'Generate packaging options'}
      </button>
    </form>
  )
}
