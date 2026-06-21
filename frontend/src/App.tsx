import { useEffect, useState } from 'react'
import { fetchHealth, fetchRecommendations } from './api/client'
import { OptionCard } from './components/OptionCard'
import { ProductForm } from './components/ProductForm'
import type { PackagingOption, ProductInput } from './types/api'
import './App.css'

const defaultInput: ProductInput = {
  length_m: 0.4,
  width_m: 0.3,
  height_m: 0.25,
  weight_kg: 8.5,
  product_material: 'ceramic',
  product_shape: 'rectangular',
  wrapping_material: 'paper',
}

function App() {
  const [product, setProduct] = useState<ProductInput>(defaultInput)
  const [options, setOptions] = useState<PackagingOption[]>([])
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [modelsReady, setModelsReady] = useState<boolean | null>(null)

  useEffect(() => {
    fetchHealth()
      .then((health) => setModelsReady(health.models_ready))
      .catch(() => setModelsReady(null))
  }, [])

  async function handleGenerate() {
    setLoading(true)
    setError(null)
    setSelectedId(null)

    try {
      const response = await fetchRecommendations(product)
      setOptions(response.options)
      setSelectedId('recommended')
    } catch (err) {
      setOptions([])
      setError(err instanceof Error ? err.message : 'Something went wrong')
    } finally {
      setLoading(false)
    }
  }

  const selectedOption = options.find((option) => option.id === selectedId) ?? null

  return (
    <div className="app">
      <header className="hero">
        <div>
          <p className="eyebrow">Pack Step</p>
          <h1>Find the right corrugated packaging</h1>
          <p className="hero-copy">
            Enter product size, weight, material, shape, and wrapping choice. We&apos;ll
            generate three packaging paths so you can pick what fits best.
          </p>
        </div>
        {modelsReady === false && (
          <div className="status-banner warning">
            Models are not trained yet — showing rule-based recommendations.
          </div>
        )}
        {modelsReady === null && (
          <div className="status-banner muted">Could not reach the API. Start the backend on port 8000.</div>
        )}
      </header>

      <main className="layout">
        <section className="panel input-panel">
          <h2>Product details</h2>
          <ProductForm
            values={product}
            loading={loading}
            onChange={setProduct}
            onSubmit={handleGenerate}
          />
          {error && <p className="error-message">{error}</p>}
        </section>

        <section className="panel results-panel">
          <div className="results-header">
            <h2>Packaging options</h2>
            <p>{options.length ? 'Compare and choose the option that fits your needs.' : 'Submit the form to see recommendations.'}</p>
          </div>

          {options.length > 0 && (
            <div className="options-grid">
              {options.map((option) => (
                <OptionCard
                  key={option.id}
                  option={option}
                  selected={selectedId === option.id}
                  onSelect={setSelectedId}
                />
              ))}
            </div>
          )}

          {selectedOption && (
            <div className="selection-summary">
              <h3>Your choice: {selectedOption.label}</h3>
              <p>
                FEFCO {selectedOption.recommendation.fefco.code}{' '}
                {selectedOption.recommendation.fefco.name} with inner dimensions{' '}
                {selectedOption.recommendation.inner_dimensions.length_mm.toFixed(0)} ×{' '}
                {selectedOption.recommendation.inner_dimensions.width_mm.toFixed(0)} ×{' '}
                {selectedOption.recommendation.inner_dimensions.height_mm.toFixed(0)} mm.
              </p>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
